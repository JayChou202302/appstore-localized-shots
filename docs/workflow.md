# Fixed demo data, fastlane and reusable images

[Back to the project](../README.md) · [中文介绍](../README.zh-CN.md)

A photo app needs three independent choices. Decide what content appears, how many times the route runs, and where the final headlines live.

| Need | Practical choice | What it saves |
| --- | --- | --- |
| Reproduce an album every time | Open a fixture by stable ID in a test build | Searching, scrolling and selecting again |
| Reduce simultaneous simulator load | Set `concurrent_simulators(false)` in a fastlane Snapfile | Peak device demand |
| Avoid repeating a route per language | Keep the current screen alive and switch its presentation | Navigation and repeated setup |
| Change the headline above a screenshot | Store raw PNGs separately from design files | Every simulator launch for a copy-only revision |

## Example for a photo app

Pick an approved set of sample assets. Keep asset IDs, order, selection, dates and scroll position stable. Localize the display name of the album, not its identifier. Use an existing test launch argument if available. Otherwise the agent can seed and open the fixture in the external copy. A launch argument has no effect unless the app handles it.

A test might request `-DemoAlbum summer-01`. The app has to map that identifier to the fixture, wait until the assets have loaded, then register the visible screen. Keep this hook out of release builds. Avoid reading personal libraries or connecting to production services.

## Where fastlane fits

The [snapshot documentation](https://docs.fastlane.tools/actions/snapshot/) describes the optional serial device setting. The [launcher implementation](https://github.com/fastlane/fastlane/blob/318b3346fce14503c20e040c93b1824cc534bc3b/snapshot/lib/snapshot/simulator_launchers/simulator_launcher.rb#L44-L76) iterates languages and schedules devices within each language. Running one device at a time can reduce contention on a busy Mac. It can also increase total elapsed time.

```ruby
# fastlane/Snapfile, for a project already using snapshot
concurrent_simulators(false)
```

If you want one-pass capture in an existing lane, schedule ShotKit once per device **outside** any per-language loop. Treat per-language cold launches as calibration or fallback for screens that require a fresh process. Keep fallback images in a separate directory and disclose them.

## Reuse the original pixels

```text
build-218/
  raw/
    manifest.json
    iPhone-17-Pro/
      de/compose.png
      en/compose.png
      zh-Hans/compose.png
  copy/
    headlines.json
  rendered/
    …
```

Changing the copy under `copy/` only requires rendering the artwork again. A changed button inside the app requires a new capture. The archive helper preserves every PNG byte and writes the SHA-256 and dimensions. Choose a new directory per build, device or appearance.

## 给中文开发者

固定相簿能让演示内容稳定。相簿 ID、照片顺序和选中项保持不变，显示名称随语言切换。启动参数需要测试包主动处理。没有现成测试入口时，Agent 可以只在临时副本里适配。

fastlane 的串行设置控制同时运行多少台模拟器。要减少多语言重复操作，把单流程拍摄安排在每种机型一次的任务里，避免再套一层语言循环。商店外部标题和原图分开管理，换标题或外框无需重启模拟器，画面内文案发生变化才需重拍。
