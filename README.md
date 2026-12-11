# Zebra 驱动与 ATO 打印工具

以下下载无需登录 GitHub。

| 文件 | 用途 |
| --- | --- |
| [Zebra_12.9.exe](https://media.githubusercontent.com/media/744619344-cell/zebra-110xi4-driver-transfer/main/Zebra_12.9.exe) | Seagull Zebra 110Xi4（600 dpi）驱动安装包 |
| [Inkscape 1.4.4 Windows x64 MSI](https://github.com/744619344-cell/zebra-110xi4-driver-transfer/releases/download/inkscape-1.4.4-windows-x64/inkscape-1.4.4-x64.msi) | 在本地将矢量 PDF 转为 SVG |
| [ATO 打印交接包 ZIP](https://github.com/744619344-cell/zebra-110xi4-driver-transfer/releases/download/inkscape-1.4.4-windows-x64/ATO-print-handoff.zip) | 包含解码脚本和交接指令 |

也可在仓库内直接查看 [PRN 解码脚本](ato-print-tools/decode-zebra-prn.py) 和 [交接指令](ato-print-tools/ATO-print-handoff.md)。脚本使用 Python 3 标准库，支持本次 Seagull Zebra 测试中产生的单页 ZPL `~DG` / `Z64` 打印数据。
