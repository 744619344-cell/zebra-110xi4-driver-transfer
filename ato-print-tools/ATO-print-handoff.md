# ATO 原理图打印交接

PDF、备货单、PRN 和渲染图均在公司环境内处理。GitHub Release 提供工具和本说明。

## 1. 解码 Zebra PRN

准备 Python 3 和同一张原理图打印出的两份 PRN。测试队列用 **Seagull Zebra 110Xi4 (600 dpi)**，端口用 `FILE:`。纸型选择 **184 × 104 mm 横向**，其余设置保持一致。对比 SVG 和 PNG 时，两份都按 100% 实际大小输出；验证裁切时，再单独对比 100% 和 98%。

把脚本和 PRN 放在同一目录，在 PowerShell 中运行。下面的画布尺寸和旋转角度适用于这次本地 Zebra 测试队列。

```powershell
python .\decode-zebra-prn.py .\ATO-PNG-100.prn .\ATO-PNG-100.png --width 2490 --height 4405 --rotate 90
python .\decode-zebra-prn.py .\ATO-SVG-100.prn .\ATO-SVG-100.png --width 2490 --height 4405 --rotate 90
```

如果命令名是 `py`，可把 `python` 换成 `py -3`。脚本仅使用 Python 标准库。其他纸型可先省略 `--width`、`--height` 和 `--rotate`，按图像占用范围输出，再按需要校正画布和方向。

脚本支持我们实测的单页 **ZPL `~DG ... :Z64:` + `^FO` / `^XG`**。它会验证 CRC 和数据长度，再按每字节 8 个打印点生成 PNG。若提示缺少 `^XA` 或 `:Z64:`，请报告内部 PRN 的打印语言和图形命令。若提示 CRC 不一致，请重新从 `FILE:` 保存原始文件。解码失败本身无法判断打印质量。

检查 `NOTE` 下方外框、`LLVD1`、`Battery`、邻近直线及动态物料数量。在整点倍率下观察点阵，避免查看器插值掩盖规律波纹。记录驱动版本、纸型、方向、实际选中的缩放和抖动设置。

## 2. PDF 转 SVG

安装同一 Release 中的 **Inkscape 1.4.4 Windows x64 MSI**。安装包 SHA-256：

```text
2FA033E95113AE83D6430B2479E7E63E4266D0632A5B03F99EE3DB9360E3B8B8
```

用 Inkscape 打开 PDF，在导入对话框选原理图页和 **Poppler/Cairo**，再另存为 **普通 SVG**。用命令行时，以第 1 页为例：

```powershell
& 'C:\Program Files\Inkscape\bin\inkscape.com' '.\source.pdf' --pages=1 --pdf-poppler --export-plain-svg '--export-filename=ThreePhase.svg'
```

确认原理图的主体线条保留为矢量路径。若 SVG 里整幅原理图仍是一张 `<image>`，原 PDF 的底图就是位图或在导入时被栅格化，需要检查原 PDF 对象，再决定找 CAD 原稿还是做位图描边。保留原比例和外框，核对 SVG 放入 ATO 打印窗口后的动态数字对齐情况。

## 可直接交给内部 AI 的指令

请在公司内网用同一备货单，分别用 ATO 原 PNG 和候选 SVG，以 Zebra 110Xi4 (600 dpi)、184 × 104 mm 横向、100% 实际大小打印到 FILE:。保留两份原始 PRN，用本包脚本解码，并把 NOTE 下方外框、LLVD1、Battery、附近直线和动态数字放到对照图里。另用原 PNG 以 98% 打一份，帮助判断裁切与缩放的关系。报告 PDF 主体是否保留为矢量、波纹和粗细差异、底框是否完整，以及哪些结论还需工厂实体样张确认。
