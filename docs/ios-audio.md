# iOS: Ton bleibt aus – Fehler, Ursache, Korrektur

Stand: 17.12.2026 · Betrifft: PWA (`index.html`) · Auf dem iPhone bestätigt am 17.12.2026

## 1. Fehlerbild

| Situation | Beobachtung |
|---|---|
| Apple Music spielt, danach Wechsel in die App, „Beginnen“ | kein Ton (Musik, WhatsApp usw. funktionieren) |
| App ca. 2 Min. ungenutzt im Vordergrund, dann „Beginnen“ | kein Ton, keine Fehlermeldung |
| App im App-Umschalter schließen und neu öffnen | Ton wieder da |

Der Timer lief normal weiter (Audio-Uhr lief, `AudioContext.state === "running"`), es war nur nichts zu hören.

## 2. Ursachen

1. **Unterbrechung durch andere Apps:** Übernimmt eine andere App die Audiositzung (Apple Music,
   Anruf, Siri), bleibt der `AudioContext` der Web-App danach oft stumm, obwohl er „running“ meldet.
   `resume()` allein hilft nicht.
2. **Leerlauf von ca. 2 Minuten:** WebKit/iOS deaktiviert die Tonausgabe einer Seite, die längere
   Zeit keinen Ton erzeugt. Diese Sperre gilt für das ganze Dokument: Auch ein neu angelegter
   `AudioContext` bleibt stumm. Erst ein Neustart der App (neuer Web-Prozess) hebt sie auf.

## 3. Korrektur in der PWA (Schichten, alle aktiv)

| # | Maßnahme | Code (`index.html`) | Wirkt gegen |
|---|---|---|---|
| 1 | **Unhörbares Grundrauschen** (~ −90 dB, 2-s-Schleife), solange die App sichtbar ist. iOS sieht die Seite dadurch nie als „still“. | `Sound.keepAlive()` / `stopKeepAlive()` | Ursache 2 (der entscheidende Schritt) |
| 2 | **Frischer AudioContext bei jedem Start** im Fingertipp; der alte wird nach 1,5 s geschlossen. Puffer (Gong, Meer, Stimmen, Musik) werden weiterverwendet. | `Sound.ensure(true)` in `start()` | Ursache 1 |
| 3 | **Audiositzung neu anmelden:** `navigator.audioSession.type = "playback"` (bei Bedarf über `"auto"`), stilles `<audio>`-WAV abspielen, 1-Sample-Puffer im Kontext abspielen. | `Sound.wakeSession()`, Ende von `ensure()` | Ursache 1, Stummschalter |
| 4 | **Hintergrund:** außerhalb einer Sitzung `ctx.suspend()` und `Sound.stale = true`; beim Zurückkommen `resume()` versuchen. | `visibilitychange`-Handler | Akku, sauberer Neustart |
| 5 | **Jeder Fingertipp** außerhalb einer Sitzung belebt den Ton wieder (neuer Kontext, falls `stale`, nicht „running“ oder ohne Grundrauschen). | `pointerdown`-Handler (capture) | Rückkehr aus dem Hintergrund |
| 6 | **Selbstprüfung** 1,5 s nach dem Start: steht die Audio-Uhr, wird die Sitzung zurückgesetzt und „Der Ton ließ sich nicht starten. Bitte noch einmal tippen.“ angezeigt. | `Sound.check()` am Ende von `start()` | Restfälle (eine stumme, aber laufende Uhr erkennt sie nicht) |

Nebenwirkung: Der erste Fingertipp in der App beendet laufende Musik anderer Apps (Kategorie
„playback“ ist nicht mischbar). Nur das Öffnen der App ohne Tippen unterbricht nichts.

Nicht entfernen, ohne auf einem echten iPhone zu testen (Apple Music → App; 3–5 Min. Leerlauf → Start).
Der Service-Worker-Cache (`CACHE` in `sw.js`) muss bei jeder Änderung hochgezählt werden.

