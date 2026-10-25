import Foundation
import Testing
@testable import InstallerCore

@Test func deliveredThirtyLanguagesAndEnglishRoundTrip() throws {
    let env = ProcessInfo.processInfo.environment
    let project = URL(fileURLWithPath: #filePath).deletingLastPathComponent().deletingLastPathComponent().deletingLastPathComponent()
    let fixture = env["HELLTAKER_FIXTURE_ROOT"] ?? project.appendingPathComponent(".build/FixtureOriginals").path
    let resourcePath = env["HELLTAKER_INSTALLER_RESOURCES"] ?? project.appendingPathComponent("Resources").path
    let resources = URL(fileURLWithPath: resourcePath)
    let config = try PackageConfig.load(resources.appendingPathComponent("PackageConfig.json"))
    #expect(config.languages.count == 30)
    #expect(config.originals.count == 79)
    #expect(!config.releaseReady)
    let base = try temporaryRoot().appendingPathComponent("helltaker-all30-test-" + UUID().uuidString)
    defer { try? FileManager.default.removeItem(at: base) }
    try FileManager.default.copyItem(at: URL(fileURLWithPath: fixture), to: base)
    try write(Data("untouched neighboring mod".utf8), root: base, path: "other-mod.txt")
    let core = InstallerCore(config: config, resources: resources, gameIsRunning: { false })
    for pack in config.languages {
        try core.install(locale: pack.code, into: base)
        try verify(base, pack.files)
        // Restart the adapter against the same on-disk state for persistence.
        #expect(try InstallerCore(config: config, resources: resources, gameIsRunning: { false }).activeLocale(in: base) == pack.code)
        print("Delivered pack verified: \(pack.code), 79 files")
    }
    let installedPacks = base.appendingPathComponent(InstallerCore.stateDirectory + "/packs")
    let packRoot = try FileManager.default.contentsOfDirectory(at: installedPacks, includingPropertiesForKeys: nil)[0]
    #expect(try FileManager.default.contentsOfDirectory(atPath: packRoot.path).count == 30)
    try core.install(locale: "en", into: base)
    try verify(base, config.originals)
    #expect(try core.activeLocale(in: base) == "en")
    #expect(try read(base, "other-mod.txt") == Data("untouched neighboring mod".utf8))
}
