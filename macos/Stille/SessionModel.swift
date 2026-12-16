import AppKit
import IOKit.pwr_mgt
import SwiftUI

/// Hält den Bildschirm während einer Sitzung wach (IOPMAssertion).
final class DisplayWakeLock {
    private var assertion: IOPMAssertionID = 0
    private var held = false

    func acquire() {
        guard !held else { return }
        held = IOPMAssertionCreateWithName(
            kIOPMAssertionTypePreventUserIdleDisplaySleep as CFString,
            IOPMAssertionLevel(kIOPMAssertionLevelOn),
            "Stille: Meditation läuft" as CFString,
            &assertion) == kIOReturnSuccess
    }

    func release() {
        guard held else { return }
        IOPMAssertionRelease(assertion)
        held = false
    }
}

/// Ablauf einer Sitzung: Ankommen → Gong → Meditation → Ausklang → Gong.
@MainActor
final class SessionModel: ObservableObject {
    enum Phase: Int { case arrive, meditate, ending }

    struct Ripple: Identifiable {
        let id = UUID()
        let sage: Bool
    }

    @Published private(set) var times: SessionTimes?
    @Published private(set) var now: Double = 0
    @Published private(set) var finished = false
    @Published private(set) var hint = ""
    @Published private(set) var ripples: [Ripple] = []
    @Published private(set) var gongCount = 0

    private(set) var minutes = 20
    private var timer: Timer?
    private var gong1Seen = false
    private var swellSeen = false
    private var hintToken = 0
    private var activity: NSObjectProtocol?
    private let sound = SoundEngine.shared
    private let wakeLock = DisplayWakeLock()

    var isRunning: Bool { times != nil }

    var phase: Phase? {
        guard let t = times else { return nil }
        if now < t.gong1 { return .arrive }
        if now < t.swell { return .meditate }
        return .ending
    }

    var phaseName: String {
        switch phase {
        case .arrive: return "Ankommen"
        case .meditate: return "Meditation"
        case .ending: return "Ausklang"
        case nil: return ""
        }
    }

    /// Restzeit der aktuellen Phase (Ankommen) bzw. der Meditation.
    var remaining: Double {
        guard let t = times else { return 0 }
        return now < t.gong1 ? t.gong1 - now : t.end - now
    }

    var progress: Double {
        guard let t = times else { return 0 }
        return min(1, max(0, (now - t.t0) / (t.end - t.t0)))
    }

    var menuBarTitle: String { isRunning ? formatTime(remaining) : "" }

    // MARK: Steuerung

    func toggle(minutes: Int, bowl: String, gongVolume: Double, oceanVolume: Double) {
        if isRunning {
            stop()
        } else {
            start(minutes: minutes, bowl: bowl, gongVolume: gongVolume, oceanVolume: oceanVolume)
        }
    }

    func start(minutes: Int, bowl: String, gongVolume: Double, oceanVolume: Double) {
        sound.cancelSession()          // ausklingendes Rauschen der letzten Sitzung beenden
        self.minutes = minutes
        finished = false
        gong1Seen = false
        swellSeen = false
        times = sound.scheduleSession(arrive: arriveSeconds, meditate: Double(minutes) * 60,
                                      bowl: bowl, gongVolume: gongVolume, oceanVolume: oceanVolume)
        now = sound.currentTime
        showHint("Komm zur Ruhe. Nach einer Minute ertönt der Gong.", for: 8)

        let timer = Timer(timeInterval: 0.1, repeats: true) { [weak self] _ in
            MainActor.assumeIsolated { self?.tick() }
        }
        RunLoop.main.add(timer, forMode: .common)
        self.timer = timer

        wakeLock.acquire()
        activity = ProcessInfo.processInfo.beginActivity(
            options: [.userInitiated, .idleSystemSleepDisabled], reason: "Meditation läuft")
    }

    func stop() {
        sound.cancelSession()
        endSession()
        showHint("Meditation beendet.", for: 4)
    }

    /// Nach einer beendeten Sitzung wieder den Ausgangszustand zeigen.
    func resetFinished() {
        guard finished else { return }
        finished = false
        hint = ""
    }

    // MARK: Intern

    private func tick() {
        guard let t = times else { return }
        now = sound.currentTime
        if !gong1Seen && now >= t.gong1 {
            gong1Seen = true
            gong(sage: false)
            showHint("Gong – die Meditation beginnt.", for: 6)
        }
        if !swellSeen && now >= t.swell {
            swellSeen = true
            showHint("Das Meer kündigt das Ende an.")
        }
        if now >= t.end { finish() }
    }

    private func finish() {
        // Der Gong ist erklungen, das Rauschen klingt auf der Audio-Uhr von selbst aus.
        gong(sage: true)
        endSession()
        finished = true
        showHint("\(minutes) Minuten in Stille.")
    }

    private func endSession() {
        timer?.invalidate()
        timer = nil
        times = nil
        wakeLock.release()
        if let activity { ProcessInfo.processInfo.endActivity(activity) }
        activity = nil
    }

    /// Sichtbares Pendant zum Gong: zwei Klangwellen und ein kurzes Leuchten.
    private func gong(sage: Bool) {
        gongCount += 1
        addRipple(sage: sage)
        Task { @MainActor [weak self] in
            try? await Task.sleep(for: .milliseconds(900))
            self?.addRipple(sage: sage)
        }
    }

    private func addRipple(sage: Bool) {
        let r = Ripple(sage: sage)
        ripples.append(r)
        Task { @MainActor [weak self] in
            try? await Task.sleep(for: .seconds(6))
            self?.ripples.removeAll { $0.id == r.id }
        }
    }

    private func showHint(_ text: String, for seconds: Double? = nil) {
        hintToken += 1
        let token = hintToken
        hint = text
        guard let seconds else { return }
        Task { @MainActor [weak self] in
            try? await Task.sleep(for: .seconds(seconds))
            if let self, self.hintToken == token { self.hint = "" }
        }
    }
}
