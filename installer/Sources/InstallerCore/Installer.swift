import AppKit
import Darwin
import Foundation

public struct InstalledState: Codable, Sendable {
    let packageID: String
    let schemaVersion: Int
    public let siteLocale: String
    public let runtimeCode: String
    let files: [String: String]
}

private struct Transaction: Codable {
    let previous: InstalledState
    let next: InstalledState
}

public struct InstallerCore: Sendable {
    public let config: PackageConfig
    public let resources: URL
    public static let stateDirectory = ".vnrevival-helltaker-installer"
    private let gameIsRunning: @Sendable () -> Bool
    // The hook is internal to the core's fixture tests; the UI never exposes it.
    var afterWrite: (@Sendable (Int) throws -> Void)?

    public init(config: PackageConfig, resources: URL,
                gameIsRunning: @escaping @Sendable () -> Bool = InstallerCore.isGameRunning) {
        self.config = config
        self.resources = resources
        self.gameIsRunning = gameIsRunning
    }

    public static func isGameRunning() -> Bool {
        NSWorkspace.shared.runningApplications.contains {
            $0.executableURL?.lastPathComponent.lowercased() == "helltaker"
        }
    }

    public func resolveInstallation(_ selected: URL) -> URL? {
        let root = selected.pathExtension.lowercased() == "app" ? selected.deletingLastPathComponent() : selected
        let executable = root.appendingPathComponent("helltaker_osx.app/Contents/MacOS/Helltaker")
        guard FileManager.default.isExecutableFile(atPath: executable.path) else { return nil }
        return root
    }

