"""Generate text/pass1_technical.json:
1. Verified control-code fixes (3 entries).
2. CommandGuide_00 action-label fixes.
3. unitString unit ('yard' -> '码') and classifier fixes.
4. Safe deterministic Simplified Chinese punctuation & whitespace normalization
   (corner quotes -> “”, half-width punctuation inside Chinese -> full-width,
    '...' -> '……', punct-residue cleanup, CRLF -> LF).
"""
import json
import os
import re

CJK = r"\u4e00-\u9fff"
CODE_RE = re.compile(r"(\{(?:[0-9A-F]{4}|0E:[^{}]*)\})")

COMMAND_GUIDE_FIXES = {
    "CommandGuide_00#T_ACT_Command_10": ("撒手", "放手", "统一 Let Go 译名"),
    "CommandGuide_00#T_ACT_Command_15": ("抛出", "投掷", "统一 Throw 操作提示"),
    "CommandGuide_00#T_ACT_Command_16": ("潜行", "贴墙移动", "修正 Sidle 误译（非潜行）"),
    "CommandGuide_00#T_ACT_Command_17": ("抓住边缘", "抓住", "Grab 亦适用于推拉箱子，不只抓边缘"),
    "CommandGuide_00#T_ACT_Command_23": ("剪影", "拍照模式", "修正 Picto Mode 严重误译"),
    "CommandGuide_00#T_ACT_Command_26": ("更换", "切换", "Switch 动作提示用“切换”更自然"),
    "CommandGuide_00#T_ACT_Command_27": ("防守", "防御", "Defend 游戏术语统一为“防御”"),
    "CommandGuide_00#T_ACT_Command_28": ("相簿", "相册", "大陆简体标准用词"),
    "CommandGuide_00#T_ACT_Command_44": ("回收", "打捞", "Salvage 为海上打捞宝藏"),
    "CommandGuide_00#T_ACT_Command_48": ("卸下", "离开", "修正 Get Out 误译（非卸下）"),
    "CommandGuide_00#T_ACT_Command_49": ("庭格尔瓶", "汀空瓶", "对齐官简中译名“汀空”"),
}

UNIT_STRING_FIXES = {
    "unitString#Unit_Meter_00": (" 米", " 码", "美版程序以 yard 为单位，未换算为米"),
    "unitString#Unit_Meter_01": (" 米", " 码", "美版程序以 yards 为单位，未换算为米"),
    "unitString#Unit_Arrow_00": (" 根", " 支", "箭矢标准量词"),
    "unitString#Unit_Arrow_01": (" 根", " 支", "箭矢标准量词"),
    "unitString#Unit_Seed_00": (" 个", " 颗", "种子标准量词"),
    "unitString#Unit_Seed_01": (" 个", " 颗", "种子标准量词"),
    "unitString#Unit_Seed_02": ("00个", "00 颗", "种子标准量词并统一空格"),
    "unitString#Unit_Necklace_00": (" 个", " 条", "项链标准量词"),
    "unitString#Unit_Necklace_01": (" 个", " 条", "项链标准量词"),
    "unitString#Unit_Necklace_02": ("00 个", "00 条", "项链标准量词"),
    "unitString#Unit_Feather_00": (" 枚", " 根", "羽毛标准量词"),
    "unitString#Unit_Feather_01": (" 枚", " 根", "羽毛标准量词"),
    "unitString#Unit_Feather_02": ("00 枚", "00 根", "羽毛标准量词"),
    "unitString#Unit_Crest_00": (" 个", " 枚", "纹章标准量词"),
    "unitString#Unit_Crest_01": (" 个", " 枚", "纹章标准量词"),
    "unitString#Unit_Crest_02": ("00 个", "00 枚", "纹章标准量词"),
}


