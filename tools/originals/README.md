# Originalaufnahmen (nicht in der App ausgeliefert)

Quellen in voller Qualität, damit App-Dateien jederzeit ohne neue ElevenLabs-Kosten neu gebaut werden können.

- `../el_cache/<voice-id>/<hash>.mp3` – jedes TTS-Fragment im ElevenLabs-Original (128 kbit/s), Cache von
  `build_guided.py`. Enthalten: Güte und Mitgefühl, Kurze Pause (alle 4 Stimmen). Wird nach jeder Erzeugung
  mit eingecheckt.
- `atem-vergleich/Stimme-D…G-*.mp3` – vollständige Vergleichsfassungen „Ankommen im Atem“ (128 kbit/s, Hall
  enthalten), Quelle für `audio/atem-*.mp3` über `../rebuild_from_demo.py`.
- `dank/s01–s20.mp3` – Dankbarkeit, je Abschnitt eine Lana-Aufnahme im ElevenLabs-Original (128 kbit/s, 30.12.2026),
  Quelle für `audio/dank-lana.mp3` über `../build_from_sections.py`.
- `chakra/s01–s61.mp3` – Chakra-Reise in den Schlaf, je Abschnitt eine Lana-Aufnahme im ElevenLabs-Original
  (128 kbit/s, Tempo 0,86, 30.12.2026), Quelle für `audio/chakra-lana.mp3` über `../build_from_sections.py`.
- `dank-elias/s01–s20.mp3` und `chakra-elias/s01–s61.mp3` – dieselben Abschnitte mit Elias (128 kbit/s, Tempo 0,9 bzw. 0,86,
  30.12.2026), Quelle für `audio/dank-elias.mp3` und `audio/chakra-elias.mp3` (Aufruf mit `elias` statt `lana`).
- `berg/`, `achtsam/`, `meer/` (Lana) und `berg-elias/`, `achtsam-elias/`, `meer-elias/` – Sei wie ein Berg, Achtsam im Moment,
  Loslassen am Meer, je Abschnitt eine Aufnahme (128 kbit/s, Tempo 0,9, 30.12.2026), Quelle für `audio/<med>-<stimme>.mp3`.
- Chakra-Musik: das gekaufte Original („108 OM Chant: 432 Hz & 639 Hz Healing Frequencies“, Jd Don, ElevenLabs
  Marketplace, WAV, 10 Min.) liegt bewusst NICHT im Repo (Lizenz: keine Weitergabe), sondern auf dem Mac unter
  `~/Cowork/Musik-Originale/`. Nur die fertige App-Schleife `audio/music/chakra-om.mp3` ist eingecheckt.
- `musik/*.mp3` – ElevenLabs-Music-Rohstücke (3–4 Min.): metta, pause, dank (Music v2.5), Restful_Resonance (vom Nutzer);
  `dank-lang.mp3` (7 Min., Music v2.5, 30.12.2026) → `../make_music_stream.py`.
  Schleifen daraus mit `../make_music_loop.py`; neue Stücke mit `../make_music.py`.
- `musik/stille-tiefe-original.m4a` – „Beneath the Surface“ aus der Gemini-App (vom Nutzer erzeugt, AAC-Tonspur verlustfrei
  aus dem Video kopiert, 01.01.2027) → `../make_music_cyclic.py … 120.2` → `audio/music/stille-tiefe.mp3` („Stille Tiefe“).
- `ambience/*.mp3` – ElevenLabs Sound Effects (`eleven_text_to_sound_v3`, 19.12.2026): bach, regen, wald
  (18-s-Schleifen, `loop: true`) und vogel1–3 (4-s-Einzelrufe). App-Dateien daraus kostenlos mit
  `../make_ambience.py --prepare`.

Nicht mehr vorhanden: Originale von Reise durch den Körper und Sanft in den Schlaf, der Atem-Fragmente sowie der
Musik für Atem, Körper und Schlaf (lagen nur in einer gelöschten Cloud-Umgebung).
