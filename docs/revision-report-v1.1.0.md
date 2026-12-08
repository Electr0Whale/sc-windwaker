# 《塞尔达传说 风之杖 HD》简体中文 v1.1.0 独立全量审校与构建报告

## 一、工程方法与独立性声明

本次 `v1.1.0` 简体中文全面精修工程在 `feat/zh-cn-revision` 分支上完成：
- **底稿与对照基准**：以原简中 `v1.0.2` 语言包为底稿，从自有合法美版 `.wua` 镜像（`0005000010143500` v0）提取原版美版英文（`UsEnglish`）、法文（`UsFrench`）与西文（`UsSpanish`）语言包，建立覆盖全部 **68 份 MSBT、5,040 条消息**的四语对齐语料库。
- **完全独立审校**：仅借鉴工程化流水线与 QA 门禁方法论，未复用任何外部繁中补丁文本，全部 5,040 条均按大陆任天堂官简中标准与角色语域指南（见 [glossary-and-register.md](glossary-and-register.md)）独立逐条审阅。
- **可复现四层补丁架构**：所有改动均记录在 `text/` 下四份 JSON 补丁中，支持一键通过 `build.ps1` 从原版底稿完整重建。

## 二、四层文本审校统计

| 层级 | 文件 | 命中条数 | 主要职责 |
| --- | --- | ---: | --- |
| Pass 1 | `text/pass1_technical.json` | 3,686 | 修复 3 处按键控制码错漏（`message#03021` / `message3#06642` / `message4#13510`）、11 处 `CommandGuide_00` 动作提示误译、`unitString` 距离单位统一为「码」与标准量词、全库 1,400+ 处半角标点/直角引号/换行规范化 |
| Pass 2 | `text/pass2_terminology.json` | 429 | 上下文受控的大陆任天堂官简中专名统一（590+ 处替换：海拉鲁、加侬多夫、大师之剑、三角力量、汀空、利特、克洛格、科奇里、卓拉、德库树、大妖精/妖精、特里、钩索、大钥匙、幸福坠饰、莫力布林、波克布林、丘丘/丘丘胶、八爪怪、魄、死亡僵尸、加摩斯等；严格保护 `加农炮`、`Spirit/精灵`、`Grappling Hook/绳钩` 不误伤） |
| Pass 3 | `text/pass3_semantic_polish.json` | 1,856 | 将全部 5,040 条划分为 9 个工作块逐条对照美版英/法/西原文独立深度纠错与官中级信达雅精修，每块均经 `tools/validate_chunk.py` 零错校验 |
| Pass 4 | `text/pass4_consistency.json` | 10 | 跨块终审收口：三女神宝珠最后两处雕像提示统一（`Farore=勇气宝珠`、`Nayru=智慧宝珠`）、全篇统一「霍鲁」、开场传说缺句补全 |
| Pass 5 | `text/pass5_pagination.json` | 300 | 4 行对话框分页边界对齐：消除全部 300 处页内错位空行与页首空行，完整保留标题页格式与选项框结构 |
| Pass 6 | `text/pass6_linewrap.json` | 68 | 避头尾均衡断行：消除孤立标点行、句中 1～2 字断头行及超 20 全角字超宽行，并保持 4 行分页对齐 |

## 三、代表性重大修正摘录

1. **机制与解谜致命误导**：
   - `SequenceWindow_00#T_Msg_00_hardmode00`：勇者模式原译“无法回复生命值” → 修正为“全程不会出现回复用的红心”。
   - `message#00206/00208/00453/00455/01522` 与 `message2#03823/03824`：纠正全篇 `Nayru's Pearl`（智慧宝珠）与 `Farore's Pearl`（勇气宝珠）张冠李戴。
   - `message#01113`：海拉鲁城堡纹章谜题 `shape of the heraldry` 原误译为“使者模样的人” → 修正为“纹章的形状”。
   - `message#02395-02437`：全面纠正剑术教学“翻滚攻击”误作“回旋斩”、漏译方向指令与反击提示错乱。
   - `message3#07313` & `message3#10027`：修复两处选项菜单丢失换行导致的界面损坏。
   - `message4#12904/12945/12946`：核对法/西文确认 `{0E:2:14:0}` 为小猪挑战剩余时间而非小猪数量。
   - `message4#12146-12149`：修正商店 30 个炸弹/30 支箭标价误写为 30 卢比（原版为 60 卢比）。
   - `message4#14388`：修正克洛格种树坐标复制粘贴错误（往西四格往北五格 → 往西一格往北一格）。
