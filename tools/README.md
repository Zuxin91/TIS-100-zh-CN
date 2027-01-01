# 开发者说明：重建与发布

面向要继续修改译文、更新手册或重新打包的维护者。**安装发布 ZIP 的玩家不需要阅读本页，也不需要安装 Python。**

## 环境

- Windows 10/11。
- Python 3.10+（本项目在 3.12 下构建）。
- 安装重建依赖：

  ```powershell
  python -m pip install -r tools/requirements.txt
  ```

- 重渲染手册需要 Chrome 或 Edge（`tools/build_manual.ps1` 自动查找常见安装位置）。
- 重新编译 IL 补丁工具可选，需要 .NET Framework 4.x 的 `csc.exe`（Windows 自带）与 `tools/bin/dnlib.dll`。
- 去混淆需要 **de4dot**（本项目使用 v3.1.41592.3405，配套 **dnlib 2.1**）。de4dot 不随仓库分发，请从你的可信来源获取并确认其许可证。将 `dnlib.dll` 放在 `de4dot.exe` 同目录；否则会提示找不到程序集。

## 原始文件的备份位置

`tools/install.ps1` 首次安装时会把三个原版文件复制到：

```text
.tis100-zh/backup/TIS-100 Reference Manual.pdf
.tis100-zh/backup/tis100_Data/sharedassets0.assets
.tis100-zh/backup/tis100_Data/Managed/Assembly-CSharp.dll
```

这些文件与 `.tis100-zh/` 一起被 Git 忽略。**不要把它们添加到版本库。** 如果你是从未运行过安装脚本的干净检出，可手动把这三个原始文件复制到上述位置。

> 再次强调：`tis100_Data/Managed/Assembly-CSharp.dll` 是 Eazfuscator.NET 3.3 保护的版本，字符串不能直接被翻译；必须先在备份副本上解密。

## 1. 解密并去混淆程序集

```powershell
New-Item -ItemType Directory -Force .build | Out-Null
# 假设 de4dot.exe 与 dnlib 2.1 位于 .work\tools\de4dot
.\.work\tools\de4dot\de4dot.exe `
    ".tis100-zh\backup\tis100_Data\Managed\Assembly-CSharp.dll" `
    -o ".build\Assembly-CSharp.clean.dll"
```

对当前 Steam 版本，de4dot 会输出：

```text
Detected Eazfuscator.NET 3.3.149 - 3.4
...
Saving ...\.build\Assembly-CSharp.clean.dll
```

清理后的程序集只用于构建输入；`.build/` 被忽略，不要把解密后的程序集提交到仓库。它仍属于原游戏的衍生副本。

> 本项目的 de4dot 是从 Debian 的 de4dot 3.1.41592.3405 包中提取、配合其 `libdnlib2.1-cil` 在 .NET Framework 下运行的。不同 de4dot 版本可能无法处理该保护版本；如果换版本，请先确认输出包含解密后的 `#US` 字符串堆，再继续。

## 2. 重新生成翻译程序集

```powershell
python tools/build_assembly.py `
    ".build\Assembly-CSharp.clean.dll" `
    "直接复制到游戏目录\tis100_Data\Managed\Assembly-CSharp.dll"
```

`build_assembly.py` 会合并：

- `translations/levels.json` 中所有已有的 `title.en→zh`、`goal.en→zh`；
- 每个关卡的 `journal.assembly_source→journal.zh`（保留程序集原文的精确大小写）；
- `translations/assembly_ui.json` 的全部 `原文→中文`。

然后生成 `.build/assembly-map.tsv` 并调用 `tools/bin/PatchAssembly.exe`。补丁器只修改方法体中的 `ldstr` 操作数，使用 dnlib 读入并写出 .NET 程序集。映射中仅出现在 Lua 资源中的 TIS-NET 标题/目标会显示为 unused，这是正常现象；最终目标是让 `Unused map entries` 只包含这类已知条目。

**不要**尝试把这个补丁器直接用在受保护的原 DLL 上：原 DLL 没有可直接修改的明文字符串。`build_assembly.py` 期望的输入是去混淆后的 `Assembly-CSharp.clean.dll`。

## 3. 重新生成 Unity 资源

```powershell
python tools/build_assets.py `
    --original ".tis100-zh\backup\tis100_Data\sharedassets0.assets" `
    --output-dir "直接复制到游戏目录\tis100_Data"
```

脚本会校验并重新加载输出，只有全部检查通过才会打印成功：

- 248 个 `UnityEngine.UI.Text` 组件被替换（60 条不重复文本）；
- 25 个 TIS-NET `TextAsset` 的 `get_name()` / `get_description()` 被重建；
- 字体对象保持旧式位图字体：`m_FontData` 为空，不内嵌 TTF；在原 `TerminalVector 12` 图集上追加 836 个字形（汉字与中文标点），共 1284 条字符矩形。图集从 256×256 扩为 512×1024 RGBA32，原图集像素完整保留在左下区域并重映射原 UV；新增字形由 Fusion Pixel 12px 渲染，原 ASCII 与终端字符保留，字号为 12。
- 输出的对象总数、类型计数与原始资源一致。

`sharedassets0.assets` 的原始 Unity 5.1.2f1 版本必须来自当前游戏。不要用已经被汉化过的资产作为 `--original` 输入，否则会找不到英文原文。运行 `uninstall.ps1` 可从备份恢复原版，或者保留 `.tis100-zh/backup`。

