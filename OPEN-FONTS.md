# 开放字体来源

原件来自 [Google Fonts 固定版本](https://github.com/google/fonts/tree/d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl)，共 36,753,939 字节。原版 TrueType 字体与各自的许可文本保持不变，详见 [文件与校验值](font-sources.json)。

| 字族 | 版本 | 设计 | 原版字体 | [SIL OFL 1.1](https://openfontlicense.org/open-font-license-official-text/) |
| --- | --- | --- | --- | --- |
| [LXGW WenKai TC](https://github.com/googlefonts/LxgwWenkaiTC) | Version 1.330 | LXGW | [原文件](https://raw.githubusercontent.com/google/fonts/d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl/lxgwwenkaitc/LXGWWenKaiTC-Regular.ttf) | [许可](fonts/lxgwwenkaitc/OFL.txt) |
| [Ma Shan Zheng](https://github.com/googlefonts/mashanzheng) | Version 2.003 | Ma ShanZheng | [原文件](https://raw.githubusercontent.com/google/fonts/d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl/mashanzheng/MaShanZheng-Regular.ttf) | [许可](fonts/mashanzheng/OFL.txt) |
| [Noto Sans SC](https://github.com/notofonts/noto-cjk) | Version 2.004-H2 | Google | [原文件](https://raw.githubusercontent.com/google/fonts/d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl/notosanssc/NotoSansSC%5Bwght%5D.ttf) | [许可](fonts/notosanssc/OFL.txt) |

模型用霞鹜文楷 TC 排楷体招牌，用 Ma Shan Zheng 排手写题名。黑体字、数字和图册使用 Noto Sans SC。校名石的几何仍从 CC0 照片复建。字体自身保留 OFL 许可。仓库不包含修改后的字体。

## 离线准备

项目依赖已包含 `fonttools==4.65.0`，Blender 内无需另行安装。随后在项目目录中执行以下命令。

```powershell
python -B src/open_fonts.py
$env:HZ2_FONT_PROFILE='open'
python -B src/rebuild.py environment
python -B src/open_fonts.py --verify
```

准备脚本离线检查六个原文件的 SHA-256，再将 Noto Sans SC 的 300、400、700 三种字重存入本机 `work/open-fonts/`。在同一终端执行后续构建命令。当前目录已生成 `work/campus.json` 时，`--verify` 还会逐条核对建筑标识。Blender 仅读取静态字体。

原版 Windows 字体与开放字库的笔画、轮廓和字宽有差别，可量取部件的表面三角形数从原版的 2,551,401 个变为开放版的 2,571,039 个。两版都保留了 293 个部件、14 个片区。字形变化会影响三角面数与文件摘要。两种字库请用不同副本构建。移除环境变量 `HZ2_FONT_PROFILE` 即恢复 Windows 字体配置。
