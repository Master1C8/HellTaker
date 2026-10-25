import Darwin
import Foundation
import Testing
@testable import InstallerCore

private struct Fixture {
    let base: URL
    let game: URL
    let resources: URL
    let config: PackageConfig

    init() throws {
        base = try temporaryRoot().appendingPathComponent("helltaker-installer-test-" + UUID().uuidString)
        game = base.appendingPathComponent("game")
        resources = base.appendingPathComponent("resources")
        let originals = ["local/1.json": Data("original dialogue".utf8), "localHM/hm_0.json": Data("original exam".utf8),
                         "helltaker_osx.app/Contents/Resources/Data/level0": Data("original scene".utf8)]
        let identity = ["helltaker_osx.app/Contents/Resources/Data/globalgamemanagers": Data("engine build identity".utf8)]
        for (path, bytes) in originals.merging(identity, uniquingKeysWith: { a, _ in a }) {
            try write(bytes, root: game, path: path)
        }
        let executable = "helltaker_osx.app/Contents/MacOS/Helltaker"
        try write(Data("fixture only; never execute".utf8), root: game, path: executable)
        try FileManager.default.setAttributes([.posixPermissions: 0o755], ofItemAtPath: game.appendingPathComponent(executable).path)
        try write(Data("leave this mod alone".utf8), root: game, path: "other-mod/config.json")
        var packs: [[String: Any]] = []
        for code in ["ru", "ja"] {
            let packedRoot = base.appendingPathComponent(code)
            var files: [String: String] = [:]
            for path in originals.keys {
                let bytes = Data((code + " localized " + path).utf8)
                try write(bytes, root: packedRoot, path: "payload/" + path)
                files[path] = digest(bytes)
            }
            let archive = resources.appendingPathComponent("Packs/" + code + ".zip")
            try FileManager.default.createDirectory(at: archive.deletingLastPathComponent(), withIntermediateDirectories: true)
            let zip = Process()
            zip.executableURL = URL(fileURLWithPath: "/usr/bin/ditto")
            zip.arguments = ["-c", "-k", packedRoot.path, archive.path]
            try zip.run(); zip.waitUntilExit()
            try require(zip.terminationStatus == 0, "Fixture ZIP failed")
            packs.append(["code": code, "nativeName": code, "archive": code + ".zip", "sha256": digest(try Data(contentsOf: archive)), "files": files])
        }
        let object: [String: Any] = ["schemaVersion": 1, "packageID": "fun.vnrevival.helltaker.languages", "version": "0.1.0",
            "steamAppID": "1289310", "steamBuildID": "6791993", "platform": "macos", "releaseReady": false,
            "originals": originals.mapValues(digest), "identity": identity.mapValues(digest), "languages": packs]
        config = try JSONDecoder().decode(PackageConfig.self, from: JSONSerialization.data(withJSONObject: object))
    }

    func core() -> InstallerCore { InstallerCore(config: config, resources: resources, gameIsRunning: { false }) }
    var state: URL { game.appendingPathComponent(InstallerCore.stateDirectory) }
    func cleanup() { try? FileManager.default.removeItem(at: base) }
}

