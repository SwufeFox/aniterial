# Aniterial · 完整覆盖 Material Icons

在 ../aniterial 中完成一套可以按 Google Material Icons 官方名称查找、预览、下载的彩色手绘动画 SVG。以首批 Activity、Agent、Approval 的圆角几何、双色层次和弹性手感为视觉基准，保留每个符号的含义和辨识特征。

## 覆盖口径

依据 [Google 官方字体目录](https://github.com/google/material-design-icons/tree/10ecc14790612ca8fd164e3f4ffe9c16fc50d5b7/font) 的五份 codepoints 汇总 material/catalog.csv。共 2,276 个不重复名称，包含只在部分风格中出现的名称。每个名称交付一套 Aniterial 风格图标，优先看 Round，缺失时看其余版本。范围不含另一套 Material Symbols。保留源数据授权 material/LICENSE。

先完成 queue.txt 首批 100 个。对照官方渲染逐一核实语义和轮廓，填写 catalog.csv 的 icon 目录名。没有对应项的原创图标单独保留。只有确认同图同义的别名可共用目录，填写 alias_of 并保留每个名称的搜索入口。相同码位只作为线索。方向、数量、状态、等级、禁用与否等有差异的图标分别制作。

## 执行

1. 先返工 material/redo.txt 中的 30 个，再按 material/catalog.csv 补齐其余图标。每图一个全新上下文的 Codex 子代理，最多三个并行。主代理审核完成后才发布。根据 refs/目录/jelly.txt 和 Git 记录跳过已返工项。
2. 子代理执行首批 WORK.md。以对应的 madeofjelly 彩色图和从同一原始 SVG 实际拆出的分层 PNG 为示例。缺少同名图标时选择形态或动作相近的 Jelly 原作。官方名称与图形用于核对语义、方向、数量和状态。
3. 第一轮内置生图传入彩色 Jelly PNG，保留色相、圆角、层次和视觉趣味。第二轮同时传入新 concept.png 与真实 layers.png。保存两轮原始结果。禁止用黑白字体替代彩色参考，禁止自制简化示意图代替原始拆层。
4. 同一子代理观察两稿，亲手写 SVG 路径、分组和动画。禁止自动描摹、矢量化、转换器、脚本生成几何、复制官方路径及嵌入位图。透明 24×24 viewBox，动作符合语义，约 800ms，次级部件错峰跟随，回弹后准确归位。
5. 主代理用 Chrome 验证自动播放、重播、减少动态效果、透明背景与静止帧。检查 24px 辨识度及运动中裁切、错层。导出 512px icon.png。一个独立图标一个 Git 提交，附参考图、两轮生成稿、icon.svg、icon.png 和对应映射。
6. 将完整目录纳入可搜索预览页，支持别名、按需加载、尺寸切换、重播、SVG 与 PNG 下载。每轮报告名称覆盖数、独立作品数、别名数、待修数和剩余数。遇到生图额度限制时保存进度，禁止用占位图补数。

## 完成条件

2,276 个名称均能查到正确、已验收、已提交的作品。没有空映射、悬空别名、错配、缺失文件、失败测试或未处理项。全库复检后提供预览入口、覆盖报告及 Git 记录。
