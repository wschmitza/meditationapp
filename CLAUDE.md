# Projekt „Stille“ – Meditations-Timer

## Stand (Dezember 2026)
- Fertige PWA in `index.html` (alles inline: CSS + JS), `sw.js`, `manifest.webmanifest`, `icons/`.
- Live über GitHub Pages: https://wschmitza.github.io/meditationapp/
- Vom Nutzer auf dem iPhone getestet und abgenommen.

## Funktion
- Großer runder Button („Beginnen“ / „Tippen für Pause“ / „Weiter“), Fortschrittsring.
- Pause (Dezember 2026 auf Wunsch, ausdrücklich ohne zusätzlichen Schalter): Tippen auf die Schale = `pause()`, nochmal = `resume()`;
  `#endBtn` „Meditation beenden“ ist nur in der Pause sichtbar. Ton: Pause = `Sound.cancel()`, Fortsetzen = frischer Kontext und
  komplette Neuplanung mit `cfg.skip` (Sitzungsbeginn liegt in der Vergangenheit). Deshalb in `schedule*()` NIE direkt
  `src.start()` oder Param-Rampen verwenden, sondern `Sound.play()` / `Sound.line()`. Geführt: zurück an den Satzanfang.
  `live()` = Sitzung läuft wirklich; in der Pause gilt alles wie außerhalb einer Sitzung (Ton beleben, kein Wake Lock).
  Einstellungen in der Pause (30.12.2026 auf Wunsch): `.is-paused` blendet den Knopf „Einstellungen“ ein („Geführt“ bleibt verborgen),
  Hinweis `#pauseNote` im Sheet. Beim Fortsetzen übernimmt `applySettings()` die aktuellen Einstellungen in `session.cfg`
  (Lautstärken, Klangschale, Musik an/aus + Stück, Klangkulisse, Stimme); Nachzuladendes holt `refreshPaused()` schon beim
  Schließen des Sheets (Promise-Kette), `resume()` wartet darauf (Ton vorher im Fingertipp freigegeben, wie `start()`).
  Andere Stimme: `mapPlanPos()` setzt am selben Satz an (Pausen je Stimme ggf. per `ps` gekürzt); fehlt die Stimme, bleibt Lana (`voiceFor`).
  Dauer und Meditation sind in der Pause nicht änderbar. Hörproben stören nicht: in der Pause ist `Sound.session` leer.
- Abdunkeln ab 10 Min. Meditation (`DIM_FROM`, `session.dim`, `Veil`): 30 s nach dem Gong bzw. nach dem Fortsetzen, Tippen hellt 8 s auf,
  zum Schlussgong wieder hell (Schlaf: bleibt dunkel). Statusleiste dabei schwarz (`statusColor()`).
  Schalter „Bildschirm abdunkeln“ unter Darstellung (30.12.2026 auf Wunsch, `settings.dim`, Standard an, `#dimToggle`):
  aus = nie abdunkeln, auch nicht beim Einschlafen. `session.dimable` (lang genug/Schlaf) × `settings.dim` = `session.dim`;
  in der Pause geändert, übernimmt `applySettings()` den Wert beim Fortsetzen.
- Ablauf: 20 s „Ankommen“ (`ARRIVE`, 19.12.2026 nach Fremdfeedback von 60 s verkürzt; macOS-App noch 60 s) → Gong → Meditation (Stepper: 1–15 Min. minutenweise, dann 20/25/30/40/45/60/75/90)
  → letzte Minute (bei < 3 Min. ein Drittel der Zeit) schwillt Meeresrauschen an (kubische Kurve) → Gong → Rauschen klingt in ca. 20 s aus.
- Navigation (Dezember 2026 auf Wunsch der Freundin des Nutzers, für die die App gedacht ist): unten nur zwei plane Knöpfe
  Geführt/Einstellungen (`nav.tabbar`, Symbol + Beschriftung direkt auf dem Hintergrund, KEINE Glas-Kapsel), mit Haptik
  (`Haptics.attach(…, defer)`: Fenster öffnet erst nach dem Tick). Verlauf ist eine Zeile in den Einstellungen („Rückblick“)
  und öffnet sich darüber. Oben nur der Titel. Geführte Meditationen öffnen
  als ganze Seite von rechts (`dialog.sheet.page`, „‹ Zurück“, nach rechts wischen schließt, `enablePage()`,
  Hauptseite rückt per `.app.behind` leicht nach links; Wischen per rAF, `.swiping` schaltet Unschärfe ab,
  Restweg mit Fingertempo 170–380 ms). Einstellungen und Verlauf bleiben Sheets von unten.
