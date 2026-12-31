"""Fügt Manifeste neuer Meditationen in GUIDED (index.html) ein, Reihenfolge nach ORDER (Tageszeit).
Aufruf: python3 tools/insert_guided.py index.html tools/guided_manifest_<id>.json …   (--fake = Platzhalter aus „Berg“ für Kartenvorschau)"""
import json, re, sys
p = sys.argv[1]; h = open(p, encoding="utf-8").read()
m = re.search(r"^const GUIDED = (.*);$", h, re.M); g = json.loads(m.group(1))
ORDER = ["atem", "morgen", "pause", "stress", "gehen", "koerper", "metta", "selbst", "gefuehle", "dank", "neubeginn", "berg", "achtsam", "meer", "nidra", "schlaf", "chakra"]
new = []
if sys.argv[2] == "--fake":
    b = next(x for x in g["meditations"] if x["id"] == "berg")
    for i, t in [("morgen", "Guten Morgen"), ("stress", "Stress und Unruhe"), ("selbst", "Selbstmitgefühl"), ("nidra", "Yoga Nidra")]:
        new.append({"id": i, "title": t, "sections": b["sections"], "sprites": {"elias": b["sprites"]["elias"]}})
else:
    for f in sys.argv[2:]:
        d = json.load(open(f, encoding="utf-8")); d.pop("voices", None); new.append(d)
ids = {x["id"] for x in new}
meds = [x for x in g["meditations"] if x["id"] not in ids] + new
g["meditations"] = sorted(meds, key=lambda x: ORDER.index(x["id"]))
h = h[:m.start(1)] + json.dumps(g, ensure_ascii=False, separators=(",", ":")) + h[m.end(1):]
open(p, "w", encoding="utf-8").write(h)
print([x["id"] for x in g["meditations"]])
