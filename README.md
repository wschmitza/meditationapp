# Stille – Meditations-Timer (PWA)

Ein einfacher Meditations-Timer mit einem großen Start/Stopp-Button.

## Ablauf
1. **Ankommen** – eine Minute Stille.
2. **Gong** – die Meditation beginnt.
3. **Ausklang** – in der letzten Minute schwillt langsam Meeresrauschen an.
4. **Gong** am Ende, danach klingt das Rauschen in rund 20 Sekunden aus.

## Geführte Meditationen
Über das Blatt-Symbol oben wählst du eine geführte Meditation und eine Stimme. Der Hauptscreen
zeigt die Auswahl dann als kleine Leiste; das × führt zurück zum stillen Timer.
- **Ankommen im Atem** (ca. 11–12 Min.): Atem beobachten, zählen, freundlich zurückkehren
- **Reise durch den Körper** (ca. 11–13 Min.): Bodyscan von den Füßen bis zum Scheitel
- **Sanft in den Schlaf** (ca. 15 Min.): Einschlafmeditation ohne Schlussgong; der Bildschirm
  wird nach 20 Sekunden fast schwarz (Tippen hellt kurz auf), das Meeresrauschen verebbt am Ende
- **Fest wie ein Berg** (15 Min.): ruhig und standfest, während Wetter, Gedanken und Gefühle vorüberziehen
- **Achtsam im Moment** (20 Min.): offenes Gewahrsein für Körper, Geräusche, Gedanken und Gefühle
- **Loslassen am Meer** (20 Min.): den Tag am Abend Welle für Welle loslassen
- **Guter Morgen** (10 Min.): wach werden und mit einer Absicht in den Tag gehen
- **Stress und Unruhe** (8 Min.): akute Hilfe mit doppeltem Einatmen und langem Ausatmen
- **Selbstmitgefühl** (15 Min.): freundlich mit dir selbst, gerade nach Fehlern
- **Yoga Nidra** (25 Min.): tiefe Ruhe im Liegen, wach bleiben, mit Schlussgong
- Vier Stimmen: Elias, Thomas, Lana, Kathy – mit Hörprobe (Dankbarkeit, Berg, Achtsamkeit, Meer und Chakra-Reise gibt es nur mit Lana und Elias, Morgen, Stress, Selbstmitgefühl und Yoga Nidra nur mit Elias)
- Ablauf: Gong → Anleitung mit langen Stille-Pausen → Meeresrauschen zum Schluss → Gong
- Optional leise **Hintergrundmusik**, je Meditation ein eigenes Stück (ElevenLabs Music); setzt erst
  nach dem ersten Gong ein und tritt zum Schluss zurück; ein- und ausschaltbar
- Stimmen und Musik sind **KI-generiert** (ElevenLabs). Jede Meditation wird beim ersten Start
  geladen (etwa 2 MB) und ist danach offline verfügbar.

## Pause und dunkler Bildschirm
- Tippen auf die Schale hält an, nochmal Tippen setzt fort; „Meditation beenden“ erscheint nur in der Pause
- Ab 10 Minuten wird der Bildschirm nach kurzer Zeit fast schwarz (Akku); Tippen hellt ihn auf

## Verlauf
- Zu finden in den Einstellungen
- Liste aller Sitzungen nach Monaten: Datum, Uhrzeit, Dauer, „vollständig“ oder „vorzeitig beendet“
- Minuten dieser Woche, Gesamtzeit, Anzahl der Sitzungen
- Optionale Notiz pro Sitzung; einzelne Einträge oder der ganze Verlauf lassen sich löschen
- Bewusst ohne Serien, Abzeichen oder Ziele; gespeichert nur auf dem Gerät

## Einstellungen
- Meditationsdauer (3–90 Min.) direkt auf dem Hauptscreen
- Fünf Klangschalen: Tibetische Schale, Himalaya-Schale, Große Zen-Schale, Kristallschale, Japanische Rin
- Getrennte Lautstärke für Stimme, Hintergrundmusik, Gong und Meeresrauschen

Alle Klänge werden per Web Audio im Gerät erzeugt (additive Synthese mit inharmonischen
Teiltönen und Schwebung; gefiltertes Rauschen mit Wellenhüllkurven). Audiodateien gibt
es nur für die Stimmen der geführten Meditationen (`audio/`); die App funktioniert nach dem
ersten Laden offline.

## Installation auf dem iPhone
1. GitHub Pages aktivieren: *Settings → Pages → Branch `main` / root*.
2. Die Seite `https://wschmitza.github.io/meditationapp/` in Safari öffnen.
3. Teilen → „Zum Home-Bildschirm“.

Hinweis: Während einer Sitzung hält die App den Bildschirm wach (Screen Wake Lock).
Wird das iPhone manuell gesperrt, kann iOS Web-Apps die Audiowiedergabe anhalten.

## Design
- UX/Komponenten nach Apples Human Interface Guidelines (Skill: dickwu/apple-design-skill)
- Farben, Stil und Typo-Richtung nach „UI/UX Pro Max“ (nextlevelbuilder/ui-ux-pro-max-skill),
  Kategorie *Meditation & Mindfulness* (hell) bzw. *Sleep Tracker* (dunkel)
- Hell- und Dunkelmodus: folgt standardmäßig dem System, in den Einstellungen umschaltbar (System · Hell · Dunkel)
