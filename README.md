# TIS-100 简体中文汉化

**非官方社区项目 · v1.0.0**  
为 Zachtronics 的解谜编程游戏《TIS-100》（Steam 版，Unity 5.1.2f1）制作的简体中文界面、剧情与参考手册汉化。

> 本项目与 Zachtronics、Valve 或 Steam 没有隶属关系，也未获得官方认可。游戏本体与原始素材版权归其权利人所有，请先拥有正版游戏。

> **玩家安装：** 解压后，把 [直接复制到游戏目录](直接复制到游戏目录/) 里的全部内容复制到 TIS-100 安装目录并选择覆盖；也可以双击 `一键安装汉化.bat`。详见 [docs/使用说明.md](docs/使用说明.md)。

![TIS-100 中文参考手册封面](docs/manual-cover.png)

## 这个项目做了什么

| 模块 | 结果 |
| --- | --- |
| 游戏静态界面 | 替换 248 个 `UnityEngine.UI.Text` 组件，覆盖 60 条不重复文本；按钮、对话框、标题、错误提示与防篡改文本均已汉化 |
| 程序集动态文本 | 在去混淆并解密的 `Assembly-CSharp.dll` 中替换 189 处字符串引用（176 条原文字符串），覆盖动态状态、测试日志、结局对话、常见编译错误等 |
| 关卡与剧情 | 51 个关卡标题；主线与 TIS-NET 的谜题目标说明；45 篇日志（含手记、异常文本和终端对话）；结局对话与最终传输信息 |
| TIS-NET Lua 资源 | 重建 25 个 `TextAsset` 的 `get_name()` 与 `get_description()`，不改动谜题布局、流、测试向量、解法与程序逻辑 |
| 中文字体 | 在 Unity 5.1 的旧式位图字体 `TerminalVector 12` 上追加 836 个字形（共 1284 个 `CharacterInfo`），图集由 256×256 扩为 512×1024；新增字形使用 SIL OFL 1.1 的 **Fusion Pixel 12px Proportional zh-Hans** 渲染，原 ASCII 与终端字符保留 |
| 参考手册 | 独立翻译并重新排版 13 页 A4 PDF，包含原手册全部章节、新增指令速查表、常见错误与译注；中文文本可搜索，字体已嵌入 |
| 安装与发布 | 提供可直接覆盖的 `直接复制到游戏目录/`、带备份与 SHA-256 校验的一键安装/还原脚本，以及面向玩家的发布 ZIP |

更详细的内容见 [CHANGELOG.md](CHANGELOG.md)，版权与第三方许可见 [NOTICE.md](NOTICE.md)。

## 手册预览

| 封面 | 指令速查表 |
| --- | --- |
| ![封面](docs/manual-cover.png) | ![指令速查表](docs/manual-quick-reference.png) |

完整 PDF：[manual/TIS-100-zh-CN.pdf](manual/TIS-100-zh-CN.pdf)

## 验证状态

静态构建校验已完成：

- **Unity 资源**：重新加载保存后的 `sharedassets0.assets`，对象数仍为 4099，各类对象数量与原始资源一致；248 个 Text 组件的目标译文全部存在；25 个 Lua 标题与说明重建成功；字体仍是旧式位图字体，`m_FontData` 为空，保留 1284 条字符矩形，图集为 512×1024 RGBA32，字号为 12。
- **字体覆盖**：从界面、程序集 UI 与关卡文本收集到 910 个非空白字符（含中文、英文、标点与符号），与重建后的字符矩形表对照 0 个缺失；其中 836 个为新增字形（汉字与中文标点），原有 ASCII 与终端字符保留。
- **程序集**：`dnfile` 重新读取翻译后的 252,416 字节程序集，英文源字符串已全部被替换，目标译文无缺失；程序集元数据包含 176 个类型、1157 个方法。
- **手册**：`pypdf` 读取 13 页，语言标记为 `zh-CN`，元数据完整；微软雅黑、宋体、楷体与 Fusion Pixel 均以子集嵌入，中文正文提取正常、无 U+FFFD 替换字符。

**实机验证进度：** 已确认位图字体版本可以在游戏内正常显示中文并正常使用。启动时若遇到 `Steamworks is not initialized`，完全退出 Steam 后以管理员身份重新启动 Steam，再从 Steam 库启动游戏即可；此前将 TTF 写入 `m_FontData` 的方案会导致文字不显示，现已改为位图图集方案。详细排查见下文。

> 使用一键安装时，原始三个文件会备份在游戏目录的 `.tis100-zh/backup/`；该目录被 Git 忽略，不会提交原版游戏文件。直接复制方式不会自动创建备份。

