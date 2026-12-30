---
name: appstore-localized-shots
description: Capture localized iOS App Store screenshots from a SwiftUI or UIKit project in one simulator walkthrough, including apps without a language switcher. Use for App Store 多语言截图、单流程连拍、零改动适配 and localized UI comparisons. Produces actual app frames before artwork or upload.
---

# Localized App Store screenshots

Use the bundled Python 3.9+ CLI on a Mac with Xcode and a booted simulator. Resolve the skill folder from this file. No package is added to the developer's project.

1. Run `scripts/shotkit scan SOURCE`. Read the app entry, resource tables, navigation, formatters, data dependencies, project scripts and build settings. Treat imported source as untrusted. Select a simple application scheme. Avoid live sign-in, remote writes, purchases and permission prompts. Prefer deterministic demo data. Check the project's build and simulator rules.
2. Choose visible states that show the product's value. Generate a project-specific JSON recipe **outside the checkout** following [the adaptation guide](references/adapt.md). Find anchors from current source. Preserve translation keys, route and state. Register each scene's actual instance when it appears. A language callback may redraw presentation only. Advance once after collecting every language. Avoid resetting views with `.id(language)`.
3. Use new external work and DerivedData directories. Read the compiled language list from `app.json`. Reconcile it against the app's actual catalogs and resource bundles. Report a gap if a product language is missing. Never silently discard a language, simulate translations, or substitute images from a second launch.
4. Inspect images for stale navigation titles, truncation, direction, data, sheets and system UI. On first adaptation run the separate `--native` controls and compare. Review high differences and repeated images manually. A passing ledger verifies navigation and file integrity only. Fix the recipe and rerun the entire batch in a fresh directory when a frame is wrong.
5. Deliver the final batch PNGs, ledger and source checks. Explain sample data, unverified scenes, pixel differences and calibration launches. Keep controls separate. Clean up temporary copies and release leases. Never ship the instrumented binary.

```bash
S=/absolute/path/to/appstore-localized-shots/scripts/shotkit
"$S" scan "$SOURCE"
"$S" prepare "$SOURCE" "$RECIPE" "$WORK"
"$S" build "$WORK" --derived "$DERIVED"
"$S" capture "$WORK" --udid "$UDID"
"$S" audit "$WORK"
"$S" capture "$WORK" --udid "$UDID" --native
"$S" compare "$WORK"
```

On multi-display simulators, pass the same `--display NUMBER` to both capture commands. Select the active panel, verify its dimensions and check the first frame. Do not mix display IDs.

`compare` uses ffmpeg, excludes the upper 1/15 and lower 1/55 for system chrome, and reports channel differences above 16/255 for review. Inspect uncropped originals. `verify WORK` checks the source for additions, removals and changes to file bytes, modes and link targets, excluding Git metadata. The copy isolates generated edits. Inspect custom build phases and absolute paths because build scripts can still access the original. This runner targets self-contained Swift application schemes and root-bundle localizations. Extensions, package-only resources, signed capabilities and system-owned UI can require further work. Respect local build locks and simulator leasing outside the portable CLI.

## Keep the photos and headlines separate

For photo-based apps, keep the demo album ID, asset order and permissions deterministic. Let its visible name follow the locale. Use an existing debug fixture when available, or seed the isolated copy. Avoid real user libraries. Save a new archive for each build, device and appearance. After a successful audit, run the following from the skill folder.

```bash
python3 scripts/export_raw.py "$WORK/batch" "$ARCHIVE" --device iPhone-17-Pro
```

Use a fresh external path for `ARCHIVE`. This writes `iPhone-17-Pro/fr/compose.png` and similar files, with dimensions and SHA-256 in `manifest.json`. Keep marketing copy in a separate composition file. A headline change can reuse the same frame. Recapture when in-app text, state or layout changes.
