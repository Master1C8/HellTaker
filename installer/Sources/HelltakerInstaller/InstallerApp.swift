// Adapted from StardewTranslationInstaller InstallerApp.swift at 84441ee086e56aee619cbd52257e6584b1d68be2.
import SwiftUI

@main
struct HelltakerInstallerApp: App {
    @StateObject private var state = AppState()

    var body: some Scene {
        WindowGroup("Helltaker Languages") {
            ContentView(state: state)
                .frame(width: 480, height: 500)
        }
        .windowResizability(.contentSize)
    }
}

struct ContentView: View {
    @ObservedObject var state: AppState

    var body: some View {
        VStack(spacing: 20) {
            Image(systemName: iconName)
                .font(.system(size: 58, weight: .semibold))
                .foregroundStyle(state.phase == .ready ? .green : .accentColor)
                .symbolEffect(.pulse, isActive: state.phase == .installing)
            Text(state.phaseTitle)
                .font(.system(size: 26, weight: .bold, design: .rounded))
                .multilineTextAlignment(.center)
            ScrollView {
                Text(state.message)
                    .foregroundStyle(state.phase == .failed ? Color.red : Color.secondary)
                    .multilineTextAlignment(.center)
                    .textSelection(.enabled)
                    .frame(maxWidth: .infinity)
            }
            .frame(height: 75)
            if state.phase == .choosing {
                Picker("Language", selection: $state.selectedLocale) {
                    Text("English (original)").tag("en")
                    ForEach(state.languages, id: \.code) { pack in
                        Text(pack.nativeName).tag(pack.code)
                    }
                }
                .frame(width: 350)
            } else if state.phase == .preparing || state.phase == .installing {
                ProgressView().progressViewStyle(.linear).frame(width: 300)
            }
            Spacer(minLength: 0)
            controls
            Text("Draft translations · Final in-game validation pending")
                .font(.caption).foregroundStyle(.secondary)
        }
        .padding(28)
        .task { state.start() }
    }

    @ViewBuilder private var controls: some View {
        switch state.phase {
        case .choosing:
            HStack {
                Button("Choose game…", action: state.chooseGameFolder)
                Button("Install languages") { Task { await state.install() } }
                    .buttonStyle(.borderedProminent).keyboardShortcut(.defaultAction)
            }
        case .ready:
            HStack {
                Button("Change language", action: state.chooseLanguage)
                Button("Launch game", action: state.launchGame)
                    .buttonStyle(.borderedProminent).keyboardShortcut(.defaultAction)
            }
        case .failed:
            HStack {
                Button("Choose game…", action: state.chooseGameFolder)
                Button("Retry", action: state.retry)
                    .buttonStyle(.borderedProminent).keyboardShortcut(.defaultAction)
            }
        case .preparing, .installing:
            Text("Please wait…").font(.caption).foregroundStyle(.tertiary)
        }
    }

    private var iconName: String {
        switch state.phase {
        case .preparing, .installing: "arrow.down.circle.fill"
        case .choosing: "globe"
        case .ready: "checkmark.circle.fill"
        case .failed: "exclamationmark.triangle.fill"
        }
    }
}