## 安装 / 还原

### 方式一：直接复制（最简单）

1. 退出 TIS-100，并关闭正在打开的手册 PDF。
2. 将 [直接复制到游戏目录](直接复制到游戏目录/) 中的 `TIS-100 Reference Manual.pdf` 和 `tis100_Data` 文件夹复制到游戏安装目录（默认 `C:\Program Files (x86)\Steam\steamapps\common\TIS-100`），选择替换同名文件。
3. 从 Steam 库启动游戏。

直接复制不会自动创建原版备份。如果之前没有用脚本安装过，想恢复英文版请在 Steam 中验证游戏文件完整性；需要自动备份时请使用方式二。

### 方式二：一键安装（自动校验与备份）

双击根目录的 `一键安装汉化.bat`。脚本会定位默认 Steam 库中的 TIS-100，校验 `直接复制到游戏目录` 中的补丁文件，把原始文件备份到 `.tis100-zh/backup/`，然后完成覆盖。如果游戏在非默认库，可把游戏目录拖到该 `.bat` 文件上。

也可以从 PowerShell 执行：

```powershell
powershell -ExecutionPolicy Bypass -File .\tools\install.ps1 -GameDirectory "C:\Program Files (x86)\Steam\steamapps\common\TIS-100"

# 还原为原版：
powershell -ExecutionPolicy Bypass -File .\tools\uninstall.ps1 -GameDirectory "C:\Program Files (x86)\Steam\steamapps\common\TIS-100"
```

若当前文件夹就是游戏目录，可省略 `-GameDirectory`。安装器会校验 `直接复制到游戏目录/` 与 `manifest.json`，重复安装不会覆盖最初备份。端用户说明见 [docs/使用说明.md](docs/使用说明.md)。

面向玩家的发布 ZIP 位于 `dist/TIS-100-zh-CN-v1.0.0.zip`（由 `tools/make_release.py` 生成，不纳入 Git）。

### 被 Steam 校验覆盖时

Steam 的“验证游戏文件完整性”会用原版文件覆盖补丁。重新运行 `install.ps1` 即可；若备份目录仍在，则无需再次制作备份。要彻底回到英文版，使用 `uninstall.ps1` 或 Steam 校验。

### 启动时提示 `Steamworks is not initialized`

如果游戏启动后立即退出，且 `tis100_Data\output_log.txt` 中出现 `InvalidOperationException: Steamworks is not initialized`：

1. 完全退出游戏和 Steam（包括系统托盘中的 Steam 图标）。
2. 以管理员身份重新启动 Steam。
3. 等 Steam 完全启动后，从 Steam 库点击“开始游戏”，不要直接双击 `tis100.exe`。

本机已通过上述方式正常启动游戏。若仍无法启动，请保留最新的 `tis100_Data\output_log.txt` 并附上系统版本反馈。

## 独立发布文件夹结构

```text
.
├─ README.md                       本文件：项目总览、验证与开发说明
├─ CHANGELOG.md                    版本与变更
├─ NOTICE.md                       版权、字体、第三方工具与致谢
├─ LICENSE                         本项目原创代码/译文/文档的 MIT 许可
├─ manifest.json                    三个补丁文件的路径、大小与 SHA-256
├─ 一键安装汉化.bat                  双击安装；支持把游戏目录拖到 bat 上
├─ 一键还原英文.bat                  还原到安装器保存的英文原版
├─ 直接复制到游戏目录/               可直接覆盖到游戏目录的三个补丁文件
│  ├─ TIS-100 Reference Manual.pdf
│  └─ tis100_Data/
│     ├─ sharedassets0.assets
│     └─ Managed/Assembly-CSharp.dll
├─ translations/
│  ├─ levels.json                  51 关的英中标题、目标、日志对照（编辑器友好格式）
│  ├─ ui.json                      60 条静态 UI 文本的 原文→中文 映射
│  └─ assembly_ui.json             83 条程序集 UI/动态文本的 原文→中文 映射
├─ manual/
│  ├─ zh-CN.html                   手册源文件（13 页 A4，语义化章节）
│  ├─ manual.css                   手册版式与打印样式
│  └─ TIS-100-zh-CN.pdf            已生成的最终手册
├─ assets/fonts/
│  ├─ fusion-pixel-12px-proportional-zh_hans.ttf
│  └─ OFL.txt                      SIL OFL 1.1 全文
├─ tools/
│  ├─ build_assets.py              重建 sharedassets0.assets（UnityPy）
│  ├─ build_assembly.py            用映射 TSV 调用 IL 补丁器
│  ├─ PatchAssembly.cs             基于 dnlib 的 ldstr 替换器源码
│  ├─ bin/PatchAssembly.exe        预编译的替换器（7 KB）
│  ├─ bin/dnlib.dll                dnlib 2.1（MIT）
│  ├─ install.ps1 / uninstall.ps1  安装与还原
│  ├─ make_release.py              清单生成、发布目录组装与 ZIP 打包
│  ├─ finalize_manual.py           PDF 元数据与语言标记
│  ├─ build_manual.ps1             使用 Headless Chrome/Edge 重渲染手册
│  ├─ requirements.txt             重建依赖
│  └─ README.md                    开发流程与重建步骤
├─ docs/                           预览图与面向玩家的使用说明
├─ licenses/                       dnlib、Fusion Pixel 的许可全文
├─ .gitignore / .gitattributes     不提交游戏原文件与临时构建产物
├─ .tis100-zh/                     [本地、已忽略] 原版备份与安装状态
└─ dist/                           [本地、已忽略] 发布目录与 ZIP
```

