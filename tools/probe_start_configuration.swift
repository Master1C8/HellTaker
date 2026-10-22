// Press only the observed Play! control in the task-owned Unity launcher.
import Foundation
import ApplicationServices

guard CommandLine.arguments.count == 2, let pid = Int32(CommandLine.arguments[1]) else {
    fatalError("Expected task-owned PID")
}
func attribute(_ element: AXUIElement, _ name: CFString) -> CFTypeRef? {
    var result: CFTypeRef?
    guard AXUIElementCopyAttributeValue(element, name, &result) == .success else { return nil }
    return result
}
let app = AXUIElementCreateApplication(pid)
let windows = attribute(app, kAXWindowsAttribute as CFString) as? [AXUIElement] ?? []
let candidates = windows.filter { attribute($0, kAXTitleAttribute as CFString) as? String == "Helltaker Configuration" }
guard candidates.count == 1 else { fatalError("Expected one Helltaker Configuration window") }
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
