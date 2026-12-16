# Projekt „Stille“ – Meditations-Timer

## Stand (Dezember 2026)
- Fertige PWA in `index.html` (alles inline: CSS + JS), `sw.js`, `manifest.webmanifest`, `icons/`.
- Live über GitHub Pages: https://wschmitza.github.io/meditationapp/
- Vom Nutzer auf dem iPhone getestet und abgenommen.

## Funktion
- Großer runder Start/Stopp-Button („Beginnen“ / „Tippen zum Beenden“), Fortschrittsring.
- Ablauf: 1 Min. „Ankommen“ → Gong → Meditation (3–90 Min., Stepper auf dem Hauptscreen)
  → letzte Minute schwillt Meeresrauschen an (kubische Kurve) → Gong → Rauschen klingt in ca. 20 s aus.
- Einstellungen (Sheet, nach unten wischen von überall schließt es):
  Darstellung System/Hell/Dunkel, 5 Klangschalen (Tibetisch 136 Hz, Himalaya 220 Hz, Zen 98 Hz,
  Kristall 261,6 Hz, Japanische Rin 587 Hz) mit Probehören, Lautstärke Gong und Meeresrauschen.
- Klänge werden synthetisiert, keine Audiodateien: `renderBowl()` (additive Synthese, inharmonische
  Teiltöne, je zwei verstimmte Sinus für Schwebung, Klöppel-Rauschen) und `renderOcean()`
  (Pink-/Brown-Noise, Wellenhüllkurven, zeitvariabler Tiefpass, 30-s-Loop mit Überblendung).
  Parameter stehen im Array `BOWLS` in `index.html`.

## Design-Vorgaben (vom Nutzer gewünscht, beibehalten)
- UX nach Apple HIG (Skill: github.com/dickwu/apple-design-skill).
- Farben nach „UI/UX Pro Max“ (github.com/nextlevelbuilder/ui-ux-pro-max-skill):
  hell `#FAF5FF` / Karte `#FFFFFF` / Text `#0F172A` / sekundär `#475569` / Lavendel `#7C3AED`
  (Text `#6D28D9`) / Salbei `#059669` (Text `#047857`);
  dunkel `#0F172A` / Karte `#192134` / Text `#F1F5F9` / sekundär `#94A3B8` / Lavendel `#A78BFA`
  (Text `#C4B5FD`) / Salbei `#34D399`.
- Serif für Display (New York / ui-serif), Systemschrift sonst. Alle Textkontraste ≥ 4,5:1.

## Nächster Schritt: macOS-App
Der Nutzer möchte eine macOS-App und hat Xcode. Zur Wahl standen:
1. Native SwiftUI-App (Empfehlung): gleiche Oberfläche und Farben, Klänge per AVAudioEngine
   (Synthese aus `renderBowl`/`renderOcean` nach Swift portieren), Einstellungen per `@AppStorage`,
   Display wach halten (IOPMAssertion), optional Menüleisten-Symbol.
2. Tauri-Hülle um die bestehende Web-App.
Vor dem Start mit dem Nutzer klären, welcher Weg. Den Mac-Code in einen eigenen Ordner `macos/` legen,
die PWA unverändert lassen.

## Arbeitsweise mit dem Nutzer
- Antworten auf Deutsch, strukturiert, direkt; Quellen am Ende verlinken.
