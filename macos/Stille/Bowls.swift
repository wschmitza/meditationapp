import Foundation

/// Ein Teilton: Verhältnis zur Grundfrequenz, Amplitude, Abklingzeit (s), Schwebung (Hz).
struct Partial {
    let ratio: Double
    let amp: Double
    let tau: Double
    let beat: Double

    init(_ ratio: Double, _ amp: Double, _ tau: Double, _ beat: Double) {
        self.ratio = ratio
        self.amp = amp
        self.tau = tau
        self.beat = beat
    }
}

struct BowlSpec: Identifiable {
    let id: String
    let name: String
    let subtitle: String
    let f0: Double
    let duration: Double
    let strike: Double
    let attack: Double
    let partials: [Partial]
}

/// Dieselben fünf Schalen wie in der PWA (`BOWLS` in index.html).
let bowls: [BowlSpec] = [
    BowlSpec(id: "tibet", name: "Tibetische Schale", subtitle: "Warm und tief, langer Nachklang",
             f0: 136.1, duration: 26, strike: 0.10, attack: 0.004,
             partials: [Partial(1, 1, 15, 0.55), Partial(2.76, 0.55, 9, 1.1), Partial(5.40, 0.28, 5.5, 1.8),
                        Partial(8.93, 0.13, 3.2, 2.4), Partial(13.34, 0.06, 2, 3.1)]),
    BowlSpec(id: "himalaya", name: "Himalaya-Schale", subtitle: "Klar, mittlere Tonlage",
             f0: 220, duration: 22, strike: 0.09, attack: 0.003,
             partials: [Partial(1, 1, 12, 0.8), Partial(2.71, 0.5, 7.5, 1.4), Partial(5.15, 0.24, 4.2, 2.1),
                        Partial(8.40, 0.1, 2.5, 2.9)]),
    BowlSpec(id: "zen", name: "Große Zen-Schale", subtitle: "Sehr tief, getragen",
             f0: 98, duration: 30, strike: 0.12, attack: 0.006,
             partials: [Partial(1, 1, 18, 0.4), Partial(2.65, 0.6, 11, 0.9), Partial(5.02, 0.3, 6.5, 1.5),
                        Partial(8.10, 0.12, 3.5, 2.2), Partial(12.1, 0.05, 2, 2.8)]),
    BowlSpec(id: "crystal", name: "Kristallschale", subtitle: "Rein, fast ohne Obertöne",
             f0: 261.6, duration: 28, strike: 0.02, attack: 0.09,
             partials: [Partial(1, 1, 20, 0.3), Partial(2.0, 0.07, 9, 0.6), Partial(3.0, 0.03, 5, 0.9)]),
    BowlSpec(id: "rin", name: "Japanische Rin", subtitle: "Hell und glockenähnlich",
             f0: 587.3, duration: 18, strike: 0.07, attack: 0.002,
             partials: [Partial(1, 1, 9, 1.6), Partial(2.82, 0.42, 4.5, 2.6), Partial(5.60, 0.16, 2.2, 3.4),
                        Partial(9.1, 0.05, 1.2, 4)]),
]

func bowlSpec(_ id: String) -> BowlSpec {
    bowls.first { $0.id == id } ?? bowls[0]
}

/// Wählbare Meditationsdauern in Minuten (wie in der PWA).
let durations = [3, 5, 10, 15, 20, 25, 30, 40, 45, 60, 75, 90]

/// Dauer der Ankommensphase in Sekunden.
let arriveSeconds = 60.0

/// Schlüssel für `@AppStorage`.
enum Keys {
    static let minutes = "minutes"
    static let bowl = "bowl"
    static let gongVolume = "gongVolume"
    static let oceanVolume = "oceanVolume"
    static let theme = "theme"
}

/// Zeitformat wie in der PWA: m:ss bzw. h:mm:ss.
func formatTime(_ seconds: Double) -> String {
    let sec = max(0, Int(seconds.rounded(.up)))
    let h = sec / 3600, m = (sec % 3600) / 60, s = sec % 60
    return h > 0 ? String(format: "%d:%02d:%02d", h, m, s) : String(format: "%d:%02d", m, s)
}
