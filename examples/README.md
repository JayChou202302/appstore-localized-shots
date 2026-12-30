# Run a sample without editing its checkout

[English overview](../README.md) · [中文介绍](../README.zh-CN.md) · [Sample PNG archive](https://github.com/JayChou202302/appstore-localized-shots/releases/latest/download/example-frames.zip)

These examples use two public MIT-licensed apps at fixed commits. Neither has an in-app language picker. The sample recipes target those exact revisions. If an anchor fails on a later revision, read the current source before updating it.

## Reproduce the captures

From the repository root, set `UDID` to a **booted, disposable iPhone simulator** from `xcrun simctl list devices booted`. Keep the simulator unlocked and do not interact with it during capture. Choose `notify` or `habit`. Run in a new shell with an unused work directory.

```bash
set -eu
: "${UDID:?Export the UDID of your booted iPhone simulator}"
demo=notify
run=$(mktemp -d)
skill="$PWD/skills/appstore-localized-shots"
cli="$skill/scripts/shotkit"

python3 examples/samples.py "$demo" "$run/sample"
src="$run/sample/source"
work="$run/job"
"$cli" scan "$src"
"$cli" prepare "$src" "examples/$demo.json" "$work"
"$cli" build "$work" --derived "$run/DerivedData"
"$cli" capture "$work" --udid "$UDID"
"$cli" audit "$work"
python3 "$skill/scripts/export_raw.py" "$work/batch" "$run/raw" --device iPhone-17-Pro
printf 'View the output in %s\n' "$run/raw"
```

Use the label of the device you actually chose for `--device`. This argument labels the archive. The UDID selects the device. The demo fetcher verifies the GitHub archive commit marker. Check the sources and build scripts before building. HabitTracker uses SnapKit and may require network access for dependency resolution.

For the first adaptation, perform a separate calibration in the same shell. Install FFmpeg for `compare`.

```bash
"$cli" capture "$work" --udid "$UDID" --native
"$cli" compare "$work"
"$cli" verify "$work"
```

Use the same `--display NUMBER` on both capture commands when the simulator has multiple displays. The CLI installs an app with a unique identifier and uninstalls that identifier after capture. It refuses to overwrite existing capture directories. Use a new work directory to repeat a batch.

| Output | How to read it |
| --- | --- |
| `app.json` | Compiled app path, capture bundle ID and detected languages |
| `batch/*.png` | Original simulator frames named `scene--language.png` |
| `batch/events.jsonl` | Process, session, ordered operations, instance witnesses and file hashes |
| `batch/audit.json`, `source-check.json` | Coverage and changes to source files outside Git metadata |
| `native/`, `comparison.json` | Independent per-language controls and pixel comparisons |
| `$run/raw/` | Reusable layout inputs with a manifest, exported without a simulator |

Keep the files you need before disposing of the temporary directory. Inspect each frame. Missing acknowledgements usually mean the intended scene did not register, while unexpected visits can indicate that a language update recreated a page.

## Gallery

### Notify · SwiftUI

[Recipe](notify.json) · [Source revision](https://github.com/jpcasas/ntfy-app/tree/d0b0326d87de2c237fd7129cc089880b3dec1c72)

The isolated build starts with three sample topics. After photographing the list, it calls the app's existing add action once and selects the Send tab. All ten compose frames show the fourth topic, `build-218`, and the same draft. Nothing is sent to a messaging server.

The grids show English, German, Spanish, French, Italian, Japanese, Brazilian Portuguese, Russian, Simplified Chinese and Arabic in reading order.

![Notify topics, ten languages](../docs/images/Notify-topics.png)

![Notify compose, ten languages](../docs/images/Notify-compose.png)

### HabitTracker · UIKit

[Recipe](habit.json) · [Source revision](https://github.com/Breadenbilly/HabitTracker/tree/10900e13e53a2d5db35ae118ed6ba6c1e3c1d5bf)

The copy skips onboarding and uses the original add-habit and schedule actions. The top row shows English and the bottom row Russian. The app fixes the date control to UK English. No habit is saved.

![HabitTracker in two languages at each of three screens](../docs/images/HabitTracker.png)

## Credits

The example adapters include small source fragments from the corresponding apps. The sample interface screenshots illustrate those projects. Their notices accompany the examples and sample archive.

- [Notify](https://github.com/jpcasas/ntfy-app) by JP Casas, [MIT notice](Notify-LICENSE.txt).
- [HabitTracker](https://github.com/Breadenbilly/HabitTracker) by Breadenbilly, [MIT notice](HabitTracker-LICENSE.txt).
