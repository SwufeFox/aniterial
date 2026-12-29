# Aniterial

一套彩色动画图标。每个图标由独立的 SVG 路径和 CSS 动画组成，可直接在网页中使用，也提供透明背景的 PNG。

[浏览图标库](https://aniterial.kfcv50.today/) · [最近添加](https://aniterial.kfcv50.today/?sort=recent) · [名称对照表](material/catalog.csv) · [MIT 许可](LICENSE)

<p>
  <a href="https://aniterial.kfcv50.today/?icon=Home"><img src="icons/Home/icon.svg" width="64" height="64" alt="首页"></a>
  <a href="https://aniterial.kfcv50.today/?icon=Bell"><img src="icons/Bell/icon.svg" width="64" height="64" alt="通知"></a>
  <a href="https://aniterial.kfcv50.today/?icon=Camera"><img src="icons/Camera/icon.svg" width="64" height="64" alt="相机"></a>
  <a href="https://aniterial.kfcv50.today/?icon=Like"><img src="icons/Like/icon.svg" width="64" height="64" alt="喜欢"></a>
  <a href="https://aniterial.kfcv50.today/?icon=Mail"><img src="icons/Mail/icon.svg" width="64" height="64" alt="邮件"></a>
  <a href="https://aniterial.kfcv50.today/?icon=mi_cloud_download"><img src="icons/mi_cloud_download/icon.svg" width="64" height="64" alt="云下载"></a>
</p>

## 参考项目与许可

Aniterial 是独立项目，原创代码、图标设计和动画采用 [MIT 许可](LICENSE)。感谢以下两个开源项目。

- **[Material Icons](https://github.com/google/material-design-icons)** 由 Google 发布。图标名称、含义、圆角轮廓和状态区分参考了这套图标，展示站的检索与预览方式也参考了 [Google Fonts Icons](https://fonts.google.com/icons)。目录数据和官方字形参考图保留 [Apache 2.0 许可](material/LICENSE)。
- **[madeofjelly](https://github.com/minwookshin/madeofjelly)** 由 Minwook Shin 创作。图标配色、分层方式和弹性动效参考了这个项目。彩色原图和分层示例由其 SVG 渲染，保留[原作者的 MIT 许可](refs/LICENSE)。

制作时先用图像生成工具探索造型和拆件，再手写 SVG 路径、分组和关键帧。第三方素材的来源和改动见 [NOTICE](NOTICE)。

## 在网页中使用

将需要的 `icon.svg` 或 `icon.png` 复制到自己的项目中即可。SVG 加载时播放一次，系统开启减少动态效果时显示静止画面。需要悬停重播时，可将 SVG 内容直接内联到 HTML 中。

```html
<img src="icons/Bell/icon.svg" width="48" height="48" alt="通知">
<img src="icons/Bell/icon.png" width="48" height="48" alt="通知">
```

## 浏览和搜索

访问 https://aniterial.kfcv50.today 或在浏览器打开 index.html。使用中文或英文搜索，按分类浏览，调节 24 至 96 像素预览大小。悬停播放，点击打开详情，可收藏、重播和下载 SVG 或 PNG。本地预览读取 material/gallery.js，验收新图标时一并更新。手工调整目录后可用 python3 gallery_index.py 从已提交的图标清单重新生成索引。在线预览按同次提交的资源和官方名称生成。建议通过 HTTP 访问以启用浏览器直接下载。系统启用减少动态效果时显示静态图。复制浏览器地址即可分享当前搜索或单个图标，例如 [双箭头](https://aniterial.kfcv50.today/?q=double_arrow) 和 [跳至首页](https://aniterial.kfcv50.today/?icon=first_page)。

按每 100 个作品划分收录批次。可对比[首批](https://aniterial.kfcv50.today/?batch=1)与[第 101–200 个作品](https://aniterial.kfcv50.today/?batch=2&sort=recent)，也可查看[最近添加](https://aniterial.kfcv50.today/?sort=recent)。同义别名共用一个作品位置。

点击「全部播放」后，当前可见的图标会立即播放。其余图标滚动到可见区域时各播放一次。切换搜索、分类、排序或收录批次会结束这次播放队列。随时可以在详情中单独重播。

每个 icons/名称 目录包含第一轮生成稿 concept.png、第二轮部件参考 parts.png、手写动画 icon.svg 和 512 像素透明静态图 icon.png。SVG 作为独立文件使用。设计以 Material Icons Rounded 为灵感。

refs 中的原图与拆层渲染来自 madeofjelly，授权见 refs/LICENSE。编号 PNG 对应顶层组内的绘制顺序，单层预览会显示原先透明度为零的元素。queue.txt 按文件名排列，列出首批 100 项。

prepare.py 从同级 madeofjelly 目录准备参考图，需要 rsvg-convert 和 ImageMagick。用 uv run --with playwright python verify.py Activity 可在本机 Chrome 检查单个动画并刷新静态图。batch.py 仅对应首批 queue.txt，后续 Material 任务由当前会话直接分配全新上下文的子代理。

## 发布

本机仓库通过 git config --local core.hooksPath .githooks 启用提交后发布。安装并登录 Cloudflare cf CLI 后，每次本地提交在后台运行 publish.py，以当前已提交版本构建公开预览页。并发任务按锁串行，积压时直接发布最新提交。线上只提供图库、最终 SVG 和 PNG、版本信息和许可。访问 https://aniterial.kfcv50.today/version.json 可核对 commit 和图标数。

日志见 .work/deploy.log。发布失败自动重试两次，也可以运行 python3 publish.py --force 补发。新克隆的仓库需单独配置本地 Git 钩子和 cf 登录。

Cloudflare 边缘节点可能先收到新版目录，稍后才收到图片。线上目录随页携带最新三个作品的 SVG 和 PNG 原文件，在独立文件尚未同步时也能预览、重播和下载。其余作品按需加载，遇到临时错误会有限次重试。

## Material Icons 全量任务

依照 GOAL.md 和 WORK.md，由当前会话逐图派发独立子代理。material/redo.txt 列出待返工的官方名称及其 Jelly 示例。refs/目录/jelly.txt 记录已审核作品使用的示例。新版 refs 中 official.png 只用于核对含义，source.png 和 layers.png 来自彩色 Jelly 原图。旧的黑白字形生产队列已经停用。线上 version.json 的 materialNames 表示已覆盖官方名称数，icons 表示所有作品数。

### 参考图与进度

material/plan.csv 列出追加制作的 2,111 个独立图标，按名称记录 Jelly 示例和展示站分类。refs 中保存 119 个 Jelly 原作的彩色渲染和真实拆层。计划表只说明选用哪张参考图，完成情况以 material/catalog.csv 的 icon 字段和独立 Git 提交为准。

续做时先读取 material/catalog.csv，跳过已有作品的名称。首批和返工作品已对应 101 个主名称，另有 64 个同图同义的别名对照见 material/aliases.txt。验收主名称时一并关联别名。每次只把一个名称、对应的彩色参考、分层图与语义图交给一个全新上下文的子代理。

首批 100 个作品全部保留。Invite 的加号在右侧，对应 person_add_alt。左侧加号版 person_add 单独绘制。使用原目录名 Pause、Music、Plan、Code 仍可访问首批设计。使用官方名称 pause、music_note、checklist、code 可找到双竖条、单音符、两行清单和双尖括号版本。

运行 `uv run --with pillow python audit_material.py` 可只读核对已提交作品的资源、两轮生成稿是否重复、示例和图层来源、别名、分类及本地预览索引。提交前和全库检查时都会检查不同图标之间的 SVG ID 和动画名称是否冲突。输出分别统计作品数、已覆盖名称、已关联别名、剩余名称与仍需独立制作的作品数。

### 逐图验收

子代理在 .work/redo/ 下使用与 WORK.md 相同的 refs/名称 和 icons/名称 结构。主代理在仓库根目录执行 uv run --with pillow --with playwright python review_art.py 图标目录名。检查 .work/inspect.png 的彩色参考图、两轮设计稿、官方语义图、静态结果和 24px 缩略图，Chrome 每 20 毫秒检查运动边界，另将 11 个关键时刻渲染到 .work/frames.png 供逐图核对。未通过的作品退回原子代理修改。审核通过后按图标单独提交，保留对应 Jelly 示例名及真实分层 PNG。

新增时使用 `uv run --with pillow --with playwright python stage_material.py thumb_up=ThumbsUp` 准备官方语义图与 Jelly 彩色参考图。38 个名称只在 Two Tone 字体里提供，使用 Chrome 直接渲染字体内的颜色和透明度，保留电量、信号等符号的浅色部分。官方图只供核对语义。两次生图的输入仍按 WORK.md 取自彩色 Jelly 示例、第一轮设计稿和真实拆层。

新图标的暂存目录和成品目录都以 mi_ 开头。完成上述人工验收后，使用 python3 accept_material.py thumb_up=1 写入对应分类并单独提交。分类依次为界面操作、文件办公、沟通社交、影音设备、开发智能、状态安全、生活符号，编号 1 至 7。
