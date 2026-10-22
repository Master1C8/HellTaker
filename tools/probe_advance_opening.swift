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
      ["opening-prompt", "beelzebub-intro"].contains(stateKey) else { fatalError("Missing matching scene guard") }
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
Thread.sleep(forTimeInterval: 0.5)
guard running.isActive else { fatalError("Task-owned game is not active") }
guard let down = CGEvent(keyboardEventSource: nil, virtualKey: 36, keyDown: true),
      let up = CGEvent(keyboardEventSource: nil, virtualKey: 36, keyDown: false) else {
    fatalError("Could not create Return event")
}
down.postToPid(pid)
Thread.sleep(forTimeInterval: 0.1)
up.postToPid(pid)
let data = try JSONSerialization.data(withJSONObject: ["pid": Int(pid), "marker": "reviewed opening-prompt image match",
    "action": "one Return key pair posted to verified PID", "result": "next-state capture required"], options: [.prettyPrinted, .sortedKeys])
FileHandle.standardOutput.write(data)