    // Adapted from Stardew InstallerCore's Steam library discovery.
    public func detectInstallation(home: URL = FileManager.default.homeDirectoryForCurrentUser) -> URL? {
        let steam = home.appendingPathComponent("Library/Application Support/Steam")
        var libraries = [steam]
        if let vdf = try? String(contentsOf: steam.appendingPathComponent("steamapps/libraryfolders.vdf"), encoding: .utf8),
           let regex = try? NSRegularExpression(pattern: #"(?m)^\s*"path"\s*"([^"]+)"\s*$"#) {
            for match in regex.matches(in: vdf, range: NSRange(vdf.startIndex..., in: vdf)) {
                if let range = Range(match.range(at: 1), in: vdf) {
                    libraries.append(URL(fileURLWithPath: String(vdf[range]).replacingOccurrences(of: #"\\"#, with: #"\"#)))
                }
            }
        }
        return libraries.compactMap { resolveInstallation($0.appendingPathComponent("steamapps/common/Helltaker")) }.first
    }

    private func ensureClosed() throws {
        try require(!gameIsRunning(), "Close Helltaker before installing or changing its language.")
    }

    private func locked<T>(_ root: URL, body: () throws -> T) throws -> T {
        try ensureClosed()
        let path = try temporaryRoot().appendingPathComponent(
            "vnrevival-helltaker-" + digest(Data(root.standardizedFileURL.path.utf8)) + ".lock").path
        let fd = open(path, O_CREAT | O_RDWR | O_NOFOLLOW, S_IRUSR | S_IWUSR)
        try require(fd >= 0, "Could not open the installation lock.")
        defer { close(fd) }
        try require(flock(fd, LOCK_EX | LOCK_NB) == 0, "Another Helltaker installation is already running.")
        defer { flock(fd, LOCK_UN) }
        return try body()
    }

    private func stateRoot(_ root: URL) throws -> URL { try checked(root, Self.stateDirectory) }

    private func loadState(_ state: URL) throws -> InstalledState {
        let value = try JSONDecoder().decode(InstalledState.self, from: read(state, "state.json"))
        try validateState(value)
        return value
    }

    private func validateState(_ value: InstalledState) throws {
        try require(value.packageID == config.packageID && value.schemaVersion == 1 &&
                    value.siteLocale == value.runtimeCode &&
                    (value.siteLocale == "en" || config.languages.contains(where: { $0.code == value.siteLocale })) &&
                    Set(value.files.keys) == Set(config.originals.keys),
                    "This folder is not owned by this installer. Existing files were preserved.")
    }

    public func activeLocale(in root: URL) throws -> String? {
        let state = try stateRoot(root)
        guard FileManager.default.fileExists(atPath: state.path) else { return nil }
        return try loadState(state).siteLocale
    }

    private func extract(_ pack: LanguagePack, into destination: URL, archiveRoot: URL) throws -> URL {
        let archive = try read(archiveRoot, pack.archive)
        try require(digest(archive) == pack.sha256, "The bundled language archive is damaged: \(pack.code)")
        // SHA-256 binds the exact flat, regular-file ZIP inventory checked by prepare_payload.py.
        try FileManager.default.createDirectory(at: destination, withIntermediateDirectories: false)
        // Unpack the exact bytes just verified, even if an external tool edits the stored ZIP.
        let snapshot = destination.appendingPathComponent("verified.zip")
        try archive.write(to: snapshot, options: .withoutOverwriting)
        let process = Process()
        process.executableURL = URL(fileURLWithPath: "/usr/bin/ditto")
        process.arguments = ["-x", "-k", snapshot.path, destination.path]
        let errors = Pipe()
        process.standardError = errors
        try process.run()
        let errorData = errors.fileHandleForReading.readDataToEndOfFile()
        process.waitUntilExit()
        try require(process.terminationStatus == 0,
                    "Could not unpack \(pack.code): " + (String(data: errorData, encoding: .utf8) ?? "archive error"))
        let payload = destination.appendingPathComponent("payload")
        try verify(payload, pack.files)
        return payload
    }

    private func originalState() -> InstalledState {
        InstalledState(packageID: config.packageID, schemaVersion: 1, siteLocale: "en", runtimeCode: "en", files: config.originals)
    }

    private var packSetID: String {
        digest(Data(config.languages.sorted { $0.code < $1.code }.map { $0.code + ":" + $0.sha256 }.joined(separator: "\n").utf8))
    }

    private func preparePacks(_ state: URL) throws -> URL {
        let parent = try checked(state, "packs")
        let destination = try checked(parent, packSetID)
        if !FileManager.default.fileExists(atPath: destination.path) {
            try FileManager.default.createDirectory(at: parent, withIntermediateDirectories: true)
            let staging = parent.appendingPathComponent(".new-" + UUID().uuidString)
            try FileManager.default.createDirectory(at: staging, withIntermediateDirectories: false)
            defer { try? FileManager.default.removeItem(at: staging) }
            for pack in config.languages {
                let bytes = try read(resources.appendingPathComponent("Packs"), pack.archive)
                try require(digest(bytes) == pack.sha256, "The bundled archive is damaged: \(pack.code)")
                try write(bytes, root: staging, path: pack.archive)
            }
            // Publishing a new version never overwrites a previous owned pack set.
            try FileManager.default.moveItem(at: staging, to: destination)
        }
        for pack in config.languages {
            try require(digest(read(destination, pack.archive)) == pack.sha256,
                        "An installed language archive changed: \(pack.code). Backups were retained.")
        }
        return destination
    }

    private func initialize(_ root: URL, state: URL) throws {
        // No game-folder mutation until identity and every original file are verified.
        try verify(root, config.originals)
        let staging = root.appendingPathComponent(Self.stateDirectory + ".new-" + UUID().uuidString)
        try FileManager.default.createDirectory(at: staging, withIntermediateDirectories: false)
        defer { try? FileManager.default.removeItem(at: staging) }
        for path in config.originals.keys {
            try write(read(root, path), root: staging, path: "originals/" + path)
        }
        try verify(staging.appendingPathComponent("originals"), config.originals)
        _ = try preparePacks(staging)
        try write(encode(originalState()), root: staging, path: "state.json")
        try ensureClosed()
        try verify(root, config.originals)
        try FileManager.default.moveItem(at: staging, to: state)
    }

    private func recover(_ root: URL, state: URL) throws {
        let journal = try checked(state, "transaction.json")
        guard FileManager.default.fileExists(atPath: journal.path) else { return }
        let tx = try JSONDecoder().decode(Transaction.self, from: read(state, "transaction.json"))
        try validateState(tx.previous)
        try validateState(tx.next)
        let rollback = state.appendingPathComponent("rollback")
        try verify(rollback, tx.previous.files)
        // Check every file before restoring any; never overwrite an external edit.
        for path in config.originals.keys {
            let current = digest(try read(root, path))
            try require(current == tx.previous.files[path] || current == tx.next.files[path],
                        "Recovery found a file changed by another tool: \(path). Backups were retained.")
        }
        for path in config.originals.keys.sorted() {
            try ensureClosed()
            try write(read(rollback, path), root: root, path: path)
        }
        try verify(root, tx.previous.files)
        try write(encode(tx.previous), root: state, path: "state.json")
        try FileManager.default.removeItem(at: journal)
    }

    public func install(locale: String, into selected: URL) throws {
        try config.validate()
        try require(locale == "en" || config.languages.contains(where: { $0.code == locale }), "Unknown language: \(locale)")
        guard let root = resolveInstallation(selected) else {
            throw InstallerFailure("Choose the Helltaker Steam folder or helltaker_osx.app.")
        }
        try locked(root) {
            try verify(root, config.identity)
            let state = try stateRoot(root)
            if !FileManager.default.fileExists(atPath: state.path) { try initialize(root, state: state) }
            _ = try loadState(state)
            try verify(state.appendingPathComponent("originals"), config.originals)
            try recover(root, state: state)
            let previous = try loadState(state)
            try verify(root, previous.files)
            // Verify the full installed language set even when only one is active.
            let installedPacks = try preparePacks(state)
            let pack = config.languages.first { $0.code == locale }
            let unpacked = try temporaryRoot().appendingPathComponent("helltaker-pack-" + UUID().uuidString)
            defer { try? FileManager.default.removeItem(at: unpacked) }
            let payload = try pack.map { try extract($0, into: unpacked, archiveRoot: installedPacks) }
                ?? state.appendingPathComponent("originals")
            let next = InstalledState(packageID: config.packageID, schemaVersion: 1, siteLocale: locale,
                                      runtimeCode: locale, files: pack?.files ?? config.originals)
            try verify(payload, next.files)
            let rollback = try checked(state, "rollback")
            if FileManager.default.fileExists(atPath: rollback.path) { try FileManager.default.removeItem(at: rollback) }
            for path in previous.files.keys { try write(read(root, path), root: rollback, path: path) }
            try verify(rollback, previous.files)
            try ensureClosed()
            try verify(root, previous.files)
            try write(encode(Transaction(previous: previous, next: next)), root: state, path: "transaction.json")
            do {
                for (index, path) in next.files.keys.sorted().enumerated() {
                    try ensureClosed()
                    try require(digest(read(root, path)) == previous.files[path], "File changed during installation: \(path)")
                    try write(read(payload, path), root: root, path: path)
                    try afterWrite?(index + 1)
                }
                try verify(root, next.files)
                try write(encode(next), root: state, path: "state.json")
                try FileManager.default.removeItem(at: state.appendingPathComponent("transaction.json"))
            } catch is SimulatedInterruption {
                // Models a terminated process for restart/recovery tests.
                throw SimulatedInterruption()
            } catch {
                let originalError = error
                do { try recover(root, state: state) }
                catch { throw InstallerFailure("Installation stopped; recovery is pending. Close the game and retry. \(error.localizedDescription)") }
                throw originalError
            }
        }
    }
}

struct SimulatedInterruption: Error {}
