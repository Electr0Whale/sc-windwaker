========================================================================
《塞尔达传说 风之杖 HD》非官方简体中文语言包 (zh-CN v1.1.0)
The Legend of Zelda: The Wind Waker HD - Simplified Chinese Pack
========================================================================

适用版本：仅适用美版（WUP-P-BCZE，Title ID: 0005000010143500，v0），
          主机/模拟器系统语言必须设为 English。欧版与日版不适用。

一、本版主要升级（v1.1.0）
------------------------------------------------------------------------
1. 全量 5,040 条独立双语精修：
   以原简中 v1.0.2 为底稿，对照美版原版英文（辅以同包法/西文消歧），
   对全部 68 份 MSBT、5,040 条消息完成四层可复现校订：
   - Pass 1（技术与格式）：修复 3 处按键图标控制码错误、11 处动作提示误译
     （如“剪影→拍照模式”“潜行→贴墙移动”“卸下→离开”）、全库 1,400+ 处
     半角标点与格式问题，统一大陆标准全角标点与距离单位“码”。
   - Pass 2（官简中专名统一）：全面对齐任天堂大陆官方简体中文译名标准
     （海拉鲁、加侬多夫、大师之剑、三角力量、利特、克洛格、科奇里、卓拉、
     德库树、大妖精/妖精、汀空、特里、钩索、大钥匙、幸福坠饰、波克布林、
     莫力布林、丘丘/丘丘胶、八爪怪、魄、死亡僵尸、加摩斯等），并保留
     《风之杖》/「风之杖」核心定名。
   - Pass 3 & 4（深度语意纠错与官中级润色）：累计精修 1,866 条，根除
     三女神宝珠张冠李戴、勇者模式机制误导、翻滚攻击误作回旋斩、选项框
     缺失换行、海拉鲁城堡纹章谜题误译、商铺标价错误、终局名台词损坏、
     OCR 错别字等数百处硬伤，并按角色建立差异化语域。
2. 高清简体字库重绘：
   采用 NotoSansSC-VF（字重 500）统一重绘对话字体 CKingMsg 全部汉字并
   追加 121 个新字形，同步补齐菜单字体 CKingMain / CKingMainL 全部缺字，
   消除新旧字形粗细不一与缺字方块问题。
3. 标题画面：
   沿用原简中 v1.0.2 标题画面（Title_00.szs）。

二、三种安装方式（择一即可）
------------------------------------------------------------------------
【方式 A】Cemu 外挂式安装（推荐电脑端 Cemu 使用）
  文件名：TWWHD_zhCN_CemuGraphicPack-v1.1.0.zip
  1. 解压 ZIP，得到整个 `TWWHD_zhCN` 文件夹（内含 rules.txt 与 content\）。
  2. 打开 Cemu，点击顶部菜单 File -> Open Cemu folder。
  3. 关闭 Cemu，将 `TWWHD_zhCN` 整个文件夹放入 `graphicPacks\` 最外层
     （与 downloadedGraphicPacks 并排，不要放进 downloadedGraphicPacks 内）。
  4. 重新打开 Cemu，右键点击游戏 -> Edit graphic packs -> 展开
     The Legend of Zelda: The Wind Waker HD -> Mods -> 勾选
     `Simplified Chinese`。
  5. 确认 Cemu 主机语言为 English，启动游戏即可。

【方式 B】SwitchWakerHD / ZeldaWWHDRecomp 模块安装（Switch / PC 原生移植版）
  文件名：TWWHD_zhCN_SwitchWakerHD-v1.1.0.wwhdmod
  1. 将 `.wwhdmod` 文件复制到 Switch SD 卡或电脑本地目录。
  2. 在游戏内打开设置菜单（F1 / 设置）-> Mods -> More ->
     Install from a file or folder，选中 `TWWHD_zhCN_SwitchWakerHD-v1.1.0.wwhdmod`。
  3. 安装完成后在 Community 列表中启用 `Simplified Chinese Localization`
     并重启游戏即可。
  （也可直接将方式 A 的 Cemu 图形包导入 SwitchWakerHD 的 Mod 管理器，
    或用方式 C 的 content\ 文件覆盖游戏提取目录。）

【方式 C】Wii U 实机 / Loadiine / 解压目录覆写
  文件名：ZLD-TWW-HD-zhCN-v1.1.0.zip
  1. 备份游戏目录下以下两个原始文件：
       content\Common\Pack\permanent_2d_UsEnglish.pack
       content\Common\Layout\Title_00.szs
  2. 解压 ZIP，将 `content` 文件夹合并覆盖到游戏根目录（与 code、meta 同级，
     切勿放成 content\content\）。

三、注意事项与鸣谢
------------------------------------------------------------------------
- 谜题密码与海盗口令沿用美版英文原词，卡关请参考英文攻略。
- 距离单位严格按美版程序实际计算单位译为「码」。
- 原始 NGC 汉化文本：鼯鼠工作室 / 漫游汉化组（2007-2008）
- Wii U HD 移植基础：wmltogether 及匿名玩家
- 简体中文工程化重审与 v1.1.0 精修：ZLD-TWW-HD-Chinese-Localization-Project
- 本语言包不包含任何游戏本体或密钥，仅供个人研究与自有合法游戏备份使用。
