# 参与校园复原

欢迎指出建筑、植被和场地的变化，也欢迎修正代码、图纸与许可说明。公开讨论请聚焦建筑外观，避免发布可辨识的学生、人名、证件、车牌或出入记录。

## 怎样参与

发现偏差可以直接[提问题](https://github.com/Loughshinny102/HZ2-Binjiang/issues/new/choose)。想动手修改，可以 [Fork 项目](https://github.com/Loughshinny102/HZ2-Binjiang/fork)，在自己的分支上修改，再向本仓库的 `main` 提交 [Pull Request](https://github.com/Loughshinny102/HZ2-Binjiang/compare)。这两种方式都不需要仓库写入权限。

建议一个改动聚焦一栋楼、一个场地或一个功能。代码改动写清测试过的浏览器和操作，建模改动附上相同视角的前后对照。优先提交可复建的源文件，避免把整套渲染图和模型压进提交历史。

## 投稿校园照片

[免账号投稿](https://loughshinny102.github.io/HZ2-Binjiang/contribute/)或用手机扫描[投稿二维码](contribute/qr.png)，无需 GitHub 账号。我们与 [hez-simulator](https://github.com/hsjv-Chai/hez-simulator) 共用这个入口。请按地点分组，标明大致日期和朝向。浏览器会移除元数据，上传长边不超过 4096 像素的照片副本。视频只提交选中的画面。默认仅供建模团队核对，可另选授权公开引用。

[直接去原站](https://hez-binjiang-photo.scentedwatermelon4.chatgpt.site/) · [查询或撤回](https://hez-binjiang-photo.scentedwatermelon4.chatgpt.site/progress) · [离线打包](https://loughshinny102.github.io/HZ2-Binjiang/contribute/?offline=1) · [使用说明](contribute/README.md)

网络不通时可先保存 ZIP，稍后在原站导入再提交。**收到私密回执才算在线送达。**

[GitHub 投稿 · 公开照片专用（模板合入后启用）](https://github.com/hsjv-Chai/hez-simulator/issues/new?template=campus-photo.yml) 只收有权公开的建筑外观照。附件会公开，请在上传前去除定位信息和可识别的个人信息，避开室内隐私。

## 报告一处偏差

1. 从[旋转校园](https://loughshinny102.github.io/HZ2-Binjiang/)选择地标。用分享按钮复制视角链接。看台、球棚、泳馆等位置也有[固定机位对照](https://loughshinny102.github.io/HZ2-Binjiang/field/)。
2. 写清位置、观察方向、看到的差异和大致年代。能确定的拍摄年月与网页发布日期请分开写。结构变化可以只给文字和公开链接。
3. 在 [Issues](https://github.com/Loughshinny102/HZ2-Binjiang/issues) 提交。拖入对照页的本机照片留在浏览器中，项目无法自动收到。请勿把完整的第三方照片、图纸、带坐标的原片或本机目录贴进公开问题单。

**只交坐标也能复核。** 在近景对照按 P 或点定位图标，点按模型上需要校正的位置，最多 6 处。点击「复制坐标」，把文字贴到问题单。坐标基于左上角从 0 计数的原尺寸模型图像，不受浏览器缩放影响。复制内容中的 `#` 及后面的部分可接在对照页网址之后，如[看台的两个点](https://loughshinny102.github.io/HZ2-Binjiang/field/#grandstand~1651,1094,3072,2160)。按 Esc 隐藏标记，刷新清除未分享的点。

例如，站在跑道直道往北看，说明某条窗带位于哪两层之间，哪一段仍被树冠挡住。对没有第二个视角支持的高度，先记录相对位置与依据。

## 改建筑

- 使用米制坐标。X 向东，Y 向北，Z 向上。相机位姿与浏览引擎之间的转换见 [site_pose.py](src/site_pose.py)。
- 先打开 [build.py](src/build.py)，查找对应建筑函数。可从[主看台](src/grandstand.py)、[膜顶](src/covered.py)、[鹤琴书院](src/heqin.py)、[泳馆与教师公寓](src/natatorium.py)开始。
- 把同一地点不同年份的状态分开。可参考[改建前场地](src/early_court.py)。看不见的背面、楼间遮挡和未能确认的棚屋应写明推断依据。
- 新点位至少留出一些独立特征检查结果。可参考[书院和公寓](src/check_august.py)，先算相机，再用另一幢楼检验。误差要同时写出原图尺寸，不能把像素误差解释成测量精度。

## 验证与提交

建议在新副本按 [README](README.md) 配置环境。完整构建会占用较多存储空间。迭代几何时先跑 `python -B src/rebuild.py geometry`，再按改动范围重建模型或局部镜位。

| 改动 | 适合的核对 |
| --- | --- |
| 看台、跑道与泳馆 | `python -B src/check_sports.py --verify`、`python -B src/check_pool_curve.py --verify` |
| 书院、教师公寓 | `python -B src/check_august.py --verify` |
| 开放字库 | `python -B src/open_fonts.py --verify` |
| 速览 | 准备 GLB 与网页依赖后运行 `python -B src/quickview.py --check` |
| 成片与交付包 | 完整构建后运行 `python -B src/rebuild.py test` 和 `python -B src/package.py --inventory` |

严格测试包含已发布模型的部件数、三角面数等基准。若几何确实变化，先检查前后差异并说明理由，再更新基准。提交时列出修改、依据、受影响的机位与执行过的检查。

提交自己有权贡献的代码和资产，并保留适用的[许可与署名](LICENSES.md)。请勿提交私有参考、缓存目录、账号凭据、受限字体或第三方原始影像。
