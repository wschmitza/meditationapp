"""Erzeugt die Linien-Motive der Meditationskarten als SVG (currentColor).

python3 tools/motifs.py --write   (braucht shapely: pip install shapely) schreibt MOTIF und den Körper-Umriss (clipPath c-koerper) in index.html.

Bewegliche Teile tragen Daten für das Modul `Motive` in index.html:
  <g class="frond" data-p="x0,y0,…,x3,y3">  Stängel als kubische Bézierkurve (Fuß → Spitze); .stem = Linie,
                                            [data-t] = Teil, das bei t (0…1) am Stängel sitzt
  .seed data-s="x,y,winkel,frei"  Pusteblumen-Samen · .stone data-y · .petal data-a (Grad) · .fig-* Körper
"""
import json, math, os, re, sys, random

def f(x): return f"{x:.1f}".rstrip("0").rstrip(".")


def frond_open(P): return '<g class="frond" data-p="' + ",".join(f(c) for q in P for c in q) + '">'
def stem_path(P, w):
    return (f'<path class="m-line stem" d="M{f(P[0][0])} {f(P[0][1])}C{f(P[1][0])} {f(P[1][1])} {f(P[2][0])} {f(P[2][1])} '
            f'{f(P[3][0])} {f(P[3][1])}" stroke-width="{w}"/>')


def dandelion():
    random.seed(4)
    cx, cy, R = 172, 46, 25
    out = []
    # Stängel, leicht geschwungen, läuft unten aus dem Bild
    P = [(cx - 20, cy + 70), (cx - 12, cy + 48), (cx - 2, cy + 30), (cx, cy + 5)]
    out.append(frond_open(P) + stem_path(P, 1.3) + '<g data-t="1">')
    seeds = []
    n = 36
    for i in range(n):
        a = -math.pi / 2 + i * 2 * math.pi / n + random.uniform(-0.04, 0.04)
        deg = math.degrees(a) % 360
        if 300 < deg < 345:        # Lücke oben rechts: diese Samen sind fortgeflogen
            continue
        seeds.append((a, R * random.uniform(0.9, 1.04), 1.0))
    # fortfliegende Samen
    drift = [(-0.42, 38, 0.85, 10), (-0.3, 54, 0.7, 25), (-0.45, 68, 0.55, -15), (-0.25, 80, 0.4, 35)]
    for a, dist, op, rot in drift:
        x, y = cx + dist * math.cos(a), cy + dist * math.sin(a) - dist * 0.05
        seeds.append(("free", x, y, a + math.radians(rot), op))

    def seed(x0, y0, a, length, op):
        x1, y1 = x0 + length * math.cos(a), y0 + length * math.sin(a)
        s = [f'<path d="M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}" opacity="{op}"/>']
        rays = 5
        for k in range(rays):
            b = a + math.radians(-58 + k * 116 / (rays - 1))
            ln = 4.6 if k in (0, rays - 1) else 5.4
            s.append(f'<path d="M{f(x1)} {f(y1)}l{f(ln*math.cos(b))} {f(ln*math.sin(b))}" opacity="{op}"/>')
        return s

    g = ['<g class="m-line" stroke-width="0.7" stroke-opacity="0.8">']
    free = []
    tag = lambda x, y, a, fr: f'<g class="seed" data-s="{f(x)},{f(y)},{a:.2f},{fr}">'
    for sd in seeds:
        mark = len(g)
        if sd[0] == "free":
            _, x, y, a, op = sd
            # Samenkorn + kurzer Stiel, Schirmchen in Flugrichtung
            bx, by = x - 11 * math.cos(a), y - 11 * math.sin(a)
            g.append(f'<circle class="m-dot" cx="{f(bx)}" cy="{f(by)}" r="1.1" opacity="{op}"/>')
            g += seed(bx, by, a, 11, op)
            free.append(tag(bx, by, a, 1) + "".join(g[mark:]) + "</g>"); del g[mark:]
        else:
            a, r, op = sd
            bx, by = cx + 4.5 * math.cos(a), cy + 4.5 * math.sin(a)
            g += [tag(bx, by, a, 0)] + seed(bx, by, a, r - 4.5, op) + ["</g>"]
    g.append("</g>")
    out += g
    out.append(f'<circle class="m-dot" cx="{cx}" cy="{cy}" r="3.4"/></g></g>')
    out.append('<g class="m-line" stroke-width="0.7" stroke-opacity="0.8">' + "".join(free) + "</g>")
    return "".join(out)


def fern(P, size=25, r0=10, curl=1):
    """Farnwedel entlang der Bézierkurve P, Spitze rollt sich ein (curl = Drehsinn)."""
    def bez(t):
        u = 1 - t
        x = u**3*P[0][0] + 3*u*u*t*P[1][0] + 3*u*t*t*P[2][0] + t**3*P[3][0]
        y = u**3*P[0][1] + 3*u*u*t*P[1][1] + 3*u*t*t*P[2][1] + t**3*P[3][1]
        dx = 3*u*u*(P[1][0]-P[0][0]) + 6*u*t*(P[2][0]-P[1][0]) + 3*t*t*(P[3][0]-P[2][0])
        dy = 3*u*u*(P[1][1]-P[0][1]) + 6*u*t*(P[2][1]-P[1][1]) + 3*t*t*(P[3][1]-P[2][1])
        return x, y, math.atan2(dy, dx)
    # Spirale, tangential an die Spitze angesetzt
    ex, ey, ea = bez(1)
    n = ea + curl * math.pi / 2
    ccx, ccy = ex + r0 * math.cos(n), ey + r0 * math.sin(n)
    sp = []
    for i in range(0, 120, 2):
        th = i * 0.09
        r, ang = r0 * math.exp(-0.2 * th), n + math.pi + curl * th
        sp.append(f"{f(ccx + r * math.cos(ang))} {f(ccy + r * math.sin(ang))}")
    out = [frond_open(P), stem_path(P, 1.2), f'<path class="m-line" data-t="1" d="M{"L".join(sp)}" stroke-width="1.2"/>', '<g class="m-leaf">']
    t = 0.12
    while t < 0.93:
        x, y, a = bez(t)
        L = size * (1 - t) ** 0.9 + size * 0.14
        for sgn in (1, -1):
            b = a + sgn * math.radians(62)
            w = L * 0.3
            tx, ty = x + L * math.cos(b), y + L * math.sin(b)
            nx, ny = -math.sin(b), math.cos(b)
            mx, my = x + 0.5 * L * math.cos(b), y + 0.5 * L * math.sin(b)
            out.append(f'<path data-t="{t:.2f}" d="M{f(x)} {f(y)}Q{f(mx + nx*w)} {f(my + ny*w)} {f(tx)} {f(ty)}'
                       f'Q{f(mx - nx*w)} {f(my - ny*w)} {f(x)} {f(y)}Z"/>')
        t += 0.07 + 0.03 * t
    out.append("</g></g>")
    return "".join(out)


BX, BY, BS = 170, 92, 0.92  # Mittelachse, Boden und Größe der Figur

def sym(d):
    """Pfad mit x relativ zur Mittelachse → absolute Koordinaten."""
    out, i = [], 0
    for tok in re.findall(r"[A-Za-z]|-?[\d.]+", d):
        if tok.isalpha(): out.append(tok); i = 0
        else: out.append(f(BX + float(tok) * BS if i % 2 == 0 else BY + (float(tok) - BY) * BS)); i += 1
    return " ".join(out)

BODY = {
    "legs": "M-13 70C-27 69 -44 77 -45.5 85C-46 91.5 -34 92 -21 90.5C-8 89 8 89 21 90.5C34 92 46 91.5 45.5 85C44 77 27 69 13 70Z",
    "torso": "M-4.6 30C-4.6 34.5 -8 36 -14 37.5C-20 39 -21.5 43 -20 49C-17.5 57 -13.5 62 -14 73C-8 77 8 77 14 73C13.5 62 17.5 57 20 49C21.5 43 20 39 14 37.5C8 36 4.6 34.5 4.6 30Z",
    "armL": "M-15 37.3C-22 38.5 -24.5 44 -26 52C-27.5 59 -31 64 -29.5 69C-28 73.5 -17 76.5 -5 79.5C-2 80 -1 76.5 -4 75.3C-12 72.5 -20 70 -20.5 66.5C-20 62 -17.5 56 -16.5 49Z",
    "armR": "M15 37.3C22 38.5 24.5 44 26 52C27.5 59 31 64 29.5 69C28 73.5 17 76.5 5 79.5C2 80 1 76.5 4 75.3C12 72.5 20 70 20.5 66.5C20 62 17.5 56 16.5 49Z",
    "head": "M0 11.5C6 11.5 8.6 15.5 8.4 20.5C8.2 26.5 4.6 32 0 32C-4.6 32 -8.2 26.5 -8.4 20.5C-8.6 15.5 -6 11.5 0 11.5Z",
    "knot": "M-4.3 12.4C-5 8.4 -2.6 6 0 6C2.6 6 5 8.4 4.3 12.4C2 11.2 -2 11.2 -4.3 12.4Z",
}

