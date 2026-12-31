"""Führt die Manifeste mehrerer Stimmen zusammen und streckt die Pausen, bis die erste Stimme genau die Ziellänge hat;
weitere Stimmen bekommen `ps` (kürzt den Teil jeder Pause über 4 s) für dieselbe Länge. Gestreckt werden nur Pausen > 8 s
außerhalb des Ausklangs. Schreibt Skript (Pausen) und tools/guided_manifest_<id>.json.
Aufruf: python3 tools/fit_length.py tools/guided/meditation-<id>.json <Minuten> man-lana.json man-elias.json …"""
import json, sys
G_GONG, G_LEAD, G_MICRO, G_TAIL, G_FLOOR = 1, 7, 1.8, 4, 4
script, minutes, mans = sys.argv[1], float(sys.argv[2]), [json.load(open(f)) for f in sys.argv[3:]]
s = json.load(open(script, encoding="utf-8")); target = minutes * 60

def t_end(sections, clips, ps=1):
    t, k = G_GONG + G_LEAD, 0
    for sec in sections:
        for i in range(sec["n"]):
            t += clips[k][1] + (G_MICRO if i < sec["n"] - 1 else 0); k += 1
        p = sec["pause"]; t += p if p <= G_FLOOR else G_FLOOR + (p - G_FLOOR) * ps
    return t + G_TAIL

base = mans[0]; secs = base["sections"]; clips0 = next(iter(base["sprites"].values()))["clips"]
orig = [a["pause"] for a in s["abschnitte"]]
lo, hi = 0.1, 5.0
for _ in range(60):
    f = (lo + hi) / 2
    for sec, p in zip(secs, orig):
        sec["pause"] = round(p * f) if p > 8 and not sec.get("closing") else p
    (lo, hi) = (f, hi) if t_end(secs, clips0) < target else (lo, f)
for a, sec in zip(s["abschnitte"], secs): a["pause"] = sec["pause"]
print(f"Faktor {f:.3f}, {base['sprites'].keys()} {t_end(secs, clips0) / 60:.2f} Min.")
for m in mans[1:]:
    v, sp = next(iter(m["sprites"].items()))
    lo, hi = 0.3, 1.5
    for _ in range(60):
        ps = (lo + hi) / 2
        (lo, hi) = (lo, ps) if t_end(secs, sp["clips"], ps) > target else (ps, hi)
    sp["ps"] = round(ps, 4); base["sprites"][v] = sp
    print(v, "ps", sp["ps"], f"{t_end(secs, sp['clips'], sp['ps']) / 60:.2f} Min.")
base.pop("voices", None)
open(script, "w", encoding="utf-8").write(json.dumps(s, ensure_ascii=False, indent=2) + "\n")
open(f"tools/guided_manifest_{base['id']}.json", "w").write(json.dumps(base, ensure_ascii=False, separators=(",", ":")))
