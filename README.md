# 80 Days 汉化工具（简体中文）

为 inkle 出品的《80 Days》（**GOG Unity 2018.4.30f1** / **Steam 最新版 Update 1.18+ Unity 6 `6000.0.59f2`**）制作简体中文汉化所用的工具与技术笔记。

> 本分支基于原始汉化项目 [ljgit428/80days-cn](https://github.com/ljgit428/80days-cn) 修改，新增对 **Steam 最新版（Unity 6 `6000.0.59f2`，Build `20790656`）** 的完整支持，解决直接覆盖 GOG 资产因序列化版本不匹配（`Expected 6000.0.59f2, Actual 2018.4.30f1`）导致的启动黑屏问题，同时保持对 GOG 旧版的兼容。

## Steam Unity 6 适配改动

- **资源序列化重建**：基于 Steam 原版 Unity `6000.0.59f2` 资产重新注入 7 个汉化 TextAsset、103 处界面文本、4 个 Noto Sans SC 静态字体及 4096×4096 TMP 动态图集。
- **自动识别版本与 PathID**：`_tools2/fix_tmp_atlas.py`、`_tools2/fix_font_robust.py`、`_tools2/apply_ui.py` 改为自动探测 `unity_version` 并按字体名称动态查找 PathID（Steam Unity 6 中 `Lato-Medium SDF Dynamic Fallback` 等 PathID 与 GOG 不同）。
- **Unity 6 TextMeshPro API 兼容**：`CNText.csproj` 自动探测 `UnityEngine.TextCoreTextEngineModule.dll` 并定义 `UNITY_6`；`CNPrewarm.cs` 适配 Unity 6 的 6 参 `TMP_FontAssetUtilities.GetCharacterFromFontAsset` 重载（同时通过 `#else` 保留 GOG 7 参重载），并跳过 Unity 6 新增的纯拉丁 `LiberationSans SDF - Fallback`。
- **细节修复**：`CNText.cs` 补译主界面按钮 `PACK -> 打包`；`make_charset.py` 与 `CNPrewarm.cs` 过滤 UTF-8 BOM（`U+FEFF`）；`build_release.py` 修正 `.ps1` 读取编码避免双 BOM。
- **安装脚本适配**：`install.ps1` / `uninstall.ps1` 自动检测 Steam 与 GOG 常见安装路径，支持 xdelta3 差分安装与一键还原。

## 下载补丁

成品补丁在 **[Releases](../../releases)** 页面下载。

补丁只包含 xdelta 差异补丁和汉化自带的程序，**不含任何原版游戏文件**——安装时用你本地的
正版游戏文件现场生成汉化版，装前逐个校验 MD5，版本不符会直接停止。

## 版权说明

- 《80 Days》的文本、代码与资源版权归 **inkle Ltd.** 所有，本项目与 inkle 无关，请购买正版。
- **本仓库只包含自写的工具代码与技术笔记，不包含任何游戏文件、游戏文本（英文原文或中文译文）、反编译代码或打好补丁的文件。**
- 使用这些工具需要自己拥有正版游戏，并自备译文。
- 代码以 MIT 协议发布（见 `LICENSE`）。

## 内容

```
_tools/        提取游戏文本、分析格式、生成与替换中文字体（make_cn_fonts / patch_font）
_tools2/       翻译流水线：可译判定、遍历 ink 剧本与数据文件、回写 resources.assets、
               场景界面文字回写、TextMeshPro 后备字体、差异补丁打包等
cnpatch/       C# 程序补丁
  CNText/        CNText.dll：中文断行、中文间空格与重复标点整理、时间/界面短标签（线索句模板 CNClue.cs 含译文，不公开，需自备）
  Patcher/       用 Mono.Cecil 按译文表替换程序内字符串、注入 CNText 调用
  Tester/        CNText 小测试
docs/          技术笔记（ink 格式、字体、排版、踩坑记录）
```

## 译文格式（需自备）

工具从 `translation/`（本仓库不含）读取译文：

- `tm_zh.json`：`{"英文片段": "中文"}`，或公开安全版 `translation/hashed/tm_zh.json`：`{"sha1(英文)[:16]": "中文"}`
- `tm_line.json`：按文件区分的短串 `{"文件名": {...}}`
- `code_strings.json`：程序内字符串 `{"类型::方法": {"英文": "中文"}}`
- `ui_scene.json`：场景界面文字 `{"英文": "中文"}`
- `ink_patches.json` / `bb_override.json`：少量 ink 结构补丁（可为空 `[]` / `{}`）

## 构建流程

环境：Windows，Python 3.10 + `UnityPy==1.25.0`、`TypeTreeGeneratorAPI`、`fontTools`；.NET SDK。
脚本中的路径默认为 `F:\Games\80 Days`（游戏）与 `D:\git\project\80 days CN`（本项目），请按需修改。

1. 把正版游戏目录复制到 `ORIGINAL_BACKUP/`（仅本地）。
2. `python _tools\dump_textassets.py` 提取文本到 `extracted/`（仅本地）。
3. 字体：`_tools\make_cn_fonts.py` → `_tools\patch_font.py` → `_tools2\fix_tmp_atlas.py`。
4. `cd _tools2 && python apply.py`：译文写回 `resources.assets`。
5. `python _tools2\apply_ui.py`：界面文字。
6. `cnpatch\CNText` 下 `dotnet build -c Release`，复制 `CNText.dll` 到游戏 `Managed\`；再在 `cnpatch\Patcher` 下 `dotnet run -c Release`。
7. `python _tools2\fix_font_robust.py`：打开 TMP 缺字警告，给全局后备与 `LiberationSans SDF` 挂上中文后备字体（需在第 4 步之后跑）。
8. `python _tools2\make_charset.py`：导出译文用到的汉字表到游戏根目录 `cn_charset.txt`（`CNText` 的字形预热要读它）。
9. `python _tools2\build_release.py v1.0.0`：生成可公开发布的 xdelta 补丁包到 `release_build/`。

## ❤️ 支持作者

《80 Days》文本量庞大，汉化与校对完全出于个人热爱，本补丁永久免费开源。  
如果补丁改善了您的游戏体验，欢迎通过爱发电请作者喝杯咖啡 ☕：

* **爱发电主页**：[https://afdian.com/a/yukikaze_studio](https://afdian.com/a/yukikaze_studio)

## 致谢

原作：inkle Ltd.《80 Days》。字体：Noto Sans SC（SIL OFL 1.1）。
