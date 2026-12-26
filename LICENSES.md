# 开放许可与署名

本仓库的独立创作部分允许学习、修改、再发布和商业使用。请按所用部分保留许可证、署名和改动记录。源代码与图像、模型、地图数据库的许可各自独立。

## 项目作品

| 内容 | 许可 |
| --- | --- |
| 本项目原创的 Python、JavaScript、网页模板、样式、命令脚本和 Blender 内嵌程序 | [GPL-3.0-or-later](LICENSE) |
| 单独使用 PyMuPDF 的图册校验程序 `src/check_pdf.py` | [AGPL-3.0-or-later](LICENSES/AGPL-3.0-or-later.txt) |
| 原创建筑几何、装饰、材质设计、渲染成片、图解、模型中原创的艺术表达、原创说明文字及其修改 | [CC BY 4.0](LICENSES/CC-BY-4.0.txt) |
| 原始及派生的开放地图数据库 | [ODbL 1.0](LICENSES/ODbL-1.0.txt) |

代码由 HZ2-Binjiang contributors 于 2026 年发布，按上述 GNU 许可第 3 版或后续版本提供，不附带担保。分发包含源码的交互页面和 Blender 文件时，应同时提供对应版本的可修改源代码，保留本说明和原有署名。只发布渲染图时，源码许可不会自动延伸到渲染成果上。

建议在使用校园模型、地图与渲染图时按如下格式署名，并在修改时注明改动。

> [杭州二中 · 滨江校区三维复原](https://github.com/Loughshinny102/HZ2-Binjiang) · HZ2-Binjiang contributors · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)  
> OpenFreeMap · © OpenMapTiles · © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) · Poly Haven (CC0)

涉及高程格网、世界建筑记录、远景或原片比对时，请补充下面相应来源。再发布数据库或其改编时，另按 ODbL 的署名、可获取与相同方式共享等条款处理。

## 上游资源

- **地图与街区**　[OpenFreeMap](https://openfreemap.org/) · © [OpenMapTiles](https://openmaptiles.org/) · © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)。`assets/context.osm`、`assets/{environment,region,skyline}.json` 中的地图要素，以及生成的 `evidence/campus.geojson`、`evidence/footprints.csv` 中的地图数据适用 ODbL 1.0。随源代码提供地图输入、换算方法和派生数据的复建途径。
- **建筑记录**　`evidence/open-model.json` 摘自 [World Buildings](https://github.com/milleleaf/world-buildings) 的 Overture 版数据。[Overture Maps Foundation](https://docs.overturemaps.org/attribution/) · © OpenStreetMap contributors，ODbL 1.0。仅用于粗略核对。
- **高度对照**　Wanben Wu，复旦大学，[CNBH-10 m，V1](https://doi.org/10.5281/zenodo.7064268)，[CC BY 4.0](LICENSES/CC-BY-4.0.txt)。`assets/cnbh.json` 取 75 × 49 格，作局部坐标换算并保留缺测。覆盖率和高度差由本项目计算。公开工程不依赖受非商业条款限制的建筑高度产品。
- **远山地形**　[Mapzen Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) 与[数据提供方说明](https://github.com/tilezen/joerd/blob/master/docs/attribution.md)。Global GMTED2010 and SRTM terrain data courtesy of the U.S. Geological Survey. Global ETOPO1 data from NOAA. 地形采样和重投影见 `src/background_data.py` 与 `references/terrain/`。
- **材质与植物**　[Poly Haven](https://polyhaven.com/license) 的天空、表面纹理和植物网格按 [CC0 1.0](LICENSES/CC0-1.0.txt) 提供。见 `assets/polyhaven.json`。工程对植株分布、树冠细节、着色和曝光作了调整。
- **南门校名石**　摄影 Huandy618，2025-02-24，[Hangzhou No. 2 High School 03](https://commons.wikimedia.org/wiki/File:Hangzhou_No._2_High_School_03.jpg)，[CC0 1.0](LICENSES/CC0-1.0.txt)。`references/gate2025.jpg` 用于构图和校名石的几何复建。CC0 只说明摄影作品的许可。苏步青题字、印记、校徽及校园艺术品在模型中作为环境的一部分呈现，原作相关权利仍归相应权利人。这里没有授予将其提取为独立标识或字库使用的权利。
- **运行库**　实时预览包含 Three.js r180，见 [MIT 许可](THREE-LICENSE.txt)。Blender、Python、Node.js、浏览器及其他外部工具和软件包各按其自身许可提供。Windows 系统字体未随仓库分发。
- **开放字体**　[霞鹜文楷 TC](fonts/lxgwwenkaitc/OFL.txt)、[Ma Shan Zheng](fonts/mashanzheng/OFL.txt)和 [Noto Sans SC](fonts/notosanssc/OFL.txt)使用 SIL Open Font License 1.1。保留原作者与各自的许可文件。详见[字库来源和构建选项](OPEN-FONTS.md)。
- **其他影像**　校方照片、新闻图片、历史全景和实拍近照仅用于判读和校核。除上列 CC0 照片，项目不分发这些原图或影像瓦片。外部链接不表示原站作品已开放授权。

本项目独立制作，不代表学校或任何资料提供方，不构成其对修改稿或衍生产品的认可。建筑及周边布局仍有估算部分。请勿把模型用于施工、测量、应急疏散或实时导航。
