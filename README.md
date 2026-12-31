# App Store Localized Shots

**English** · [简体中文](README.zh-CN.md) · [Download the Skill](https://github.com/JayChou202302/appstore-localized-shots/releases/latest/download/appstore-localized-shots.zip) · [Try a sample app](examples/README.md) · [Benchmarks](benchmarks/README.md)

![inPhotos, Picli and Everflow iPhone store creatives](docs/products/gallery-en.jpg)

[See the original captures and 9 localized creatives](docs/products/README.md) · [Run the SwiftUI and UIKit examples](examples/README.md)

Capture localized App Store screenshots from SwiftUI and UIKit apps, including apps with no language picker. Give a coding agent a route through the app. It adapts a temporary copy, holds each screen open, captures the languages shipped in the app, then moves forward once.

The deliverable is a set of real iOS Simulator PNGs. Keep them separate from marketing headlines so a copy change needs **zero simulator launches**.

In a separate [inPhotos run](docs/products/README.md), one demo birthday supplied 19 language previews in one app process. We also re-rendered six Picli and Everflow cards from saved captures. The three products use in-house templates and capture helpers. The benchmark below measures the public runner on two open-source apps.

## How much work disappears?

Take a notification app with ten languages. With one launch per language, you open the topics list, add a topic and open the composer ten times. Here, you photograph the list in ten languages, add the topic once and photograph the same draft ten times.

![Mean time across the two apps fell from 156.1 to 106.7 seconds](docs/images/compare.svg)

We ran two pairs on each app, reversing the order for the second pair. Times include installation, app launch, capture, uninstall and audit. We averaged each mode per app, then added the two means. Both modes used the same app builds.

| Two sample apps on one iPhone 17 Pro simulator | One run per language | One run per app | Change |
| --- | ---: | ---: | ---: |
| App launches / walkthroughs | 12 | 2 | **83% fewer** |
| Page transitions | 14 | 3 | **79% fewer** |
| PNGs | 26 | 26 | Same coverage |
| Full capture command | 156.1 s | 106.7 s | **31.7% less time** |

**The benefit depended on the app.** Notify (10 languages) took 48.0% less time. HabitTracker (2 languages) took 13.5% longer.

This small sample compares two modes of the same runner. It excludes building, first-time adaptation, extra calibration and human review. Host load and installation matter. An earlier trial took 12.7% longer for the batch when setup was included. [See every run, the earlier result and reproduction commands](benchmarks/README.md).

## Install and give your agent a route

Use macOS with Xcode, an available iOS Simulator and Python 3.9+. The capture CLI uses the Python standard library. Install FFmpeg for the optional pixel comparison.

Download the [release ZIP](https://github.com/JayChou202302/appstore-localized-shots/releases/latest/download/appstore-localized-shots.zip). Extract the whole `appstore-localized-shots` folder into your agent's skills directory. For Codex, you can also install from a checkout.

```bash
git clone https://github.com/JayChou202302/appstore-localized-shots.git
cd appstore-localized-shots
mkdir -p "$HOME/.agents/skills"
# Copy to an unused destination.
dest="$HOME/.agents/skills/appstore-localized-shots"
test ! -e "$dest" && cp -R skills/appstore-localized-shots "$dest"
```

Start a new session in your iOS project and give the agent a concrete request.

> Use $appstore-localized-shots. Open the demo album, select the first photo and show the editor. Capture every shipped language on each screen. Keep my checkout untouched, use sample data and flag anything that differs from a cold launch. Save raw PNGs by device and language.

Other agents can read [SKILL.md](skills/appstore-localized-shots/SKILL.md) directly. The agent writes a small JSON recipe specific to the current source revision. No SDK, package dependency or production language switch is added to your app.

## What ran on real projects?

![The same Notify draft in English, Simplified Chinese and German](docs/images/cover.png)

| App | Screen sequence | Languages | Images | Original files changed |
| --- | --- | ---: | ---: | ---: |
| [Notify](https://github.com/jpcasas/ntfy-app/tree/d0b0326d87de2c237fd7129cc089880b3dec1c72) · SwiftUI | Topics → Compose | 10 | 20 | 0 of 17 |
| [HabitTracker](https://github.com/Breadenbilly/HabitTracker/tree/10900e13e53a2d5db35ae118ed6ba6c1e3c1d5bf) · UIKit | Trackers → New habit → Schedule | 2 | 6 | 0 of 84 |

![The HabitTracker route in English above the same route in Russian](docs/images/HabitTracker.png)

[All 26 example frames](examples/README.md#gallery) · [SwiftUI recipe](examples/notify.json) · [UIKit recipe](examples/habit.json) · [Arabic layout comparison](benchmarks/README.md#visual-fidelity)

## How the capture works

1. **Inspect.** `shotkit scan` finds projects, entry points and translation signals. The agent checks the actual navigation, resources, build scripts and data dependencies.
2. **Isolate.** `prepare` fingerprints the checkout and edits an external copy at unique Swift anchors. `build` uses a fresh DerivedData path, a separate bundle ID and a simulator-only probe.
3. **Capture.** SwiftUI recipes update the locale and layout direction. UIKit recipes refresh existing labels and controls. The CLI asks the app to advance only after the last language on that screen.
4. **Verify.** `audit` checks the process, page witnesses, sequence, PNG hashes and original files. The separate `--native` control relaunches the same instrumented build per language using its normal localization path. On first adaptation, budget for those extra launches.
5. **Reuse.** Export verified PNGs to `device/language/scene.png`. Recompose the store artwork whenever a headline changes. Recapture when the underlying app UI or content changes.

[Run the CLI end to end](examples/README.md) · [Write an adapter](skills/appstore-localized-shots/references/adapt.md) · [Use with fastlane](docs/workflow.md)

## Boundaries

- Best fit today is a self-contained Swift application scheme with localizations in the main app bundle. Complex workspaces, extensions, signing-dependent features, Objective-C-only targets and package-owned translations need separate evaluation.
- The agent must identify safe fixtures and wire real navigation in the temporary copy. Only build trusted code. A copied directory does not sandbox build scripts or absolute paths.
- System controls can retain launch-time alignment, fonts or spacing. Review RTL, text clipping, formatters and stale strings before publishing. A valid event log only proves capture integrity. The sample Arabic placeholders differ from cold launch.
- This tool uses local translations and simulator screenshots. Store artwork, submission and translation authoring remain separate steps.

## Contribute

Run `python3 skills/appstore-localized-shots/scripts/test_shotkit.py` and `python3 tools/report.py`. A useful new example includes a pinned public revision, an external recipe, evidence of unchanged sources and a description of visible differences. Keep private screenshots, raw traces and credentials out of issues and commits.

[MIT license](LICENSE) · [Example credits and upstream licenses](examples/README.md#credits)
