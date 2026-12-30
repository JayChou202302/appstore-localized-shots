// Appended to one application source file in an isolated Debug simulator build only.
#if targetEnvironment(simulator)
import Foundation
import Combine

@MainActor final class LocaleShot: ObservableObject {
    static let shared = LocaleShot()
    static let plan: [String] = [/*__SCENES__*/]
    let native = ProcessInfo.processInfo.environment["LS_NATIVE"] == "1"
    @Published private(set) var language = Bundle.main.preferredLocalizations.first ?? ""
    private var entered: [String] = []
    private var identity: () -> String = { "" }
    private var advance: (() -> Void)?
    private var updates: [() -> Void] = []
    private var transitions = 0

    // Wire this to a visible page, never to rendering or a language callback.
    func enter(_ name: String, id: @escaping () -> String, next: (() -> Void)? = nil) {
        entered.append(name)
        identity = id
        advance = next
    }

    // UIKit views can register independent, weakly captured presentation updates.
    func bind(_ update: @escaping () -> Void) {
        updates.append(update)
        if !native { update() }
    }

    func text(_ key: String, table: String? = nil, bundle: Bundle = .main) -> String {
        if !native, let path = bundle.path(forResource: language, ofType: "lproj"),
           let localized = Bundle(path: path) {
            return localized.localizedString(forKey: key, value: nil, table: table)
        }
        return bundle.localizedString(forKey: key, value: nil, table: table)
    }

    private init() {
        guard let session = ProcessInfo.processInfo.environment["LS_SESSION"],
              UUID(uuidString: session) != nil else { return }
        Task { @MainActor in
            do { try await run(session) } catch { print("LocaleShot", error) }
        }
    }

    private func run(_ session: String) async throws {
        let dir = FileManager.default.temporaryDirectory
        let request = dir.appendingPathComponent(session + ".request")
        let reply = dir.appendingPathComponent(session + ".reply")
        let original = language
        let delay = min(10_000, max(150, Int(ProcessInfo.processInfo.environment["LS_DELAY"] ?? "") ?? 900))
        var serial = 0
        while true {
            try await Task.sleep(nanoseconds: 80_000_000)
            guard let data = try? Data(contentsOf: request),
                  let message = try JSONSerialization.jsonObject(with: data) as? [String:String],
                  message["serial"] == String(serial + 1), let op = message["op"] else { continue }
            try FileManager.default.removeItem(at: request)
            serial += 1
            for _ in 0..<200 where entered.count <= transitions {
                try await Task.sleep(nanoseconds: 75_000_000)
            }
            if op == "next", transitions + 1 < Self.plan.count, let go = advance {
                advance = nil
                transitions += 1
                go()
                for _ in 0..<200 where entered.count <= transitions {
                    try await Task.sleep(nanoseconds: 75_000_000)
                }
            } else if op == "language", !native, let code = message["lang"],
                      Bundle.main.localizations.contains(code) {
                language = code
                updates.forEach { $0() }
            }
            try await Task.sleep(nanoseconds: UInt64(delay) * 1_000_000)
            let result: [String:Any] = [
                "session":session, "serial":serial, "pid":ProcessInfo.processInfo.processIdentifier,
                "native":native, "original":original, "lang":language, "visits":entered,
                "instance":identity(), "transitions":transitions
            ]
            try JSONSerialization.data(withJSONObject: result).write(to: reply, options: .atomic)
        }
    }
}
#endif