### Nachtrag 18.12.2026: Knistern
Nutzer meldete helles Knistern bei Stimmen und Klangschalen (nach der Änderung auf dem iPhone verschwunden). Digital übersteuert nichts (Spitzen gemessen,
Summe aller Klänge < 0,7). Vermutete Ursache: das stille `<audio>`-WAV lief fest mit 44,1 kHz, der Kontext
meist mit 48 kHz, und bei jedem Start liefen 1,5 s lang zwei Kontexte parallel – beides kann iOS zum
Umschalten/Umrechnen der Abtastrate bringen. Änderung: WAV in der Abtastrate des Kontexts, nur abspielen,
wenn der Kontext neu ist oder nicht läuft (`wakeSession(rate)`), Audiositzungs-Typ separat (`sessionType()`),
alten Kontext sofort schließen. Native App: eine Abtastrate durchgängig (`AVAudioSession.preferredSampleRate`
setzen, Puffer in der Hardware-Rate rendern), nie zwei Engines gleichzeitig.

## 4. Vorgaben für eine spätere native iOS-App

### 4.1 Native App (Swift, AVAudioEngine – wie `macos/`)
Das Web-Problem entfällt, die zugrunde liegenden Ereignisse muss die App aber selbst behandeln:

| Thema | Vorgabe |
|---|---|
| Audiositzung | `AVAudioSession.sharedInstance().setCategory(.playback, mode: .default)` und `setActive(true)` **vor** `engine.start()`. Ob `.mixWithOthers` gewünscht ist (Musik anderer Apps läuft weiter), bewusst entscheiden; heute: nicht mischen. |
| Unterbrechungen | `AVAudioSession.interruptionNotification` beobachten. Bei `.ended`: Sitzung wieder aktivieren, `engine.start()` erneut aufrufen; bei laufender Meditation die Sample-Uhr fortsetzen bzw. neu planen. |
| Konfigurationswechsel | `.AVAudioEngineConfigurationChange` (Kopfhörer, Bluetooth, AirPods) → Engine neu verbinden und starten. Die macOS-App macht das bereits (`SoundEngine.swift`). |
| Mediendienste-Neustart | `AVAudioSession.mediaServicesWereResetNotification` → Engine und Knoten komplett neu aufbauen. |
| Hintergrund | `UIBackgroundModes` = `audio` in der Info.plist, damit eine Meditation bei gesperrtem Bildschirm weiterläuft. Außerhalb einer Sitzung Sitzung deaktivieren (`setActive(false, options: .notifyOthersOnDeactivation)`), damit Apple Music weiterspielen kann. |
| Stummschalter | Mit `.playback` ist der Ton unabhängig vom Stummschalter – gewollt. |
| Kein Grundrauschen nötig | Der Keep-Alive-Trick (Schicht 1) ist nur ein Web-Workaround und gehört **nicht** in eine native App. |

### 4.2 Hülle um die Web-App (WKWebView, z. B. Capacitor)
Hier gilt dasselbe WebKit-Verhalten wie in der PWA:
- Alle Schichten aus Abschnitt 3 beibehalten.
- Nativ zusätzlich `AVAudioSession` auf `.playback` setzen und aktivieren, `UIBackgroundModes` = `audio`.
- WKWebView-Konfiguration: `allowsInlineMediaPlayback = true`, `mediaTypesRequiringUserActionForPlayback = []`.
- Unterbrechungen nativ beobachten und danach an die Seite melden (z. B. JS-Aufruf, der `Sound.stale = true` setzt).

## Quellen
- [Apple: AVAudioSession](https://developer.apple.com/documentation/avfaudio/avaudiosession)
- [Apple: Handling audio interruptions](https://developer.apple.com/documentation/avfaudio/handling-audio-interruptions)
- [Apple: AVAudioEngine](https://developer.apple.com/documentation/avfaudio/avaudioengine)
- [W3C: Audio Session API (`navigator.audioSession`)](https://w3c.github.io/audio-session/)
- [MDN: AudioContext.state](https://developer.mozilla.org/en-US/docs/Web/API/BaseAudioContext/state)
