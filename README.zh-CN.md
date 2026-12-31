# App Store Localized Shots

[English](README.md) · **简体中文** · [下载 Skill](https://github.com/JayChou202302/appstore-localized-shots/releases/latest/download/appstore-localized-shots.zip) · [运行示例](examples/README.md) · [查看实测数据](benchmarks/README.md)

![inPhotos、Picli、Everflow 的 iPhone 商店成品](docs/products/gallery-zh.jpg)

[对照原图与三款产品的 9 张多语言成品](docs/products/README.md) · [运行 SwiftUI 和 UIKit 示例](examples/README.md)

让 AI 在 SwiftUI 或 UIKit 项目里走一遍指定流程，拍完所有已支持语言的 App Store 截图。即使应用没有语言切换入口，也可以从现有翻译资源开始适配。

Agent 在工程外的临时副本里工作。每到一个页面，先保留同一份数据和页面状态，切换语言逐张拍摄，再进入下一页。交付的是模拟器原图。原图和宣传标题分开保存，**下次改标题，启动模拟器 0 次**。

[inPhotos 实拍](docs/products/README.md)只设置一次演示生日，就在同一进程拍完了 19 种语言的倒数日预览。Picli 和 Everflow 则用留存原图重排了三种语言、6 张成品。上图的三款产品有自己的截图辅助代码和设计模板。下文用两个开源项目实测公开工具的速度和原工程改动数。

## 省下的时间花在哪里？

以支持 10 种语言的 Notify 为例。逐语言拍摄需要重复 10 次「进入主题列表 → 新增主题 → 打开发送页」。现在先在主题列表拍 10 张，新增一次主题，再对着同一份草稿拍 10 张。

![两款应用完整拍摄命令的平均总耗时从 156.1 秒降至 106.7 秒](docs/images/compare-zh.svg)

两款 App 分别交换先后顺序，各跑两轮。以下耗时从启动拍摄命令算到它退出，包含安装、启动、截图、卸载和校验。每款 App 先取两次平均，再相加。两种方式使用同一套应用构建。

| 两款示例 App，使用同一台 iPhone 17 Pro 模拟器 | 每种语言重新走一遍 | 每个 App 走一遍 | 变化 |
| --- | ---: | ---: | ---: |
| App 启动与完整流程 | 12 次 | 2 次 | **减少 83%** |
| 页面跳转 | 14 次 | 3 次 | **减少 79%** |
| 产出原图 | 26 张 | 26 张 | 覆盖相同 |
| 完整拍摄命令 | 156.1 秒 | 106.7 秒 | **缩短 31.7%** |

**分开看，10 种语言的 Notify 用时减少 48.0%，2 种语言的 HabitTracker 用时增加 13.5%。**

用例只有两个，时间会受机器负载和安装等待影响。首次适配、构建、额外校准和人工验图均未计时。早期一次测试计入首次安装后，连拍反而慢了 12.7%。这里对比的是本工具的两种执行模式。[每次耗时、早期结果和复现步骤](benchmarks/README.md)

## 怎么用

准备一台有 Xcode、iOS 模拟器和 Python 3.9+ 的 Mac。拍摄工具只依赖 Python 标准库。需要逐像素对照时另装 FFmpeg。

下载 [Skill 压缩包](https://github.com/JayChou202302/appstore-localized-shots/releases/latest/download/appstore-localized-shots.zip)，解压后将整个 `appstore-localized-shots` 目录放入 Agent 的技能目录。Codex 也可以从源码安装。

```bash
git clone https://github.com/JayChou202302/appstore-localized-shots.git
cd appstore-localized-shots
mkdir -p "$HOME/.agents/skills"
dest="$HOME/.agents/skills/appstore-localized-shots"
test ! -e "$dest" && cp -R skills/appstore-localized-shots "$dest"
```

在你的 iOS 项目里新开对话，告诉 Agent 想拍的流程。

> 使用 $appstore-localized-shots，打开演示相簿，选择第一张照片，再进入编辑页。每一页都拍全 App 已支持的语言。保留原工程不动，用样例数据，标出与冷启动有差异的画面，按机型和语言保存原图。

其他 Agent 可以直接阅读 [SKILL.md](skills/appstore-localized-shots/SKILL.md)。首次使用时，Agent 需要读源码，为当前版本编写一份小型 JSON 适配文件。开发者无需接入 SDK，也无需给正式版增加语言切换入口。

## 在两个开源项目上的结果

![同一份 Notify 草稿的英文、简体中文和德文实拍](docs/images/cover-zh.png)

| 应用 | 核心路径 | 语言 | 原图 | 原工程改动 |
| --- | --- | ---: | ---: | ---: |
| [Notify](https://github.com/jpcasas/ntfy-app/tree/d0b0326d87de2c237fd7129cc089880b3dec1c72) · SwiftUI | 主题列表 → 发送页 | 10 | 20 | 0 / 17 个文件 |
| [HabitTracker](https://github.com/Breadenbilly/HabitTracker/tree/10900e13e53a2d5db35ae118ed6ba6c1e3c1d5bf) · UIKit | 列表 → 新建习惯 → 星期选择 | 2 | 6 | 0 / 84 个文件 |

![HabitTracker 同一路径，上排英语，下排俄语](docs/images/HabitTracker.png)

[全部 26 张示例](examples/README.md#gallery) · [SwiftUI 适配](examples/notify.json) · [UIKit 适配](examples/habit.json) · [阿语对照](benchmarks/README.md#visual-fidelity)

## Agent 怎么完成拍摄

1. **识别工程。** `shotkit scan` 找出工程、入口和翻译线索。Agent 再核对目标页面、路由、依赖、构建脚本和演示数据。
2. **隔离改动。** `prepare` 记录原工程文件摘要，在外部副本中按唯一锚点改写 Swift。构建使用独立的 DerivedData 和 bundle ID，拍摄代码只用于模拟器。
3. **逐页连拍。** SwiftUI 适配语言环境和排版方向。UIKit 刷新页面上已有的控件。每页拍完全部语言才执行下一次跳转。
4. **核验结果。** 对照进程、页面实例、拍摄顺序、PNG 哈希和原文件变化。首次适配另用 `--native` 按语言重启同一测试包，走原有本地化逻辑，做画面对照。这部分有额外启动成本。
5. **复用原图。** 按 `机型/语言/场景.png` 归档。改商店宣传标题或外框时直接重新排版。应用内文案、界面或内容变化时重新拍摄。

[完整 CLI 示例](examples/README.md) · [适配文件写法](skills/appstore-localized-shots/references/adapt.md) · [固定演示数据与 fastlane 分工](docs/workflow.md)

## 使用边界

- 目前适合主包自带翻译的独立 Swift 应用。复杂工作区、多扩展、依赖签名的能力、纯 Objective-C 工程、资源位于独立包中的项目需要具体评估。
- 临时副本能隔离适配改动，构建脚本和绝对路径仍能访问本机。只构建可信项目，只用可公开的样例数据。
- 系统控件可能保留启动时的排版。发布前要看从右到左的布局、截断、日期格式和残留文案。示例中阿语输入框对齐仍与冷启动有差异。
- 工具只用已有翻译拍摄模拟器画面。翻译、商店套版和上传由各自流程负责。

欢迎贡献可复现的新样例。请附公开源码的固定提交、适配文件、原工程无改动的证据和已知视觉差异。提交前运行 `python3 skills/appstore-localized-shots/scripts/test_shotkit.py` 和 `python3 tools/report.py`，避免上传私有截图、原始日志或凭证。

[MIT 许可证](LICENSE) · [示例来源与许可](examples/README.md#credits)
