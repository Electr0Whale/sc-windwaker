"""Extract only the 2D language packs (En/Fr/Es) from a Wind Waker HD USA .wua archive."""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wuaextract import Zar  # noqa: E402

TARGETS = {
    "permanent_2d_UsEnglish.pack",
    "permanent_2d_UsFrench.pack",
    "permanent_2d_UsSpanish.pack",
}


def walk_extract(zar, node, prefix, out_dir, found):
    name, is_file, a, b = zar.nodes[node]
    path = f"{prefix}/{name}" if prefix else name
    if is_file:
        if name in TARGETS:
            dst = os.path.join(out_dir, name)
            print(f"extracting {path} -> {dst} ({b:,} bytes)")
            zar.write_file(node, dst)
            found.add(name)
        return
    for child in range(a, a + b):
        walk_extract(zar, child, path, out_dir, found)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("wua", help="path to USA Wind Waker HD .wua")
    ap.add_argument("out_dir", help="directory to write extracted .pack files")
    args = ap.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    zar = Zar(args.wua)
    found = set()
    walk_extract(zar, 0, "", args.out_dir, found)
    missing = TARGETS - found
    if missing:
        sys.exit(f"missing packs in .wua: {sorted(missing)}")
    print(f"extracted {len(found)} packs successfully")


if __name__ == "__main__":
    main()