def body():
    """Sitzende, stark stilisierte Figur zwischen zwei Farnwedeln – für die Reise durch den Körper."""
    P = lambda k: f'<path class="m-fill" d="{sym(BODY[k])}"/>'
    line = lambda d, o=0.6, w=0.9: f'<path class="m-line" d="{sym(d)}" stroke-width="{w}" stroke-opacity="{o}"/>'
    out = [fern([(134, 108), (124, 80), (112, 58), (86, 47)], 19, 7, -1),
           fern([(207, 108), (216, 86), (225, 68), (245, 60)], 15, 5.5, 1)]
    out.append(f'<path class="m-line" d="M{BX-74} 92C{BX-30} 90.5 {BX+30} 93.5 {BX+74} 92" stroke-width="0.9" stroke-opacity="0.6"/>')
    out.append(f'<circle class="m-line fig-halo" cx="{BX}" cy="25.8" r="15.2" stroke-width="0.8" stroke-opacity="0.45"/>')
    out.append('<g class="fig">' + P("legs")
               + line("M-38 88.6C-22 88 -4 85.5 13 80.5M38 88.6C29 88.3 19 87 9 84.6")       # gekreuzte Unterschenkel
               + '<g class="fig-chest">' + P("torso")
               + P("armL") + P("armR") + "</g>"
               + '<g class="fig-head">' + P("knot") + P("head")
               + line("M-5 21.6C-4 22.6 -2.6 22.6 -1.7 21.8M1.7 21.8C2.6 22.6 4 22.6 5 21.6M-1.7 27.2C-0.6 27.9 0.6 27.9 1.7 27.2", 0.65, 0.7)  # geschlossene Augen, Lächeln
               + "</g></g>")
    out.append(f'<g clip-path="url(#c-koerper)"><rect class="fig-scan" x="{BX-50}" y="92" width="100" height="40" fill="url(#g-scan)" opacity="0"/></g>')
    return "".join(out)


def lavender():
    """Lavendelzweig mit schmaler Mondsichel – für die Einschlafmeditation."""
    out = []
    # Mondsichel oben rechts
    mx, my, r1 = 214, 30, 13
    c2x, c2y, r2 = mx - 6.5, my - 3.5, 11.5
    outer = [(mx + r1 * math.cos(a), my + r1 * math.sin(a)) for a in [i * math.pi / 180 for i in range(-180, 180, 3)]]
    outer = [q for q in outer if math.hypot(q[0] - c2x, q[1] - c2y) > r2]
    # zusammenhängend ordnen (Bogen rechts), von oben nach unten
    outer.sort(key=lambda q: math.atan2(q[1] - my, q[0] - mx))
    inner = [(c2x + r2 * math.cos(a), c2y + r2 * math.sin(a)) for a in [i * math.pi / 180 for i in range(-180, 180, 3)]]
    inner = [q for q in inner if math.hypot(q[0] - mx, q[1] - my) < r1]
    inner.sort(key=lambda q: -math.atan2(q[1] - c2y, q[0] - c2x))
    pts = outer + inner
    out.append('<path class="m-fill-moon moon" d="M' + "L".join(f"{f(x)} {f(y)}" for x, y in pts) + 'Z"/>')

    def stem(x0, y0, x1, y1, bend, florets, lean):
        # quadratische Kurve als Stängel
        cx, cy = (x0 + x1) / 2 + bend, (y0 + y1) / 2
        P = [(x0, y0), (x0 + 2/3*(cx-x0), y0 + 2/3*(cy-y0)), (x1 + 2/3*(cx-x1), y1 + 2/3*(cy-y1)), (x1, y1)]
        out.append(frond_open(P) + stem_path(P, 1.2))
        def pt(t):
            u = 1 - t
            x = u*u*x0 + 2*u*t*cx + t*t*x1; y = u*u*y0 + 2*u*t*cy + t*t*y1
            dx = 2*u*(cx-x0) + 2*t*(x1-cx); dy = 2*u*(cy-y0) + 2*t*(y1-cy)
            return x, y, math.atan2(dy, dx)
        g = ['<g class="m-leaf">']
        for i in range(florets):
            t = 0.52 + 0.48 * i / (florets - 1)
            x, y, a = pt(t)
            size = 5.2 - 2.6 * i / (florets - 1)
            for sgn in (1, -1):
                b = a + sgn * math.radians(lean)
                ex, ey = x + size * math.cos(b), y + size * math.sin(b)
                g.append(f'<ellipse data-t="{t:.2f}" cx="{f((x+ex)/2)}" cy="{f((y+ey)/2)}" rx="{f(size*0.62)}" ry="{f(size*0.34)}" '
                         f'transform="rotate({f(math.degrees(b))} {f((x+ex)/2)} {f((y+ey)/2)})"/>')
        x, y, a = pt(1.0)
        g.append(f'<ellipse data-t="1" cx="{f(x + 1.6*math.cos(a))}" cy="{f(y + 1.6*math.sin(a))}" rx="2.4" ry="1.5" '
                 f'transform="rotate({f(math.degrees(a))} {f(x + 1.6*math.cos(a))} {f(y + 1.6*math.sin(a))})"/>')
        g.append("</g></g>")
        out.extend(g)

    stem(118, 112, 150, 14, -8, 9, 38)
    stem(112, 112, 112, 30, -16, 8, 40)
    stem(124, 112, 176, 40, 4, 7, 36)
    # zwei schmale Blätter am Grund
    out.append('<path class="m-fill" d="M117 100C104 90 94 88 84 80C96 94 106 98 117 100Z"/>')
    out.append('<path class="m-fill" d="M121 98C134 90 142 90 152 84C142 96 132 98 121 98Z"/>')
    return "".join(out)

def lotus():
    """Lotusblüte auf dem Wasser – für die Metta-Meditation."""
    cx, by = 168, 74
    out = []
    def petal(angle, length, width, cls="m-fill"):
        # Blütenblatt als zwei Bézierkurven von der Basis zur Spitze, um 'angle' (Grad, 0 = oben) gedreht
        a = math.radians(angle)
        tx, ty = cx + length * math.sin(a), by - length * math.cos(a)
        nx, ny = math.cos(a), math.sin(a)
        c1 = (cx + 0.45 * (tx - cx) + width * nx, by + 0.45 * (ty - by) + width * ny)
        c2 = (cx + 0.45 * (tx - cx) - width * nx, by + 0.45 * (ty - by) - width * ny)
        return (f'<path class="{cls} petal" data-a="{angle}" d="M{cx} {by}Q{f(c1[0])} {f(c1[1])} {f(tx)} {f(ty)}'
                f'Q{f(c2[0])} {f(c2[1])} {cx} {by}Z"/>')
    for ang, ln, w in [(-78, 34, 9), (78, 34, 9), (-52, 42, 11), (52, 42, 11), (-24, 50, 12), (24, 50, 12)]:
        out.append(petal(ang, ln, w))
    out.append(petal(0, 56, 13))
    # Wasserlinien
    out.append(f'<g class="m-line" stroke-width="0.9" stroke-opacity="0.7">'
               f'<ellipse class="ring" cx="{cx}" cy="{by+9}" rx="40" ry="7" opacity="0"/><ellipse class="ring" cx="{cx}" cy="{by+9}" rx="40" ry="7" opacity="0"/>'
               f'<path class="wave" d="M{cx-58} {by+8}C{cx-40} {by+4} {cx-22} {by+12} {cx-4} {by+8}"/>'
               f'<path class="wave" d="M{cx+6} {by+8}C{cx+24} {by+4} {cx+42} {by+12} {cx+60} {by+8}"/>'
               f'<path class="wave" d="M{cx-34} {by+18}C{cx-16} {by+14} {cx+14} {by+22} {cx+36} {by+17}" stroke-opacity="0.45"/></g>')
    for x, y, r in [(cx - 46, 22, 1.1), (cx + 50, 28, 0.9), (cx + 30, 12, 0.7)]:
        out.append(f'<circle class="m-dot mote" cx="{x}" cy="{y}" r="{r}" opacity="0.6"/>')
    return "".join(out)


