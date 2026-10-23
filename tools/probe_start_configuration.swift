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
// Unity can be alive in Mono initialization before AppKit registers it.
// Share the existing configuration deadline; do not extend the input window
// or treat a live process without a verified app identity as actionable.
let configurationDeadline = Date().addingTimeInterval(20)
var registered = NSRunningApplication(processIdentifier: pid)
while registered == nil && Date() < configurationDeadline {
    _ = RunLoop.main.run(mode: .default, before: Date().addingTimeInterval(0.1))
    registered = NSRunningApplication(processIdentifier: pid)
}
guard let running = registered else {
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
let deadline = configurationDeadline
func hasNativeWindow(_ title: String) -> Bool {
    guard let rows = CGWindowListCopyWindowInfo([.optionAll, .excludeDesktopElements], kCGNullWindowID) as? [[String: Any]] else { return false }
    let matches = rows.filter {
        ($0[kCGWindowOwnerPID as String] as? NSNumber)?.int32Value == pid &&
        ($0[kCGWindowName as String] as? String) == title &&
        ($0[kCGWindowLayer as String] as? NSNumber)?.intValue == 0
    }
    return matches.count == 1
}
var candidates: [AXUIElement] = []
var observedTitles: [String] = []
repeat {
    let windows = attribute(app, kAXWindowsAttribute as CFString) as? [AXUIElement] ?? []
    observedTitles = windows.map { attribute($0, kAXTitleAttribute as CFString) as? String ?? "<untitled>" }
    candidates = windows.filter { attribute($0, kAXTitleAttribute as CFString) as? String == "Helltaker Configuration" }
    // Unity can expose the generic app title through AX while CoreGraphics
    // still identifies the configuration window. Require both that exact
    // task-owned native window and a unique AX window; the Play! button below
    // remains mandatory before any action.
    if candidates.isEmpty && windows.count == 1 && observedTitles == ["Helltaker"] && hasNativeWindow("Helltaker Configuration") {
        candidates = windows
        FileHandle.standardError.write(Data("Configuration title reconciled through task-owned CoreGraphics window\n".utf8))
    }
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
// AXPress has repeatedly timed out while the configuration window remained
// open. Click the observed button once, after exact foreground and hit-test
// validation; do not retry an ambiguous action in the same launch.
func pointValue(_ element: AXUIElement, _ name: CFString) -> CGPoint? {
    guard let raw = attribute(element, name), CFGetTypeID(raw) == AXValueGetTypeID() else { return nil }
    var point = CGPoint.zero
    guard AXValueGetValue(unsafeBitCast(raw, to: AXValue.self), .cgPoint, &point) else { return nil }
    return point
}
func sizeValue(_ element: AXUIElement, _ name: CFString) -> CGSize? {
    guard let raw = attribute(element, name), CFGetTypeID(raw) == AXValueGetTypeID() else { return nil }
    var size = CGSize.zero
    guard AXValueGetValue(unsafeBitCast(raw, to: AXValue.self), .cgSize, &size) else { return nil }
    return size
}
guard NSWorkspace.shared.frontmostApplication?.processIdentifier == pid,
      hasNativeWindow("Helltaker Configuration"), !hasNativeWindow("Helltaker"),
      let position = pointValue(buttons[0], kAXPositionAttribute as CFString),
      let size = sizeValue(buttons[0], kAXSizeAttribute as CFString),
      size.width > 0, size.height > 0 else {
    FileHandle.standardError.write(Data("Configuration button foreground/geometry guard failed\n".utf8))
    exit(2)
}
let center = CGPoint(x: position.x + size.width / 2, y: position.y + size.height / 2)
var hit: AXUIElement?
var hitPid: pid_t = 0
guard AXUIElementCopyElementAtPosition(AXUIElementCreateSystemWide(), Float(center.x), Float(center.y), &hit) == .success,
      let target = hit, AXUIElementGetPid(target, &hitPid) == .success, hitPid == pid,
      attribute(target, kAXRoleAttribute as CFString) as? String == "AXButton",
      attribute(target, kAXTitleAttribute as CFString) as? String == "Play!",
      let down = CGEvent(mouseEventSource: nil, mouseType: .leftMouseDown, mouseCursorPosition: center, mouseButton: .left),
      let up = CGEvent(mouseEventSource: nil, mouseType: .leftMouseUp, mouseCursorPosition: center, mouseButton: .left) else {
    FileHandle.standardError.write(Data("Configuration button hit-test guard failed\n".utf8))
    exit(2)
}
FileHandle.standardError.write(Data("One guarded native Play! click at \(center.x),\(center.y), PID \(pid)\n".utf8))
down.post(tap: .cghidEventTap)
Thread.sleep(forTimeInterval: 0.08)
up.post(tap: .cghidEventTap)
let launchDeadline = Date().addingTimeInterval(20)
var gameWindows: [AXUIElement] = []
repeat {
    let windows = attribute(app, kAXWindowsAttribute as CFString) as? [AXUIElement] ?? []
    observedTitles = windows.map { attribute($0, kAXTitleAttribute as CFString) as? String ?? "<untitled>" }
    gameWindows = windows.filter { attribute($0, kAXTitleAttribute as CFString) as? String == "Helltaker" }
    // Unity may stop exposing AX windows while its native game window exists.
    // The exact PID/title and absence of its configuration window establish
    // readiness; later screenshot guards still precede every keyboard action.
    if hasNativeWindow("Helltaker") && !hasNativeWindow("Helltaker Configuration") { break }
    RunLoop.main.run(until: Date().addingTimeInterval(0.1))
} while Date() < launchDeadline
guard hasNativeWindow("Helltaker") && !hasNativeWindow("Helltaker Configuration") else {
    FileHandle.standardError.write(Data("Play! postcondition missing after one native click; windows: \(observedTitles)\n".utf8))
    exit(2)
}
print("Observed Helltaker game window after one native Play! click for PID \(pid)")