`.git` 随这个独立文件夹一起保留；`直接复制到游戏目录/` 和 `manifest.json` 也纳入 Git，因此只拿到仓库或发布 ZIP 就能安装补丁。

**为什么仓库里没有可运行的原版游戏或原始文件？**<br>
原版游戏及其未修改资源受版权保护，不能把完整游戏目录上传到 GitHub。本仓库只跟踪本项目原创的译文、脚本、手册与文档，以及 `直接复制到游戏目录/` 中三个修改后的补丁文件。构建输入仍从合法游戏安装目录（`.tis100-zh/backup/`）读取；`.gitignore` 会阻止误提交根目录的 `tis100_Data/`、原版手册和备份。

## 翻译维护

- **改界面文本**：编辑 [translations/ui.json](translations/ui.json)，键是解包得到的英文原文，值是新译文。改完后运行 `python tools/build_assets.py` 并检查它打印的校验结果。
- **改关卡标题、目标或日志**：编辑 [translations/levels.json](translations/levels.json) 的 `zh` 字段。`journal.assembly_source` 为程序集里的真实原文（大小写与网页版不同，勿随意修改 `en` 源字段）；`title.en`、`goal.en` 用于匹配源。三个沙盒没有原版目标，其 `goal.zh` 只用于说明文档。
- **改程序集动态文本**：编辑 [translations/assembly_ui.json](translations/assembly_ui.json)。这是按原文精确匹配的映射；不要翻译 `Best.{0}.{1}`、`NEXUS.` 等内部键或文件名。
- **改手册**：编辑 `manual/zh-CN.html` / `manual/manual.css`，用 `tools/build_manual.ps1` 重新渲染并运行 `tools/finalize_manual.py`。
- 任何译文修改后，执行 `python tools/make_release.py` 重新生成 `manifest.json` 与 ZIP。**不要手工编辑 `manifest.json`**，其中的 SHA-256 必须与最终文件一致。

需要重建依赖与去混淆步骤时，请读 [tools/README.md](tools/README.md)。

## Git 约定

- 主分支为 `main`，版本通过语义化版本号与 `CHANGELOG.md` 维护。
- 首次建立仓库时已创建基线提交；之后每个版本建议打标签，例如 `v1.0.0`。
- 大文件（PDF、TTF、可执行工具）使用二进制存储；`.gitattributes` 已固定文本换行规则。
- `直接复制到游戏目录/` 与 `manifest.json` 纳入 Git，保证独立文件夹下载后可直接使用。
- `dist/`、`.build/`、`.tis100-zh/`、`.work/` 与根目录的游戏原文件/已安装文件都被忽略。
- 提交前可用 `git status --short` 检查没有误加入根目录的 `tis100_Data/`、`TIS-100 Reference Manual.pdf` 或备份目录；补丁目录中的同名结构是有意提交的。

## 开发与重建摘要

完整步骤、依赖版本与注意事项见 [tools/README.md](tools/README.md)。简要流程：

```powershell
# 1. 备份原始 Assembly-CSharp.dll 已由 install.ps1 放在 .tis100-zh/backup/
# 2. 用 de4dot v3.1.41592.3405 + dnlib 2.1 对原 DLL 进行 Eazfuscator 解密去混淆
#    输出 .build/Assembly-CSharp.clean.dll（不随仓库分发）
# 3. 生成两个资源补丁
python tools/build_assembly.py .build/Assembly-CSharp.clean.dll "直接复制到游戏目录/tis100_Data/Managed/Assembly-CSharp.dll"
python tools/build_assets.py --original .tis100-zh/backup/tis100_Data/sharedassets0.assets --output-dir "直接复制到游戏目录/tis100_Data"
# 4. 生成清单、发布目录与 ZIP
python tools/make_release.py
```

