# Aniterial

在浏览器打开 index.html，点击图标重播，可切换 24、48、80 和 128 像素预览。系统启用减少动态效果时显示静态图。

每个 icons/名称 目录包含第一轮生成稿 concept.png、第二轮部件参考 parts.png、手写动画 icon.svg 和 512 像素透明静态图 icon.png。SVG 作为独立文件使用。设计以 Material Icons Rounded 为灵感。

refs 中的原图与拆层渲染来自 madeofjelly，授权见 refs/LICENSE。编号 PNG 对应顶层组内的绘制顺序，单层预览会显示原先透明度为零的元素。queue.txt 按文件名排列，列出首批 100 项。

prepare.py 从同级 madeofjelly 目录准备参考图，需要 rsvg-convert 和 ImageMagick。用 uv run --with playwright python verify.py Activity 可在本机 Chrome 检查单个动画并刷新静态图。batch.py 启动独立 Codex 任务并逐项提交，会使用生图额度。已提交的项目自动跳过。
