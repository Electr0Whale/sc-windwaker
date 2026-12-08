"""Generate text/pass6_linewrap.json to eliminate:
1. Lone punctuation lines (even when preceded by color/control codes).
2. Mid-sentence orphan tail lines (<= 2 CJK chars on a continuation line).
3. Over-wide lines (> 840 CKingMsg font units ~= 20 full-width CJK chars) that risk
   engine auto-wrapping 1-2 orphan characters onto the next line.

Uses balanced kinsoku-aware (避头尾) wrapping + 4-line page-boundary repagination
while preserving 100% of text characters and control codes.
"""
import collections
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bffnt  # noqa: E402
import msbt  # noqa: E402

CODE_RE = re.compile(r"\{(?:[0-9A-F]{4}|0E:[^{}]*)\}")
CJK_RE = re.compile(r"[\u4e00-\u9fff]")
NO_LINE_START = set("，。！？；：、”’》）】…·.,!?;:)]~～")
NO_LINE_END = set("“‘《（【([")
SENTENCE_BREAK = set("，。！？；：、…")
MAX_LINE_W = 840  # ~20 full-width CJK chars (99.9% of retail EN lines are <= 856)


def build_width_fn(font_path):
    f = bffnt.parse(open(font_path, "rb").read())
    wmap = {}
    for first, last, entries in f.cwdh:
        for i, e in enumerate(entries):
            wmap[first + i] = e[2]
    def_w = f.finf["def_char"]

    def char_w(ch):
        gi = f.charmap.get(ord(ch))
        return wmap.get(gi, def_w) if gi is not None else def_w

    def line_w(line):
        scale = 1.0
        m = re.search(r"\{0E:0:2:2:([0-9A-F]{4})\}", line)
        if m:
            v = int(m.group(1), 16)
            if 30 <= v <= 150:
                scale = v / 100.0
        s = re.sub(r"\{0E:3:[^{}]*\}", "国", line)
        s = re.sub(r"\{0E:2:[^{}]*\}", "林克林克", s)
        s = CODE_RE.sub("", s)
        return int(sum(char_w(c) for c in s) * scale)

    return char_w, line_w


def plain(s):
    return CODE_RE.sub("", s).strip()


def load_tree(root):
    out = {}
    for dp, _, fs in os.walk(root):
        for fn in fs:
            if fn.endswith(".msbt"):
                stem = os.path.splitext(fn)[0]
                data = open(os.path.join(dp, fn), "rb").read()
                msgs, _ = msbt.read(data)
                labels = msbt.read_labels(data) or {}
                for i, m in enumerate(msgs):
                    lb = labels.get(i)
                    out[f"{stem}#{lb}" if lb else f"{stem}#idx{i}"] = msbt.to_display(m)
    return out


def tokenize_para(text, char_w):
    """Split a paragraph into atomic tokens: each token is (str, width, visible_char_or_empty).
    Control codes attach to the next visible token (or previous token if trailing).
    English words / numbers stay grouped as single tokens so we don't split inside words.
    """
    parts = re.split(r"(\{(?:[0-9A-F]{4}|0E:[^{}]*)\})", text)
    raw = []  # list of (is_code, text)
    for idx, p in enumerate(parts):
        if not p:
            continue
        if idx % 2 == 1:
            raw.append((True, p))
        else:
            # Split into ASCII word/number runs or single chars
            for m in re.finditer(r"[A-Za-z0-9']+|\s|.", p):
                raw.append((False, m.group(0)))

    tokens = []  # (str, width, visible_str)
    pending_codes = ""
    pending_code_w = 0
    for is_code, seg in raw:
        if is_code:
            cw = 42 if seg.startswith("{0E:3:") else (168 if seg.startswith("{0E:2:") else 0)
            if cw > 0:
                # Data/icon control code is itself a visible token
                tokens.append((pending_codes + seg, pending_code_w + cw, "国"))
                pending_codes = ""
                pending_code_w = 0
            else:
                pending_codes += seg
        else:
            w = sum(char_w(c) for c in seg)
            tokens.append((pending_codes + seg, pending_code_w + w, seg))
            pending_codes = ""
            pending_code_w = 0

    if pending_codes:
        if tokens:
            s, w, v = tokens[-1]
            tokens[-1] = (s + pending_codes, w + pending_code_w, v)
        else:
            tokens.append((pending_codes, pending_code_w, ""))
    return tokens


