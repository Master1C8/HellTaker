// Adapted from StardewTranslationInstaller AppState.swift; engine work lives in InstallerCore.
import AppKit
import InstallerCore
import SwiftUI

enum InstallerPhase { case preparing, choosing, installing, ready, failed }

@MainActor
final class AppState: ObservableObject {
    @Published private(set) var phase: InstallerPhase = .preparing
    @Published private(set) var message = "Finding Helltaker…"
    @Published var selectedLocale = "en"
    @Published private(set) var languages: [LanguagePack] = []
    private var core: InstallerCore?
    private var installation: URL?
    private var started = false

    var phaseTitle: String {
        switch phase {
        case .preparing, .choosing: "Helltaker Languages"
        case .installing: "Installing translations"
        case .ready: "Ready"
        case .failed: "Installation stopped"
        }
    }

    func start() {
        guard !started else { return }
        started = true
        do {
            guard let resources = Bundle.main.resourceURL else { throw InstallerFailure("Application resources are missing.") }
            let config = try PackageConfig.load(resources.appendingPathComponent("PackageConfig.json"))
            core = InstallerCore(config: config, resources: resources)
            languages = config.languages
            let preferred = Locale.preferredLanguages.first ?? "en"
            selectedLocale = languages.first(where: { $0.code == preferred })?.code
                ?? languages.first(where: { $0.code == Locale(identifier: preferred).language.languageCode?.identifier })?.code
                ?? "en"
            installation = core?.detectInstallation()
            chooseLanguage()
        } catch { fail(error.localizedDescription) }
    }

    func chooseLanguage() {
        guard let core, let installation else {
            return fail("Helltaker was not found. Choose its Steam folder or helltaker_osx.app.")
        }
        do {
            if let active = try core.activeLocale(in: installation) { selectedLocale = active }
            phase = .choosing
            message = "Install all 30 languages and choose the active language.\nYour original files are backed up; changes apply at the next game start."
        } catch { fail(error.localizedDescription) }
    }

    func install() async {
        guard phase == .choosing, let core, let installation else { return }
        phase = .installing
        message = "Verifying and installing all language packs…"
        let locale = selectedLocale
        do {
            try await Task.detached(priority: .userInitiated) {
                try core.install(locale: locale, into: installation)
            }.value
            phase = .ready
            let name = languages.first(where: { $0.code == locale })?.nativeName ?? "English (original)"
            message = "All 30 language packs installed.\nActive language: \(name)."
        } catch { fail(error.localizedDescription) }
    }

    func chooseGameFolder() {
        let panel = NSOpenPanel()
        panel.title = "Choose Helltaker"
        panel.message = "Choose the Helltaker Steam folder or helltaker_osx.app (build 6791993)."
        panel.prompt = "Choose"
        panel.canChooseDirectories = true
        panel.canChooseFiles = true
        panel.treatsFilePackagesAsDirectories = false
        panel.allowsMultipleSelection = false
        guard panel.runModal() == .OK, let url = panel.url else { return }
        guard let found = core?.resolveInstallation(url) else { return fail("Helltaker was not found in this folder.") }
        installation = found
        chooseLanguage()
    }

    func retry() {
        if core == nil { started = false; start() } else { chooseLanguage() }
    }

    func launchGame() {
        guard phase == .ready, let appID = core?.config.steamAppID,
              let url = URL(string: "steam://rungameid/\(appID)"), NSWorkspace.shared.open(url) else {
            return fail("Steam could not be opened. Launch Helltaker from your Steam library.")
        }
        message = "Launching Helltaker…"
    }

    private func fail(_ text: String) { phase = .failed; message = text }
}
