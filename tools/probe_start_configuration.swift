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
let pressResult = AXUIElementPerformAction(buttons[0], kAXPressAction as CFString)
FileHandle.standardError.write(Data("Play! AX result: \(pressResult.rawValue); reconciling next window without repeating input\n".utf8))
// AX can time out while Unity initializes after accepting Play!. An error does
// not prove that no input reached the app. Reconcile the semantic postcondition;
// never press again merely because the synchronous call reported an error.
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
    FileHandle.standardError.write(Data("Play! postcondition missing; AX result \(pressResult.rawValue), windows: \(observedTitles)\n".utf8))
    exit(2)
}
print("Observed Helltaker game window after one Play! action for PID \(pid); AX result \(pressResult.rawValue)")