def normalize_zh_text(s):
    """Apply safe punctuation normalization ONLY on text segments outside control codes."""
    if not re.search(f"[{CJK}]", s):
        return s.replace("\r\n", "\n")

    s = s.replace("\r\n", "\n")
    parts = CODE_RE.split(s)
    out = []
    for i, part in enumerate(parts):
        if i % 2 == 1:
            out.append(part)
            continue
        t = part
        # Corner quotes -> Mainland standard quotes
        t = t.replace("「", "“").replace("」", "”").replace("『", "‘").replace("』", "’")
        # Ellipsis '...' or '。。。' -> '……'
        t = re.sub(r"\.{3,}", "……", t)
        t = re.sub(r"。{2,}", "……", t)
        # Fix mixed full/half-width punctuation residue
        t = re.sub(r"\.。", "。", t)
        t = re.sub(r"。\.", "。", t)
        t = re.sub(r"，,", "，", t)
        t = re.sub(r",，", "，", t)
        t = re.sub(r"！!", "！", t)
        t = re.sub(r"!！", "！", t)
        t = re.sub(r"？\?", "？", t)
        t = re.sub(r"\?？", "？", t)
        t = re.sub(r"，，+", "，", t)
        # Half-width ! ? , ; : when adjacent to CJK or at end of CJK clause
        t = re.sub(r"([%s…》”’）])!" % CJK, r"\1！", t)
        t = re.sub(r"([%s…》”’）])\?" % CJK, r"\1？", t)
        t = re.sub(r"([%s…》”’）])," % CJK, r"\1，", t)
        t = re.sub(r"([%s…》”’）]);" % CJK, r"\1；", t)
        t = re.sub(r"([%s]):" % CJK, r"\1：", t)
        # Leading/standalone ! ? , before CJK
        t = re.sub(r",(\s*[%s])" % CJK, r"，\1", t)
        t = re.sub(r"!(\s*[%s])" % CJK, r"！\1", t)
        t = re.sub(r"\?(\s*[%s])" % CJK, r"？\1", t)
        t = re.sub(r";(\s*[%s])" % CJK, r"；\1", t)
        # Also !? / ?! inside Chinese text
        t = t.replace("？！", "？！").replace("！？", "！？")
        t = t.replace("?!", "？！").replace("!?", "！？")
        t = re.sub(r"！\?", "！？", t)
        t = re.sub(r"？!", "？！", t)
        t = re.sub(r"([！？」”’）])!", r"\1！", t)
        t = re.sub(r"([！？」”’）])\?", r"\1？", t)
        # Full-width parens when wrapping Chinese text
        t = re.sub(r"\(([^{}\n]*?[%s][^{}\n]*?)\)" % CJK, r"（\1）", t)
        # Remove stray space right after full-width comma/period/excl/quest before CJK
        t = re.sub(r"([，。！？；：]) +([%s])" % CJK, r"\1\2", t)
        out.append(t)
    res = "".join(out)
    # Catch half-width punctuation right after a color/icon/data control code in a CJK message
    res = re.sub(r"(\{0E:[^{}]*\}) *!", r"\1！", res)
    res = re.sub(r"(\{0E:[^{}]*\}) *\?", r"\1？", res)
    res = re.sub(r"(\{0E:[^{}]*\}) *,", r"\1，", res)
    res = re.sub(r"(\{0E:[^{}]*\}) *;", r"\1；", res)
    res = re.sub(r"(\{0E:[^{}]*\}) *:", r"\1：", res)
    res = re.sub(r"(\{0E:[23]:[^{}]*\})\.(?=\s|$|\{)", r"\1。", res)
    # Replace animated pause dots '。{0E:1:6:...}。' or '.{0E:1:6:...}.' with '…'
    res = re.sub(r"[。.](\{0E:1:6:[^{}]*\})[。.](\{0E:1:6:[^{}]*\})[。.]", r"…\1…\2…", res)
    res = re.sub(r"[。.](\{0E:1:6:[^{}]*\})[。.]", r"…\1…", res)
    res = re.sub(r"(\{0E:1:6:[^{}]*\})[。.](\{0E:1:6:[^{}]*\})[。.](\{0E:1:6:[^{}]*\})[。.]", r"\1…\2…\3…", res)
    # Clean any repeated mixed full/half-width marks
    res = res.replace("！!", "！！").replace("!！", "！！").replace("？?", "？？").replace("?？", "？？")
    res = re.sub(r"([。！？，、])[.!?,]", r"\1", res)
    return res


