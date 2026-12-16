# Stille für macOS

Native SwiftUI-App, gleiche Oberfläche, Farben und Klänge wie die PWA im Hauptordner.

## Öffnen und starten
1. `macos/Stille.xcodeproj` in Xcode öffnen.
2. Schema **Stille**, Ziel **My Mac** → **⌘R**.

Signiert wird lokal („Sign to Run Locally“), ein Apple-Entwicklerkonto ist nicht nötig.
Wer die App weitergeben will, wählt unter *Signing & Capabilities* ein eigenes Team.

Aus dem Terminal:

```bash
xcodebuild -project macos/Stille.xcodeproj -scheme Stille -configuration Release build
```

## Bedienung
- Klick auf die Schale oder **Leertaste**: Meditation beginnen bzw. beenden
- **← / →**: Dauer ändern (3–90 Min.)
- **⌘,**: Einstellungen (Darstellung, Klangschale mit Probehören, Lautstärken)
- Während einer Sitzung zeigt die Menüleiste die Restzeit; der Bildschirm bleibt an.

## Aufbau
| Datei | Inhalt |
| --- | --- |
| `Stille/StilleApp.swift` | App, Fenster, Einstellungen, Menüleisten-Anzeige |
| `Stille/ContentView.swift` | Hauptscreen: Schale, Fortschrittsring, Stepper, Ablauf |
| `Stille/SettingsView.swift` | Einstellungen |
| `Stille/SessionModel.swift` | Ablauf der Sitzung, Display wach halten (IOPMAssertion) |
| `Stille/SoundEngine.swift` | AVAudioEngine mit eigener Audio-Uhr, sampelgenaue Planung |
| `Stille/Synth.swift` | Klangsynthese, Port von `renderBowl()` / `renderOcean()` |
| `Stille/Bowls.swift` | Die fünf Klangschalen, Dauern, Einstellungs-Schlüssel |
| `Stille/Theme.swift` | Farbpalette hell/dunkel, Hintergrund |

Mindestens macOS 14 (Sonoma).
