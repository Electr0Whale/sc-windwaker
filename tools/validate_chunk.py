"""Validate a Pass 3 chunk JSON file against its source JSONL chunk.

Checks:
1. Valid JSON list of objects with key, old, new, reason.
2. Every key exists in the chunk and appears at most once.
3. 'old' matches the exact post-Pass-2 text in the chunk.
4. Control-code multiset matches exactly (unless codes=='changed').
5. No blocking QA violations (stray-latin, stray-brace, orphan-punct,
   latin-fullstop, punct-residue, corner-quote, ascii-punct-in-zh, long-line,
   classifier, duplicate-layout-control).
6. No regression to deprecated v1.0.2 terms.
"""
import collections
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qa_align  # noqa: E402

CODE_RE = re.compile(r"\{(?:[0-9A-F]{4}|0E:[^{}]*)\}")
FORBIDDEN_TERMS = [
    ("海拉尔", "海拉鲁"),
    ("加农多夫", "加侬多夫"),
    ("王者之剑", "大师之剑"),
    ("黄金圣三角", "三角力量"),
    ("庭格尔", "汀空"),
    ("瑞托", "利特"),
    ("古洛克", "克洛格"),
    ("古基利", "科奇里"),
    ("德古树", "德库树"),
    ("德古叶", "德库叶"),
    ("链钩", "钩索"),
    ("魔头钥匙", "大钥匙"),
    ("幸福耳坠", "幸福坠饰"),
    ("大猪怪", "莫力布林"),
    ("恶鼠怪", "波克布林"),
    ("飘飘鬼", "魄"),
    ("诈尸者", "死亡僵尸"),
    ("蝶虫怪", "加摩斯"),
    ("商人比多", "特里"),
    ("照片盒", "照相机"),
    ("高级相机", "高级照相机"),
]


def main():
    if len(sys.argv) != 3:
        sys.exit("usage: validate_chunk.py <chunk.jsonl> <edits.json>")
    chunk_path, edits_path = sys.argv[1], sys.argv[2]
    recs = {r["key"]: r for r in (json.loads(l) for l in open(chunk_path, encoding="utf-8"))}
    edits = json.load(open(edits_path, encoding="utf-8"))
    if not isinstance(edits, list):
        sys.exit("ERROR: edits JSON must be a list")

    errors = []
    seen = set()
    changed = 0
    for idx, e in enumerate(edits):
        if not isinstance(e, dict):
            errors.append(f"#{idx}: not a dict")
            continue
        key = e.get("key")
        if key not in recs:
            errors.append(f"#{idx} ({key}): key not in chunk")
            continue
        if key in seen:
            errors.append(f"#{idx} ({key}): duplicate key")
            continue
        seen.add(key)
        rec = recs[key]
        old = e.get("old")
        new = e.get("new")
        if old != rec["zh"]:
            errors.append(f"{key}: 'old' does not match chunk zh")
            continue
        if not isinstance(new, str):
            errors.append(f"{key}: 'new' is not a string")
            continue
        if new == old:
            continue
        changed += 1
        if e.get("codes") != "changed":
            if collections.Counter(CODE_RE.findall(old)) != collections.Counter(CODE_RE.findall(new)):
                errors.append(f"{key}: control codes changed! before={CODE_RE.findall(old)} after={CODE_RE.findall(new)}")
        # Check blocking QA rules
        en_esc = rec["en"].replace("\n", "\\n")
        zh_esc = new.replace("\n", "\\n")
        for name, _why, fn in qa_align.CHECKS:
            if name in qa_align.BLOCKING:
                hit = fn(key, en_esc, zh_esc)
                if hit:
                    errors.append(f"{key}: QA blocking [{name}] -> {hit}")
        # Check forbidden old terms
        for bad, good in FORBIDDEN_TERMS:
            if bad in new:
                errors.append(f"{key}: deprecated term '{bad}' (should be '{good}')")

    if errors:
        print(f"VALIDATION FAILED ({len(errors)} errors):")
        for err in errors[:50]:
            print("  ERROR:", err)
        sys.exit(1)
    print(f"VALIDATION PASSED: {changed} changed entries (out of {len(recs)} in chunk), 0 errors")


if __name__ == "__main__":
    main()