def wrap_paragraph(lines, char_w, line_w):
    """Reflow a contiguous paragraph block into balanced lines <= MAX_LINE_W with kinsoku rules."""
    # Preserve leading/trailing spaces carefully when joining Chinese lines
    joined = ""
    for li, ln in enumerate(lines):
        if li == 0:
            joined = ln
        else:
            prev_p = plain(joined)
            cur_p = plain(ln)
            # Add space only between two ASCII alphanumeric chars
            if prev_p and cur_p and prev_p[-1].isascii() and prev_p[-1].isalnum() and cur_p[0].isascii() and cur_p[0].isalnum():
                joined += " " + ln.lstrip(" ")
            else:
                joined += ln.lstrip(" ")

    # Respect effective scale if entire paragraph is scaled down (e.g. 75%)
    scale = 1.0
    m = re.search(r"\{0E:0:2:2:([0-9A-F]{4})\}", joined)
    if m:
        v = int(m.group(1), 16)
        if 30 <= v <= 150:
            scale = v / 100.0
    eff_max = int(MAX_LINE_W / scale)

    tokens = tokenize_para(joined, char_w)
    if not tokens:
        return lines

    total_w = sum(w for _, w, _ in tokens)
    if total_w <= eff_max:
        return ["".join(s for s, _, _ in tokens)]

    # Dynamic programming for optimal balanced line breaks (Knuth-Plass style)
    n = len(tokens)
    prefix_w = [0] * (n + 1)
    for i in range(n):
        prefix_w[i + 1] = prefix_w[i] + tokens[i][1]

    min_lines = max(2, (total_w + eff_max - 1) // eff_max)
    target_w = total_w / min_lines

    INF = 10**18
    dp = [(INF, -1)] * (n + 1)
    dp[0] = (0.0, -1)

    for j in range(1, n + 1):
        # Cannot end a line with opening bracket (unless j == n)
        if j < n and tokens[j - 1][2] in NO_LINE_END:
            continue
        # Cannot start next line with closing punct (unless j == n)
        if j < n and tokens[j][2] and tokens[j][2][0] in NO_LINE_START:
            continue
        for i in range(j - 1, -1, -1):
            w = prefix_w[j] - prefix_w[i]
            if w > eff_max:
                break
            if dp[i][0] >= INF:
                continue
            # Strongly penalize very short orphan lines (<= 140 units ~= 3 CJK)
            cost = (w - target_w) ** 2
            if w <= 130:
                cost += 500000.0
            elif w <= 175:
                cost += 60000.0
            # Reward breaking right after Chinese sentence/clause punctuation
            if j < n and tokens[j - 1][2] and tokens[j - 1][2][-1] in SENTENCE_BREAK:
                cost -= 25000.0
            cand = dp[i][0] + cost
            if cand < dp[j][0]:
                dp[j] = (cand, i)

    if dp[n][0] >= INF:
        # Fallback greedy if DP couldn't satisfy strict kinsoku
        return lines

    # Reconstruct lines
    cuts = []
    cur = n
    while cur > 0:
        prev = dp[cur][1]
        cuts.append((prev, cur))
        cur = prev
    cuts.reverse()

    out_lines = []
    for a, b in cuts:
        seg = "".join(tokens[k][0] for k in range(a, b)).strip(" ")
        out_lines.append(seg)
    return out_lines


def needs_fix(lines, line_w):
    """Return True if any line in this message has lone punct, orphan tail, or overwide > MAX_LINE_W."""
    for li, ln in enumerate(lines):
        p = plain(ln)
        if not p:
            continue
        if "{0E:1:7:0}" in ln or "{0E:1:8:0}" in ln or "{0E:1:A:0}" in ln:
            continue
        if li > 0 and ("{0E:1:7:0}" in lines[li - 1] or "{0E:1:8:0}" in lines[li - 1] or "{0E:1:A:0}" in lines[li - 1]):
            continue
        if li > 1 and ("{0E:1:8:0}" in lines[li - 2]):
            continue
        # 1. Lone punct after non-empty line
        if li > 0 and lines[li - 1].strip() and re.fullmatch(r"[。，、！？；：”’》…·\.\,\!\?]+", p) and not re.search(r"\{0E:[23]:", ln):
            return True
        # 2. Mid-sentence orphan <= 2 CJK chars
        if li > 0 and lines[li - 1].strip() and not re.search(r"\{0E:[23]:", ln):
            cjk = CJK_RE.findall(p)
            if len(p) <= 4 and len(cjk) <= 2 and not re.fullmatch(r"第[一二三四五六七八九十]+课", p):
                prev_p = plain(lines[li - 1])
                if prev_p and (prev_p[-1] not in "。！？…：”" or p[0] in NO_LINE_START):
                    return True
        # 3. Over-wide line
        if line_w(ln) > MAX_LINE_W:
            return True
    return False


def is_protected_block(blk):
    """Don't reflow choice menus, figurine header cards (出生地：/弱点：), or Sturgeon title cards."""
    joined = "\n".join(blk)
    if any(c in joined for c in ("{0E:1:7:0}", "{0E:1:8:0}", "{0E:1:A:0}")):
        return True
    if any(re.search(r"^(?:出生地|出没地点|弱点|有效武器|有效的武器|最讨厌|特长|职业|活动目的|类型|爱好|擅长攻击|最喜欢)[：:]", plain(l)) for l in blk):
        return True
    if any("青鲟一点通" in l for l in blk):
        return True
    return False


def fix_message(en_text, zh_text, char_w, line_w):
    en_lines = en_text.split("\n")
    zh_lines = zh_text.split("\n")

    # Preserve Page 1 intact if EN page 1 has intentional title card blank
    en_p1 = en_lines[:4]
    en_p1_ne = [i for i, l in enumerate(en_p1) if l.strip()]
    keep_p1 = bool(en_p1_ne and any(not en_p1[i].strip() for i in range(en_p1_ne[0] + 1, en_p1_ne[-1])))
    if keep_p1 and len(zh_lines) >= 4:
        zh_p1 = zh_lines[:4]
        rest = zh_lines[4:]
    else:
        zh_p1 = []
        rest = zh_lines

    # Split rest into contiguous non-empty paragraph blocks
    blocks = []
    cur = []
    for l in rest:
        if l.strip():
            cur.append(l)
        else:
            if cur:
                blocks.append(cur)
                cur = []
    if cur:
        blocks.append(cur)

    new_blocks = []
    for blk in blocks:
        if is_protected_block(blk):
            # Even in protected figurine header blocks, wrap any individual overwide line (> MAX_LINE_W)
            fixed_blk = []
            for l in blk:
                if line_w(l) > MAX_LINE_W and not any(c in l for c in ("{0E:1:7:0}", "{0E:1:8:0}", "{0E:1:A:0}")):
                    fixed_blk.extend(wrap_paragraph([l], char_w, line_w))
                else:
                    fixed_blk.append(l)
            new_blocks.append(fixed_blk)
        elif needs_fix(blk, line_w):
            new_blocks.append(wrap_paragraph(blk, char_w, line_w))
        else:
            new_blocks.append(blk)

    # Re-assemble with exact 4-line page boundary padding!
    out = list(zh_p1)
    for bi, blk in enumerate(new_blocks):
        out.extend(blk)
        if bi < len(new_blocks) - 1:
            rem = len(out) % 4
            if rem != 0:
                out.extend([""] * (4 - rem))
    return "\n".join(out)


def main():
    char_w, line_w = build_width_fn("work/out_font/CKingMsg.bffnt")
    en_map = load_tree("work/tree_en")
    zh_map = load_tree("work/tree_final")

    entries = []
    for key in sorted(zh_map):
        if not key.startswith("message"):
            continue
        zh = zh_map[key]
        if not CJK_RE.search(zh):
            continue
        lines = zh.split("\n")
        if not needs_fix(lines, line_w):
            continue
        en = en_map.get(key, "")
        new_zh = fix_message(en, zh, char_w, line_w)
        if new_zh != zh:
            # Verify control codes are 100% preserved!
            assert collections.Counter(CODE_RE.findall(zh)) == collections.Counter(CODE_RE.findall(new_zh)), f"code mismatch in {key}"
            entries.append({
                "key": key,
                "old": zh,
                "new": new_zh,
                "reason": "消除孤立标点行、句中1-2字断头行及超20字超宽行，并保持4行分页对齐",
            })

    with open("text/pass6_linewrap.json", "w", encoding="utf-8") as f:
        json.dump(entries, f, ensure_ascii=False, indent=2)
    print(f"wrote {len(entries)} entries -> text/pass6_linewrap.json")
    for e in entries[:8]:
        print(f"\n--- {e['key']} ---")
        print("BEFORE:", e["old"].replace("\n", " / "))
        print("AFTER :", e["new"].replace("\n", " / "))


if __name__ == "__main__":
    main()
