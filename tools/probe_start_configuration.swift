// Press only the observed Play! control in the task-owned Unity launcher.
import Foundation
import ApplicationServices
import AppKit

guard CommandLine.arguments.count == 2, let pid = Int32(CommandLine.arguments[1]) else {
    fatalError("Expected task-owned PID")
}
func attribute(_ element: AXUIElement, _ name: CFString) -> CFTypeRef? {
    var result: CFTypeRef?
    guard AXUIElementCopyAttributeValue(element, name, &result) == .success else { return nil }
    return result
}
let app = AXUIElementCreateApplication(pid)
guard let running = NSRunningApplication(processIdentifier: pid) else {
    FileHandle.standardError.write(Data("Task-owned PID is not registered with AppKit: \(pid)\n".utf8))
    exit(2)
}
let expectedExecutable = "/Users/antonkrutov/Desktop/HellTaker/build/ru-runtime/helltaker_osx.app/Contents/MacOS/Helltaker"
guard running.executableURL?.standardizedFileURL.path == expectedExecutable else {
    FileHandle.standardError.write(Data("Unexpected executable identity: \(String(describing: running.executableURL))\n".utf8))
    exit(2)
}
// The legacy Unity configuration UI can remain uncreated until app activation.
let activated = running.activate(options: [])
FileHandle.standardError.write(Data("Configuration app activation requested: \(activated), PID \(pid)\n".utf8))
// Startup latency varies. Poll the exact semantic window without sending input.
let deadline = Date().addingTimeInterval(20)
var candidates: [AXUIElement] = []
var observedTitles: [String] = []
repeat {
    let windows = attribute(app, kAXWindowsAttribute as CFString) as? [AXUIElement] ?? []
    observedTitles = windows.map { attribute($0, kAXTitleAttribute as CFString) as? String ?? "<untitled>" }
    candidates = windows.filter { attribute($0, kAXTitleAttribute as CFString) as? String == "Helltaker Configuration" }
    if !candidates.isEmpty { break }
    RunLoop.main.run(until: Date().addingTimeInterval(0.1))
} while Date() < deadline
guard candidates.count == 1 else {
    FileHandle.standardError.write(Data("Expected one Helltaker Configuration window; observed: \(observedTitles)\n".utf8))
    exit(2)
}
var buttons: [AXUIElement] = []
var visited = 0
func walk(_ element: AXUIElement, _ depth: Int) {
    visited += 1
    guard depth <= 12, visited <= 300 else { return }
    let role = attribute(element, kAXRoleAttribute as CFString) as? String
    let title = attribute(element, kAXTitleAttribute as CFString) as? String
    if role == "AXButton" && title == "Play!" { buttons.append(element) }
    for child in attribute(element, kAXChildrenAttribute as CFString) as? [AXUIElement] ?? [] { walk(child, depth + 1) }
}
walk(candidates[0], 0)
guard buttons.count == 1 else { fatalError("Expected one observed Play! button") }
guard AXUIElementPerformAction(buttons[0], kAXPressAction as CFString) == .success else {
    fatalError("Play! action failed")
}
print("Pressed Play! in Helltaker Configuration for PID \(pid)")
