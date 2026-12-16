import SwiftUI

final class AppDelegate: NSObject, NSApplicationDelegate {
    /// Einfenster-App: Schließen des Fensters beendet die App.
    func applicationShouldTerminateAfterLastWindowClosed(_ sender: NSApplication) -> Bool { true }
}

@main
struct StilleApp: App {
    @NSApplicationDelegateAdaptor(AppDelegate.self) private var appDelegate
    @StateObject private var model = SessionModel()
    @AppStorage(Keys.theme) private var theme = AppTheme.system.rawValue

    var body: some Scene {
        Window("Stille", id: "main") {
            ContentView()
                .environmentObject(model)
                .frame(minWidth: 380, idealWidth: 440, minHeight: 620, idealHeight: 720)
                .onAppear { applyTheme() }
                .onChange(of: theme) { applyTheme() }
        }
        .windowStyle(.hiddenTitleBar)
        .defaultSize(width: 440, height: 720)
        .windowResizability(.contentMinSize)
        .commands {
            CommandGroup(replacing: .newItem) {}
        }

        Settings {
            SettingsView()
        }

        // Restzeit in der Menüleiste, solange eine Sitzung läuft
        MenuBarExtra(isInserted: Binding(get: { model.isRunning }, set: { _ in })) {
            Text(model.phaseName)
            Button("Meditation beenden") { model.stop() }
        } label: {
            Text(model.menuBarTitle).monospacedDigit()
        }
    }

    private func applyTheme() {
        (AppTheme(rawValue: theme) ?? .system).apply()
    }
}
