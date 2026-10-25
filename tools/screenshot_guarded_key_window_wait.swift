// One guarded key pair from private state for the task-owned native screenshot route.
import Foundation
import AppKit
import ApplicationServices

guard CommandLine.arguments.count == 3, let pid = Int32(CommandLine.arguments[1]) else {
    fatalError("Expected task-owned PID and opening-marker receipt")
}
let receipt = try JSONSerialization.jsonObject(with: Data(contentsOf: URL(fileURLWithPath: CommandLine.arguments[2]))) as? [String: Any]
guard receipt?["status"] as? String == "passed", receipt?["pid"] as? Int == Int(pid),
      let stateKey = receipt?["stateKey"] as? String,
      ["opening-prompt", "beelzebub-intro", "sample-dialogue", "ru-menu-newgame", "ru-menu-chapters", "chapter-strip-right", "chapter-strip-left", "chapter-strip-enter", "examtaker-intro", "phase1-start", "review-return", "review-escape", "review-down", "review-right", "review-up"].contains(stateKey) else { fatalError("Missing matching scene guard") }
let keyCode: CGKeyCode = stateKey == "review-up" ? 126 : stateKey == "review-escape" ? 53 : (["ru-menu-newgame", "review-down"].contains(stateKey) ? 125 : (["chapter-strip-right", "phase1-start", "review-right", "review-up"].contains(stateKey) ? 124 : (stateKey == "chapter-strip-left" ? 123 : 36)))
guard let running = NSRunningApplication(processIdentifier: pid),
      running.executableURL?.standardizedFileURL.path == "/Users/antonkrutov/Desktop/HellTaker/build/ru-runtime/helltaker_osx.app/Contents/MacOS/Helltaker",
      running.activate(options: []) else { fatalError("Could not activate game") }
// AppKit caches time-varying NSRunningApplication properties until the main
// run loop advances. Sleeping here can leave isActive stale after activation.
// Pump events with a deadline; never replace the foreground safety guard.
let activationDeadline = Date().addingTimeInterval(1.5)
repeat {
    _ = RunLoop.main.run(mode: .default, before: Date().addingTimeInterval(0.05))
} while !running.isActive && Date() < activationDeadline
guard running.isActive else {
    let foreground = NSWorkspace.shared.frontmostApplication?.processIdentifier ?? 0
    FileHandle.standardError.write(Data("Activation deadline expired: expected PID \(pid), AppKit foreground PID \(foreground), active \(running.isActive), hidden \(running.isHidden), policy \(running.activationPolicy.rawValue); no key sent\n".utf8))
    exit(2)
}
// Unity exposes AX windows intermittently (AXError.cannotComplete). Use the
// native window server for ownership and AppKit's foreground application for
// focus; input remains posted to the exact verified child PID.
var gameWindows: [[String: Any]] = []
let windowDeadline = Date().addingTimeInterval(1.5)
repeat {
    let windows = CGWindowListCopyWindowInfo([.optionOnScreenOnly, .excludeDesktopElements], kCGNullWindowID) as? [[String: Any]] ?? []
    gameWindows = windows.filter { row in
        (row[kCGWindowOwnerPID as String] as? Int) == Int(pid) &&
        (row[kCGWindowName as String] as? String) == "Helltaker" &&
        (row[kCGWindowLayer as String] as? Int) == 0
    }
    if !gameWindows.isEmpty { break }
    _ = RunLoop.main.run(mode: .default, before: Date().addingTimeInterval(0.05))
} while Date() < windowDeadline
guard gameWindows.count == 1 else {
    FileHandle.standardError.write(Data("Expected one native Helltaker window for verified PID; found \(gameWindows.count)\n".utf8))
    exit(2)
}
let focusedPid = NSWorkspace.shared.frontmostApplication?.processIdentifier ?? 0
guard running.isActive, focusedPid == pid else {
    FileHandle.standardError.write(Data("Foreground guard rejected input: expected PID \(pid), workspace PID \(focusedPid), active \(running.isActive)\n".utf8))
    exit(2)
}
guard !CGEventSource.keyState(.hidSystemState, key: keyCode) else {
    FileHandle.standardError.write(Data("Physical route key is held; no synthetic key sent\n".utf8))
    exit(2)
}
guard let source = CGEventSource(stateID: .privateState),
      let down = CGEvent(keyboardEventSource: source, virtualKey: keyCode, keyDown: true),
      let up = CGEvent(keyboardEventSource: source, virtualKey: keyCode, keyDown: false) else {
    fatalError("Could not create Return event")
}
// Private event state prevents inherited keyboard/modifier state. The original
// 100 ms duration is retained; this does not claim to identify the prior cause.
down.flags = []; up.flags = []
down.setIntegerValueField(.keyboardEventAutorepeat, value: 0)
up.setIntegerValueField(.keyboardEventAutorepeat, value: 0)
let downTime = ProcessInfo.processInfo.systemUptime
down.postToPid(pid)
Thread.sleep(forTimeInterval: 0.1)
// Always release the exact owned PID before checking a later focus change.
up.postToPid(pid)
let upTime = ProcessInfo.processInfo.systemUptime
_ = RunLoop.main.run(mode: .default, before: Date().addingTimeInterval(0.02))
let afterPid = NSWorkspace.shared.frontmostApplication?.processIdentifier ?? 0
let privateKeyStillDown = CGEventSource.keyState(source.sourceStateID, key: keyCode)
guard afterPid == pid, !privateKeyStillDown else {
    FileHandle.standardError.write(Data("Post-release guard rejected: expected PID \(pid), foreground \(afterPid), private key held \(privateKeyStillDown); key-up already sent\n".utf8))
    exit(2)
}
let data = try JSONSerialization.data(withJSONObject: ["pid": Int(pid), "marker": "reviewed opening-prompt image match",
    "action": "one guarded key pair posted to verified PID", "keyCode": Int(keyCode), "stateKey": stateKey,
    "foregroundPid": Int(focusedPid), "activationCheck": "main-run-loop foreground PID plus native window-server ownership",
    "eventSource": "privateState", "autorepeat": 0, "modifierFlags": 0, "keyDownMonotonic": downTime, "keyUpMonotonic": upTime, "postReleaseForegroundPid": Int(afterPid), "privateKeyReleased": !privateKeyStillDown, "result": "next-state capture required"], options: [.prettyPrinted, .sortedKeys])
FileHandle.standardOutput.write(data)