def main():
    recs = [json.loads(l) for l in open("work/quad_v102.jsonl", encoding="utf-8")]
    entries = []

    for r in recs:
        key = r["key"]
        zh = r["zh"]

        # 1. Explicit control-code fixes
        if key == "message#03021":
            new = normalize_zh_text(zh.replace("{0E:3:6:0}", "{0E:3:4:0}"))
            entries.append({
                "key": key,
                "old": zh,
                "new": new,
                "codes": "changed",
                "reason": "修正望远镜按键图标控制码 {0E:3:6:0} -> {0E:3:4:0}（与美版英文一致）",
            })
            continue
        if key == "message3#06642":
            # Remove the second (spurious) {0E:3:0:0}
            new = normalize_zh_text(zh.replace("{0E:0:3:2:FFFF}{0E:3:0:0}那个方向", "{0E:0:3:2:FFFF}{0E:0:3:2:0000}那个方向"))
            entries.append({
                "key": key,
                "old": zh,
                "new": new,
                "codes": "changed",
                "reason": "删除多余的第二个 A 键控制码 {0E:3:0:0}，恢复颜色控制码 {0E:0:3:2:0000}",
            })
            continue
        if key == "message4#13510":
            new = normalize_zh_text(zh).replace(
                "来打捞宝物。\n简单吧！{0E:0:3:2:FFFF}",
                "来打捞宝物！{0E:0:3:2:FFFF}\n只要按下{0E:3:26:0}就行，简单吧！",
            )
            entries.append({
                "key": key,
                "old": zh,
                "new": new,
                "codes": "changed",
                "reason": "补回美版原有的打捞按键图标控制码 {0E:3:26:0}",
            })
            continue

        # 2. Specific rare technical fixes
        if key == "message#00813":
            new = normalize_zh_text(zh.replace(" }就会降低", "就会降低").replace("左上南", "左上角"))
            entries.append({
                "key": key,
                "old": zh,
                "new": new,
                "reason": "修复裸露大括号 '}' 及错别字“左上南”->“左上角”",
            })
            continue
        if key == "message#00829":
            new = normalize_zh_text(zh.replace("S。W。", "S.W."))
            entries.append({
                "key": key,
                "old": zh,
                "new": new,
                "reason": "修复英文姓名缩写误用全角句号 S。W。 -> S.W.",
            })
            continue

        # 3. CommandGuide_00
        if key in COMMAND_GUIDE_FIXES:
            old_v, new_v, reason = COMMAND_GUIDE_FIXES[key]
            assert zh == old_v, f"unexpected {key}: {zh!r}"
            entries.append({"key": key, "old": zh, "new": new_v, "reason": reason})
            continue

        # 4. unitString
        if key in UNIT_STRING_FIXES:
            old_v, new_v, reason = UNIT_STRING_FIXES[key]
            assert zh == old_v, f"unexpected {key}: {zh!r}"
            entries.append({"key": key, "old": zh, "new": new_v, "reason": reason})
            continue

        # 5. Deterministic punctuation & CRLF normalization
        new = normalize_zh_text(zh)
        if new != zh:
            entries.append({
                "key": key,
                "old": zh,
                "new": new,
                "reason": "规范化全角中文标点、省略号、引号及换行符",
            })

    os.makedirs("text", exist_ok=True)
    with open("text/pass1_technical.json", "w", encoding="utf-8") as f:
        json.dump(entries, f, ensure_ascii=False, indent=2)
    print(f"wrote {len(entries)} entries -> text/pass1_technical.json")


if __name__ == "__main__":
    main()