def cairn():
    """Kleiner Steinturm – für die kurze Pause."""
    cx, gy = 166, 92
    stones = [(44, 12, 0), (34, 10, -3), (25, 8.5, 2), (17, 7, -1), (10, 5.5, 1)]  # Halbachsen, Versatz
    out, y = [f'<ellipse class="aura" cx="{cx}" cy="66" rx="74" ry="48" fill="url(#g-aura)" opacity="0"/>'], gy
    for rx, ry, dx in stones:
        y -= ry
        out.append(f'<ellipse class="m-fill" cx="{cx + dx}" cy="{f(y)}" rx="{rx/2:.1f}" ry="{ry/2*1.0:.1f}"/>'
                   .replace(f'rx="{rx/2:.1f}"', f'rx="{f(rx/2*1.6)}"').replace(f'ry="{ry/2*1.0:.1f}"', f'ry="{f(ry*0.62)}"'))
        # Stein + Glut darüber (unsichtbar, bis die Szene sie anfacht)
        out[-1] = (f'<g class="stone" data-c="{cx + dx},{f(y)}">' + out[-1]
                   + f'<ellipse class="glut" cx="{cx + dx}" cy="{f(y)}" rx="{f(rx * 0.8)}" ry="{f(ry * 0.62)}" fill="url(#g-glut)" opacity="0"/></g>')
        y -= ry * 0.2
    out.append(f'<path class="m-line" d="M{cx-70} {gy}C{cx-30} {gy-2} {cx+30} {gy+2} {cx+70} {gy}" stroke-width="0.9" stroke-opacity="0.7"/>')
    # Grashalme
    for x, tx, h in [(cx + 44, 8, 16), (cx + 48, -2, 14), (cx - 48, -8, 13)]:
        P = [(x, gy), (x + 1, gy - h * 0.4), (x + tx * 0.4, gy - h * 0.75), (x + tx, gy - h)]
        out.append(frond_open(P) + stem_path(P, 0.9) + "</g>")
    for x, yy, r in [(cx + 34, 30, 1.0), (cx - 40, 40, 0.8)]:
        out.append(f'<circle class="m-dot mote" cx="{x}" cy="{yy}" r="{r}" opacity="0.6"/>')
    return "".join(out)


def sun():
    """Aufgehende Sonne über sanften Hügeln – für die Dankbarkeit."""
    cx, gy, r = 168, 80, 20
    out = [f'<ellipse class="aura" cx="{cx}" cy="{gy - 6}" rx="70" ry="44" fill="url(#g-aura)" opacity="0"/>',
           f'<clipPath id="c-dank"><rect x="80" y="0" width="180" height="{gy}"/></clipPath>',
           f'<g class="sun" clip-path="url(#c-dank)"><circle class="m-fill" cx="{cx}" cy="{gy}" r="{r}"/>']
    # Strahlen: kurze Linien rund um die Sonne, nur über dem Horizont
    for ang in range(-80, 81, 20):
        a = math.radians(ang)
        x0, y0 = cx + (r + 6) * math.sin(a), gy - (r + 6) * math.cos(a)
        x1, y1 = cx + (r + 15) * math.sin(a), gy - (r + 15) * math.cos(a)
        out.append(f'<path class="m-line ray" data-a="{ang}" d="M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}" stroke-width="1.1" stroke-linecap="round"/>')
    out.append("</g>")
    # Hügel und Horizont
    out.append(f'<g class="m-line" stroke-width="0.9" stroke-opacity="0.75">'
               f'<path d="M{cx-74} {gy}C{cx-40} {gy-1} {cx+40} {gy+1} {cx+74} {gy}"/>'
               f'<path d="M{cx-70} {gy+9}C{cx-44} {gy+1} {cx-18} {gy+3} {cx+4} {gy+10}" stroke-opacity="0.55"/>'
               f'<path d="M{cx-6} {gy+12}C{cx+18} {gy+4} {cx+44} {gy+5} {cx+68} {gy+12}" stroke-opacity="0.45"/></g>')
    # zwei Halme vorn
    for x, tx, h in [(cx - 50, -6, 15), (cx - 46, 3, 12)]:
        P = [(x, gy + 8), (x + 1, gy + 8 - h * 0.4), (x + tx * 0.4, gy + 8 - h * 0.75), (x + tx, gy + 8 - h)]
        out.append(frond_open(P) + stem_path(P, 0.9) + "</g>")
    for x, y, rr in [(cx - 44, 24, 1.0), (cx + 48, 30, 0.9), (cx + 26, 12, 0.7)]:
        out.append(f'<circle class="m-dot mote" cx="{x}" cy="{y}" r="{rr}" opacity="0.6"/>')
    return "".join(out)


CHAKRA = ["#E5484D", "#F76B15", "#FFC53D", "#46A758", "#3E9BE6", "#5B5BD6", "#A855F7"]  # Wurzel → Krone


# Vitruvianischer Mensch (nach Leonardo): Quadrat = Körpergröße = Armspanne, Kreis um den Nabel, Füße auf dem Kreisgrund
VX, VB, VH = 168, 93, 72          # Mittelachse, Fußlinie, Körpergröße
VR = 0.6 * VH                     # Kreisradius = Nabelhöhe
VN = VB - VR                      # Nabel = Kreismitte

def limb(pts):
    """Sich verjüngende Gliedmaße: Folge von (x, y, halbe Breite) → Fläche (shapely)."""
    from shapely.geometry import Point
    from shapely.ops import unary_union
    caps = [Point(x, y).buffer(w, 24) for x, y, w in pts]
    return unary_union([a.union(b).convex_hull for a, b in zip(caps, caps[1:])])

def mirror(g):
    from shapely import affinity
    from shapely.ops import unary_union
    return unary_union([g, affinity.scale(g, -1, 1, origin=(VX, 0))])

def geo_path(g):
    polys = getattr(g, "geoms", [g])
    d = []
    for poly in polys:
        for ring in [poly.exterior, *poly.interiors]:
            c = list(ring.simplify(0.05).coords)[:-1]
            d.append("M" + "L".join(f"{f(x)} {f(y)}" for x, y in c) + "Z")
    return "".join(d)