- Geführte Meditationen (Blatt-Knopf in der unteren Leiste, Seite `#guided`): 10 Meditationen (7.: Chakra-Reise; seit 30.12.2026 Berg, Achtsamkeit, Meer, s. u.) in der Reihenfolge
  „Ankommen im Atem“ (Pusteblume), „Kurze Pause“ (`pause`, 5 Min., Steinturm), „Reise durch den Körper“ (sitzende Buddha-Figur zwischen Farnwedeln, 23.12.2026),
  „Güte und Mitgefühl“ (`metta`, 15 Min., Lotus), „Dankbarkeit“ (`dank`, 15 Min., aufgehende Sonne, 30.12.2026), „Sanft in den Schlaf“ (Lavendel + Mondsichel); Linien-Motive aus `tools/motifs.py`,
  als `MOTIF` in index.html) × 4 ElevenLabs-Stimmen (Elias, Thomas, Lana, Kathy).
  AUSNAHME Dankbarkeit und Chakra-Reise: nur Lana und Elias (Elias am 30.12.2026 auf Wunsch der Freundin nachgereicht, vorher nur Lana).
  `voiceFor(med)` löst die gewählte Stimme auf; fehlt sie (Thomas, Kathy), spricht Lana. Karte zeigt dann „· mit Lana statt Thomas“
  (`voiceHint()` in `medMeta()`), Leiste/Verlauf nennen Lana, `#voiceNote` erklärt es. Nur ein Eintrag in `sprites` = feste Stimme
  (`fixedVoice`, Karte „· mit …“). Gleiche Dauer bei langsamerer Stimme: Sprite-Feld `ps` kürzt den Teil jeder Pause über 4 s
  (`pauseFor`, `G_FLOOR`); Elias: Dankbarkeit `ps` 0,9423, Chakra 0,6893 (Elias spricht ca. 20 % länger), beide genau wie Lana 15,0/25,2 Min. Auswahl in
  `settings.guided` (null = Timer) und `settings.voice`; Hauptscreen zeigt dann statt Stepper eine Leiste
  (`#guidedPill`, × = zurück zum Timer). Stimme hat eigenen Lautstärkeregler (`voiceVol`).
  Audio: je Meditation+Stimme eine MP3 (`audio/<med>-<stimme>.mp3`, nur Sprache, Fragmente durch 1 s
  Stille getrennt) + Zeitmarken in `GUIDED` (index.html). `guidedPlan()` setzt Pausen (Skript-JSON),
  1,8-s-Atempausen, Gong bei 1 s, Sprache ab 8 s, KEIN Meeresrauschen (18.12.2026 auf Wunsch, außer Schlaf),
  Schlussgong 4 s nach dem letzten Abschnitt; `Sound.scheduleGuided()` plant alles auf der Audio-Uhr.
  Hörproben: `audio/voices/<stimme>.mp3`. Service Worker cacht `audio/` in „stille-audio-v3“ (bleibt
  über Updates). Neu erzeugen: `tools/build_guided.py` mit Skripten in `tools/guided/`
  (ElevenLabs Multilingual v2, Tempo 0,9, Stabilität 0,6; Schlüssel liegt als Netzwerk-Secret in der
  Cloud-Umgebung). Nutzer hat ElevenLabs-Starter (40.000 Credits/Monat). KI-Kennzeichnung im Sheet.
  Einschlafmeditation (`"schlaf": true` im Skript → `sleep` im Manifest, Tempo 0,86): kein Schlussgong,
  Meeresrauschen (45 %) blendet ca. 3 Min. vor Ende über 45 s ein, füllt die
  lange Schlusspause und verebbt bis 15 s nach dem Ende; `Veil` legt nach 20 s ein fast schwarzes Overlay über alles
  (Tippen hellt 8 s auf), bleibt nach dem Ende dunkel bis zur Auto-Sperre.
  Hintergrundmusik (ElevenLabs Music, je Meditation eigenes Stück, `audio/music/<med>.mp3`): nahtlose
  135-s-Schleife mit 1 s Polster vorn/hinten (`tools/make_music_loop.py`, Quellen: 3-Min.-Stücke,
  Mittelteil 15–160 s, 10 s Überblendung); App spielt `loopStart = pad`, `loopEnd = pad + loop` (`MUSIC`).
  Schalter in den Einstellungen (`settings.music`, Standard an), Regler „Hintergrundmusik“ (`musicVol`, 50 %,
  Pegel = 0,5 × vol()). Einsatz erst nach dem Gong: `tIn = Gong + Schalendauer + 1 s` (19.12.2026: Gong ganz verklungen, vorher 0,7 × + 2 s überlappte), 12 s
  Einblenden; normal ab Schlussabschnitt bis kurz vor dem Schlussgong ausblenden, Schlaf: verebbt mit Rauschen.
  Zweitstück wählbar (18.12.2026 auf Wunsch): „Restful Resonance“ (vom Nutzer geliefert, ElevenLabs, 4 Min.,
  Schleife 36–206 s → 160 s, `audio/music/resonance.mp3`, `MUSIC_ALT`), Auswahl unter dem Musik-Schalter in den Einstellungen
  (`#trackList`, `settings.musicTrack` "own"|"resonance"|"goldruhe"|"om", Antippen = Probehören); `musicFor(medId)` löst auf.
  „108 OM Chant“ (`MUSIC_ALT.om` = `MUSIC.chakra`, gestreamt) seit 30.12.2026 für alle wählbar.
  Anzeigenamen seit 31.12.2026 (Nutzerwunsch, Namen wie Morgenlicht/Geborgen): `resonance` = „Wolkenruhe“, `om` = „Urklang“
  (nur `#trackList` und `TRACK_SHORT`; IDs und gespeicherte Einstellungen unverändert, Originaltitel in Kommentaren/Doku).
  Musik auch im stillen Timer (19.12.2026 auf Wunsch): gleicher Schalter (`settings.music`), Stück = Zweitstück falls gewählt, sonst Atem-Musik (`musicFor(null)`);
  `Sound.timerMusic()`: Einsatz wie bei geführten, tritt ab Anschwellen des Meeresrauschens über ≤ 30 s zurück.
  Hinweis im Timer (19.12.2026 auf Wunsch): Kapsel `#musicChip` unter dem Stepper („♪ Mit Hintergrundmusik“ /
  „Ohne Musik“), Antippen schaltet um; „Ohne Anleitung“ auf der Seite Geführt zeigt Musik im Untertitel
  (`#medNoneSub`). Alle Musik-Anzeigen über `syncMusicUI()`.
  Seit 30.12.2026 (Nutzerfrage „kann man die Musik abstellen?“) steht die Kapsel auch bei gewählter geführter Meditation
  sichtbar unter der Leiste `#guidedPill`: ein Tipp schaltet die Musik für Timer und geführte Sitzungen ab/an.
  VORGABE für alle künftigen Meditationen: Sprache und Musik immer als getrennte Dateien (nie zusammenmischen),
  Musik individuell einstellbar (Regler, Stückwahl) oder ganz abschaltbar.
  Rückmeldung 30.12.2026: Musik „Dankbarkeit“ etwas eintönig → am selben Tag neues, abwechslungsreicheres Stück (s. u.).
  LANGE MUSIK (30.12.2026, Nutzerwunsch: Wiederholung frühestens nach 5 Min., auch für Meditationen > 30 Min.):
  `MUSIC[..].stream = true` → nicht dekodiert (7 Min. Stereo wären ~160 MB RAM), sondern als Blob geladen
  (`Guided.music()` gibt `{stream, blob, url}` zurück) und aus zwei <audio>-Elementen über `createMediaElementSource`
  gespielt (`Sound.streamMusic`): Datei = Schleife (`loop`) + `xfade` s Fortsetzung; am Schleifenende setzt das zweite
  Element am Anfang ein, gleiche Leistung über `xfade` s. iOS gibt Elemente nur im Fingertipp frei: `ensure()` →
  `unlockMusic()` hält zwei freigegebene Elemente im Pool (`musicPool`). Spielt ein Element nicht (play() abgelehnt),
  wird doch dekodiert und auf der Audio-Uhr verkettet (`chainMusic`). Datei bauen: `tools/make_music_stream.py`
  (EINE Kodierung, 96 kbit/s). Erstes Stück: Dankbarkeit `audio/music/dank-lang.mp3` (ElevenLabs Music v2.5, 7 Min.,
  A-Dur, 3.149 Credits mit MCP-Rabatt; Ausschnitt 5–412 s → Schleife 397 s = 6:37, 4,9 MB; Rohstück
  `tools/originals/musik/dank-lang.mp3`, 192 kbit/s). Das frühere Dankbarkeits-Stück bleibt auf Wunsch als drittes
  wählbares Stück „Goldene Ruhe“ (`MUSIC_ALT.goldruhe`, `audio/music/dank.mp3`). Neue lange Stücke: neue Dateinamen
  verwenden (Audio-Cache ist unveränderlich). Musik-MP3s der kurzen Schleifen sind 112 kbit/s.
  Kosten laut MCP-Schätzung (estimate_only) etwa doppelt so hoch wie die tatsächliche Abbuchung (7 Min.: 5.775 geschätzt, 3.149 abgebucht).
  Klangkulisse (19.12.2026 auf Wunsch, „Einfachheit ist oberste Regel“): Auswahl Aus/Bach mit Vögeln/Sanfter Regen/
  Waldmorgen (`AMBIENCE`, `settings.ambience`, aufklappbar unter der Musik, `#ambList`) + Regler „Klangkulisse“
  (`ambienceVol`, 50 %, Pegel 0,6 × vol()). Unabhängig von der Musik kombinierbar. Dateien `audio/ambience/`:
  18-s-Schleifen (1 s Polster, `AMB_PAD`/`AMB_LOOP`, auf −24 dBFS RMS) und 3 Vogelrufe (Bach + Wald), erzeugt mit
  ElevenLabs Sound Effects v3 (40 Credits/s) über `tools/make_ambience.py`. `Sound.scheduleAmbience()`: zwei
  versetzte Schleifen (Tempo 1 / 0,985), damit der 18-s-Takt verschwimmt; Vogelrufe zufällig (Abstand, Pegel,
  Stereo, Tonhöhe) vorab auf der Audio-Uhr. Einsatz ab Sitzungsbeginn (auch beim Ankommen), 8 s Einblenden;
  Timer: tritt ab Anschwellen des Meeres über 30 s zurück; geführt: mit den Schlussworten aus, Schlaf: bis +15 s.
  Kapsel `#musicChip` zeigt „Musik · Wald“ bzw. „Ohne Musik · Regen“.
  Dazu (19.12.2026 auf Wunsch) Pink/Brown/White Noise in derselben Liste, Erklärung im Untertitel des Eintrags;
  in der App erzeugt (`renderNoise()`, 20 s Stereo, Ende in den Anfang überblendet, RMS −24/−23/−28 dBFS),
  keine Dateien; `Guided.ambience()` liefert `pad`/`loop` je Klang.
  LANGE NATURAUFNAHMEN (30.12.2026 auf Wunsch): „Nordseestrand“ (`strand`) und „Gewitterregen“ (`gewitter`) in derselben Liste,
  `AMBIENCE[..].stream = true` (loop/xfade wie lange Musik): `Guided.ambience()` lädt nur den Blob, `scheduleAmbience()` spielt
  über `Sound.streamMusic()` (zwei <audio>-Elemente, Überblendung gleicher Leistung), Hörprobe über `streamVoice()`. `musicPool`
  hält dafür VIER freigegebene Elemente (je zwei für lange Musik und lange Kulisse). Quellen von freesound.org, Originale NICHT im
  Repo (zu groß, 128 MB FLAC / 781 MB WAV), lagen beim Nutzer in `~/Cowork/Klang-Originale/`, notfalls neu laden:
  Strand = klankbeeld „CalmWaves SandBeach 04 LONG 130430_03“ (https://freesound.org/s/188475, CC BY 4.0, Nennung „klankbeeld“ +
  freesound.org gewünscht, nicht in Stock-Material/Rohdatei-Uploads). Autor markiert Störungen: Propellerflugzeug 5:40–8:10
  (auch per Tiefton-Detektor bestätigt), Hunde 10:47–13:29, 18:02–19:07, ab 22:35. Verwendet 0:15–5:30 + 14:05–16:05 →
  Schleife 421 s (7:01), 5,1 MB. Gewitterregen = Walking.With.Microphones „Heavy rain and a bit of thunderstorm“
  (https://freesound.org/s/813092, CC0, 96 kHz). Laute Donnerschläge bei 6:47 (Spitze −0,1 dBFS), 7:29–7:40, 9:50–9:58 →
  gemieden; verwendet 2:55–6:44 + 7:44–9:47 + 10:10–13:12 (darin fernes Grollen ca. 10:30–10:52), Hochpass 40 Hz,
  Schleife 514 s (8:34), 6,3 MB. Bau: `tools/make_ambience_stream.py` (Abschnitte einzeln auf gleiche Lautheit, 6 s Überblendung,
  EINE Kodierung 96 kbit/s, Spitzen ≤ −1,5 dBFS). LEVEL.ambience strand 1,23 / gewitter 1,035 (MP3 gemessen −23,3/−21,8 LUFS).
  Meeresrauschen: im Timer tritt der Strand ab dem Anschwellen über 30 s zurück (kubisches Anschwellen ist dann erst bei −18 dB);
  beim Einschlafen entfällt das künstliche Meeresrauschen, wenn „Nordseestrand“ läuft (`realSea`, kein doppeltes Meer).
  Urhebernennung + Lizenz + Bearbeitungshinweis am Ende der Einstellungen (`.section-footer.credits`).
  Musik-Prompts: ruhige Ambient-Pads ohne Drums/Melodie/Gesang (Atem D-Dur luftig, Körper F-Dur erdig,
  Schlaf As-Dur sehr leise). Nutzer fand eigene Synthese-Fläche „gruselig/dystopisch“ → nicht verwenden.
- Gong: Nachklang gekürzt (`BOWL_DECAY` 0,55, Länge 0,6 × `dur`, 3 s Ausblendung) und Grundeinstellung
  55 % statt 80 % (einmalige Umstellung alter Werte von 80 über `settings.gongV2`). Die macOS-App
  (`macos/Synth.swift`) hat diese Änderungen noch NICHT.
- iOS-Ton: Jeder Sitzungsstart legt einen frischen AudioContext an (`Sound.ensure(true)`), aktiviert die
  Audiositzung neu (`wakeSession()`: `audioSession.type`, stilles `<audio>`-WAV) und prüft nach 1,5 s, ob die
  Audio-Uhr läuft (`Sound.check`), sonst Hinweis „noch einmal tippen“. Grund: nach Apple Music / längerer
  Pause blieb die App stumm, bis sie geschlossen wurde. iOS legt die Tonausgabe nach ca. 2 Min. Stille
  dauerhaft still (neuer Kontext hilft dann nicht) → `Sound.keepAlive()`: unhörbares Rauschen (~−90 dB),
  solange die App sichtbar ist; im Hintergrund `ctx.suspend()`; jeder Fingertipp außerhalb einer Sitzung
  belebt den Ton wieder (pointerdown-Handler). Auf dem iPhone am 17.12.2026 bestätigt (Langzeit beobachten).
  18.12.2026 Knistern gemeldet → stilles WAV in Kontext-Abtastrate, nur bei neuem/stehendem Kontext,
  alter Kontext sofort zu (auf dem iPhone am 18.12.2026 bestätigt: Knistern weg). Lana ist ca. 3 dB leiser aufgenommen →
  angeglichen. 18.12.2026 Stimmen „blechern“ und zu leise gemeldet: Ursache 64-kbit/s-MP3 (zweite
  Kompression, el_cache fehlt → nicht verlustfrei neu kodierbar) und −28…−32 LUFS. Jetzt: `VOICE_NORM`
  hebt alle Stimmen auf ca. −23 LUFS, `voiceChain()` = Wärme (+2,5 dB @ 300 Hz) + Höhen −4 dB ab 5 kHz,
  `limiter()` (DynamicsCompressor −3 dB) im Master geführter Sitzungen und der Stimmprobe, Musik 0,7 × vol().
  Neue Aufnahmen mit 96 kbit/s (build_guided.py). Metta + Pause am 18.12.2026 aus el_cache (128-kbit/s-Originale,
  nur im damaligen Cloud-Container) kostenlos in 96 kbit/s neu kodiert, Zeitmarken identisch; Audio-Cache des
  Service Workers dafür „stille-audio-v2“. Atem am 18.12.2026 aus vom Nutzer gelieferten 128-kbit/s-Vergleichsfassungen
  (ganze Meditation je Stimme, Hall schon enthalten) neu gebaut: Sätze per Kreuzkorrelation ausgeschnitten, an
  dieselben Zeitmarken gesetzt, Pegel angeglichen, 96 kbit/s; Satz 1 (Kathy) bzw. 1–2 (übrige) waren dort andere
  Aufnahmen → bleiben 64 kbit/s. Audio-Cache jetzt „stille-audio-v3“ (`OLD_AUDIO` in sw.js: übernimmt alte Caches
  ohne die ersetzten Dateien). Körper/Schlaf und Hörproben weiter 64 kbit/s (Originale weg).
  Ausführlich, mit Vorgaben für eine spätere native iOS-App: `docs/ios-audio.md` (bei iOS-Umbau zuerst lesen).
  AKKU (31.12.2026, Nutzer meldete nach der Chakra-Reise leeren Akku über Nacht): Nach `finish()` blieb `Sound.session` für den
  Nachklang stehen und wurde nie freigegeben, deshalb hielt der visibilitychange-Handler den Kontext im Hintergrund NICHT an
  (unhörbares Grundrauschen + Wiedergabe-Audiositzung die ganze Nacht, betraf alle Sitzungen). Jetzt: `tailUntil` = tDone + 1,
  danach `settle()` → `Sound.release()` (stoppt Quellen und Musik-Elemente) und `ctx.suspend()`, falls verdeckt/gesperrt;
  auch bei jedem visibilitychange geprüft. Wake Lock: `wantLock` gibt eine verspätet erteilte Sperre sofort wieder frei.
  Eine Web-App kann sich selbst nicht schließen und den Bildschirm nicht sperren; das erledigt die Auto-Sperre von iOS.
- Verlauf (Zeile in den Einstellungen, eigenes Sheet): bewusst schlicht, ohne Serien oder Abzeichen.
  `localStorage` „stille.history.v1“: `{id, start, planned, meditated (s nach dem 1. Gong), completed, note}`.
  Gespeichert wird bei Abschluss oder beim Stoppen, wenn ≥ 30 s nach dem ersten Gong meditiert wurde.
  Geführte Sitzungen speichern zusätzlich `title` („Meditation · Stimme“).
  Statistik: diese Woche (ab Montag), gesamt, Anzahl; Liste nach Monaten; Notiz (speichert beim Tippen),
  Eintrag löschen und Verlauf löschen mit Rückfrage. Nach der Sitzung erscheint „Notiz hinzufügen“.
  Tastatur nur auf Fingertipp (22.12.2026 auf Wunsch): Sheets fokussieren beim Öffnen `.sheet-body` (`tabindex="-1" autofocus`),
  „Notiz hinzufügen“ klappt nur auf und scrollt, kein `focus()` auf Textfelder (iOS würde sonst die Tastatur öffnen).
- Haptisches Feedback bei Start/Stopp und Plus/Minus: `navigator.vibrate` wo vorhanden. iPhone: über jedem
  Knopf liegt eine unsichtbare `<label class="haptic-hit">`, verbunden mit einem versteckten
  `<input type="checkbox" switch>`; der echte Fingertipp legt ihn um (Haptik) und ruft `btn.click()` auf.
  Kein `label.click()` aus dem Code: zählt seit iOS 26.5 nicht mehr (WebKit-Bug 309082).
- Einstellungen (Sheet, nach unten wischen von überall schließt es). Reihenfolge seit 19.12.2026 (auf Wunsch,
  „alles in die Einstellungen“): Lautstärke (nur eine Zeile, klappt alle 5 Regler auf, auf Wunsch „aufgeräumter“) → Hintergrundmusik (`#musicToggle` + `#trackList`)
  → Stimme (`#voiceList`, `buildVoiceList()`) → Klangschale → Darstellung → Rückblick (Verlauf) → Ablauf. Lautstärke, Klangkulisse, Stimme und
  Klangschale sind aufklappbar (`.list.disclose`, `#volDisc`/`#ambDisc`/`#voiceDisc`/`#bowlDisc`, `setDisclosure()`, beim Öffnen zu);
  ihr Hinweistext (`#volNote` usw.) erscheint erst aufgeklappt.
  Die Seite „Geführt“ enthält nur noch Meditationen + „Ohne Anleitung“, eine Zeile „Stimme: <Name> ›“ (`#guidedVoice`,
  öffnet die Einstellungen über der Seite mit aufgeklappter Stimmenliste, `openSettings("voice")`; `syncGuidedVoice()`
  aktualisiert Name und Dauern) und den Ablauf.
  Darstellung: Schalter „Dunkles Design“ (18.12.2026, „System“ entfernt; alte Werte einmalig nach Gerät gesetzt), 5 Klangschalen (Tibetisch 136 Hz, Himalaya 220 Hz, Zen 98 Hz,
  Kristall 261,6 Hz, Japanische Rin 587 Hz) mit Probehören, Lautstärke Gong und Meeresrauschen.
- Klänge werden synthetisiert, keine Audiodateien: `renderBowl()` (additive Synthese, inharmonische
  Teiltöne, je zwei verstimmte Sinus für Schwebung, Klöppel-Rauschen) und `renderOcean()`
  (Pink-/Brown-Noise, Wellenhüllkurven, zeitvariabler Tiefpass, 30-s-Loop mit Überblendung).
  Parameter stehen im Array `BOWLS` in `index.html`.

## Übersicht (31.12.2026, Konzept vom Nutzer freigegeben)
- Seite „Geführt“: Gruppen nach Anlass (`MED_GROUPS`: Für den Tag / Achtsamkeit und Körper / Herz öffnen / Abend und Schlaf; nicht
  eingetragene Meditationen landen unter „Weitere“), Kacheln in zwei Spalten (`.med-tile`, Motiv über `medArtHtml()`), Sprungleiste
  `#medJump` (seit 1.1.2027 auf Wunsch schwebende Glas-Kapsel UNTEN im Daumenbereich statt altmodischer Chips oben, `.jump-btn`, wandernde
  Markierung `.jump-ind` der aktuellen Gruppe per `jumpSpy()` beim Scrollen, `--jump-bg` hell + beide dunklen Blöcke, Deckkraft 0,5 damit die Kacheln unscharf durchschimmern (Nutzerwunsch); „Tag“ scrollt ganz nach oben (Zuletzt); passt ohne Scrollen ab 320 px, „Achtsam“ als Kurzname; scrollt zur Gruppe, filtert nicht; `#medTail` fügt unten Platz an, damit auch „Stille“ oben anhält), „Zuletzt“ (`settings.recent`, beim Start einer geführten Sitzung gesetzt), „Stille“ = Ohne Anleitung.
  Neue Meditation: ID in `MED_GROUPS` eintragen.
- Tipp auf eine Kachel öffnet das Detailblatt `#medDetail` (Szene spielt dort, Beschreibung, Stimmen-Knöpfe, fehlende Stimmen deaktiviert,
  feste Stimme ohne Knöpfe, Zeile „Klang“, empfohlene Klangkulisse `MED_AMB` per Tipp, „Auswählen“ → zurück zur Schale).
- Klang-Blatt `#klang` (`openKlang()`): Musik (Schalter + Stück-Knöpfe), Klangkulisse (3×3-Raster), Stimme, Klangschale, je mit eigenem Regler.
  Erreichbar über die Klang-Kapsel `#musicChip` (zeigt `klangSummary()`, z. B. „108 OM Chant · Regen · Elias“; ein Tipp öffnet das Blatt,
  schaltet NICHT mehr direkt die Musik), aus dem Detailblatt und aus den Einstellungen (Zeile „Klang“). In der Pause ist die Kapsel sichtbar.
- Kapseln unter der Schale (`#guidedPill`, `#musicChip`) seit 1.1.2027 auf Wunsch FLACH und durchscheinend (`--flat-bg`/`--flat-border`, hell + beide
  dunklen Blöcke, kein Schatten, keine Wölbung, keine Unschärfe): die Hintergrundfarbe kommt durch. Kontraste gemessen ≥ 6:1. Plus/Minus seit 1.1.2027 ebenso flach.
  Beide Kapseln (auch das × der Leiste) haben seit 1.1.2027 den haptischen Tick (`Haptics.attach`, Hüllen `.gp-wrap`/`.chip-wrap`; Abstände hängen an `.klang-row`).
  Musik-Schnellschalter `#musicQuick` (1.1.2027 auf Wunsch, runder Knopf links neben der Kapsel in `.klang-row`): Tipp = Musik an/aus
  (`toggleMusic()`, an = Akzentfarbe, aus = durchgestrichene Note `#i-music-off`), die Kapsel selbst öffnet weiter das Klang-Blatt. Stille = × der Leiste.
- Einstellungen: nur noch Klang-Zeile, Darstellung, Rückblick, Ablauf, Quellen. Aufklappbare Listen gibt es nicht mehr.

## Lautheit: Zielwerte für alle Stimmen, Musik und Klänge (30.12.2026, Nutzerwunsch „alles auf einem Niveau“)
- Gemessen wird die empfundene Lautheit (EBU R128, `ffmpeg -af ebur128`), so wie es in der App ankommt, bei Regler 100 %.
  Die Pausen zählen nicht mit (das Gating von R128 lässt die Stillen zwischen den Sätzen weg).
- Angeglichen wird NUR über Faktoren in `index.html`, Dateien werden NICHT neu kodiert (nur eine verlustbehaftete Kodierung):
  - Stimmen: `VOICE_NORM` (je Stimme) → **−22,5 LUFS**, gemessen NACH der Stimmkette (`equalizer=f=300:t=q:w=0.8:g=2.5,highshelf=f=5000:g=-4`).
    Alle Meditationen einer Stimme liegen innerhalb ±0,4 dB, daher reicht ein Faktor je Stimme.
  - Musik: `LEVEL.music` (je Datei, auch für Zweitstücke) → **−16,5 LUFS** × `musicLevel` (0,7 × Regler).
  - Klangkulissen: `LEVEL.ambience` (je Klang) → **−21,5 LUFS**, gemessen als 10-Min.-Mischung wie in `scheduleAmbience`
    (zwei Schleifen 0,75/0,5, Vogelrufe), Rauschen aus `renderNoise()`, dann `ambienceLevel` (0,6 × Regler).
  - Klangschalen: `LEVEL.bowl` → alle wie die Tibetische (Standard): lautestes 3-s-Fenster −12 LUFS bei Spitze 0,85.
    Gong-Regler-Standard 55 % bleibt (Nutzer fand den Gong früher zu laut).
- Verhältnis bei den Standardreglern (Stimme 85 %, Musik 50 %, Klangkulisse 50 %, Gong 55 %): Stimme ca. −24,8 LUFS,
  Musik ca. −29,2 (4,4 dB darunter), Klangkulisse ca. −35,9, Gong-Spitze ca. −20,3 (kurzzeitig).
- Neue Stimme / neues Stück / neuer Klang: Datei messen, Faktor = 10^((Ziel − gemessen)/20) eintragen (fehlt er, gilt 1).
  Vorher (gemessen 30.12.2026): Lana war nach VOICE_NORM ca. 1 dB lauter als Elias; „108 OM Chant“ 2,1 dB und
  „Restful Resonance“ 1,3 dB leiser als die übrigen Stücke; Brown Noise 7 dB leiser als die anderen Klangkulissen;
  Kristallschale 5,4 dB, Rin 1,6 dB lauter als die Tibetische Schale. Meeresrauschen (Timer-Ende) unverändert.

## Design-Vorgaben (vom Nutzer gewünscht, beibehalten)
- App-Icon (21.12.2026 auf Wunsch): goldene Klangschale (Metallverlauf + Glanzlicht) auf Purpur (`#76206C` → `#1E0826`),
  ohne grünen Strich. Quelle `icons/icon.svg`; PNGs (PWA + `macos/…/AppIcon.appiconset`, dort abgerundet mit Schatten) daraus gerendert.
- UX nach Apple HIG (Skill: github.com/dickwu/apple-design-skill).
- Farben dunkel nach „UI/UX Pro Max“ (github.com/nextlevelbuilder/ui-ux-pro-max-skill), vom Nutzer ausdrücklich gelobt → NICHT verändern:
  `#0F172A` / Karte `#192134` / Text `#F1F5F9` / sekundär `#94A3B8` / Lavendel `#A78BFA` (Text `#C4B5FD`) / Salbei `#34D399`.
- Farben hell (24.12.2026 auf Wunsch, passend zum App-Icon): Verlauf `--ground` von sattem, warmem Purpur (`--bg` `#AB4A91`, links oben)
  über Champagner nach Salbeigrün (`#A1B896`, rechts unten); purpurnes Wasser mit hellem Text (`--water*`), dunkle Ringrille mit
  goldenem Fortschritt (`--groove`, `--bar`), Gold nur als Akzent (Kanten, Perle, Gong-Schein). KEIN Flieder/Lavendel, auch nicht in
  Zwischentönen. Fenster: Kopfzeile = Purpurband mit Goldlinie (`--head*`), Grund `--sheet-ground` elfenbein, Karten `#FFFBF5`,
  Text `#2A0F30` / sekundär `#552F4C` / Purpur `#7A2272` (Text `#6B1C64`).
  Text auf dem Purpur oben (`--head`) hell, unterhalb der Schale dunkel. Neue helle Tokens immer auch in BEIDEN dunklen Blöcken setzen.
- Schalter (Hintergrundmusik, Dunkles Design) eingeschaltet purpur (`--switch-on`), KEIN Grün (23.12.2026 auf Wunsch), seit 1.1.2027 einfarbig ohne Verlauf.
- Fokusrahmen (violette Umrandung) nur bei Tastaturbedienung (`html.keys`), nie nach Fingertipp (Dezember 2026 auf Wunsch).
- Statusleiste: iOS füllt sie mit `theme-color` (= `--bg`, Wert auch in `statusColor()`); der Hintergrund-Schimmer von `body` muss deshalb am oberen Rand genau
  `--bg` sein (zwei Verläufe), sonst harte Kante. Schleier (`.night-veil`) ausgeblendet mit transparenter Hintergrundfarbe + `visibility: hidden`, NICHT nur `opacity: 0`: iOS 26+ tastet die Hintergrundfarbe fester Elemente oben ab, sonst blieb die Statusleiste nach dem Aufhellen schwarz (30.12.2026). `statusColor()` stößt das Abtasten zusätzlich an. Nicht auf `black-translucent` umstellen (weiße Uhr im hellen Design, Neuinstallation nötig).
- Display-Schrift SF Pro Rounded (`ui-rounded`, 18.12.2026 auf Wunsch statt New York), Systemschrift (SF Pro) sonst.
  Alle Textkontraste ≥ 4,5:1.

- 3D-Gestaltung (22.12.2026 auf Wunsch, „dezent“): EIN Licht von oben links für die ganze App (Schale, Ring, Karten: `--card-depth`,
  `--sunken` nur noch für die Rille im Dunklen, `--pearl` für die Perle). `--raised`/`--pebble` gibt es nicht mehr.
- SCHALTELEMENTE FLACH (1.1.2027, Nutzer: gewölbte Knöpfe wirken wie aus den Nullerjahren): KEINE Wölbung, kein Prägeschatten, kein Verlauf
  auf Knöpfen. Auf dem Hintergrund der Startseite `--flat-bg` + 1 px `--flat-border` (Plus/Minus, Kapseln, Musik-Schnellschalter,
  „Meditation beenden“); in Blättern/Karten `.chip` mit `--ctl-bg` + 1 px `--ctl-border` (Stimmen, Musikstücke, Klangkulisse, Klangschale);
  gewählt/an = volle Akzentfarbe (`--accent`, Text `--on-accent`), keine Schatten. Schalter: Spur `--track` bzw. `--switch-on` (einfarbig),
  Knopf `--knob` mit `--knob-shadow` (auch Regler). Große Aktionen (`.cta`, `.recent-go`) einfarbig ohne Schatten. Gedrückt = Deckkraft
  0,6–0,7 (Plus/Minus zusätzlich scale 0,94). Neue Tokens immer hell + beide dunklen Blöcke. Neue Bedienelemente nur so bauen.
  Hauptknopf = Klangschale mit Wasser, WebGL-Shader im Modul `Schale` (index.html, keine Bibliothek): Gong → Wellen vom Rand,
  Fingertipp → Wellen am Finger; seit 24.12.2026 auf Wunsch physikalisch: Modul `Becken` löst die Wellengleichung (128er-Gitter, 60 Schritte/s,
  nur solange das Wasser bewegt ist), die Innenwand wirft die Wellen zurück, die Wasserlinie glitzert beim Auftreffen; Sitzung → Licht und Schatten (`.shade`) wandern von links nach rechts (`Schale.time`),
  Ausklang → Wasser wogt und wird salbeigrün. Fortschritt = Perle (`#bead`) in der Rille (`.groove`).
  Akku: max. 30 Bilder/s, Pause bei Sheet/Hintergrund/Schleier; „Bewegung reduzieren“ = Standbild; ohne WebGL alte CSS-Schale.
  Geführt-Karten: Motiv + Schatten als zwei Ebenen, `parallax()` beim Scrollen. Farben im Shader so gewählt, dass der Text
  auf dem Wasser in allen Zuständen ≥ 4,5:1 bleibt (gemessen; bei Änderungen erneut messen). Die macOS-App hat das NICHT.

- Bewegte Motive (23.12.2026 auf Wunsch, „sehr dezent“): Antippen einer Geführt-Karte spielt einmal 6–8 s ihre Szene
  (Modul `Motive`, `SCENES` in index.html): Pusteblume verliert Samen, Steine schweben und glühen (`#g-glut`, `#g-aura`),
  Licht wandert von den Füßen zum Scheitel der Figur, Lotus schließt und öffnet sich, Lavendel/Mond/Sternschnuppe.
  Sterne (`STARS`, CSS `twinkle`) funkeln dauernd, solange die Seite offen ist. Bild und Schatten sind zwei gleiche SVGs,
  beide werden bewegt; danach exakt Ausgangslage. „Bewegung reduzieren“ = Standbild. Motive NUR in `tools/motifs.py`
  ändern und mit `python3 tools/motifs.py --write` in index.html schreiben (MOTIF + `clipPath#c-koerper`).
  Szenen spielen seit PR 28 nur im Detailblatt (`#mdArt`, für alle Meditationen dasselbe Element): `Motive.play()` bricht eine noch
  laufende Szene ab und startet neu (31.12.2026 Fehler: zweite Karte binnen ca. 8 s blieb starr); Ende, sobald das Blatt zu ist.

## macOS-App (`macos/`)
Entschieden: native SwiftUI-App (nicht Tauri). Die PWA bleibt unverändert.
- `macos/Stille.xcodeproj` (Xcode 16+ Format, synchronisierter Ordner `macos/Stille/`), macOS 14+,
  Swift 5, Sandbox, lokale Signierung (`CODE_SIGN_IDENTITY = "-"`), Bundle-ID `io.github.wschmitza.stille`.
- Klänge: `Synth.swift` ist ein 1:1-Port von `renderBowl`/`renderOcean`; `SoundEngine.swift` mischt alle
  Klänge in einem `AVAudioSourceNode` nach eigener Sample-Uhr (Sitzung wird beim Start vorgeplant).
- Einstellungen per `@AppStorage` (Schlüssel in `Bowls.swift`), Settings-Fenster (⌘,) statt Sheet,
  Darstellung über `NSApp.appearance`, Restzeit als `MenuBarExtra`, Display wach per IOPMAssertion.
- Tastatur: Leertaste Start/Stopp, ← → Dauer.
- Bauen: `xcodebuild -project macos/Stille.xcodeproj -scheme Stille build`. Ohne Xcode (nur
  Command Line Tools) fehlt das Makro-Plugin für `@State`; dann gegen ein älteres SDK mit `swiftc` prüfen.

## Arbeitsweise mit dem Nutzer
- Antworten auf Deutsch, strukturiert, direkt; Quellen am Ende verlinken.
- Quelldateien IMMER im Repo sichern (Wunsch vom 18.12.2026): ElevenLabs-Originale (`tools/el_cache/`, nicht mehr
  in .gitignore), Musik-Rohstücke und vom Nutzer gelieferte Dateien unter `tools/originals/` (README dort).
  Cloud-Umgebungen werden gelöscht – was nur dort liegt, ist verloren (so geschehen mit Körper/Schlaf).

## Dankbarkeit (30.12.2026)
- Erzeugt auf dem Mac über das ElevenLabs-MCP (Plugin `elevenlabs@elevenlabs`, global installiert), nicht über die Cloud-Umgebung.
  Flow „Stille – Dankbarkeit (Lana)“ in ElevenLabs: je Abschnitt EIN TTS-Knoten (Multilingual v2, Lana `rAmra0SCIYOxYmRNDSm3`,
  Tempo 0,9, Stabilität 0,6, Ähnlichkeit 0,75), die ` | `-Stellen als `<break time="1.5s" />`. Das MCP liefert nur 128 kbit/s
  (`output_format` nicht einstellbar). Originale: `tools/originals/dank/s01–s20.mp3`.
- `tools/build_from_sections.py` schneidet die Abschnitte an den Break-Pausen in Fragmente (Kombination aus langen Stillen und
  Zeichenzahl-Anteil), gleiche Lautheit, EINE Kodierung mit 96 kbit/s → `audio/dank-lana.mp3`, Zeitmarken in
  `tools/guided_manifest_dank.json` (Eintrag in GUIDED, ohne `voices`). Neu bauen kostet nichts.
- Pausen im Skript auf genau 15,0 Min. gestreckt (Nutzerwunsch 15 statt 13 Min.). Sprache 170 s.
- Musik: ElevenLabs Music v2.5 (`eleven_music_v2_5`, Nachfolger von music_v1), 180 s, instrumental, A-Dur warm/golden,
  Rohstück `tools/originals/musik/dank.mp3` (192 kbit/s), Schleife 15–160 s → `audio/music/dank.mp3`.
- Kosten (mit 50 % MCP-Rabatt): Sprache ca. 1.280, Musik 1.350 Credits.
- Konto seit Dezember 2026: ElevenLabs **Creator** (123.723 Credits/Monat, Stand 30.12.2026 vor der Erzeugung: 0 verbraucht).

## Chakra-Reise in den Schlaf (30.12.2026)
- 7. Meditation (`chakra`, 25 Min., NUR Lana, Einschlafmodus `sleep`), Karte nach „Sanft in den Schlaf“: seit 30.12.2026 auf Wunsch ein stilisierter
  vitruvianischer Mensch nach Leonardo (`vitruvian()` in `tools/motifs.py`, braucht `shapely`): Kreis um den Nabel + Quadrat, Silhouette
  mit Armen waagrecht/Beinen geschlossen, zweite Haltung (Arme gehoben, Beine gegrätscht) halbtransparent (`.ghost`). Sieben farbige Punkte
  (`.core`) auf der Mittelachse: Wurzel (Steißbein) … Krone knapp über dem Scheitel. Szene: Lichter leuchten von der Wurzel bis zur Krone
  auf (`.glow`, `SCENES.chakra`), über dem Scheitel öffnet sich ein Lichtkreis (`.halo`), Sterne wie bei Schlaf. Vorher: Lichter über einer Lotusblüte.
  Feinschliff (30.12.2026): organischere Kontur (Gliedmaßen über `along()` mit Profil `ARM`/`LEG`, Hände, Kinn, größerer Kopf), kleinere
  Lichter, Sterne nur außerhalb von Kreis/Quadrat (`STARS_CHAKRA` = `starsHtml([45, 83])`), Schatten der Karte schwach (0,1), Rahmen und
  zweite Haltung ohne Schatten (`.frame`, `.ghost`).
  Heller Kartengrund seit 30.12.2026 auf Wunsch Salbei nach Creme (`--art-chakra-1/2` `#EEF2E4`/`#D3E0CB`) statt Rosé („fleischfarben“ störte),
  Chakra-Punkte mit feinem Rand (`.core`), damit Gelb/Grün auf hellem Grund sichtbar bleiben. Rosé haben weiter Atem (und ähnlich Metta).
  Umgebung (30.12.2026 auf Wunsch, Karte wirkte leer): `chakra_scene()` – alter Baum links (Laub aus Kreisen, Äste im Laub verdeckt), ruhendes
  Rehkitz mit Tupfen (`deer()`, Blick zur Figur), Gebüsch + Gräser, Bodenlinie; eigene, zurückhaltende Farbe `--art-chakra-scene`
  (hell `#3F6B4A`, dunkel `#9DB8A0`, `.scenery` Deckkraft 0,75). Sterne auch nicht in der Baumkrone (`starsHtml([[15, 31], [45, 83]])`).
- Text: eigene Paraphrase (vom Nutzer freigegeben) nach einer englischen Vorlage. Die Übersetzung der Vorlage, ihre Korrektur und das PDF
  liegen NICHT im Repo (Urheberrecht, Repo öffentlich) und kommen auch nie in einen Branch oder PR. Überschriften und Regieanweisungen werden
  nicht gesprochen. Skript: `tools/guided/meditation-chakra.json` (61 Abschnitte, Pausen auf genau 25,0 Min. gestreckt, Sprache 665 s).
- ELIAS (30.12.2026): in denselben beiden Flows je Abschnitt ein duplizierter Knoten „Elias NN“ (gleicher Prompt, Elias `Kjeny11gi7eRow36ExYY`,
  Tempo 0,9 bzw. 0,86, sonst wie Lana), je EINE Aufnahme. Kosten: Dankbarkeit 1.212, Chakra 4.745, zusammen 5.957 Credits (Kontozähler
  18.706 → 24.663). Originale `tools/originals/dank-elias/`, `chakra-elias/`; `audio/dank-elias.mp3` (3,0 MB, Sprache 204 s),
  `audio/chakra-elias.mp3` (11,6 MB, Sprache 798 s). Lautheit nach Stimmkette −30,0/−29,9 LUFS wie die übrigen Elias-Dateien → `VOICE_NORM`
  unverändert. Offline-Cache wächst nur, wenn Elias tatsächlich gehört wird (Cache beim Abspielen), um bis zu 14,6 MB.
  Dekodiert hält die Chakra-Reise mit Elias ca. 16 Min. Mono im RAM (ca. 185 MB bei 48 kHz, Lana ca. 160 MB).
- Erzeugt wie Dankbarkeit über das ElevenLabs-MCP: Flow „Stille – Chakra-Reise in den Schlaf (Lana)“, Tempo 0,86: 61 Knoten, je EINE Aufnahme (keine Wiederholung), ca. 4.870 Credits.
  Kontozähler stieg im selben Zeitraum um ca. 13.000 (5.711 → 18.706): die übrigen ~8.100 fallen zeitlich mit dem Kauf der Musik
  durch den Nutzer zusammen (WAV-Download 10:01 UTC, Marktplatz zahlt in Credits), nicht mit Aufnahmen.
  Originale `tools/originals/chakra/`. `build_from_sections.py` schreibt jetzt `sleep` ins Manifest und wertet beim Schneiden auch die
  kürzeste Schnittpause (sonst landete ein Schnitt bei kurzen Ein-Wort-Fragmenten wie „Rot.“ mitten im Wort).
- RICHTWERT Sprache (ElevenLabs-MCP, Multilingual v2, mit 50 % MCP-Rabatt, der beim Zähler wirklich ankommt): ca. 0,46 Credits je
  Zeichen des Prompts INKLUSIVE der `<break time="1.5s" />`-Tags (22 Zeichen je ` | `), also ca. 460 Credits je 1.000 Prompt-Zeichen
  bzw. ca. 580 je 1.000 gesprochene Zeichen bei so vielen Atempausen wie hier. Ohne Rabatt das Doppelte. Vorher mit estimate_only prüfen.
- Musik: vom Nutzer gekauftes Marketplace-Stück „108 OM Chant“ (Jd Don, instrumental, 10 Min.); Original außerhalb des Repos
  (`~/Cowork/Musik-Originale/`). Schleife 8–585 s (`make_music_stream.py`) → `audio/music/chakra-om.mp3`, `MUSIC.chakra` mit
  `stream: true`, loop 567, xfade 10: Wiederholung erst nach 9:27 Min. Keine Ersatzmusik für dieses Stück erzeugen.

## Stand der letzten Sitzung (19.12.2026) – mögliche nächste Schritte
- 18.12.2026 auf dem iPhone abgenommen: untere Leiste, Seite „Geführt“ von rechts (Wischen geglättet),
  eindeutige Ablauf-Überschriften, Timer 1–15 Min. minutenweise, Schalter „Dunkles Design“, Ton-Fix.
- Nutzer hat geführte Meditationen, Einschlafmeditation und Musik gewünscht und (bis auf die Musik,
  die zuletzt eingebaut wurde) auf dem iPhone abgenommen. Musik und kürzerer Gong am 17.12.2026 positiv
  zurückgemeldet; Nutzer testet ausführlich und meldet Änderungswünsche in diesem Chat.
- ElevenLabs: Starter-Abo, Schlüssel als Netzwerk-Secret für api.elevenlabs.io in der Cloud-Umgebung
  „Standard“ (Header xi-api-key). Max. 2 gleichzeitige Anfragen. Verbrauch am 19.12.2026 nach den Klangkulissen ca. 39.300 von 40.000 (Rest ~700)
  (Musik ~750 Credits/Min., Zähler bucht Musik verzögert). Stimm-IDs stehen in `tools/build_guided.py`.
- 18.12.2026: Metta und Kurze Pause mit allen 4 Stimmen + eigener Musik (Metta G-Dur warm, Pause C-Dur luftig)
  erzeugt. OFFEN: „Dankbarkeit“ (`tools/guided/meditation-dank.json`, ca. 15 Min., 2.197 Zeichen) – Skript fertig,
  Erzeugung nach dem ElevenLabs-Reset am 17.01.2027 (Kontingent reichte nicht). Dann: build_guided.py NUR mit
  dem neuen Skript aufrufen (el_cache enthält nur Metta/Pause, alte Meditationen würden sonst neu bezahlt), Einträge aus
  tools/guided_manifest.json in GUIDED einfügen, Musik erzeugen (ElevenLabs Music, `music_v1`, 180 s,
  force_instrumental) + make_music_loop.py, Motiv in tools/motifs.py, MED_INFO/MOTIF/MUSIC/Farben ergänzen,
  Pausen auf ~15 Min. abstimmen.
  → ERLEDIGT 30.12.2026 (siehe Abschnitt „Dankbarkeit“ oben).
- 19.12.2026 auf dem iPhone abgenommen: 20 s Ankommen, Musik im stillen Timer, Musik-Hinweis (`#musicChip`),
  Knistern weg; lautere/wärmere Stimmen und 96-kbit/s-Neukodierung ohne Beanstandung.
- macOS-App vom Nutzer zurückgestellt (18.12.2026).
- ACHTUNG Modelle: ElevenLabs `music_v1` wird am 31.01.2027 abgeschaltet, `eleven_text_to_sound_v2` am 01.03.2027.
  Musik für „Dankbarkeit“ also zwischen 17.01. und 31.01.2027 erzeugen oder auf das Nachfolgemodell umstellen.

## Fest wie ein Berg, Achtsam im Moment, Loslassen am Meer (30.12.2026)
- Wunsch des Nutzers: zwei Vorschläge des Assistenten (Berg 15 Min., Meer 20 Min.) und eine Achtsamkeitsmeditation (20 Min.). Texte eigen,
  vom Nutzer vor der Vertonung freigegeben: `tools/guided/meditation-berg.json`, `-achtsam.json`, `-meer.json` (IDs `berg`, `achtsam`, `meer`).
  Reihenfolge der Karten: … Dankbarkeit, Berg, Achtsamkeit, Meer, Schlaf, Chakra. Meer ist für den Abend, aber MIT Schlussgong (kein `sleep`).
- Lana und Elias (Thomas/Kathy → Lana), Erzeugung wie Dankbarkeit über das ElevenLabs-MCP auf dem Mac: Flows „Stille – Fest wie ein Berg
  (Lana + Elias)“, „… Loslassen am Meer …“, „… Achtsam im Moment …“, je Abschnitt EINE Aufnahme, Tempo 0,9, Stabilität 0,6, Ähnlichkeit 0,75.
  Kosten 8.584 Credits für alle sechs (Kontozähler 24.663 → 33.247). Originale `tools/originals/<med>/` (Lana) und `<med>-elias/`.
- Bau: `build_from_sections.py` je Stimme, Pausen danach so gestreckt, dass Lana genau 15,0/20,0/20,0 Min. ergibt; Elias über `ps`
  (Berg 0,9373, Meer 0,9645, Achtsamkeit 0,9402) gleich lang. Lautheit nach Stimmkette wie die übrigen Dateien (Lana −30,4…−30,9,
  Elias −29,8…−30,2 LUFS) → `VOICE_NORM` unverändert. Dateien `audio/<med>-<stimme>.mp3`, 96 kbit/s, je 2,8–3,9 MB.
- Musik: auf Wunsch KEINE neue Musik. `MUSIC.berg = MUSIC.achtsam = MUSIC.dank` (dank-lang, 6:37 Schleife), `MUSIC.meer = MUSIC.chakra`
  („108 OM Chant“, 9:27). Klangkulisse nur als Empfehlung im Kartentext (Berg: Gewitterregen, Meer: Nordseestrand), keine automatische Wahl.
- Motive (`tools/motifs.py`: `mountain()`, `enso()`, `sea()`): Berg mit Wolke (Szene: Wolke zieht über den Gipfel, regnet ab, zieht zurück),
  Ensō mit Tropfen (Szene: Tropfen fällt, Ringe breiten sich aus, Kreis atmet), Abendmeer mit Düne, Lichtweg und Möwe (Wellen rollen, Möwe gleitet).
  Farben `--art-berg-*` (Schiefer), `--art-achtsam-*` (Papier/Tusche), `--art-meer-*` (Meergrün), hell + beide dunklen Blöcke.
  `.m-cloud` füllt die Wolke mit der Kartenfarbe (verdeckt den Berg).

## Guter Morgen, Stress und Unruhe, Selbstmitgefühl, Yoga Nidra (31.12.2026)
- Themen vom Nutzer gewählt, Texte und Vertonung auf Wunsch „in Eigenregie“ (keine Textfreigabe), NUR Stimme Elias (Nutzerwunsch):
  IDs `morgen` (10 Min.), `stress` (8 Min., akute Hilfe: doppeltes Einatmen, dann vorgegebene Atemzüge kurz ein/lang aus –
  Abschnitte 7–14 sind der Rhythmus, ihre Pausen nie strecken), `selbst` (15 Min., Hand aufs Herz, innere strenge Stimme, wie mit
  einem Freund sprechen; Metta richtet sich dagegen an andere), `nidra` (25 Min., Herzenswunsch, schnelle Körperwanderung,
  Rückwärtszählen 27→1, Gegensatzpaare, Bilder; MIT Schlussgong, kein `sleep`; Pausen der Körperwanderung, Abschnitte 12–21, nie strecken).
  Skripte `tools/guided/meditation-<id>.json` (`"stimmen": ["elias"]`).
- Nur ein Sprite → `fixedVoice`: Karte „· mit Elias“, bei jeder gewählten Stimme spricht Elias (`voiceFor` fällt auf den einzigen Eintrag zurück).
- Erzeugt über das ElevenLabs-MCP auf dem Mac (Remote Control): Flows Morgen `95BAEor0znrWaKdIQu9m`, Stress `7VOE6mjqWevP16IQIfHM`,
  Selbst `0nXB5XpgReetVQHsxWJD`, Nidra `EJZmEsXc97ekCP8o0UGt`; je Abschnitt EINE Aufnahme, Tempo 0,9, Stabilität 0,6, Ähnlichkeit 0,75.
  Kosten 6.896 Credits (Zähler 33.247 → 40.143, danach 83.580 frei; Schätzung 0,46 Credits/Prompt-Zeichen ergab 7.750).
  Originale `tools/originals/<id>-elias/`. Bau: `build_from_sections.py`, Pausen danach auf genau 10/8/15/25 Min. gestreckt
  (nur Pausen > 8 s, ohne Rhythmus- und Schlussabschnitte), Lautheit nach Stimmkette −29,8…−30,0 LUFS → `VOICE_NORM` unverändert.
  Einfügen in GUIDED: `tools/insert_guided.py` (Reihenfolge nach Tageszeit: atem, morgen, pause, stress, koerper, metta, selbst, dank,
  berg, achtsam, meer, nidra, schlaf, chakra).
- Musik: keine neue; `MUSIC.morgen = MUSIC.stress = MUSIC.selbst = MUSIC.dank` (6:37), `MUSIC.nidra = MUSIC.chakra` (9:27).
- Motive (`tools/motifs.py`): `cup()` dampfende Tasse + kleine Sonne (Szene: Dampf steigt, Sonne hebt sich), `feather()` Feder über
  Atemlinie kurz/lang (Feder sinkt pendelnd; `.notch` = Kerben in Kartenfarbe), `heart_hands()` Herz in zwei gewölbten Händen
  (ein Umriss per shapely; Herz schlägt und leuchtet), `candle()` Kerze mit Flamme `url(#g-glut)` + Sterne `STARS` (Flamme flackert und
  beruhigt sich). Farben `--art-morgen-*` (Morgencreme → Himmelblau), `-stress-*` (Eukalyptus), `-selbst-*` (Rosé-Apricot),
  `-nidra-*` (Dämmerblau, kein Flieder), hell + beide dunklen Blöcke.

## Loslassen und Neubeginn, Mit schwierigen Gefühlen sein (31.12.2026)
- Nutzerwunsch (Silvester): Jahreswechsel-Meditation und Umgang mit schwierigen Gefühlen, Lana UND Elias, Texte/Vertonung/Motive in Eigenregie.
  IDs `neubeginn` (15 Min., Gruppe „Herz öffnen“; Rückblick, an einer Tür ablegen, Landschaft im Morgenlicht, ein Wort als Haltung;
  ohne Jahreszahl) und `gefuehle` (15 Min., Gruppe „Achtsamkeit und Körper“; Füße/Atem als Anker, benennen, erlauben, im Körper
  erkunden, Baum im Wind, halten; Hinweis auf Hilfe bei langer Belastung, keine Heilversprechen).
  Titel seit 31.12.2026 auf Wunsch „Mit schwierigen Gefühlen sein“ (vorher „Schwierige Gefühle halten“; „halten“ klang nach festhalten),
  Beschreibung „… da sein lassen, ohne sie zu verdrängen“. Abschnitt 1 am 31.12.2026 auf Wunsch neu gesprochen (Lana + Elias, je eine Aufnahme, 220 Credits): „Wir versuchen nicht, es zu verdrängen. Wir üben, es da sein zu lassen.“ Abschnitt 18 („Nur halten.“) bleibt bewusst. Neu gebaut aus den Originalen, Dateien seitdem `audio/gefuehle-<stimme>-2.mp3` (neue Namen wegen des unveränderlichen Audio-Caches), Faktor 1,014, Elias `ps` 0,8481.
- Aufnahme über das ElevenLabs-MCP auf dem Mac (Remote Control), je Abschnitt und Stimme EINE Aufnahme, Tempo 0,9, Stabilität 0,6,
  Ähnlichkeit 0,75. Neubeginn: Flow `rOktsCIwUmUrcrawcwY1`, 3.222 Credits (Zähler 40.281 → 43.503). Originale `tools/originals/<id>/` (Lana), `<id>-elias/`.
- Bau: `build_from_sections.py` je Stimme, dann `tools/fit_length.py` (führt die Manifeste zusammen, streckt/staucht Pausen > 8 s außerhalb
  des Ausklangs auf die Ziellänge für die erste Stimme, `ps` für die übrigen). Neubeginn: Faktor 0,90, Elias `ps` 0,9053.
  Lautheit nach Stimmkette Lana −31,0 / Elias −29,9 LUFS → `VOICE_NORM` unverändert.
  Gefühle: Flow `att8HBt1OMBGj1RflbN1`, 3.506 Credits (Zähler 43.687 → 47.193), Faktor 0,817, Elias `ps` 0,853, Lautheit −30,7 / −30,0 LUFS.
- Motive (`tools/motifs.py`): `twig()` Zweig im Morgenlicht (Szene: altes Blatt fällt, junge Blätter öffnen sich), `storm_tree()` Baum im
  Wind mit Wurzeln (Szene: Windstoß, Krone schwankt und beruhigt sich, Wurzeln leuchten). Farben `--art-neubeginn-*` (Creme → Frühlingsgrün),
  `--art-gefuehle-*` (Seegrün/Petrol), hell + beide dunklen Blöcke.
- Musik (Nutzerwunsch: ruhige Klangflächen, die zu den neuen passen): zwei eigene Stücke, ElevenLabs Music v2.5, je 420 s, je EINE Erzeugung,
  zusammen 6.298 Credits. „Morgenlicht“ (E-Dur, hell, luftig) = `MUSIC.neubeginn`, Ausschnitt 3–396 s → Schleife 383 s;
  „Geborgen“ (Es-Dur, tiefe warme Flächen) = `MUSIC.gefuehle`, Ausschnitt 2–411 s → Schleife 399 s; beide `stream`, xfade 10,
  `audio/music/<id>-lang.mp3` (96 kbit/s), Rohstücke `tools/originals/musik/<id>-lang.mp3` (192 kbit/s). Für alle wählbar
  (`MUSIC_ALT.morgenlicht`/`.geborgen`, `#trackList`, `TRACK_SHORT`). LEVEL.music 1,084 / 1,059 (gemessen −17,2 / −17,0 LUFS).
  Morgenlicht hat bei ca. 3:30–4:00 eine leisere Passage (gewollt: Schimmer zieht sich zurück).
  ElevenLabs-Zähler nach allem: 54.283 von 123.723 verbraucht.

## Schritt für Schritt – Gehmeditation (31.12.2026)
- Nutzerwunsch: Gehmeditation mit Lana UND Elias, Text/Vertonung/Motiv in Eigenregie. ID `gehen`, 15 Min., Gruppe „Für den Tag“ (5. Kachel).
  Draußen, Augen offen; Sicherheit im Text (Abschnitte 2–3 und 16: vertrauter Weg, Umgebung hörbar, an Straßen ganz beim Verkehr,
  jederzeit anhalten, iPhone sperren und einstecken), Ausklang: an sicherer Stelle stehen bleiben. MIT Schlussgong.
- App: Flag `walk: true` im GUIDED-Eintrag → `session.walk`: nie abdunkeln (`dimable` false) und KEINE Wake-Lock-Sperre (Start,
  Fortsetzen, visibilitychange), damit sich das iPhone in der Tasche selbst sperrt; der Ton ist auf der Audio-Uhr vorgeplant und läuft
  gesperrt weiter (lange Musik über <audio>-Elemente). Andere Meditationen unverändert. iPhone-Test mit gesperrtem Bildschirm offen.
- Raster: bleibt in einer Gruppe eine Kachel allein in der letzten Reihe, nimmt sie die volle Breite ein (CSS `.med-grid > li:last-child:nth-child(odd)`,
  Bild 136 px hoch, Motiv 354 px breit mittig). Ab 600 px 6er-Raster: eine übrige Kachel ganz breit, zwei übrige je halb.
- Aufnahme über das ElevenLabs-MCP auf dem Mac (Remote Control), Flow `4Ijwx3yL5meJcq0UOW9D`, je Abschnitt und Stimme EINE Aufnahme,
  Tempo 0,9, Stabilität 0,6, Ähnlichkeit 0,75; 3.402 Credits. Originale `tools/originals/gehen/` (Lana), `gehen-elias/`.
  Bau: `build_from_sections.py` je Stimme, `fit_length.py` (Faktor 0,986, Elias `ps` 0,9101), danach `walk` ins Manifest.
  Lautheit nach Stimmkette Lana −31,0 / Elias −30,0 LUFS → `VOICE_NORM` unverändert.
- Musik: `MUSIC.gehen = MUSIC.neubeginn` („Morgenlicht“, hell). Motiv `walk()`: Feldweg in Hügel mit nackten Fußspuren, Baum, Sonne, Vogel;
  Szene: Spuren verblassen und erscheinen Schritt für Schritt neu, Baum wiegt sich, Vogel gleitet. Farben `--art-gehen-*` (Sand/Weizen).

## Sternenweite – erstes Stück aus ACE Music (31.12.2026)
- Nutzerwunsch: das 7-Min.-Probestück aus ACE Music V1 Flash (lokal auf dem MacBook Air, keine Credits) als für alle wählbare Musik.
  Name „Sternenweite“ (Wahl Claude, leicht änderbar): As-Dur, weite warme Flächen, Streicherteppiche, vereinzelt Filzklavier, Glockenschimmer;
  das Modell wählte 115 statt 60 bpm, klingt aber ruhig (Nutzer: „hört sich sehr gut an“).
- Quelle: verlustfreie Kopie der ACE-Bibliothek (`~/.local/share/acemusic/outputs/versions/<id>/audio.f32`, 48 kHz Stereo float32) → WAV
  → `tools/make_music_stream.py … 4 404 10 "ACE Music"` (neues 6. Argument setzt den Kommentar-Tag), also nur EINE verlustbehaftete Kodierung.
  Einklingen 0–4 s und Ausklang ab 404 s abgeschnitten → Schleife 390 s (6:30), xfade 10, `stream`. `audio/music/sternenweite-lang.mp3`,
  Rohstück `tools/originals/musik/sternenweite-lang.mp3` (MP3 192 kbit/s). Gemessen −17,0 LUFS → LEVEL.music 1,059.
- Eintrag nur in `MUSIC_ALT.sternenweite`, `#trackList`, `TRACK_SHORT`; keiner Meditation fest zugeordnet.
- ACE Music lokal: Aufruf, Plan-Datei mit festem bpm und Rechenzeiten siehe Projektgedächtnis; Lizenz: keine Rechte an Outputs, keine Nennung für Audiodateien nötig.

## Titel geändert (31.12.2026, Nutzerwunsch)
- `morgen`: „Guter Morgen“ → „Guten Morgen“; `berg`: „Fest wie ein Berg“ → „Sei wie ein Berg“. IDs, Dateien, Einstellungen unverändert.
  Der Titel wird in keiner Aufnahme gesprochen (Morgen beginnt ohnehin mit „Guten Morgen.“). Die ID3-Titel der MP3s tragen noch die
  alten Namen (in der App unsichtbar; Dateien bewusst nicht neu geschrieben). „Mit schwierigen Gefühlen sein“ bleibt (Nutzer entschied so).

## Atempause – Klavierstück aus ACE Music (31.12.2026)
- Nutzerwunsch: 7-Min.-Fassung der 30-s-Klavierprobe als wählbare Musik, Name „Atempause“ (Nutzer). A-Dur, Soloklavier mit Hall.
- Erzeugt mit `acemusic run … --plan <plan> --seed 7` (Plan aus der Probe, duration 420, bpm 64 fest – wurde eingehalten), 21 Min. Rechenzeit.
- Wie Sternenweite: aus `audio.f32` der ACE-Bibliothek, `make_music_stream.py … 1 419 10 "ACE Music"` (kein Ein-/Ausklang) → Schleife 408 s (6:48),
  `audio/music/atempause-lang.mp3`, Rohstück `tools/originals/musik/atempause-lang.mp3` (192 kbit/s). −16,3 LUFS → LEVEL.music 0,977.
  Nur `MUSIC_ALT.atempause`, `#trackList`, `TRACK_SHORT`.
- Musikauswahl: Eintrag `own` heißt seit 31.12.2026 „Automatisch“ statt „Passend zur Meditation“ (Nutzerwunsch: klang, als passten die anderen nicht).
- Atempause: bei 5:00 der Rohfassung (300,0–300,25 s) erfand das Modell ein kurzes Geräusch wie ein Hundebellen (Nutzer hörte es).
  Vor dem Bau mit `tools/ace/remove_artifact.py … 299.9 300.4 250 2500` spektral entfernt (Pegel dort −2 dB, Klaviertöne bleiben).
  Das Rohstück in `tools/originals/musik/` ist die unbereinigte Fassung.
- KORREKTUR (31.12.2026, Nutzer hörte Zerren in Atempause): Die ACE-Rohdaten `audio.f32` sind unnormiert und gehen bis +2 bis +3 dBFS
  (Atempause 1.606, Sternenweite 2.705 Samples über 1,0). Beim ersten Bau lief der Weg über 16-Bit-WAV → Spitzen hart abgeschnitten.
  Neu gebaut aus pcm_f32le-WAV (Spitzen jetzt −2,3 dBFS, Lautheit unverändert −16,3/−17,0 LUFS, LEVEL bleibt), neue Dateinamen
  `atempause-lang-2.mp3`, `sternenweite-lang-2.mp3` (Audio-Cache unveränderlich). `make_music_stream.py` warnt jetzt bei Begrenzung.

## Stille Tiefe – Gemini-Stück als kurze, nahtlose Schleife (01.01.2027)
- Nutzer erzeugte das Stück in der Gemini-App (Originaltitel „Beneath the Surface“, ca. 2 Min.) und nahm eine Schleifen-Probe ab
  („Schnittstellen fallen überhaupt nicht auf“). Name „Stille Tiefe“ (Nutzer). Für alle wählbar: `MUSIC_ALT.stilletiefe`, `#trackList`, `TRACK_SHORT`.
- Wiederholt sich alle 117,9 s (Regel „frühestens nach 5 Min.“ bewusst NICHT erfüllt, vom Nutzer so angenommen); läuft bis zum Ende jeder Sitzung.
- Bau: `tools/make_music_cyclic.py tools/originals/musik/stille-tiefe-original.m4a audio/music/stille-tiefe.mp3 120.2` (Algorithmus der
  abgenommenen Probe: 0–120,2 s, letzte 2,3 s in den Anfang überblendet, zyklische Pegelglättung, Spitze −2,5 dBFS) + 1 s Polster vorn/hinten
  aus der Schleife selbst, EINE Kodierung 96 kbit/s, 1,4 MB. App: NICHT gestreamt, sondern dekodierter Puffer mit `loop`, `loopStart = pad`,
  `loopEnd = pad + loop` (loop = 5.199.390 / 44.100 s) – probenexakt, keine Überblendung (eine App-Überblendung würde bei Rhythmus den Takt
  verwischen). MP3-Füllsamples verschieben beide Schleifenpunkte gleich und stören dank Polster nicht. Dekodiert ca. 46 MB.
- Nachgemessen (Chromium, OfflineAudioContext 48 kHz): Sprung an der Naht 0,025 ≤ normaler Maximalsprung 0,033, Versatz 1 Sample.
  Lautheit −15,5 LUFS → LEVEL.music 0,891. Nutzungsrechte an Gemini-Musik ungeprüft (Nutzer wurde hingewiesen).
