# From a simulator frame to a store listing

[English guide](../../README.md) · [中文指南](../../README.zh-CN.md) · [Open-source benchmarks](../../benchmarks/README.md)

Each row starts with an English iPhone capture. The next three images show the finished creative in English, Simplified Chinese and Japanese. Each locale has its own UI capture. The headline and device frame live in a separate template.

每行左边是英文原图，右边是英文、简体中文、日文成品。三种语言分别使用对应的真实界面。想换标题、底色或外框时，直接拿原图重新排版。

### inPhotos · Passcode / 密码保护

![An English passcode screen and three localized inPhotos creatives](inphotos.jpg)

The passcode prompt comes from the app. The orange background, sticker and headline come from the store template. These are existing store assets.

密码提示框由 App 绘制。橙色背景、贴纸和标题由商店模板添加。这里展示的是已有商店素材。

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