private func expectFailure(_ text: String, _ body: () throws -> Void) throws {
    do { try body(); Issue.record("Expected rejection: \(text)") }
    catch { #expect(error.localizedDescription.contains(text), "Wrong rejection: \(error)") }
}

@Test func installSwitchRestoreAndRepeat() throws {
    let f = try Fixture(); defer { f.cleanup() }
    let core = f.core()
    try core.install(locale: "ru", into: f.game)
    // Verify the first postcondition before testing an unchanged repeat.
    try verify(f.game, f.config.languages[0].files)
    #expect(try core.activeLocale(in: f.game) == "ru")
    let packRoot = try FileManager.default.contentsOfDirectory(at: f.state.appendingPathComponent("packs"), includingPropertiesForKeys: nil)[0]
    for pack in f.config.languages { #expect(try digest(read(packRoot, pack.archive)) == pack.sha256) }
    try core.install(locale: "ru", into: f.game)
    try verify(f.game, f.config.languages[0].files)
    try core.install(locale: "ja", into: f.game.appendingPathComponent("helltaker_osx.app"))
    try verify(f.game, f.config.languages[1].files)
    #expect(try f.core().activeLocale(in: f.game) == "ja")
    try core.install(locale: "en", into: f.game)
    try verify(f.game, f.config.originals)
    #expect(try core.activeLocale(in: f.game) == "en")
    #expect(try read(f.game, "other-mod/config.json") == Data("leave this mod alone".utf8))
}

@Test func failedWriteRollsBackToPreviousLanguage() throws {
    let f = try Fixture(); defer { f.cleanup() }
    try f.core().install(locale: "ru", into: f.game)
    var failing = f.core()
    failing.afterWrite = { n in if n == 2 { throw InstallerFailure("injected disk failure") } }
    try expectFailure("injected disk failure") { try failing.install(locale: "ja", into: f.game) }
    try verify(f.game, f.config.languages[0].files)
    #expect(try f.core().activeLocale(in: f.game) == "ru")
    #expect(!FileManager.default.fileExists(atPath: f.state.appendingPathComponent("transaction.json").path))
}

@Test func interruptedProcessRecoversFromActualPartialState() throws {
    let f = try Fixture(); defer { f.cleanup() }
    try f.core().install(locale: "ru", into: f.game)
    var interrupted = f.core()
    interrupted.afterWrite = { n in if n == 1 { throw SimulatedInterruption() } }
    do { try interrupted.install(locale: "ja", into: f.game); Issue.record("Interruption expected") }
    catch is SimulatedInterruption { }
    #expect(FileManager.default.fileExists(atPath: f.state.appendingPathComponent("transaction.json").path))
    let first = f.config.originals.keys.sorted()[0]
    #expect(try digest(read(f.game, first)) == f.config.languages[1].files[first])
    #expect(try f.core().activeLocale(in: f.game) == "ru")
    // A new core adopts the same partial folder, recovers it, then installs.
    try f.core().install(locale: "ja", into: f.game)
    try verify(f.game, f.config.languages[1].files)
    #expect(try f.core().activeLocale(in: f.game) == "ja")
}

@Test func externalChangeDuringRecoveryIsPreserved() throws {
    let f = try Fixture(); defer { f.cleanup() }
    try f.core().install(locale: "ru", into: f.game)
    var interrupted = f.core()
    interrupted.afterWrite = { _ in throw SimulatedInterruption() }
    do { try interrupted.install(locale: "ja", into: f.game) } catch is SimulatedInterruption { }
    let path = "local/1.json"
    try write(Data("another mod".utf8), root: f.game, path: path)
    try expectFailure("Recovery found a file changed by another tool") { try f.core().install(locale: "ja", into: f.game) }
    #expect(try read(f.game, path) == Data("another mod".utf8))
    #expect(FileManager.default.fileExists(atPath: f.state.appendingPathComponent("transaction.json").path))
}

@Test func wrongBaselineAndRunningGameRejectBeforeMutation() throws {
    let f = try Fixture(); defer { f.cleanup() }
    let running = InstallerCore(config: f.config, resources: f.resources, gameIsRunning: { true })
    try expectFailure("Close Helltaker") { try running.install(locale: "ru", into: f.game) }
    #expect(!FileManager.default.fileExists(atPath: f.state.path))
    // The matching positive control validates every unrelated prerequisite.
    try f.core().install(locale: "ru", into: f.game)
    try f.core().install(locale: "en", into: f.game)
    try write(Data("foreign edit".utf8), root: f.game, path: "local/1.json")
    try expectFailure("changed by another mod") { try f.core().install(locale: "ja", into: f.game) }
    #expect(try read(f.game, "local/1.json") == Data("foreign edit".utf8))
}

@Test func corruptArchiveAndBackupReject() throws {
    let f = try Fixture(); defer { f.cleanup() }
    let ru = f.resources.appendingPathComponent("Packs/ru.zip")
    let original = try Data(contentsOf: ru)
    try Data("corrupt".utf8).write(to: ru)
    try expectFailure("bundled archive is damaged") { try f.core().install(locale: "ru", into: f.game) }
    #expect(!FileManager.default.fileExists(atPath: f.state.path))
    try verify(f.game, f.config.originals)
    try original.write(to: ru)
    try f.core().install(locale: "ru", into: f.game)
    try write(Data("damaged backup".utf8), root: f.state, path: "originals/local/1.json")
    try expectFailure("changed by another mod") { try f.core().install(locale: "en", into: f.game) }
    try verify(f.game, f.config.languages[0].files)
}

@Test func foreignStateSymlinkAndUnknownLocaleReject() throws {
    let f = try Fixture(); defer { f.cleanup() }
    try expectFailure("Unknown language") { try f.core().install(locale: "xx", into: f.game) }
    #expect(!FileManager.default.fileExists(atPath: f.state.path))
    try FileManager.default.createSymbolicLink(at: f.state, withDestinationURL: f.resources)
    try expectFailure("symbolic link") { try f.core().install(locale: "ru", into: f.game) }
    try FileManager.default.removeItem(at: f.state)
    try FileManager.default.createDirectory(at: f.state, withIntermediateDirectories: false)
    try write(Data("foreign data".utf8), root: f.state, path: "keep.txt")
    do { try f.core().install(locale: "ru", into: f.game); Issue.record("Foreign state must reject") } catch { }
    #expect(try read(f.state, "keep.txt") == Data("foreign data".utf8))
    try verify(f.game, f.config.originals)
}

@Test func gameFileSymlinkRejectsWithoutTouchingTarget() throws {
    let f = try Fixture(); defer { f.cleanup() }
    let target = f.game.appendingPathComponent("local/1.json")
    let external = f.base.appendingPathComponent("external.json")
    let before = try Data(contentsOf: target)
    try before.write(to: external)
    try FileManager.default.removeItem(at: target)
    try FileManager.default.createSymbolicLink(at: target, withDestinationURL: external)
    try expectFailure("symbolic link") { try f.core().install(locale: "ru", into: f.game) }
    #expect(try Data(contentsOf: external) == before)
    #expect(!FileManager.default.fileExists(atPath: f.state.path))
}

@Test func packageUpdateKeepsOriginalsAndRollsBackToPreviousVersion() throws {
    let f = try Fixture(); defer { f.cleanup() }
    try f.core().install(locale: "ru", into: f.game)
    let oldPackRoot = try FileManager.default.contentsOfDirectory(at: f.state.appendingPathComponent("packs"), includingPropertiesForKeys: nil)[0]
    let oldArchive = try read(oldPackRoot, "ru.zip")
    let changed = Data("new Russian payload version".utf8)
    try write(changed, root: f.base.appendingPathComponent("ru"), path: "payload/local/1.json")
    let archive = f.resources.appendingPathComponent("Packs/ru.zip")
    try FileManager.default.removeItem(at: archive)
    let zip = Process()
    zip.executableURL = URL(fileURLWithPath: "/usr/bin/ditto")
    zip.arguments = ["-c", "-k", f.base.appendingPathComponent("ru").path, archive.path]
    try zip.run(); zip.waitUntilExit()
    #expect(zip.terminationStatus == 0)
    var object = try #require(JSONSerialization.jsonObject(with: encode(f.config)) as? [String: Any])
    var languages = try #require(object["languages"] as? [[String: Any]])
    languages[0]["sha256"] = digest(try Data(contentsOf: archive))
    var files = try #require(languages[0]["files"] as? [String: String])
    files["local/1.json"] = digest(changed)
    languages[0]["files"] = files
    object["languages"] = languages
    object["version"] = "0.1.1"
    let config = try JSONDecoder().decode(PackageConfig.self, from: JSONSerialization.data(withJSONObject: object))
    var updated = InstallerCore(config: config, resources: f.resources, gameIsRunning: { false })
    updated.afterWrite = { n in if n == 2 { throw InstallerFailure("update failure") } }
    try expectFailure("update failure") { try updated.install(locale: "ru", into: f.game) }
    try verify(f.game, f.config.languages[0].files)
    #expect(try read(oldPackRoot, "ru.zip") == oldArchive)
    #expect(try FileManager.default.contentsOfDirectory(atPath: f.state.appendingPathComponent("packs").path).count == 2)
    updated.afterWrite = nil
    try updated.install(locale: "ru", into: f.game)
    try verify(f.game, config.languages[0].files)
    try updated.install(locale: "en", into: f.game)
    try verify(f.game, f.config.originals)
}

@Test func exclusiveWriterLockRejectsConcurrentInstallation() throws {
    let f = try Fixture(); defer { f.cleanup() }
    let path = try temporaryRoot().appendingPathComponent(
        "vnrevival-helltaker-" + digest(Data(f.game.standardizedFileURL.path.utf8)) + ".lock").path
    let fd = open(path, O_CREAT | O_RDWR | O_NOFOLLOW, S_IRUSR | S_IWUSR)
    #expect(fd >= 0)
    defer { close(fd) }
    #expect(flock(fd, LOCK_EX | LOCK_NB) == 0)
    try expectFailure("already running") { try f.core().install(locale: "ru", into: f.game) }
    #expect(!FileManager.default.fileExists(atPath: f.state.path))
    flock(fd, LOCK_UN)
    try f.core().install(locale: "ru", into: f.game)
    try verify(f.game, f.config.languages[0].files)
}

@Test func unsupportedInitialFilesRejectBeforeCreatingState() throws {
    let f = try Fixture(); defer { f.cleanup() }
    let original = try read(f.game, "local/1.json")
    try write(Data("unknown localization".utf8), root: f.game, path: "local/1.json")
    try expectFailure("changed by another mod") { try f.core().install(locale: "ru", into: f.game) }
    #expect(!FileManager.default.fileExists(atPath: f.state.path))
    #expect(try read(f.game, "local/1.json") == Data("unknown localization".utf8))
    try write(original, root: f.game, path: "local/1.json")
    try f.core().install(locale: "ru", into: f.game)
    try verify(f.game, f.config.languages[0].files)
}
