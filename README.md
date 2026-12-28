# Aniterial

访问 https://aniterial.kfcv50.today 或在浏览器打开 index.html。使用中文或英文搜索，按分类浏览，调节 24 至 96 像素预览大小。悬停播放，点击打开详情，可收藏、重播和下载 SVG 或 PNG。建议通过 HTTP 访问以启用浏览器直接下载。系统启用减少动态效果时显示静态图。

每个 icons/名称 目录包含第一轮生成稿 concept.png、第二轮部件参考 parts.png、手写动画 icon.svg 和 512 像素透明静态图 icon.png。SVG 作为独立文件使用。设计以 Material Icons Rounded 为灵感。

refs 中的原图与拆层渲染来自 madeofjelly，授权见 refs/LICENSE。编号 PNG 对应顶层组内的绘制顺序，单层预览会显示原先透明度为零的元素。queue.txt 按文件名排列，列出首批 100 项。

prepare.py 从同级 madeofjelly 目录准备参考图，需要 rsvg-convert 和 ImageMagick。用 uv run --with playwright python verify.py Activity 可在本机 Chrome 检查单个动画并刷新静态图。batch.py 启动独立 Codex 任务并逐项提交，会使用生图额度。已提交的项目自动跳过。

## 发布

本机仓库通过 git config --local core.hooksPath .githooks 启用提交后发布。安装并登录 Cloudflare cf CLI 后，每次本地提交在后台运行 publish.py，以当前已提交版本构建公开预览页。并发任务按锁串行，积压时直接发布最新提交。线上只提供图库、最终 SVG 和 PNG、版本信息和许可。访问 https://aniterial.kfcv50.today/version.json 可核对 commit 和图标数。

日志见 .work/deploy.log。发布失败自动重试两次，也可以运行 python3 publish.py --force 补发。新克隆的仓库需单独配置本地 Git 钩子和 cf 登录。

## Material Icons 全量任务

运行 ./run-material.sh 从 material/catalog.csv 继续。每轮最多 100 项，最多 3 个独立 Codex 子代理并行。每个子代理执行 MATERIAL.md 中的两轮生图和手绘流程，会消耗生图及 Codex 额度。通过检查后将作品和映射一起提交。首批图标用原有目录，新增目录以 mi_ 为前缀以避免大小写冲突。

通过 uu-touch .work/pause 暂停新任务，已开始的任务仍会收尾。恢复时用 trash .work/pause 并重新运行脚本。遇到失败会停止派发，详见 .work/material.log 以及对应的 .work/mi_名称.log。线上 version.json 的 materialNames 表示已覆盖官方名称数，icons 表示所有作品数。
