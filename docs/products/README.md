# From a simulator frame to a store listing

[English guide](../../README.md) · [中文指南](../../README.zh-CN.md) · [Open-source benchmarks](../../benchmarks/README.md)

Each row starts with an English iPhone capture. The next three images show the finished creative in English, Simplified Chinese and Japanese. Each locale has its own UI capture. The headline and device frame live in a separate template.

每行左边是英文原图，右边是英文、简体中文、日文成品。三种语言分别使用对应的真实界面。想换标题、底色或外框时，直接拿原图重新排版。

### inPhotos · Passcode / 密码保护

![An English passcode screen and three localized inPhotos creatives](inphotos.jpg)

The passcode prompt comes from the app. The orange background, sticker and headline come from the store template. These are existing store assets.

密码提示框由 App 绘制。橙色背景、贴纸和标题由商店模板添加。这里展示的是已有商店素材。

**Live capture check · Countdown widget**
We set up one demo birthday and photo, then captured the preview in **19 left-to-right locales in 281 seconds** on one simulator, with the same app process throughout. We reopened the preview from its style picker after each language change because the visible countdown could keep the old language. The timer covers that loop, including waits, accessibility checks and PNG capture. Setup and the separate right-to-left pass are excluded. This used the app’s own language hook. We did not time a cold-start baseline for this screen.

**实拍验证 · 倒数日小组件**
在同一台模拟器、同一个 App 进程里，设置一次演示生日和照片，**281 秒拍完 19 种从左到右排版的语言**。预览有时会保留旧语言，所以每次换语言都从样式列表重开预览。计时涵盖换语言、重开、等待、检查界面标签和截图。准备工作和单独处理的从右到左布局不计入。这一页用的是 App 内部换语言能力，未计时逐语言冷启动的基线。

| inPhotos · one screen per run / 单页分开计时 | Locales / 语言 | App processes / 进程 | Timed loop / 计时 |
| --- | ---: | ---: | ---: |
| Album list / 相簿列表 | 19 | 1 | 135.47 s |
| Countdown preview / 倒数日预览 | 19 | 1 | 281.04 s |

The album run reselected the Albums tab after each switch. One Spanish frame was retaken after a cover transition (+8.96 s). Arabic was captured in a separate launch for both screens. No speedup is inferred from these single-mode runs.

相簿每次换语言后重新点选相簿标签。西语封面切换时补拍一次，另用 8.96 秒。阿语单独启动后拍了两页。这里没有与逐语言冷启动的对照，只报告本次耗时。

### Picli · Compression / 照片压缩

![An English compression screen and three localized Picli creatives](picli.jpg)

The progress sheet changes while compression runs. For a fresh capture, reopen it for each language and check the selected frame. We rebuilt these three cards from the saved captures.

压缩进度会变化，浮层打开后有些文字会固定。实拍时要按语言重开浮层、挑选画面。这三张成品用留存原图重新排版。

### Everflow · Lock Screen / 锁屏歌词

![A Lock Screen Live Activity and three localized Everflow creatives](everflow.jpg)

iOS renders the Lock Screen. A language change in the app alone cannot update it. These captures use a demo track with original lyrics. We reused the localized system captures and rendered all three cards again.

锁屏由 iOS 绘制，单独切换 App 语言无法更新系统界面。原图使用原创演示歌词。三张成品都从已有的本地化锁屏截图重新排版。

### What was measured / 验证范围

Re-rendering the six Picli and Everflow creatives required **0 simulator launches**. The projects have their own capture helpers and visual templates. The public Skill produces raw PNGs. Its timing and source-change checks use [Notify and HabitTracker](../../benchmarks/README.md).

这次重排 Picli 和 Everflow 的 6 张成品，**启动模拟器 0 次**。三个产品使用自己的截图辅助代码和设计模板。公开 Skill 输出原始 PNG。耗时和原工程改动数见 [Notify 和 HabitTracker 的实测](../../benchmarks/README.md)。

### Credits

Product artwork, screenshots and trademarks in this directory belong to their respective owners and are outside the code license. The Picli example includes [Experiment #3 by Jimmy Snell](https://www.flickr.com/photos/jimemo7/422175418), [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/), resized and cropped for the photo preview and blurred background.
