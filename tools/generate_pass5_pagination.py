"""Generate text/pass5_pagination.json to fix mid-page and top-of-page blank lines.

Wind Waker HD paginates dialogue boxes strictly every 4 lines (no separate page-break
control code). When a Chinese paragraph is shorter than the original English paragraph
(e.g. 2 lines instead of 3), keeping a single blank line leaves a blank row in the
middle of the 4-line box and splits the next paragraph across pages.

This generator finds every message* entry whose 4-line pagination has more mid-page or
top-of-page blank lines than the retail English script, preserves intentional Page-1
title cards (e.g. Sturgeon's One-Point Lessons), and aligns paragraph boundaries cleanly
to multiples of 4 lines without altering any text or control codes.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import msbt  # noqa: E402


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


def page_stats(lines):
    mid_blank = 0
    top_blank = 0
    for p in range(0, len(lines), 4):
        page = lines[p:p + 4]
        ne = [i for i, l in enumerate(page) if l.strip()]
        if not ne:
            continue
        if ne[0] > 0:
            top_blank += 1
        for i in range(ne[0] + 1, ne[-1]):
            if not page[i].strip():
                mid_blank += 1
    return top_blank, mid_blank


def repaginate(en_text, zh_text):
    en_lines = en_text.split("\n")
    zh_lines = zh_text.split("\n")

    en_p1 = en_lines[:4]
    en_p1_ne = [i for i, l in enumerate(en_p1) if l.strip()]
    keep_p1 = bool(en_p1_ne and any(not en_p1[i].strip() for i in range(en_p1_ne[0] + 1, en_p1_ne[-1])))
    if keep_p1 and len(zh_lines) >= 4:
        zh_p1 = zh_lines[:4]
        rest = zh_lines[4:]
    else:
        zh_p1 = []
        rest = zh_lines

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

    out = list(zh_p1)
    for bi, blk in enumerate(blocks):
        out.extend(blk)
        if bi < len(blocks) - 1:
            rem = len(out) % 4
            if rem != 0:
                out.extend([""] * (4 - rem))
    return "\n".join(out)


def main():
    en_map = load_tree("work/tree_en")
    zh_map = load_tree("work/tree_final")

    entries = []
    for key in sorted(zh_map):
        if not key.startswith("message"):
            continue
        en = en_map.get(key, "")
        zh = zh_map[key]
        et, em = page_stats(en.split("\n"))
        zt, zm = page_stats(zh.split("\n"))
        if zt > et or zm > em:
            new_zh = repaginate(en, zh)
            nt, nm = page_stats(new_zh.split("\n"))
            assert nt <= et and nm <= em, f"failed to fix pagination for {key}"
            if new_zh != zh:
                entries.append({
                    "key": key,
                    "old": zh,
                    "new": new_zh,
                    "reason": "对齐 4 行对话框翻页边界，消除页内错位空行与页首空行",
                })

    with open("text/pass5_pagination.json", "w", encoding="utf-8") as f:
        json.dump(entries, f, ensure_ascii=False, indent=2)
    print(f"wrote {len(entries)} entries -> text/pass5_pagination.json")


if __name__ == "__main__":
    main()