## 4. 重新生成手册

无需打开浏览器，编辑 `manual/zh-CN.html` 与 `manual/manual.css` 后执行：

```powershell
powershell -ExecutionPolicy Bypass -File .\tools\build_manual.ps1
python tools/finalize_manual.py ".work\manual-final-raw.pdf" "manual\TIS-100-zh-CN.pdf"
```

- `build_manual.ps1` 用 Headless Chrome/Edge 打印 `.work/manual-final-raw.pdf`。
- `finalize_manual.py` 用 pypdf 写入标题、作者、主题、关键词与 `/Lang zh-CN`，并断言 13 页、可搜索文本存在、无 U+FFFD。
- 版式采用固定 A4 分页（`.page`）。改动正文后，务必重新查看每一页，避免内容越过页脚或表格被截断。
- 当前正文用字为：微软雅黑（标题）、宋体（正文）、楷体（手写信与便笺）、Fusion Pixel（代码与表格标签）。这些字体在 Windows 10/11 上可用；发布 PDF 已嵌入子集。

PDF 预览可看 [docs/manual-cover.png](../docs/manual-cover.png)、[docs/manual-quick-reference.png](../docs/manual-quick-reference.png)，或直接把最终 PDF 渲染成图片。

## 5. 打包发布

```powershell
python tools/make_release.py
```

输出：

- `直接复制到游戏目录/TIS-100 Reference Manual.pdf`：从 `manual/TIS-100-zh-CN.pdf` 同步；
- `manifest.json`：三个补丁文件的相对路径、字节数和 SHA-256；
- `dist/TIS-100-zh-CN-v1.0.0/`：玩家可解压的发布目录，包含 `直接复制到游戏目录/`、两个 `.bat` 脚本、清单与说明；
- `dist/TIS-100-zh-CN-v1.0.0.zip`：正式发布 ZIP；
- `dist/SHA256SUMS.txt`：ZIP 的 SHA-256。

发布 ZIP 只包含说明、一键安装/还原脚本、许可证、预览图、`manifest.json` 与 `直接复制到游戏目录/` 中的三个修改文件；**不会包含游戏主程序、未修改的原始文件、备份、解密后的程序集、Python 工具或开发依赖**。`manifest.json` 每次都必须由脚本重新生成，不能手改哈希。

## 6. 重新编译 PatchAssembly.exe（可选）

如果修改了 `tools/PatchAssembly.cs`，用 .NET Framework 的 C# 编译器重建：

```powershell
& "C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe" `
    /nologo /r:"tools\bin\dnlib.dll" /out:"tools\bin\PatchAssembly.exe" `
    "tools\PatchAssembly.cs"
```

确保 `dnlib.dll` 与 `PatchAssembly.exe` 保持同目录。补丁器的协议是 UTF-8 文本 TSV，每行两列：`base64(UTF-8 原字符串)\tbase64(UTF-8 目标字符串)`，`#` 开头的行会被忽略。它只会处理精确匹配的 `ldstr`。未命中的条目会被计数但不会失败，便于将 Lua 专用条目和程序集条目放在同一张映射表中。

## 7. 排查与注意

- **改完译文后 `git status` 出现 `直接复制到游戏目录/` 或 `manifest.json`**：这是正常且应当提交的发布内容。`dist/`、`.build/`、`.work/` 被忽略；根目录的 `tis100_Data/` 与 `TIS-100 Reference Manual.pdf` 是本地游戏文件，不应提交。
- **`UnityPy` 报 `EOFError: read_length out of bounds`**：通常是重打包 `TextAsset` 时漏了末尾空的 `m_PathName` 字段。`rebuild_text_asset()` 已专门处理这个 Unity 5.1 布局。
- **重新加载后页面中文成方块或不可见**：确认字体对象 `m_FontData` 为空、`m_CharacterRects` 非空，图集为 512×1024 RGBA32，并且 910 个所需字符均有对应字符矩形。不要改回向 `m_FontData` 写入 TTF 并清空字符矩形的方案：Unity 5.1 实测会不显示文字。同时检查字体文件与 `assets/fonts/OFL.txt` 是否被意外替换。
- **程序集里残留英文日志**：核对 `translations/levels.json` 的 `journal.assembly_source` 是否为解密后基础程序集的精确原文。网页版文本通常是全大写，而主线日记在程序集中是小写/混合大小写（例如 `1C15/Sa.64...`），不能简单 `.lower()` 后当作源键。
- **手册内容超出页脚**：`build_manual.ps1` 不会自动发现溢出。请用 PDF 渲染器逐页检查，必要时把段落移到下一章/页或调整 `.page` 内边距，不要用 `overflow: visible` 遮盖问题。
- **de4dot 运行时提示缺少程序集**：这通常是因为它的同目录没有正确版本的 `dnlib.dll`，而不是原游戏 DLL 损坏。

## 8. 已执行的验证与限制

见根目录 [README.md](../README.md) 的“验证状态”与 [CHANGELOG.md](../CHANGELOG.md)。已实机确认位图字体版本的中文显示与使用正常；修改字体、版式或译文后，发布前仍应实际启动游戏核对字体、对齐与按钮状态。
