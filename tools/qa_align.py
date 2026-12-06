"""Simplified Chinese (zh-CN) automated QA checks over the EN/ZH alignment.

Run after tools/align_en.py has written a bilingual TSV.
"""
import collections
import re
import sys

CODE = re.compile(r"\{[^{}]*\}")
DATA_CODE = re.compile(r"\{0E:[^{}]*\}")
CJK = r"\u4e00-\u9fff"


def plain(s):
    """Display string with control codes and escaped newlines resolved."""
    return CODE.sub("", s.replace("\\n", "\n"))


def flat(s):
    return re.sub(r"\s+", " ", plain(s)).strip()


def load(path):
    rows = []
    for line in open(path, encoding="utf-8"):
        p = line.rstrip("\n").split("\t")
        if len(p) == 4 and p[0] != "key":
            rows.append(p)
    return rows


CHECKS = []
BLOCKING = {
    "stray-latin",
    "stray-brace",
    "orphan-punct",
    "latin-fullstop",
    "punct-residue",
    "long-line",
    "classifier",
    "corner-quote",
    "ascii-punct-in-zh",
    "duplicate-layout-control",
}


def check(name, why):
    def deco(fn):
        CHECKS.append((name, why, fn))
        return fn
    return deco


@check("stray-latin", "中文句中夹杂孤立的英文字母，通常是打字残留")
def stray_latin(key, en, zh):
    # Allow single-letter button names like A/B/L/R/X/Y/Z if preceded/followed by 键/按
    t = plain(zh)
    for m in re.finditer(r"[%s]([A-Za-z])[%s]|[%s]([A-Za-z])[，。！？]" % (CJK, CJK, CJK), t):
        ch = m.group(1) or m.group(2)
        span = m.group(0)
        if ch in "ABLRXYZ" and ("键" in span or "按" in span):
            continue
        return span
    return None


@check("stray-brace", "文字中出现裸露的大括号，会原样显示在游戏里")
def stray_brace(key, en, zh):
    t = plain(zh)
    m = re.search(r"[{}]", t)
    return repr(t[max(0, m.start() - 8):m.start() + 8]) if m else None


@check("orphan-punct", "整行只有标点，通常是标点被换行挤到下一行")
def orphan_punct(key, en, zh):
    lines = zh.replace("\\n", "\n").split("\n")
    for i, ln in enumerate(lines[1:], 1):
        if not re.fullmatch(r"\s*[。，、！？；：”’》]+\s*", ln):
            continue
        if re.search(r"[%s]\s*$" % CJK, lines[i - 1]):
            return ln.strip()
    return None


@check("latin-fullstop", "英文缩写误用了全角句号")
def latin_fullstop(key, en, zh):
    m = re.search(r"[A-Za-z]。[A-Za-z]", plain(zh))
    return m.group(0) if m else None


@check("punct-residue", "全角与半角标点叠加或异常重复")
def punct_residue(key, en, zh):
    # Replace data/icon control codes with placeholder so "，{0E:2:0:0}，" isn't mistaken for "，，"
    t = re.sub(r"\{0E:[23]:[^{}]*\}", "X", zh.replace("\\n", "\n"))
    t = CODE.sub("", t)
    z = re.sub(r"\.\.\.", "\u2026", t)
    m = re.search(r"[。！？，、][.!?,]|[.]。|，，|。。(?!。)", z)
    return m.group(0) if m else None


@check("corner-quote", "使用了港台/日系直角引号「」『』而非大陆标准弯引号“”‘’")
def corner_quote(key, en, zh):
    t = plain(zh)
    m = re.search(r"[「」『』]", t)
    return m.group(0) if m else None


@check("ascii-punct-in-zh", "中文句子中混用了半角标点（, ! ? ; :）")
def ascii_punct_in_zh(key, en, zh):
    t = plain(zh)
    if not re.search(r"[%s]" % CJK, t):
        return None
    # Ignore time format like 0:00 or control/code patterns
    m = re.search(r"[%s]\s*[,!?;]|[,!?;]\s*[%s]|[%s]:\s*[%s]" % (CJK, CJK, CJK, CJK), t)
    return m.group(0) if m else None


@check("duplicate-layout-control", "同一条消息中出现重复的按键图标控制码，需核对是否多余")
def duplicate_layout_control(key, en, zh):
    en_icons = collections.Counter(re.findall(r"\{0E:3:\d+:0\}", en))
    zh_icons = collections.Counter(re.findall(r"\{0E:3:\d+:0\}", zh))
    for tok, cnt in zh_icons.items():
        if cnt > en_icons.get(tok, 0) and cnt >= 2:
            return f"{tok} x{cnt} (EN x{en_icons.get(tok, 0)})"
    return None