2. **经典歧义与离谱误译**：
   - `message2#03907`：`O fine customer of mine?` 原误作“我的第0位好顾客？”。
   - `message2#04406`：`draw that monster bird off` 原误作“把那只怪鸟画下来”。
   - `message2#05412`：清除美卡台词中的低俗瞎编。
   - `message4#12014`：航海祝福 `bow` 核对法/西文修正为“船首”而非“弓”。
   - `message4#12625/12629`：海盗称呼 `Miss!` 核对法/西文修正为“大小姐！”而非“脱靶喽！”。
   - `message4#13618/13619`：修复加侬多夫终局名台词损坏重复段，修正 `the three with the crests` 为“三位纹章持有者”。
   - `message4#14313/14341/14343`：修正图鉴“偷心脏”“葡萄→可丽饼”“丢帽子流泪”等习语直译错误。
3. **OCR 错别字与乱码清零**：全库彻底根除 `眼睹`、`残醅/冷醅`、`卑鄱`、`包裏`、`首領`、`占領`、`闲嘴`、`表琪`、`没没`、`左南` 等数百处错字与残留半角标点。

## 四、字库构建与全量校验结果

- **MSBT 与 QA 门禁**：
  - `tools/qa_align.py`：**0 blocking hits**（从基线 1,460 处阻断问题降至 0）。
  - `tools/validate_msbt.py`：**68 MSBT files checked, 0 with structural errors**。
- **高清简体字库**：
  - `CKingMsg.bffnt`：使用系统 `NotoSansSC-VF.ttf`（字重 500、**1.1 倍放大 `size=40`**、`dx=0, dy=2, outline=2, blur=0.5`）追加 121 个新字形并统一重绘全部 3,938 个汉字（总计 4,511 / 5,520 槽位），全文本 2,623 个唯一字符 **0 缺字、0 裁切**，573 个图标/非汉字字格像素保持完全一致。
  - `CKingMain.bffnt` / `CKingMainL.bffnt`：完整保留原版 569 个经典卡通 POP 艺术字形像素不变（保留「普罗罗岛」等地名艺术字风格），仅用风格接近的 `华康POP3体W12` 追加 78 个新增菜单字形（总计 647 / 920 槽位）。
- **SARC 封包与 `verify_release.py` 校验**：
  - 内部 2,085 个叶子文件完整保留，仅变更 32 份 MSBT 与 3 个字体文件；所有布局文件（`.bflyt`）与 `Title_00.szs` 均保持原样无损。
  - 最终 `permanent_2d_UsEnglish.pack` 体积为 **14,445,262 字节**（约 13.78 MiB），严格保持大端序 SARC 与 Yaz0 对齐规范，满足 Wii U、Cemu 与 SwitchWakerHD 堆内存要求。

## 五、发布产物清单与 SHA-256 指纹（`out/`）

| 产物文件 | 适用平台 | 大小（字节） | SHA-256 |
| --- | --- | ---: | --- |
| `permanent_2d_UsEnglish.pack` | 核心语言包 | 14,445,262 | `f581281ffc75653b32cb52cec94b4ba927cb6a3e2b3308df757557f12b344fcc` |
| `ZLD-TWW-HD-zhCN-v1.1.0.zip` | Wii U / Loadiine / 解压目录覆写 | 11,983,135 | `3ac4163fc732127342331105f9833fbc111b9c0cd28422c911d2cf7ae845f7ad` |
| `TWWHD_zhCN_CemuGraphicPack-v1.1.0.zip` | Cemu 外挂图形包 | 11,983,731 | `862115298da58de4e12975a8178061cbfcd2af8c7c96907c982df94ca6b82b86` |
| `TWWHD_zhCN_SwitchWakerHD-v1.1.0.wwhdmod` | SwitchWakerHD / ZeldaWWHDRecomp 内容模块 | 11,983,556 | `9b15e298590573294bd3d5fd2fe01152508dc1b44c09d512f94f54db2b4862f2` |
