# Writing the external recipe

Use paths relative to the original source root. Every replacement is literal, ordered and must match exactly once. Pick a Swift file compiled in the app for `entry`. The CLI appends [the probe](../assets/LocaleShot.swift) there. `project` can be a workspace. `base` defaults to the development language. `delayMs` defaults to 900 after each transition or language change. Wait for real content before registering a scene if it loads asynchronously.

```json
{
  "project": "Demo.xcodeproj",
  "scheme": "Demo",
  "entry": "Demo/Root.swift",
  "scenes": ["feed","details"],
  "base": "en",
  "delayMs": 900,
  "edits": [
    {"file":"Demo/Root.swift","find":"struct Root: View {","replace":"struct Root: View {\n    @ObservedObject var shots = LocaleShot.shared"}
  ]
}
```

This fragment demonstrates an anchor. Add scene and presentation edits from the actual source. If generating JSON programmatically use real newlines in Swift replacements and let the encoder escape them.

## SwiftUI

Observe the probe where it drives rendering. Set the locale above tabs, stacks and sheets. Preserve native behavior during controls. Use `.environment(\.locale, shots.native ? original : Locale(identifier: shots.language))` with `@Environment(\.locale) var original`. For RTL inspect `layoutDirection` separately. Pre-resolved strings, computed titles and cached navigation preferences often need explicit keys. For example use `.navigationTitle(shots.native ? Text("New") : Text(verbatim: shots.text("New")))`. Keep interpolation, plural rules and tables. Avoid mutating the model just to translate a display string.

Check every transition across layout directions. On some builds, switching a live SwiftUI List or Form from RTL to LTR can leave the text mirrored while the navigation title looks correct. The runner groups common RTL languages together and journals a non-image `restore` of the base language before navigation in mixed-direction batches. The instance and visit checks still apply. Inspect the first page in the next scene and compare text fields, picker chevrons and tabs with native controls. The language-code heuristic only schedules frames. Set the correct layout direction for the actual scripts in the recipe.

Give the visible root `@State private var witness = UUID()`. Attach to the actual stable view and use the product's binding or action.

```swift
.onAppear {
    LocaleShot.shared.enter("feed", id: { witness.uuidString }, next: { showDetails = true })
}
```

On the destination register `enter("details", id: { witness.uuidString })` with its own witness. For in-page states register when the selection really changes. Include the current selection in the returned identity if useful. Never call `enter` in `body` or on each locale. Do not report an intended transition before observing it.

## UIKit

Use the controller's original action or router. In a one-time visible hook bind existing labels with weak captures.

```swift
let shot = LocaleShot.shared
shot.bind { [weak self] in self?.title = LocaleShot.shared.text("feed.title") }
shot.enter("feed", id: { [weak self] in
    self.map { String(describing: ObjectIdentifier($0)) } ?? ""
}, next: { [weak self] in self?.openDetails() })
```

`bind` runs immediately and on each batch language. In controls it never runs. For reusable cells localize during configuration and refresh visible cells. Do not refetch data or re-run lifecycle methods. Verify storyboard strings, button configurations, placeholder text, row heights and system controls separately.

A work directory is single-use. The snapshot excludes `.git` and rejects links that escape the source root. Inspect project scripts, package plugins and schemes before building. A unique application ID avoids replacing user installs. Both runs use the same instrumented build. The control starts with the desired language and keeps the original localization code. Reset data deterministically for subsequent native launches if necessary. Outputs include `comparison.json`, `batch/audit.json`, `native/audit.json` and `source-check.json`.