@check("dup-phrase", "相邻重复的汉字词组或虚词")
def dup_phrase(key, en, zh):
    t = re.sub(r"\s", "", plain(zh))
    m = re.search(r"([%s]{2,6})\1" % CJK, t)
    if m and m.group(1) not in (
        "哈哈", "呵呵", "嘿嘿", "哟哟", "呵呵", "啊啊", "呼呼",
        "嗯嗯", "噢噢", "哦哦", "喔喔", "咯咯", "嘻嘻", "谢谢", "咔咔", "嘎嘎", "呜呜", "嗡嗡",
    ):
        return m.group(0)
    m = re.search(r"([的了是在我你他也就都很不])\1", t)
    return m.group(0) if m else None


@check("truncated", "英文有句尾标点但中文没有，可能被截断")
def truncated(key, en, zh):
    e, z = flat(en), flat(zh)
    if len(z) < 4 or not re.search(r"[%s]" % CJK, z):
        return None
    if not re.search(r"[.!?\"'\u2026]\s*$", e):
        return None
    if re.search(r"[。！？…”’》）\)\u2026.!?~～]\s*$", z):
        return None
    return "ends with: " + z[-14:]


@check("too-short", "中文长度不到英文的五分之一，可能漏译或截断")
def too_short(key, en, zh):
    e, z = flat(en), flat(zh)
    if len(e) < 70 or not re.search(r"[a-z]{3}", e):
        return None
    ratio = len(z) / len(e)
    return "%d/%d = %.2f" % (len(z), len(e), ratio) if ratio < 0.2 else None


@check("long-line", "单行超过 34 个全角字（68 半角列），对话框可能溢出")
def long_line(key, en, zh):
    if not re.search(r"[%s]" % CJK, plain(zh)):
        return None
    for ln in plain(zh).split("\n"):
        w = sum(2 if ord(c) > 0x2000 else 1 for c in ln.strip())
        if w > 68:
            return "%d cols: %s" % (w // 2, ln.strip()[:40])
    return None


NEG_EN = re.compile(
    r"\b(?:don't|doesn't|didn't|won't|can't|cannot|never|no one|"
    r"nobody|nothing|isn't|aren't|wasn't|weren't|shouldn't|"
    r"mustn't|couldn't|wouldn't|neither)\b",
    re.I,
)
NEG_ZH = re.compile(r"[不没别勿莫无非未少难甭休]")


@check("negation-flip", "英文有强否定而中文未见否定词，可能语意颠倒")
def negation_flip(key, en, zh):
    e, z = flat(en), flat(zh)
    if not (25 < len(e) < 130):
        return None
    if not NEG_EN.search(e) or NEG_ZH.search(z):
        return None
    return "EN neg, zh none"


@check("question-flip", "英文是问句而中文不是问句（或相反）")
def question_flip(key, en, zh):
    e, z = flat(en), flat(zh)
    if len(e) < 25 or "\n" in flat(en):
        return None
    qe = e.rstrip().endswith("?")
    qz = bool(re.search(r"[？?]\s*$", z))
    if qe and not qz:
        return "EN ?, zh none"
    if qz and not qe:
        return "zh ?, EN none"
    return None


CLASSIFIER = {
    "棵": "歌|曲|花|剑|人|信",
    "颗": "树|苗|歌|曲|剑",
    "只": "歌|曲|花|树|剑",
    "首": "花|树|剑|人",
    "朵": "树|剑|人|歌",
    "把": "花|树(?!叶)|人",
    "张": "花|树|剑",
    "面": "花|树|歌",
}


@check("classifier", "量词与名词不搭配")
def classifier(key, en, zh):
    t = re.sub(r"\s", "", plain(zh))
    for cl, bad in CLASSIFIER.items():
        m = re.search(r"[一二三四五六七八九十两这那每几]%s(%s)" % (cl, bad), t)
        if m:
            return m.group(0)
    return None


def main():
    tsv = sys.argv[1]
    out_path = sys.argv[2]
    rows = load(tsv)
    hits = collections.defaultdict(list)
    for key, _flags, en, zh in rows:
        for name, _why, fn in CHECKS:
            res = fn(key, en, zh)
            if res:
                hits[name].append((key, res, en, zh))

    lines = [f"QA report over {len(rows)} aligned messages ({tsv})"]
    blocking_total = 0
    for name, why, _ in CHECKS:
        n = len(hits[name])
        tag = "[BLOCKING]" if name in BLOCKING else "[advisory]"
        if name in BLOCKING:
            blocking_total += n
        lines.append(f"  {tag:10s} {name:26s} {n:5d}  - {why}")

    for name, why, _ in CHECKS:
        if not hits[name]:
            continue
        lines.append(f"\n================ {name} ({len(hits[name])}) ================")
        for key, res, en, zh in hits[name][:200]:
            lines.append(f"  {key}  [{res}]")
            lines.append(f"    EN: {en}")
            lines.append(f"    ZH: {zh}")

    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    print(f"QA complete: {blocking_total} blocking hits across {len(rows)} messages -> {out_path}")
    for name, _, _ in CHECKS:
        if hits[name]:
            tag = "BLOCKING" if name in BLOCKING else "advisory"
            print(f"  [{tag:8s}] {name:26s} {len(hits[name]):5d}")
    return 1 if blocking_total else 0


if __name__ == "__main__":
    sys.exit(main())
