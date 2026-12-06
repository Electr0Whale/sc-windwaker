"""Build a 4-language (EN/FR/ES/ZH) aligned corpus and print MSBT file stats."""
import argparse
import collections
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import msbt  # noqa: E402


def find_msbt(root):
    out = {}
    for dirpath, _, files in os.walk(root):
        for name in files:
            if name.endswith(".msbt"):
                out[name] = os.path.join(dirpath, name)
    return out


def load(path):
    data = open(path, "rb").read()
    messages, _ = msbt.read(data)
    return messages, msbt.read_labels(data) or {}


def message_key(stem, index, labels):
    label = labels.get(index)
    return f"{stem}#{label}" if label else f"{stem}#idx{index}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("en_root")
    ap.add_argument("fr_root")
    ap.add_argument("es_root")
    ap.add_argument("zh_root")
    ap.add_argument("out_jsonl")
    args = ap.parse_args()

    en_f = find_msbt(args.en_root)
    fr_f = find_msbt(args.fr_root)
    es_f = find_msbt(args.es_root)
    zh_f = find_msbt(args.zh_root)

    shared = sorted(set(en_f) & set(zh_f))
    os.makedirs(os.path.dirname(args.out_jsonl) or ".", exist_ok=True)
    counts = []
    total = 0
    with open(args.out_jsonl, "w", encoding="utf-8") as out:
        for name in shared:
            stem = os.path.splitext(name)[0]
            en_m, en_l = load(en_f[name])
            fr_m, _ = load(fr_f[name]) if name in fr_f else ([None] * len(en_m), {})
            es_m, _ = load(es_f[name]) if name in es_f else ([None] * len(en_m), {})
            zh_m, _ = load(zh_f[name])
            assert len(en_m) == len(zh_m), f"count mismatch in {name}"
            counts.append((stem, len(en_m)))
            for i in range(len(en_m)):
                rec = {
                    "key": message_key(stem, i, en_l),
                    "file": stem,
                    "index": i,
                    "en": msbt.to_display(en_m[i]),
                    "fr": msbt.to_display(fr_m[i]) if fr_m[i] is not None else "",
                    "es": msbt.to_display(es_m[i]) if es_m[i] is not None else "",
                    "zh": msbt.to_display(zh_m[i]),
                }
                out.write(json.dumps(rec, ensure_ascii=False) + "\n")
                total += 1
    print(f"wrote {total} records across {len(shared)} MSBTs -> {args.out_jsonl}")
    for stem, n in sorted(counts, key=lambda x: -x[1]):
        if n >= 10:
            print(f"  {stem:32s} {n:5d}")
    small = [x for x in counts if x[1] < 10]
    print(f"  ... plus {len(small)} small UI MSBTs (<10 entries each, total {sum(x[1] for x in small)})")


if __name__ == "__main__":
    main()
