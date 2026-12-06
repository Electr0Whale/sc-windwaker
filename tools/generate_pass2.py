"""Generate text/pass2_terminology.json from the Pass 1 MSBT tree.

Applies context-guarded official Mainland Simplified Chinese (zh-CN) Zelda
terminology across all 68 MSBTs without touching unrelated words (e.g. 加农炮,
Spirit/精灵, Grappling Hook/绳钩).
"""
import collections
import json
import os
import re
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


def load_tree(root):
    out = {}
    for name, path in sorted(find_msbt(root).items()):
        stem = os.path.splitext(name)[0]
        data = open(path, "rb").read()
        msgs, _ = msbt.read(data)
        labels = msbt.read_labels(data) or {}
        for i, m in enumerate(msgs):
            label = labels.get(i)
            key = f"{stem}#{label}" if label else f"{stem}#idx{i}"
            out[key] = msbt.to_display(m)
    return out


# Rules: (regex_pattern, replacement, en_guard_regex_or_None, label)
RULES = [
    # World & Core
    (r"海拉尔", "海拉鲁", None, "Hyrule->海拉鲁"),
    (r"加农多夫", "加侬多夫", None, "Ganondorf->加侬多夫"),
    (r"加农(?!炮)", "加侬", None, "Ganon->加侬"),
    (r"王者之剑", "大师之剑", None, "Master Sword->大师之剑"),
    (r"黄金圣三角", "三角力量", None, "Triforce->三角力量"),
    # Races & Characters
    (r"庭格尔", "汀空", None, "Tingle->汀空"),
    (r"瑞托", "利特", None, "Rito->利特"),
    (r"古洛克", "克洛格", None, "Korok->克洛格"),
    (r"古基利", "科奇里", None, "Kokiri->科奇里"),
    (r"卓拉地区", "卓拉领地", None, "Zora's Domain->卓拉领地"),
    (r"佐拉", "卓拉", None, "Zora->卓拉"),
    (r"德古树", "德库树", None, "Deku Tree->德库树"),
    (r"德古叶", "德库叶", None, "Deku Leaf->德库叶"),
    (r"商人比多", "特里", None, "Beedle->特里"),
    (r"比多", "特里", r"\bBeedle\b", "Beedle->特里"),
    # Great Fairy / Fairy (strictly guarded by EN Fairy/Fairies so Spirit stays 精灵!)
    (r"大精灵", "大妖精", r"\bFair(?:y|ies)\b", "Great Fairy->大妖精"),
    (r"([南北东西])精灵岛", r"\1妖精岛", r"\bFair(?:y|ies)\b", "Fairy Isle->妖精岛"),
    (r"精灵岛", "妖精岛", r"\bFair(?:y|ies)\b", "Fairy Island->妖精岛"),
    (r"精灵泉", "妖精泉", r"\bFair(?:y|ies)\b", "Fairy Fountain->妖精泉"),
    (r"小精灵", "妖精", r"\bFair(?:y|ies)\b", "Fairy->妖精"),
    # Items & Collectibles
    (r"链钩", "钩索", None, "Hookshot->钩索"),
    (r"魔头钥匙", "大钥匙", None, "Big Key->大钥匙"),
    (r"幸福耳坠", "幸福坠饰", None, "Joy Pendant->幸福坠饰"),
    (r"照片盒", "照相机", None, "Picto Box->照相机"),
    (r"高级相机", "高级照相机", None, "Deluxe Picto Box->高级照相机"),
    (r"啾啾果冻", "丘丘胶", None, "Chu Jelly->丘丘胶"),
    (r"([红绿蓝])果冻", r"\1丘丘胶", r"\bChu\b", "Chu Jelly->丘丘胶"),
    (r"果冻", "丘丘胶", r"\bChu\s+Jell", "Chu Jelly->丘丘胶"),
    # Monsters & Enemies
    (r"大猪怪", "莫力布林", None, "Moblin->莫力布林"),
    (r"恶鼠怪", "波克布林", None, "Bokoblin->波克布林"),
    (r"啾啾怪", "丘丘", None, "Chuchu->丘丘"),
    (r"触手怪", "八爪怪", r"\bOctorok", "Octorok->八爪怪"),
    (r"飘飘鬼", "魄", None, "Poe->魄"),
    (r"诈尸者", "死亡僵尸", None, "ReDead->死亡僵尸"),
    (r"蝶虫怪", "加摩斯", None, "Mothula->加摩斯"),
    (r"火焰蝙蝠", "火蝙蝠", r"\bFire\s+Keese", "Fire Keese->火蝙蝠"),
]


def main():
    en_map = load_tree("work/tree_en")
    zh_map = load_tree("work/tree_p1")

    entries = []
    stats = collections.Counter()

    for key, zh in zh_map.items():
        en = en_map.get(key, "")
        new = zh
        reasons = []
        for pat, repl, en_guard, label in RULES:
            if en_guard and not re.search(en_guard, en, re.I):
                continue
            updated, n = re.subn(pat, repl, new)
            if n:
                new = updated
                stats[label] += n
                reasons.append(label)
        if new != zh:
            entries.append({
                "key": key,
                "old": zh,
                "new": new,
                "reason": "官译统一：" + "；".join(reasons),
            })

    with open("text/pass2_terminology.json", "w", encoding="utf-8") as f:
        json.dump(entries, f, ensure_ascii=False, indent=2)

    print(f"wrote {len(entries)} entries -> text/pass2_terminology.json")
    for label, cnt in stats.most_common():
        print(f"  {label:28s} {cnt:4d}")


if __name__ == "__main__":
    main()
