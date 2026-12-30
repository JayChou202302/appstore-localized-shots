# What changed in the two walkthroughs?

[English overview](../README.md) · [中文介绍](../README.zh-CN.md) · [Reproduce the apps](../examples/README.md)

We held the simulator, app build, screen sequence, sample state, frame count and per-frame settle delay constant within each pair. Both modes use the same navigation hooks. The per-language control keeps normal launch-time localization. The batch updates the current screen before it advances. This is an internal mode comparison. It does not measure fastlane or hand-operated UI.

## Full-command crossover

Two runs per mode per app on an iPhone 17 Pro simulator running iOS 26.5. We used the same compiled binaries and recipes as the first validation. Notify ran control → batch → batch → control. HabitTracker ran batch → control → control → batch. The stopwatch surrounded each complete CLI capture process. Each execution installed and removed its own copy. The simulator remained booted.

| App | Per-language runs (s) | Batch runs (s) | Mean per mode | Change |
| --- | ---: | ---: | ---: | ---: |
| [Notify](Notify-timed.json) | 111.196 / 118.134 | 59.413 / 59.868 | 114.7 → 59.6 s | -48.0% |
| [HabitTracker](HabitTracker-timed.json) | 47.642 / 35.250 | 58.116 / 35.994 | 41.4 → 47.1 s | +13.5% |
| **Sum of means** | | | **156.1 → 106.7 s** | **−31.7%** |

The eight capture commands wrote 104 frames. All audits checked scope, frame count, hashes, process and scene identity, and original files. This timing exercise does not add new app coverage. The gallery and visual review below come from the first validation. The control is the same runner with one cold launch per language. A coding agent still needs to adapt the project. No developer time, build time, design work or calibration overhead is included in this measurement.

Recompute the comparison with Python from the repository root.

```bash
python3 tools/report.py benchmarks/Notify-timed.json benchmarks/HabitTracker-timed.json
```

## First validation run

The two independent projects were selected after the initial tool was built. The same coding agent wrote both recipes and refined the general runner during validation. Each app had one final batch and one set of cold controls. The simulator was an iPhone 17 Pro on iOS 26.5, using Xcode 27.3, Debug builds and 1206 × 2622 PNGs.

| Project | Locales × screens | Launches | Page changes | PNGs | Time after first launch | With initial setup |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [Notify](Notify.json) | 10 × 2 | 10 → 1 | 10 → 1 | 20 → 20 | 86.7 → 57.8 s | 98.1 → 63.5 s |
| [HabitTracker](HabitTracker.json) | 2 × 3 | 2 → 1 | 4 → 2 | 6 → 6 | 35.1 → 21.0 s | 42.4 → 94.7 s |
| **Sum** | | **12 → 2** | **14 → 3** | **26 → 26** | **121.8 → 78.8 s** | **140.4 → 158.3 s** |

The more repeatable result is the number of route traversals. For a linear route of S screens and L languages on one device, the control makes L launches and L × (S − 1) transitions. The batch makes one launch and S − 1 transitions. Both save L × S PNGs. A batch can still spend substantial time rendering and waiting for each frame.

**Time after first launch** measures the interval between the creation of the event log just after the first simulator launch returns and the final frame log entry. The runner waits 1.2 s per operation for Notify and 1.4 s for HabitTracker. This interval includes subsequent cold starts in the control and a direction restore in the mixed-direction batch.

**With initial setup** starts at capture directory creation. It includes simulator app inspection, installation and first launch. The HabitTracker batch spent 73.7 s before the first event, compared with 7.3 s for its control. Leaving out this wait reverses the comparison. Both windows exclude build time, initial adaptation, cleanup, visual inspection and extra calibration work.

We recovered these intervals from original macOS file birth and modification times before packaging. The logs were append-only. We checked every PNG against its logged digest. The public records contain relative times, hashes and aggregate counts. The initial trial ran batch before control. The figures describe one machine under load, not a universal speedup. Failed development trials and a separate multi-display diagnostic run do not contribute images or timings.

```bash
python3 tools/report.py
```

This recalculates the totals from the two JSON files. File times in downloaded archives are unsuitable for recalculating the original timing windows.

## Measure the full command on your Mac

Start with the built work directory in the [sample instructions](../examples/README.md). From the repository root, use a fresh output path and an idle, already booted simulator.

```bash
python3 tools/benchmark.py "$work" "$run/timing" --udid "$UDID" --first native
python3 tools/report.py "$run/timing/measurements.json"
```

The command runs two pairs in opposite orders and uses a monotonic clock around each complete capture process. This includes install, launch, PNG writes, termination, uninstall and audit. Queue time, project preparation, compilation and visual review are outside the timer. Each pair uses new output directories. The report averages the two observations for each mode per file, then sums across the supplied apps. Run `shotkit compare` on each pair directory separately for image differences. Never use a reused PNG as a timed frame.

## Visual fidelity

The checks on a process ID, session, scene transitions, page identity, source files and frame hashes passed. Those checks cannot tell whether text is aligned correctly. The comparison uses raw RGB pixels excluding the upper 1/15 and lower 1/55 of the display. Full images were also inspected.

| Sample | Exact region match | Peak channel difference 1–2 of 255 | Contains differences above 16 |
| --- | ---: | ---: | ---: |
| [Notify](Notify-pixels.json) | 1 | 6 | 13 |
| [HabitTracker](HabitTracker-pixels.json) | 5 | 0 | 1 |

The two left frames show the Arabic topics screen, the two right frames the composer. In each pair the batch is on the left and the cold control on the right.

![Arabic topics and composer, each captured in batch and cold modes](../docs/images/Arabic-comparison.png)

- Notify retains the draft and topic. Some rows move vertically by about 17 physical pixels in several languages. Japanese and Chinese show text or spacing differences. In Arabic, placeholders and the picker chevron differ from cold launch. Review both Arabic frames before using them.
- HabitTracker's Russian tab bar differs. The other five images match inside the comparison area. The original app fixes the date locale to UK English.
- A first multi-display experiment exposed mirrored text after switching back from Arabic. The runner now groups common text directions and restores the base language before advancing. That earlier diagnostic batch is excluded.

The same instrumented app runs both paths. A fixture mistake common to both can therefore escape pixel comparison. Check the original app and its data assumptions before publishing.

## 中文摘要

交替顺序复测时，每款应用两种方式各跑两遍。两款应用完整命令的平均时间相加，从 156.1 秒降至 106.7 秒（减少 31.7%）。包含安装、启动、截图、卸载和校验，不含首次适配、构建或人工验图。

首轮共拍摄 26 张原图和 26 张冷启动对照图。两个项目的完整流程从 12 遍降到 2 遍。只计首次启动成功至最后一帧，少用 35.3% 的时间。把检查、安装和首次启动也算进去，反而多用 12.7%。第一次安装等待较长，计时仅代表这次实测。上面的脚本会交换两种方式的顺序，重新测量含卸载和校验的完整命令。

对照图中 6 张比较区域一致，另 6 张的最大色值差只有 2。其余 14 张包含排版差异。阿语两张图需特别检查输入框和选择器。数字是逐语言冷启动与单流程两种模式的对照，没有在这里实测 fastlane。
