// One guarded Return event for the task-owned synthetic opening screen.
import Foundation
import AppKit
import ApplicationServices

guard CommandLine.arguments.count == 3, let pid = Int32(CommandLine.arguments[1]) else {
    fatalError("Expected task-owned PID and opening-marker receipt")
}
let receipt = try JSONSerialization.jsonObject(with: Data(contentsOf: URL(fileURLWithPath: CommandLine.arguments[2]))) as? [String: Any]
guard receipt?["status"] as? String == "passed", receipt?["pid"] as? Int == Int(pid),
      let stateKey = receipt?["stateKey"] as? String,
      ["opening-prompt", "beelzebub-intro", "sample-dialogue", "sample-menu-enter", "ru-menu-newgame", "ru-menu-chapters", "chapter-strip-right", "chapter-strip-left", "chapter-strip-enter", "examtaker-intro", "phase1-start"].contains(stateKey) else { fatalError("Missing matching scene guard") }
let keyCode: CGKeyCode = stateKey == "ru-menu-newgame" ? 125 : (["chapter-strip-right", "phase1-start"].contains(stateKey) ? 124 : (stateKey == "chapter-strip-left" ? 123 : 36))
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
let app = AXUIElementCreateApplication(pid)
let windowDeadline = Date().addingTimeInterval(3)
var gameWindows: [AXUIElement] = []
var observedTitles: [String] = []
var windowResult = AXError.failure
repeat {
    var value: CFTypeRef?
    windowResult = AXUIElementCopyAttributeValue(app, kAXWindowsAttribute as CFString, &value)
    let windows = value as? [AXUIElement] ?? []
    observedTitles = windows.map { window in
        var title: CFTypeRef?
        AXUIElementCopyAttributeValue(window, kAXTitleAttribute as CFString, &title)
        return title as? String ?? "<untitled>"
    }
    gameWindows = zip(windows, observedTitles).filter { $0.1 == "Helltaker" }.map { $0.0 }
    if gameWindows.count == 1 { break }
    _ = RunLoop.main.run(mode: .default, before: Date().addingTimeInterval(0.05))
} while Date() < windowDeadline
 guard windowResult == .success, gameWindows.count == 1 else {
    FileHandle.standardError.write(Data("Expected one Helltaker window; AX status \(windowResult.rawValue), titles \(observedTitles)\n".utf8))
    exit(2)
}
var focusedPid: pid_t = 0
var focusResult = AXError.failure
let focusDeadline = Date().addingTimeInterval(1.5)
// NSRunningApplication and the AX server can observe activation at different
// times. Wait for their agreement without reactivating or sending any input.
repeat {
    var focusedApplication: CFTypeRef?
    focusResult = AXUIElementCopyAttributeValue(AXUIElementCreateSystemWide(), kAXFocusedApplicationAttribute as CFString, &focusedApplication)
    focusedPid = 0
    if focusResult == .success, let focusedApplication {
        focusResult = AXUIElementGetPid(focusedApplication as! AXUIElement, &focusedPid)
    }
    if running.isActive && focusResult == .success && focusedPid == pid { break }
    _ = RunLoop.main.run(mode: .default, before: Date().addingTimeInterval(0.05))
} while Date() < focusDeadline
guard running.isActive, focusResult == .success, focusedPid == pid else {
    FileHandle.standardError.write(Data("Foreground guard rejected input: expected PID \(pid), AX PID \(focusedPid), AX status \(focusResult.rawValue), AppKit active \(running.isActive)\n".utf8))
    exit(2)
}
guard let down = CGEvent(keyboardEventSource: nil, virtualKey: keyCode, keyDown: true),
      let up = CGEvent(keyboardEventSource: nil, virtualKey: keyCode, keyDown: false) else {
    fatalError("Could not create Return event")
}
down.postToPid(pid)
Thread.sleep(forTimeInterval: 0.1)
up.postToPid(pid)
let data = try JSONSerialization.data(withJSONObject: ["pid": Int(pid), "marker": "reviewed opening-prompt image match",
    "action": "one guarded key pair posted to verified PID", "keyCode": Int(keyCode), "stateKey": stateKey,
    "foregroundPid": Int(focusedPid), "activationCheck": "main-run-loop refresh plus AX foreground PID",
    "result": "next-state capture required"], options: [.prettyPrinted, .sortedKeys])
FileHandle.standardOutput.write(data)
