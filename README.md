# 塞尔达传说 风之杖 HD 简体中文化项目 (`sc-windwaker` / zh-CN)

Wii U《The Legend of Zelda: The Wind Waker HD》（美版，Title ID `0005000010143500`）的非官方**简体中文（大陆官中标准）**语言包工程，作为 [wmltogether/ZLD-TWW-HD-Chinese-Localization-Project](https://github.com/wmltogether/ZLD-TWW-HD-Chinese-Localization-Project) 的维护分支（Fork）。

本项目以原简中 `v1.0.2` 为底稿，构建了完全可复现的五层文本审校、自动化 QA 门禁与高清字库流水线，并对全部 **68 份 MSBT、5,040 条文本**完成了对照美版英/法/西原文的独立深度重审、官中级信达雅精修与 4 行对话框分页对齐。

## v1.1.0 核心改进

- **全量 5,040 条独立精修（五层可追溯补丁）**：通过 `text/` 下五份 JSON 补丁（`pass1_technical.json`、`pass2_terminology.json`、`pass3_semantic_polish.json`、`pass4_consistency.json`、`pass5_pagination.json`）系统修复控制码错漏、动作提示误译、三女神宝珠张冠李戴、选项框损坏、机制与谜题误导、OCR 错别字、生硬翻译腔以及 300 处 4 行对话框页内错位空行，并建立角色语域规范。
- **大陆任天堂官简中专名统一**：核心标题与道具统一为 **《塞尔达传说 风之杖 HD》 / 「风之杖」**，系列专有名词全面对齐《旷野之息》《王国之泪》《智慧的再现》等官简中标准（详见 [docs/glossary-and-register.md](docs/glossary-and-register.md)）。
- **1.1 倍高清对话字库 + 保留原版艺术地名字体**：
  - 对话字体 `CKingMsg`：基于 `NotoSansSC-VF.ttf`（字重 500，`size=40`，约 1.1 倍放大）统一重绘全部 3,938 个汉字并追加 121 个新字形，全文本 **0 缺字**、573 个图标像素原样保留。
  - 地名与菜单字体 `CKingMain` / `CKingMainL`：100% 保留原版 569 个经典卡通 POP 艺术字形像素不动，仅用风格接近的 `华康POP3体W12` 补齐新增菜单缺字。
- **三平台一键构建产物**：`build.ps1` 自动输出 Wii U 散装覆写包、Cemu Graphic Pack 与 SwitchWakerHD `.wwhdmod` 内容模块包。

## 目录结构

- `docs/`：术语表与角色语域指南、审校与构建报告
- `text/`：四层可复现文本修正补丁 JSON
- `tools/`：`.wua` 解包、SARC/Yaz0/MSBT/BFFNT 读写、双语对齐、QA 门禁与字库重绘工具
- `build.ps1`：一键端到端构建与三平台打包脚本
- `cemu-rules.txt` / `switchwakerhd-manifest.json`：Cemu 与 SwitchWakerHD 模块清单

## 自行构建

需求：Python 3.11+，建立 `.venv` 并安装 `pillow`、`numpy`、`libyaz0`、`zstandard`、`texture2ddecoder`，系统已安装 `NotoSansSC-VF.ttf`。

```powershell
# 1. 从自有合法美版 .wua 提取原版英/法/西语言包并展开英文对照树
.\.venv\Scripts\python.exe tools\extract_wua_packs.py "<美版.wua路径>" work\orig
.\.venv\Scripts\python.exe tools\expand_tree.py work\orig\permanent_2d_UsEnglish.pack work\tree_en out\inventory_en.txt

# 2. 将上游 v1.0.2 语言包解压至 work\pack102\release\ 后运行一键构建
.\build.ps1
```

构建完成后，全部三套安装包与校验报告将输出于 `out/` 目录：
- `out\ZLD-TWW-HD-zhCN-v1.1.0.zip`（Wii U / Loadiine 散装覆写包）
- `out\TWWHD_zhCN_CemuGraphicPack-v1.1.0.zip`（Cemu Graphic Pack）
- `out\TWWHD_zhCN_SwitchWakerHD-v1.1.0.wwhdmod`（SwitchWakerHD 内容模块包）

## 出处与声明

- **NGC 原始简体中文补丁**：鼯鼠工作室 / 漫游汉化组（2007-2008）
- **Wii U HD 版移植基础**：[wmltogether](https://github.com/wmltogether) 及匿名玩家
- 本仓库不包含任何原版游戏本体、密钥或版权资源，仅供个人研究与自有合法游戏备份使用；请勿用于任何商业用途。
