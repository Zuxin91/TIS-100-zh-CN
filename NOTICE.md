# 版权与第三方声明

## 游戏原作

**TIS-100** 由 Zachtronics 开发并发行，游戏及其原始文本、名称、设定、图像与音频的相关权利归 Zachtronics LLC 及其许可方所有。

本项目是非官方、非营利的社区本地化项目，与 Zachtronics、Valve 或 Steam 均无隶属关系，也未获得其官方认可或赞助。本项目只提供汉化补丁、译文源文件与重新制作的中文手册，不包含可直接独立运行的原版游戏。

## 本项目原创内容

除非另有说明，本仓库中由本项目作者编写的构建脚本、安装脚本、界面与关卡译文、手册中文正文与版式设计，均按根目录 [LICENSE](LICENSE) 中的 MIT 许可证提供。该许可不覆盖原版游戏素材或任何第三方的受版权保护内容。

本手册是对 Zachtronics 原版英文手册的独立中文翻译与重新排版，未使用或嵌入原版 PDF 的扫描图像，也未复制社区已有中文译本的正文或排版。

## 字体

游戏补丁与中文手册使用了 **Fusion Pixel Font**（缝合像素字体）的 *Fusion Pixel 12px Proportional zh-Hans* 版本：补丁用其字形生成位图并追加到游戏原有的旧式字体图集，中文手册则嵌入其字体子集。

- 项目地址：<https://github.com/TakWolf/fusion-pixel-font>
- 版权：Copyright (c) 2022, TakWolf 及字体贡献者
- 许可：SIL Open Font License, Version 1.1
- 许可全文：[assets/fonts/OFL.txt](assets/fonts/OFL.txt)（另有副本 [licenses/FusionPixel-OFL.txt](licenses/FusionPixel-OFL.txt)）

字形随本项目的游戏资源补丁分发，字体子集随 PDF 手册嵌入分发，均未单独售卖字体文件。SIL OFL 允许将字体用于商业或非商业软件，再分发时必须保留版权与许可声明。

中文手册还嵌入了来自本机 Windows 的微软雅黑、宋体、楷体字体子集，用于标题、正文与手写信件排版；这些字体不随仓库单独分发，其权利归各自权利人所有。

## 构建工具

- **dnlib 2.1**：用于 `tools/bin/PatchAssembly.exe` 的 IL 字符串替换。Copyright (C) 2012-2026 de4dot@gmail.com，MIT 许可证。许可全文见 [licenses/dnlib.LICENSE.txt](licenses/dnlib.LICENSE.txt)。`tools/bin/dnlib.dll` 是该库的未修改副本。
- `tools/bin/PatchAssembly.exe` 由 `tools/PatchAssembly.cs` 编译，源代码随仓库提供。
- 构建中使用了 **de4dot** 对受 Eazfuscator.NET 保护的 `Assembly-CSharp.dll` 进行字符串解密与去混淆。de4dot 是独立的开源工具，不随本仓库或发布包分发；其许可证与版权属于其作者。
- 资源解析与构建使用了 **UnityPy**、**Pillow**、**pypdf**、**fontTools** 等工具；它们不随游戏补丁分发，各自适用其原许可证。

## 社区资料与致谢

以下资料仅用于核对原文、术语和功能细节。本项目没有直接复制其源代码或成品译文/排版：

- **cache-tlb / TIS-100-Web-Port**：用于核对关卡数量、剧情文本和部分谜题机制。网页版中已有的中文关卡说明为本项目的译文修订提供了有价值的参考。该项目的权利与免责声明归其作者所有。
- **YaCHEN（xuchen.wang）《TIS-100 用户手册中文版》**：作为英文手册技术术语的交叉核对资料。它帮助确认了部分术语和手册结构；本项目的中文手册为独立重写与全新排版，不包含该中文 PDF 的页面或正文。

再次感谢上述作者与社区参与者。他们不一定是本项目的参与者，也不对本项目表示认可或背书。

## 发布提醒

Steam、Steamworks 和 Valve 是 Valve Corporation 的商标。Zachtronics 与 TIS-100 是其各自权利人的商标或作品。发布到 Steam 或其他平台前，请确认你拥有相应授权，或仅以需要正版游戏的免费非官方补丁形式分发。不要把原版游戏文件、原始 PDF 或受版权保护的素材作为自己的独立产品再次上传。