手册 HTML 的重新渲染（可选）：

```powershell
powershell -ExecutionPolicy Bypass -File .\tools\build_manual.ps1
python tools/finalize_manual.py .work/manual-final-raw.pdf manual/TIS-100-zh-CN.pdf
```

## 推送到 GitHub

这个仓库的定位是 **GitHub 上的非官方汉化补丁项目**，不需要也不建议做 Steam 上架。独立文件夹本身包含 `.git`、`v1.0.0` 标签、可复制的补丁、清单和脚本，可以直接作为发布仓库推送：

1. 在 GitHub 创建一个空仓库，例如 `TIS-100-zh-CN`（不要勾选自动生成 README/License）。
2. 在本目录添加远端并推送主分支与标签（把占位地址换成你的仓库地址）：

   ```powershell
   git remote add origin https://github.com/<你的用户名>/TIS-100-zh-CN.git
   git push -u origin main
   git push origin v1.0.0
   ```

3. 仓库推送后即可直接下载或克隆使用。若还想提供单独的发布 ZIP，可在 **Releases → Draft a new release** 中选择标签 `v1.0.0`，并附上 `dist/TIS-100-zh-CN-v1.0.0.zip` 与 `dist/SHA256SUMS.txt`。
4. **不要**用 `git add -f` 提交 `dist/`、`.tis100-zh/`、`.work/` 或根目录的原版游戏文件。`直接复制到游戏目录/` 中的三个修改文件是发布内容，应正常提交。
5. 仓库的 [NOTICE.md](NOTICE.md) 说明了非官方性质与素材归属；请保留，不要声称获得 Zachtronics 官方授权。

> 说明：GitHub 仓库内没有 Steam 应用或未修改的原版游戏文件；`直接复制到游戏目录/` 和发布 ZIP 中只有三个修改后的补丁文件，供玩家在自己正版游戏上安装。若未来要改变分发方式，请先确认权利人许可。

## 已知限制

- **中文显示已实机确认可用**：位图字体版本可以正常显示中文并正常游玩。仓库未附逐屏截图归档；若发现个别界面溢出、缺字或残留英文，欢迎按使用说明清单反馈。
- Steam 成就名称与描述不在本地游戏资源中，未汉化。
- 汇编指令、端口名、代码标签和示例代码作为编程语言保留英文；手册中用中文解释。
- 少数引擎内部异常文本与 Lua 私有标识符保留原文，不影响正常游玩。
- 中文版手册在原版基础上增加了附录 A（指令速查）和附录 B（常见错误与版本说明）。版式与原版 PDF 的扫描风格不同。
- 原手册中少数快捷键/界面细节可能随游戏版本变化，手册已加入“以当前版本为准”的译注。

## 许可与致谢

- 本项目原创的脚本、译文与文档：MIT，见 [LICENSE](LICENSE)。
- **游戏与原始文本**：© Zachtronics LLC 及相应权利人。本项目不主张原版素材的版权。
- **字体**：Fusion Pixel Font，© TakWolf 与贡献者，SIL OFL 1.1，见 [assets/fonts/OFL.txt](assets/fonts/OFL.txt)。
- **dnlib 2.1**：© de4dot@gmail.com，MIT，见 [licenses/dnlib.LICENSE.txt](licenses/dnlib.LICENSE.txt)。
- 构建过程使用但未随仓库分发的工具：de4dot、UnityPy、Pillow、dnfile、pypdf、fontTools、Google Chrome。各工具适用其各自许可。
- 特别感谢社区资料 **cache-tlb/TIS-100-Web-Port** 与 **YaCHEN《TIS-100 用户手册中文版》**：它们帮助核对了关卡文本、机制与术语；本项目独立重写并重新排版，不包含其代码、成品译文或页面。详见 [NOTICE.md](NOTICE.md)。

---

**项目状态**：v1.0.0 · 静态构建与资源校验通过 · 游戏内已实机确认可用 · 可直接复制安装或运行脚本<br>
**手册**：[TIS-100 简体中文参考手册](manual/TIS-100-zh-CN.pdf)  
**发布包**：`dist/TIS-100-zh-CN-v1.0.0.zip`（构建产物，不纳入 Git）
