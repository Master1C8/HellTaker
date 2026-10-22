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
      ["opening-prompt", "beelzebub-intro", "ru-menu-newgame", "ru-menu-chapters", "chapter-strip-right", "chapter-strip-left", "chapter-strip-enter", "examtaker-intro", "phase1-start"].contains(stateKey) else { fatalError("Missing matching scene guard") }
let keyCode: CGKeyCode = stateKey == "ru-menu-newgame" ? 125 : (["chapter-strip-right", "phase1-start"].contains(stateKey) ? 124 : (stateKey == "chapter-strip-left" ? 123 : 36))
let app = AXUIElementCreateApplication(pid)
var value: CFTypeRef?
guard AXUIElementCopyAttributeValue(app, kAXWindowsAttribute as CFString, &value) == .success,
      let windows = value as? [AXUIElement], windows.count == 1 else {
    fatalError("Expected one task-owned window")
}
var title: CFTypeRef?
guard AXUIElementCopyAttributeValue(windows[0], kAXTitleAttribute as CFString, &title) == .success,
      title as? String == "Helltaker" else { fatalError("Unexpected window") }
guard let running = NSRunningApplication(processIdentifier: pid),
      running.activate(options: []) else { fatalError("Could not activate game") }
// AppKit caches time-varying NSRunningApplication properties until the main
// run loop advances. Sleeping here can leave isActive stale after activation.
// Pump events with a deadline; never replace the foreground safety guard.
let activationDeadline = Date().addingTimeInterval(1.5)
repeat {
    _ = RunLoop.main.run(mode: .default, before: Date().addingTimeInterval(0.05))
} while !running.isActive && Date() < activationDeadline
guard running.isActive else { fatalError("Task-owned game is not active") }
var focusedApplication: CFTypeRef?
guard AXUIElementCopyAttributeValue(AXUIElementCreateSystemWide(), kAXFocusedApplicationAttribute as CFString,
                                   &focusedApplication) == .success,
      let focusedApplication else { fatalError("Cannot verify foreground application") }
var focusedPid: pid_t = 0
guard AXUIElementGetPid(focusedApplication as! AXUIElement, &focusedPid) == .success,
      focusedPid == pid else { fatalError("Foreground application is not the task-owned game") }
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
