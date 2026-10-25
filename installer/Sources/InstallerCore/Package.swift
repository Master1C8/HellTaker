import CryptoKit
import Darwin
import Foundation

public struct InstallerFailure: LocalizedError {
    public let message: String
    public var errorDescription: String? { message }
    public init(_ message: String) { self.message = message }
}

func require(_ condition: Bool, _ message: String) throws {
    if !condition { throw InstallerFailure(message) }
}

public func digest(_ data: Data) -> String {
    SHA256.hash(data: data).map { String(format: "%02x", $0) }.joined()
}

// Foundation intentionally reintroduces /var after resolving/standardizing URLs.
// POSIX realpath gives staging a physical root without weakening game-path checks.
func temporaryRoot() throws -> URL {
    guard let pointer = realpath(FileManager.default.temporaryDirectory.path, nil) else {
        throw InstallerFailure("Could not resolve the system temporary folder.")
    }
    defer { free(pointer) }
    return URL(fileURLWithPath: String(cString: pointer), isDirectory: true)
}

public struct LanguagePack: Codable, Sendable {
    public let code: String
    public let nativeName: String
    public let archive: String
    public let sha256: String
    public let files: [String: String]
}

public struct PackageConfig: Codable, Sendable {
    public let schemaVersion: Int
    public let packageID: String
    public let version: String
    public let steamAppID: String
    public let steamBuildID: String
    public let platform: String
    public let releaseReady: Bool
    public let originals: [String: String]
    public let languages: [LanguagePack]
    public let identity: [String: String]

    public static func load(_ url: URL) throws -> Self {
        let value = try JSONDecoder().decode(Self.self, from: Data(contentsOf: url))
        try value.validate()
        return value
    }

    public func validate() throws {
        try require(schemaVersion == 1 && packageID == "fun.vnrevival.helltaker.languages" &&
                    steamAppID == "1289310" && steamBuildID == "6791993" && platform == "macos",
                    "This package does not target the supported Helltaker build.")
        let codes = languages.map(\.code)
        try require(!codes.isEmpty && Set(codes).count == codes.count && !codes.contains("en"),
                    "The language inventory is invalid.")
        for pack in languages {
            try require(pack.archive == pack.code + ".zip" && !pack.code.contains("/") &&
                        Set(pack.files.keys) == Set(originals.keys), "Incomplete language pack: \(pack.code)")
        }
        for path in Set(originals.keys).union(identity.keys) { try validateRelative(path) }
        for hash in Array(originals.values) + Array(identity.values) + languages.flatMap({ [$0.sha256] + Array($0.files.values) }) {
            try require(hash.count == 64 && hash.allSatisfy({ $0.isHexDigit && !$0.isUppercase }),
                        "Invalid package fingerprint.")
        }
    }
}

func validateRelative(_ path: String) throws {
    try require(!path.isEmpty && !path.hasPrefix("/") && !path.contains("\\") &&
                path.split(separator: "/", omittingEmptySubsequences: false).allSatisfy {
                    !$0.isEmpty && $0 != "." && $0 != ".."
                }, "Unsafe package path: \(path)")
}

// Reject symlinks in every existing path component, including the selected root.
func checked(_ root: URL, _ path: String) throws -> URL {
    try validateRelative(path)
    let target = root.appendingPathComponent(path)
    var cursor = URL(fileURLWithPath: "/", isDirectory: true)
    for part in target.pathComponents.dropFirst() {
        cursor.appendPathComponent(part)
        if let attrs = try? FileManager.default.attributesOfItem(atPath: cursor.path) {
            try require(attrs[.type] as? FileAttributeType != .typeSymbolicLink,
                        "A symbolic link is not safe to replace: \(cursor.path)")
        }
    }
    return target
}

func read(_ root: URL, _ path: String) throws -> Data {
    let url = try checked(root, path)
    let attributes = try FileManager.default.attributesOfItem(atPath: url.path)
    try require(attributes[.type] as? FileAttributeType == .typeRegular, "Expected a regular file: \(path)")
    return try Data(contentsOf: url)
}

func verify(_ root: URL, _ files: [String: String]) throws {
    for (path, expected) in files {
        try require(digest(try read(root, path)) == expected,
                    "The file differs from the supported version or was changed by another mod: \(path)")
    }
}

func write(_ data: Data, root: URL, path: String) throws {
    let target = try checked(root, path)
    try FileManager.default.createDirectory(at: target.deletingLastPathComponent(), withIntermediateDirectories: true)
    try data.write(to: target, options: .atomic)
}

func encode<T: Encodable>(_ value: T) throws -> Data {
    let encoder = JSONEncoder()
    encoder.outputFormatting = [.prettyPrinted, .sortedKeys]
    return try encoder.encode(value)
}