def along(p0, p1, prof):
    """Gliedmaße von p0 nach p1: prof = [(t, halbe Breite, Wölbung quer zur Richtung)] → Fläche."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy); nx, ny = -dy / L, dx / L
    return limb([(p0[0] + t * dx + b * nx, p0[1] + t * dy + b * ny, w) for t, w, b in prof])

def hand(c, ang, rx=2.15, ry=1.3):
    from shapely.geometry import Point
    from shapely import affinity
    e = affinity.scale(Point(0, 0).buffer(1, 32), rx, ry)
    return affinity.translate(affinity.rotate(e, ang), *c)

ARM = [(0, 2.55, 0), (0.18, 2.1, 0.15), (0.45, 1.5, 0), (0.58, 1.65, 0.05), (0.93, 1.0, 0)]          # Schulter … Handgelenk
LEG = [(0, 3.9, 0), (0.25, 3.15, -0.2), (0.52, 2.05, 0), (0.66, 2.3, 0), (0.97, 1.15, 0)]       # Hüfte … Knöchel

def blob(circles):
    from shapely.geometry import Point
    from shapely.ops import unary_union
    return unary_union([Point(cx, cy).buffer(r, 32) for cx, cy, r in circles])

def ellipse(cx, cy, rx, ry, ang=0):
    from shapely.geometry import Point
    from shapely import affinity
    return affinity.translate(affinity.rotate(affinity.scale(Point(0, 0).buffer(1, 32), rx, ry), ang), cx, cy)

def deer(x0, gy, s=1.1):
    """Ruhendes Rehkitz, liegend, Kopf erhoben, Blick nach rechts (zur Figur). → (Fläche, Tupfen)"""
    from shapely.ops import unary_union
    from shapely import affinity
    g = unary_union([
        ellipse(0, -4.8, 10, 5.0), ellipse(-2, -6.4, 8, 4.1), ellipse(-6.5, -5.4, 5.2, 5.1),   # Rumpf, Rücken, Keule
        ellipse(6.4, -5.4, 4.2, 4.6),                                          # Brust
        limb([(7.2, -7.4, 3.2), (10.4, -12.4, 2.2)]),                          # Hals
        ellipse(12.6, -14.2, 3.2, 2.4, 25),                                    # Kopf
        limb([(13.0, -14.0, 2.0), (16.4, -12.0, 1.0)]),                        # Schnauze
        ellipse(10.2, -17.4, 2.9, 1.15, -125), ellipse(13.8, -17.8, 2.9, 1.15, -62),   # Ohren
        limb([(6.0, -0.9, 1.1), (13.0, -0.7, 0.8)]),                           # untergeschlagener Vorderlauf
        ellipse(-11.6, -8.0, 1.6, 0.9, -35),                                   # Wedel
    ]).buffer(0.3, 16).buffer(-0.3, 16)
    T = lambda geo: affinity.translate(affinity.scale(geo, s, s, origin=(0, 0)), x0, gy)
    spots = [(x0 + s * dx, gy + s * dy) for dx, dy in [(-4.6, -8.0), (-0.6, -8.9), (3.4, -8.3), (-2.4, -6.0), (1.4, -6.1)]]
    return T(g), spots

def chakra_scene(animal=True):
    """Umgebung der Chakra-Karte: alter Baum links, ruhendes Reh, Gebüsch rechts, Bodenlinie – zurückhaltend, eigene Farbe."""
    from shapely.geometry import box
    from shapely.ops import unary_union
    gy = VB
    trunk = unary_union([limb([(60, gy + 1, 3.0), (61.5, gy - 12, 2.2), (59.5, gy - 26, 1.7), (58, gy - 40, 1.2)]),
                         limb([(61, gy - 17, 1.4), (70, gy - 28, 1.0), (79, gy - 36, 0.7)]),
                         limb([(60, gy - 24, 1.2), (50, gy - 34, 0.8), (42, gy - 40, 0.6)]),
                         limb([(58.5, gy - 33, 0.9), (66, gy - 48, 0.6)])])
    random.seed(7)
    cc = [(60, 40, 15), (48, 43, 11), (72, 43, 11)]
    for i in range(16):                                   # Laub: Kreise entlang einer flachen Ellipse
        t = i / 16 * 2 * math.pi
        cc.append((60 + 31 * math.cos(t), 39 + 15 * math.sin(t) * (0.8 if math.sin(t) > 0 else 1), random.uniform(6, 8.5)))
    crown = blob(cc).buffer(0.8, 32).buffer(-0.8, 32)
    from shapely.geometry import Polygon
    crown = Polygon(crown.exterior)                       # ohne Löcher im Laub
    trunk = trunk.difference(crown.buffer(0.4))            # Äste verschwinden im Laub
    bush = blob([(222, gy - 3, 6), (231, gy - 6, 8), (241, gy - 4, 6.5), (249, gy - 1.5, 4)]).intersection(box(0, 0, 260, gy))
    bush_l = blob([(26, gy - 2.5, 5), (34, gy - 4, 6), (41, gy - 1.5, 3.5)]).intersection(box(0, 0, 260, gy))
    out = ['<g class="scenery">',
           f'<path class="m-line" d="M14 {gy}C40 {gy - 1} 80 {gy + 0.6} 132 {gy}M204 {gy}C220 {gy - 0.6} 238 {gy + 0.5} 258 {gy}" stroke-width="0.9" stroke-opacity="0.6"/>',
           f'<path class="m-fill" d="{geo_path(trunk)}"/>',
           f'<path class="m-fill crown" d="{geo_path(crown)}"/>',
           f'<path class="m-fill" d="{geo_path(bush_l)}"/>',
           f'<path class="m-fill" d="{geo_path(bush)}"/>']
    # Gräser am Gebüsch
    for x, tx, h in [(214, -5, 11), (217, 2, 13), (252, 4, 10), (19, -4, 9), (22, 3, 11)]:
        P = [(x, gy), (x + 0.5, gy - h * 0.4), (x + tx * 0.4, gy - h * 0.75), (x + tx, gy - h)]
        out.append(frond_open(P) + stem_path(P, 0.8) + "</g>")
    if animal:
        body, spots = deer(98, gy)
        out.append(f'<path class="m-fill deer" d="{geo_path(body)}"/>'
                   + "".join(f'<circle class="m-dot" cx="{f(sx)}" cy="{f(sy)}" r="0.65" opacity="0.45"/>' for sx, sy in spots))
    out.append("</g>")
    return "".join(out)


def vitruvian():
    """Silhouette in zwei Haltungen: Arme waagrecht + Beine geschlossen (Quadrat), Arme gehoben + Beine gegrätscht (Kreis)."""
    from shapely.geometry import Point, Polygon
    from shapely.ops import unary_union
    from shapely import affinity
    x, T = VX, VB - VH
    head = affinity.translate(affinity.scale(Point(0, 0).buffer(1, 48), 3.95, 4.95), x, T + 4.95)
    jaw = Polygon([(x - 3.2, T + 6.5), (x + 3.2, T + 6.5), (x + 1.9, T + 9.4), (x, T + 10.1), (x - 1.9, T + 9.4)])
    neck = limb([(x, T + 8.6, 1.75), (x, T + 11.4, 2.05)])
    torso = mirror(Polygon([(x, T + 11.0), (x + 2.3, T + 11.4), (x + 5.4, T + 12.2), (x + 7.9, T + 12.9), (x + 9.3, T + 14.4),
                            (x + 9.1, T + 16.6), (x + 8.2, T + 18.4), (x + 7.8, T + 21), (x + 6.6, T + 25), (x + 5.5, T + 27.6),
                            (x + 5.7, T + 30), (x + 6.9, T + 33), (x + 7.1, T + 35.2), (x + 6.3, T + 37.4), (x + 0.6, T + 38.3)]))
    sh = (x + 8.3, T + 14.0)
    hand_h = (x + 33.6, T + 14.0)
    arm_h = mirror(along(sh, hand_h, ARM).union(hand(hand_h, 0)))
    up = (x + 32.2, T + 0.9)                       # Fingerspitzen der gehobenen Hand auf Scheitelhöhe, am Kreis
    ang = math.degrees(math.atan2(up[1] - sh[1], up[0] - sh[0]))
    hc = (up[0] - 2.1 * math.cos(math.radians(ang)), up[1] - 2.1 * math.sin(math.radians(ang)))
    arm_u = mirror(along(sh, hc, ARM).union(hand(hc, ang)))
    upper = unary_union([head, jaw, neck, torso, arm_h]).buffer(1.0, 32).buffer(-1.0, 32)   # Achseln, Nacken, Schultern runden
    hip = (x + 3.7, T + 34.6)
    def leg(ankle, toe):
        g = along(hip, ankle, LEG)
        return g.union(limb([(ankle[0] - 0.3, ankle[1] + 0.9, 1.05), (toe[0], toe[1], 0.8)]))
    leg_c = mirror(leg((x + 1.95, T + 69.6), (x + 4.4, T + 71.3)))
    foot = (x + 19.0, T + 68.4)
    leg_s = mirror(leg(foot, (foot[0] + 2.9, foot[1] + 1.4)))
    main = unary_union([upper, leg_c]).buffer(-0.2, 32).buffer(0.2, 32)
    ghost = unary_union([arm_u, leg_s]).difference(main.buffer(0.35))
    out = [chakra_scene(), f'<g class="m-line frame" stroke-width="0.9" stroke-opacity="0.55">'
           f'<circle cx="{x}" cy="{f(VN)}" r="{f(VR)}"/>'
           f'<rect x="{f(x - VH / 2)}" y="{f(T)}" width="{VH}" height="{VH}"/></g>',
           f'<path class="m-fill ghost" d="{geo_path(ghost)}"/>',
           f'<path class="m-fill" d="{geo_path(main)}"/>']
    # Chakren auf der Mittelachse: Wurzel (Steißbein), Sakral (unter dem Nabel), Solarplexus, Herz, Hals, Stirn, Krone (über dem Scheitel)
    ys = [T + 37.6, T + 31.8, T + 24.6, T + 18.6, T + 10.4, T + 2.9, T - 3.6]
    for i, (y, col) in enumerate(zip(ys, CHAKRA)):
        out.append(f'<g class="light" data-c="{x},{f(y)}">'
                   f'<circle class="glow" cx="{x}" cy="{f(y)}" r="3.2" fill="{col}" opacity="0"/>'
                   f'<circle class="core" cx="{x}" cy="{f(y)}" r="1.45" fill="{col}"/></g>')
    out.append(f'<circle class="m-line halo" data-c="{x},{f(ys[-1])}" cx="{x}" cy="{f(ys[-1])}" r="4.4" stroke-width="0.7" stroke-opacity="0"/>')
    for mx, my, rr in [(x - 70, 66, 0.9), (x + 60, 40, 0.9), (x + 54, 12, 0.7)]:
        out.append(f'<circle class="m-dot mote" cx="{mx}" cy="{my}" r="{rr}" opacity="0.6"/>')
    return "".join(out)


def mountain():
    """Berg mit Schneekante, dahinter zwei Hügelketten; eine Wolke (bringt in der Szene Regen) – für „Fest wie ein Berg“."""
    gy = 88
    out = [f'<g class="m-line" stroke-width="0.9" stroke-opacity="0.55">'
           f'<path d="M96 {gy}L120 64L128 69"/><path d="M212 63L220 56L230 62L248 {gy}"/></g>',
           f'<path class="m-fill" d="M112 {gy}L139 57L147 61L158 43L163 45L170 26L178 38L183 36L192 49L198 46L228 {gy}Z"/>',
           '<path class="m-line" d="M160 42L164 44L168 38L172 43L176 37L180 40" stroke-width="0.9" stroke-opacity="0.8" stroke-linejoin="round"/>',
           f'<path class="m-line" d="M92 {gy}C130 {gy - 1.5} 210 {gy + 1.5} 250 {gy}" stroke-width="0.9" stroke-opacity="0.7"/>']
    # Wolke (Fläche in Kartenfarbe, verdeckt den Berg) mit Regenstrichen, die erst in der Szene erscheinen
    cx, cy = 212, 24
    rain = "".join(f'<path class="rain" d="M{cx + dx} {cy + 7}l-2 7" opacity="0"/>' for dx in (-12, -6, 0, 6, 12))
    out.append(f'<g class="cloud" data-c="{cx},{cy}"><g class="m-line" stroke-width="0.8" stroke-opacity="0.7">{rain}</g>'
               f'<path class="m-cloud" d="M{cx - 16} {cy + 6}C{cx - 22} {cy + 6} {cx - 21} {cy - 3} {cx - 14} {cy - 2}'
               f'C{cx - 13} {cy - 9} {cx - 3} {cy - 11} {cx} {cy - 5}C{cx + 4} {cy - 11} {cx + 15} {cy - 9} {cx + 14} {cy - 1}'
               f'C{cx + 21} {cy - 1} {cx + 21} {cy + 6} {cx + 15} {cy + 6}Z" stroke-width="0.9"/></g>')
    for x, y, rr in [(cx - 76, 20, 1.0), (cx - 98, 46, 0.8), (cx + 26, 46, 0.8)]:
        out.append(f'<circle class="m-dot mote" cx="{x}" cy="{y}" r="{rr}" opacity="0.6"/>')
    return "".join(out)


def sea():
    """Abendmeer: tiefe Sonne mit Lichtweg, Wellen, Düne mit Strandhafer, eine Möwe – für „Loslassen am Meer“."""
    hy, cx, r = 56, 194, 13
    out = [f'<ellipse class="aura" cx="{cx}" cy="{hy}" rx="62" ry="34" fill="url(#g-aura)" opacity="0"/>',
           f'<clipPath id="c-meer"><rect x="80" y="0" width="180" height="{hy}"/></clipPath>',
           f'<g class="sun" clip-path="url(#c-meer)"><circle class="m-fill" cx="{cx}" cy="{hy}" r="{r}"/></g>',
           f'<path class="m-line" d="M100 {hy}L250 {hy}" stroke-width="0.9" stroke-opacity="0.75"/>']
    # Lichtweg auf dem Wasser
    glints = "".join(f'<path class="glint" d="M{f(cx - w)} {y}L{f(cx + w)} {y}" opacity="{op}"/>'
                     for y, w, op in [(60, 9, 0.8), (64, 6, 0.7), (68, 10, 0.6), (72, 5, 0.5), (76, 8, 0.4)])
    out.append(f'<g class="m-line" stroke-width="1" stroke-linecap="round">{glints}</g>')
    # Wellen: Sinuszüge, in der Szene seitlich bewegt
    for i, (y, x0, x1, a) in enumerate([(66, 150, 180, 1.4), (78, 158, 248, 1.8), (90, 170, 250, 2.2)]):
        pts, n = [], 24
        for k in range(n + 1):
            x = x0 + (x1 - x0) * k / n
            pts.append(f'{f(x)} {f(y + a * math.sin((x - x0) / 9))}')
        out.append(f'<path class="m-line wave" d="M{"L".join(pts)}" stroke-width="0.9" stroke-opacity="{0.7 - 0.12 * i:.2f}"/>')
    # Düne links mit Strandhafer
    out.append('<path class="m-fill" d="M84 100C92 86 104 79 116 80C127 81 135 90 141 100Z"/>')
    for x, tx, h in [(106, -5, 11), (110, 1, 14), (114, 6, 10), (124, 5, 8)]:
        y0 = 81 if x < 120 else 83
        P = [(x, y0), (x + 0.5, y0 - h * 0.4), (x + tx * 0.4, y0 - h * 0.75), (x + tx, y0 - h)]
        out.append(frond_open(P) + stem_path(P, 0.9) + "</g>")
    out.append('<path class="m-line gull" data-c="226,24" d="M219 25Q222.5 21 226 24.5Q229.5 21 233 25" stroke-width="1" stroke-linecap="round"/>')
    for x, y, rr in [(150, 22, 0.9), (242, 40, 0.8)]:
        out.append(f'<circle class="m-dot mote" cx="{x}" cy="{y}" r="{rr}" opacity="0.6"/>')
    return "".join(out)


def enso():
    """Ensō: offener Pinselkreis, dazu ein Tropfen, dessen Ringe sich in der Szene ausbreiten – für „Achtsam im Moment“."""
    cx, cy, r = 170, 52, 31
    a0, a1, n = math.radians(-58), math.radians(-58 + 322), 90
    outer, inner = [], []
    for k in range(n + 1):
        t = k / n
        a = a0 + (a1 - a0) * t
        w = 5.2 * (1 - t) ** 0.7 + 0.6 + 0.5 * math.sin(t * 19) * (1 - t)   # Pinsel: kräftiger Ansatz, trocken auslaufend
        rr = r + 0.9 * math.sin(t * 7 + 1)
        outer.append((cx + (rr + w / 2) * math.cos(a), cy + (rr + w / 2) * math.sin(a)))
        inner.append((cx + (rr - w / 2) * math.cos(a), cy + (rr - w / 2) * math.sin(a)))
    pts = outer + inner[::-1]
    d = "M" + "L".join(f"{f(x)} {f(y)}" for x, y in pts) + "Z"
    out = [f'<ellipse class="aura" cx="{cx}" cy="{cy}" rx="58" ry="44" fill="url(#g-aura)" opacity="0"/>',
           f'<g class="enso" data-c="{cx},{cy}"><path class="m-fill" d="{d}"/></g>',
           f'<g class="m-line" stroke-width="0.8">'
           + "".join(f'<circle class="ring" cx="{cx}" cy="{cy + 4}" r="3" opacity="0"/>' for _ in range(3)) + '</g>',
           f'<circle class="m-dot drop" cx="{cx}" cy="{cy + 4}" r="1.6"/>']
    for x, y, rr in [(cx - 56, 26, 1.0), (cx + 52, 70, 0.9), (cx + 44, 16, 0.7)]:
        out.append(f'<circle class="m-dot mote" cx="{x}" cy="{y}" r="{rr}" opacity="0.6"/>')
    return "".join(out)


def cup():
    """Dampfende Tasse am Morgen, dahinter eine kleine aufgehende Sonne – für „Guter Morgen“."""
    out = ['<ellipse class="aura" cx="224" cy="30" rx="34" ry="26" fill="url(#g-aura)" opacity="0"/>',
           '<g class="sun"><circle class="m-fill" cx="224" cy="30" r="8.5"/>']
    for ang in range(0, 360, 45):
        a = math.radians(ang)
        out.append(f'<path class="m-line ray" d="M{f(224 + 12 * math.cos(a))} {f(30 + 12 * math.sin(a))}L{f(224 + 16.5 * math.cos(a))} '
                   f'{f(30 + 16.5 * math.sin(a))}" stroke-width="1" stroke-opacity="0.75"/>')
    out.append('</g>')
    # Dampf: drei weiche Schlangenlinien, in der Szene steigen und wiegen sie sich
    for i, (x, h, op) in enumerate([(160, 30, 0.5), (170, 36, 0.65), (180, 28, 0.5)]):
        y0, k = 54, 1 if i % 2 else -1
        d = f'M{x} {y0}C{x + 4 * k} {y0 - h * 0.25} {x - 4 * k} {y0 - h * 0.45} {x} {f(y0 - h * 0.6)}S{x + 4 * k} {f(y0 - h * 0.85)} {x} {y0 - h}'
        out.append(f'<path class="m-line steam" d="{d}" stroke-width="1" stroke-opacity="{op}"/>')
    out += ['<path class="m-fill" d="M134 90C146 95.5 194 95.5 206 90C194 87.5 146 87.5 134 90Z"/>',
            '<path class="m-line" d="M190.5 65C203 62 204 81 187 80" stroke-width="1.8" stroke-opacity="0.7"/>',
            '<path class="m-fill" d="M148 60L192 60C192 76 186 88.5 170 88.5C154 88.5 148 76 148 60Z"/>',
            '<ellipse class="m-line" cx="170" cy="60" rx="22" ry="3" stroke-width="0.9" stroke-opacity="0.7"/>']
    for x, y, rr in [(132, 30, 1.0), (204, 48, 0.8), (118, 58, 0.7)]:
        out.append(f'<circle class="m-dot mote" cx="{x}" cy="{y}" r="{rr}" opacity="0.6"/>')
    return "".join(out)


def feather():
    """Eine Feder sinkt sacht nieder, darunter die Atemlinie: kurz ein, lang aus – für „Stress und Unruhe“."""
    P0, P1, P2 = (146, 82), (158, 50), (202, 22)
    q = lambda t: tuple((1 - t) ** 2 * a + 2 * (1 - t) * t * b + t * t * c for a, b, c in zip(P0, P1, P2))
    def nrm(t):
        dx = 2 * (1 - t) * (P1[0] - P0[0]) + 2 * t * (P2[0] - P1[0]); dy = 2 * (1 - t) * (P1[1] - P0[1]) + 2 * t * (P2[1] - P1[1])
        L = math.hypot(dx, dy); return -dy / L, dx / L
    left, right, n = [], [], 40
    for k in range(n + 1):
        t = 0.12 + 0.88 * k / n
        w = math.sin(math.pi * (t - 0.12) / 0.88) ** 0.75
        (x, y), (nx, ny) = q(t), nrm(t)
        left.append((x + nx * 10 * w, y + ny * 10 * w)); right.append((x - nx * 7 * w, y - ny * 7 * w))
    d = "M" + "L".join(f"{f(x)} {f(y)}" for x, y in left + right[::-1]) + "Z"
    barbs = []
    for k in range(17):
        t = 0.2 + 0.72 * k / 16
        w = math.sin(math.pi * (t - 0.12) / 0.88) ** 0.75
        (x, y), (nx, ny) = q(t), nrm(t)
        for side, wd in [(1, 10), (-1, 7)]:
            ln = wd * w * 0.92
            barbs.append(f'<path d="M{f(x)} {f(y)}Q{f(x + side * nx * ln * 0.5 + 1.2)} {f(y + side * ny * ln * 0.5 - 0.4)} {f(x + side * nx * ln + 3)} {f(y + side * ny * ln - 1.6)}"/>')
    # Kerben im Fahnenrand (Lücken in Kartenfarbe) und Flaum am Kiel
    for t, side in [(0.5, 1), (0.66, -1)]:
        (x, y), (nx, ny) = q(t), nrm(t); wd = 10 if side > 0 else 7
        w = math.sin(math.pi * (t - 0.12) / 0.88) ** 0.75
        barbs.append(f'<path class="notch" d="M{f(x + side * nx * wd * w * 0.45)} {f(y + side * ny * wd * w * 0.45)}L{f(x + side * nx * wd * w * 1.05 + 3)} {f(y + side * ny * wd * w * 1.05 - 1.5)}" stroke-width="1.6" stroke-opacity="1"/>')
    for k in range(5):
        (x, y), (nx, ny) = q(0.1 + 0.025 * k), nrm(0.1 + 0.025 * k)
        for side in (1, -1):
            barbs.append(f'<path d="M{f(x)} {f(y)}q{f(side * nx * 3)} {f(side * ny * 3 - 2)} {f(side * nx * 5 + 1.5)} {f(side * ny * 5 - 0.5)}" stroke-opacity="0.4"/>')
    sp = "M" + "L".join(f"{f(x)} {f(y)}" for x, y in (q(k / 20) for k in range(21)))
    out = [f'<g class="feather" data-c="172,52"><path class="m-fill" d="{d}"/>'
           f'<g class="m-line" stroke-width="0.45" stroke-opacity="0.5">{"".join(barbs)}</g>'
           f'<path class="m-line" d="M141 90L{P0[0]} {P0[1]}{sp[1:].replace(f"{P0[0]} {P0[1]}", "", 1)}" stroke-width="1.1"/></g>']
    # Atemlinie: kurzer Anstieg, langer Abfall
    pts, x = [], 98.0
    while x < 250:
        for u in range(9):
            pts.append((x + 8 * u / 8, 93 - 4 * math.sin(math.pi / 2 * u / 8)))
        for u in range(1, 23):
            pts.append((x + 8 + 22 * u / 22, 89 + 4 * (1 - math.cos(math.pi * u / 22)) / 2))
        x += 30
    out.append('<path class="m-line breath" d="M' + "L".join(f"{f(a)} {f(b)}" for a, b in pts if a <= 250) + '" stroke-width="0.9" stroke-opacity="0.55"/>')
    for x, y, rr in [(122, 36, 1.0), (222, 58, 0.8), (230, 20, 0.7)]:
        out.append(f'<circle class="m-dot mote" cx="{x}" cy="{y}" r="{rr}" opacity="0.6"/>')
    return "".join(out)


def heart_hands():
    """Zwei offene, gewölbte Hände halten ein leuchtendes Herz – für „Selbstmitgefühl“."""
    # linke Hand: Fingerkuppen als Bögen am Außenrand (oben → unten), innen der Daumen, der zum Herz zeigt
    tips = [(127, 52), (124.5, 60), (125.5, 68.5), (130, 76.5)]
    d = f"M{tips[0][0] + 6} {tips[0][1] + 1}"
    for (x, y), (x2, y2) in zip(tips, tips[1:] + [(146, 85)]):
        d += f"C{x - 1} {y - 5} {x - 6} {y + 1} {f((x + x2) / 2 - 3)} {f((y + y2) / 2)}"
    d += "C152 88.5 160 90.5 171 90.5L171 83C158 82.5 147 78 139.5 68C136.5 62 135 56 133 53Z"
    # beide Hände als EIN Umriss (keine Naht in der Mitte): Bézier abtasten, spiegeln, vereinigen
    from shapely.geometry import Polygon
    pts, cur = [], None
    for cmd, nums in re.findall(r"([MCLZ])([^MCLZ]*)", d):
        v = [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", nums)]
        if cmd == "M": cur = (v[0], v[1]); pts.append(cur)
        elif cmd == "L": cur = (v[0], v[1]); pts.append(cur)
        elif cmd == "C":
            for k in range(0, len(v), 6):
                p0, p1, p2, p3 = cur, v[k:k + 2], v[k + 2:k + 4], v[k + 4:k + 6]
                for i in range(1, 13):
                    t = i / 12
                    pts.append(tuple((1 - t) ** 3 * p0[j] + 3 * (1 - t) ** 2 * t * p1[j] + 3 * (1 - t) * t * t * p2[j] + t ** 3 * p3[j] for j in (0, 1)))
                cur = tuple(p3)
    left = Polygon([(x + 1.5 if x > 170.5 else x, y) for x, y in pts]).buffer(0)
    right = Polygon([(340 - x, y) for x, y in left.exterior.coords]).buffer(0)
    both = left.union(right).buffer(0.15).buffer(-0.15)
    d = "M" + "L".join(f"{f(x)} {f(y)}" for x, y in both.exterior.coords) + "Z"
    seams = "".join(f'<path d="M{f((a[0] + b[0]) / 2 - 3)} {f((a[1] + b[1]) / 2)}c3.5 -0.2 6 0.3 8.5 1.6"/>' for a, b in zip(tips, tips[1:]))
    thumb = '<path class="m-fill" d="M139 70C141 63.5 146.5 58.5 151 59C153.5 59.5 153 62.5 150.5 64.5C147 67.5 145 71 144 74Z"/>'
    one = f'<g class="m-line" stroke-width="0.7" stroke-opacity="0.5">{seams}</g>{thumb}'
    out = ['<ellipse class="aura" cx="170" cy="50" rx="44" ry="34" fill="url(#g-aura)" opacity="0"/>',
           f'<g class="hands"><path class="m-fill" d="{d}"/>{one}<g transform="translate(340 0) scale(-1 1)">{one}</g></g>',
           '<g class="heart" data-c="170,52"><path class="m-fill" d="M170 70C160 63 151 56 152 47.5C153 40 163 38.5 170 46C177 38.5 187 40 188 47.5C189 56 180 63 170 70Z"/></g>']
    for x, y, rr in [(150, 24, 1.0), (192, 20, 0.8), (208, 40, 0.7), (134, 40, 0.7)]:
        out.append(f'<circle class="m-dot mote" cx="{x}" cy="{y}" r="{rr}" opacity="0.6"/>')
    return "".join(out)


def candle():
    """Eine Kerze in der Nacht, ihre Flamme brennt ruhig – für „Yoga Nidra“ (Sterne setzt die App dazu)."""
    out = ['<ellipse class="aura" cx="170" cy="44" rx="46" ry="36" fill="url(#g-aura)" opacity="0.32"/>',
           '<path class="m-line" d="M100 92C140 90.5 200 93.5 240 92" stroke-width="0.9" stroke-opacity="0.6"/>',
           '<ellipse class="m-fill" cx="170" cy="89" rx="22" ry="3.6"/>',
           '<path class="m-fill" d="M162 56L178 56L178 87.5C178 89 162 89 162 87.5Z"/>',
           '<path class="m-line" d="M162 57.5C165 59.5 168 58 170 59.5C172 61 175 58.5 178 57.5M174.5 59L174.5 65" stroke-width="0.8" stroke-opacity="0.6"/>',
           '<path class="m-line" d="M170 56.5L170 51" stroke-width="1"/>',
           '<path class="flame" data-c="170,51" d="M170 31C174.5 38.5 177.5 43.5 175 48.5C173.5 51.5 166.5 51.5 165 48.5C162.5 43.5 165.5 38.5 170 31Z" fill="url(#g-glut)"/>']
    return "".join(out)


def leaf(x, y, ang, ln, wd, cls="m-fill"):
    """Blatt vom Stielansatz (x, y) in Richtung ang (Grad), Länge ln, Breite wd, mit Mittelrippe."""
    a = math.radians(ang); ux, uy = math.cos(a), math.sin(a); nx, ny = -uy, ux
    tip = (x + ux * ln, y + uy * ln)
    c1 = (x + ux * ln * 0.35 + nx * wd, y + uy * ln * 0.35 + ny * wd); c2 = (x + ux * ln * 0.35 - nx * wd, y + uy * ln * 0.35 - ny * wd)
    d1 = (x + ux * ln * 0.8 + nx * wd * 0.55, y + uy * ln * 0.8 + ny * wd * 0.55); d2 = (x + ux * ln * 0.8 - nx * wd * 0.55, y + uy * ln * 0.8 - ny * wd * 0.55)
    P = lambda q: f"{f(q[0])} {f(q[1])}"
    return (f'<path class="{cls}" d="M{P((x, y))}C{P(c1)} {P(d1)} {P(tip)}C{P(d2)} {P(c2)} {P((x, y))}Z"/>'
            f'<path class="m-line" d="M{P((x, y))}L{P((x + ux * ln * 0.85, y + uy * ln * 0.85))}" stroke-width="0.5" stroke-opacity="0.5"/>')


def twig():
    """Ein Zweig im Morgenlicht: an der Spitze öffnet sich eine Knospe, ein altes Blatt hängt noch – für „Loslassen und Neubeginn“."""
    from shapely.ops import unary_union
    br = unary_union([limb([(92, 99, 2.8), (112, 82, 2.2), (136, 66, 1.6), (164, 52, 1.1), (188, 43, 0.6)]),
                      limb([(127, 71, 1.0), (129.5, 75, 0.7), (129, 78, 0.45)]),
                      limb([(153, 57, 0.85), (160, 45, 0.55), (158, 36, 0.35)])])
    out = ['<ellipse class="aura" cx="196" cy="38" rx="44" ry="32" fill="url(#g-aura)" opacity="0.25"/>',
           '<path class="m-line" d="M80 94C130 92 190 95.5 250 93" stroke-width="0.8" stroke-opacity="0.45"/>',
           f'<path class="m-fill" d="{geo_path(br)}"/>']
    out.append(leaf(158, 36, -100, 7, 2.6))
    out.append('<g class="sprout" data-c="188,43">' + leaf(188, 43, -62, 19, 6.2, "m-fill young l") + leaf(188, 43, 6, 17, 5.6, "m-fill young r")
               + '<path class="m-fill" d="M188 43C184.5 37 186.5 31 190.5 28C193.5 32.5 193.5 38.5 188 43Z"/></g>')
    out.append('<g class="old" data-c="129,78">' + leaf(129, 78, 96, 14, 5, "m-fill") + '</g>')
    for x, y, rr in [(216, 20, 1.0), (170, 24, 0.8), (104, 50, 0.7)]:
        out.append(f'<circle class="m-dot mote" cx="{x}" cy="{y}" r="{rr}" opacity="0.6"/>')
    return "".join(out)


def storm_tree():
    """Ein Baum im Wind: die Krone schwankt, die Wurzeln halten – für „Schwierige Gefühle halten“."""
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    gy = 86
    trunk = unary_union([limb([(170, gy + 1, 4.2), (169, gy - 14, 3.0), (171, gy - 30, 2.2), (170, gy - 44, 1.4)]),
                         limb([(170, gy - 22, 1.6), (182, gy - 36, 1.0)]), limb([(170, gy - 26, 1.4), (157, gy - 40, 0.9)])])
    random.seed(11)
    cc = [(170, 38, 17), (156, 42, 12), (184, 41, 12), (170, 26, 11)]
    for i in range(14):
        t = i / 14 * 2 * math.pi
        cc.append((170 + 29 * math.cos(t), 37 + 17 * math.sin(t) * (0.75 if math.sin(t) > 0 else 1), random.uniform(6, 8.5)))
    crown = Polygon(blob(cc).buffer(0.8, 32).buffer(-0.8, 32).exterior)
    trunk = trunk.difference(crown.buffer(0.4))
    roots = []
    for x1, y1, cx, w in [(140, 97, 156, 1.0), (152, 99, 162, 0.9), (188, 99, 178, 0.9), (202, 96, 186, 1.0), (170, 99.5, 170, 0.8)]:
        roots.append(f'<path d="M170 {gy + 1}Q{cx} {gy + 3} {x1} {y1}" stroke-width="{w}"/>')
    out = ['<ellipse class="aura" cx="170" cy="94" rx="40" ry="10" fill="url(#g-aura)" opacity="0"/>',
           f'<g class="m-line roots" stroke-opacity="0.55">{"".join(roots)}</g>',
           f'<path class="m-line" d="M104 {gy}C140 {gy - 0.8} 200 {gy + 0.6} 238 {gy}" stroke-width="0.9" stroke-opacity="0.6"/>',
           f'<g class="tree" data-c="170,{gy}"><path class="m-fill" d="{geo_path(trunk)}"/><path class="m-fill crown" d="{geo_path(crown)}"/>'
           '<g class="m-line" stroke-width="0.6" stroke-opacity="0.4"><path d="M158 34c4 -3 9 -3 13 0"/><path d="M174 46c4 -2.5 8 -2 11 1"/><path d="M150 46c3 -2 6 -2 9 0"/></g></g>']
    tree = out.pop()
    # Windlinien links der Krone (hinter dem Baum)
    for i, (x, y, ln) in enumerate([(90, 30, 26), (100, 46, 20), (86, 58, 24)]):
        out.append(f'<path class="m-line gust" d="M{x} {y}C{x + ln * 0.4} {y - 3} {x + ln * 0.7} {y + 2} {x + ln} {y - 1}c3 -1 3.5 -5 0.5 -5.5" '
                   f'stroke-width="0.9" stroke-opacity="0.55"/>')
    out.append(tree)
    for x, y, rr in [(222, 30, 1.0), (232, 56, 0.8), (124, 76, 0.7)]:
        out.append(f'<circle class="m-dot mote" cx="{x}" cy="{y}" r="{rr}" opacity="0.6"/>')
    return "".join(out)


def bez(P, t):
    u = 1 - t
    return tuple(u**3 * P[0][i] + 3 * u * u * t * P[1][i] + 3 * u * t * t * P[2][i] + t**3 * P[3][i] for i in (0, 1))


def walk():
    """Ein Feldweg führt in sanfte Hügel, darauf nackte Fußspuren, die zum Horizont kleiner werden; ein Baum am Weg, ein Vogel – für die Gehmeditation."""
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    C = [(158, 106), (162, 86), (175, 70), (181, 57)]          # Mitte des Weges, vorn → Horizont
    out = ['<ellipse class="aura" cx="216" cy="30" rx="42" ry="30" fill="url(#g-aura)" opacity="0.3"/>',
           '<circle class="m-dot sun" cx="216" cy="30" r="6.5"/>',
           # Hügel: hinten zart, vorn kräftiger
           '<path class="m-line" d="M40 59C78 49 112 51 140 56C168 60.5 198 49 236 51" stroke-width="0.7" stroke-opacity="0.45"/>',
           '<path class="m-line" d="M18 66C66 58 120 56 166 58.5C200 60 228 63 256 61" stroke-width="0.9" stroke-opacity="0.7"/>',
           # Weg: zarte Fläche, kräftige Ränder
           '<path class="m-fill path" d="M112 106C136 89 169 70 178.5 58.5L182.5 58.5C183.5 72 195 89 214 106Z" fill-opacity="0.18"/>',
           '<path class="m-line" d="M112 106C136 89 169 70 178.5 58.5" stroke-width="1.1"/>',
           '<path class="m-line" d="M214 106C195 89 183.5 72 182.5 58.5" stroke-width="1.1"/>']
    # Baum am Weg links, auf der vorderen Hügellinie: Krone aus Kreisen, Stamm mit zwei Ästen
    random.seed(5)
    tx, gy = 94, 62.5
    cc = [(tx, 38, 10.5), (tx - 8, 42, 8), (tx + 8, 41, 8), (tx, 30, 7)]
    for k in range(11):
        a = k / 11 * 2 * math.pi
        cc.append((tx + 15 * math.cos(a), 38 + 10 * math.sin(a) * (0.8 if math.sin(a) > 0 else 1), random.uniform(4, 5.5)))
    crown = Polygon(blob(cc).buffer(0.6, 32).buffer(-0.6, 32).exterior)
    trunk = unary_union([limb([(tx, gy + 0.5, 1.9), (tx + 0.3, gy - 8, 1.4), (tx - 0.2, gy - 16, 1.0), (tx, gy - 22, 0.7)]),
                         limb([(tx, gy - 12, 0.8), (tx + 6, gy - 19, 0.45)]), limb([(tx, gy - 14, 0.7), (tx - 6, gy - 20, 0.4)])])
    trunk = trunk.difference(crown.buffer(0.3))
    out.append(f'<g class="tree" data-c="{tx},{gy}"><path class="m-fill" d="{geo_path(trunk)}"/><path class="m-fill crown" d="{geo_path(crown)}"/>'
               f'<g class="m-line" stroke-width="0.55" stroke-opacity="0.4"><path d="M{tx - 9} 35c3 -2.4 7 -2.4 10 0"/><path d="M{tx + 2} 44c3 -2 6 -1.8 8.5 0.6"/></g></g>')
    # Gräser am Wegrand
    for x, y, h in [(118, 100, 6), (126, 94, 5), (210, 99, 6), (202, 92, 4.5), (56, 71, 4), (238, 69, 4), (140, 76, 3.5)]:
        out.append(f'<path class="m-line" d="M{f(x)} {f(y)}q-1.6 {f(-h * 0.6)} -1 {f(-h)}M{f(x)} {f(y)}q0.4 {f(-h * 0.7)} 2 {f(-h * 0.95)}M{f(x)} {f(y)}q-0.2 {f(-h * 0.5)} 0.6 {f(-h * 1.15)}" '
                   'stroke-width="0.6" stroke-opacity="0.6"/>')
    # Fußspuren (nackter Fuß, Zehen), abwechselnd links/rechts, zum Horizont kleiner und flacher
    sole = "M0.4 -4.6C2.3 -4.5 2.6 -2.2 2.2 0C1.9 1.8 2.1 3.2 1.6 4.4C1.1 5.4 -1.1 5.4 -1.5 4.3C-1.9 3.1 -1.2 1.6 -1.5 0C-1.8 -2.3 -1.6 -4.7 0.4 -4.6Z"
    toes = [(-1.1, -6.0, 0.85), (0.6, -6.5, 0.62), (1.7, -6.1, 0.55), (2.5, -5.4, 0.48), (3.0, -4.5, 0.42)]
    steps = []
    for i, t in enumerate([0.11, 0.23, 0.35, 0.46, 0.56, 0.65, 0.73, 0.8, 0.87]):
        x, y = bez(C, t); x2, y2 = bez(C, t + 0.01)
        ang = math.degrees(math.atan2(y2 - y, x2 - x)) + 90        # Zehen zeigen den Weg entlang
        sc = 2.1 * (1 - t) ** 1.45 + 0.18
        side = -1 if i % 2 == 0 else 1                             # -1 = linker Fuß
        a = math.radians(ang); x += side * 3.4 * sc * math.cos(a); y += side * 3.4 * sc * math.sin(a) * 0.6
        mx = -1 if side < 0 else 1                                  # linker Fuß: großer Zeh rechts → spiegeln
        tf = f'translate({f(x)} {f(y)}) rotate({f(ang + side * 7)}) scale({f(sc * mx)} {f(sc * 0.62)})'
        tt = "".join(f'<circle cx="{f(-tx_)}" cy="{f(ty)}" r="{f(r)}"/>' for tx_, ty, r in toes) if sc > 0.45 else ""
        steps.append(f'<g class="step m-fill" transform="{tf}"><path d="{sole}"/>{tt}</g>')
    out.append('<g class="steps">' + "".join(steps) + '</g>')
    # Vogel
    out.append('<path class="m-line bird" d="M58 24q3.5 -3.2 7 0q3.5 -3.2 7 0" stroke-width="0.9" stroke-opacity="0.75"/>')
    for x, y, rr in [(238, 44, 0.9), (140, 34, 0.8), (64, 46, 0.7)]:
        out.append(f'<circle class="m-dot mote" cx="{x}" cy="{y}" r="{rr}" opacity="0.6"/>')
    return "".join(out)

ALL = {"atem": dandelion, "koerper": body, "schlaf": lavender, "metta": lotus, "pause": cairn, "dank": sun, "chakra": vitruvian, "berg": mountain, "meer": sea, "achtsam": enso, "morgen": cup, "stress": feather, "selbst": heart_hands, "nidra": candle, "neubeginn": twig, "gefuehle": storm_tree, "gehen": walk}

if __name__ == "__main__":
    motif = json.dumps({k: fn() for k, fn in ALL.items()}, ensure_ascii=False)
    if "--write" not in sys.argv:
        print(motif); sys.exit()
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "index.html")
    html = open(path, encoding="utf-8").read()
    html, n = re.subn(r"^const MOTIF = .*$", lambda _: f"const MOTIF = {motif};", html, flags=re.M)
    clip = "".join(f'<path d="{sym(d)}"/>' for d in BODY.values())
    html, k = re.subn(r'(<clipPath id="c-koerper">).*?(</clipPath>)', lambda m: m[1] + clip + m[2], html)
    assert n == 1 and k == 1, "MOTIF oder clipPath nicht gefunden"
    open(path, "w", encoding="utf-8").write(html)
