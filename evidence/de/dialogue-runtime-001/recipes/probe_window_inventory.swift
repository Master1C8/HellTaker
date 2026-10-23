// Read-only window inventory for one verified task-owned game process.
import Foundation
import CoreGraphics

guard CommandLine.arguments.count == 2, let pid = Int(CommandLine.arguments[1]) else {
    fatalError("Expected task-owned PID")
}
// A task-owned window can be on another Space while the owner works elsewhere.
// Keep its explicit window identity instead of excluding off-screen windows.
let windows = CGWindowListCopyWindowInfo([.optionAll, .excludeDesktopElements], kCGNullWindowID) as? [[String: Any]] ?? []
let owned = windows.filter { ($0[kCGWindowOwnerPID as String] as? Int) == pid }
let data = try JSONSerialization.data(withJSONObject: owned, options: [.prettyPrinted, .sortedKeys])
FileHandle.standardOutput.write(data)
