"""Erzeugt die Linien-Motive der Meditationskarten als SVG (currentColor)."""
import math, random

def f(x): return f"{x:.1f}".rstrip("0").rstrip(".")


def dandelion():
    random.seed(4)
    cx, cy, R = 172, 46, 25
    out = []
    # Stängel, leicht geschwungen, läuft unten aus dem Bild
    out.append(f'<path class="m-line" d="M{cx} {cy+5} C{cx-2} {cy+30} {cx-12} {cy+48} {cx-20} {cy+70}" stroke-width="1.3"/>')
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
    for sd in seeds:
        if sd[0] == "free":
            _, x, y, a, op = sd
            # Samenkorn + kurzer Stiel, Schirmchen in Flugrichtung
            bx, by = x - 11 * math.cos(a), y - 11 * math.sin(a)
            g.append(f'<circle class="m-dot" cx="{f(bx)}" cy="{f(by)}" r="1.1" opacity="{op}"/>')
            g += seed(bx, by, a, 11, op)
        else:
            a, r, op = sd
            g += seed(cx + 4.5 * math.cos(a), cy + 4.5 * math.sin(a), a, r - 4.5, op)
    g.append("</g>")
    out += g
    out.append(f'<circle class="m-dot" cx="{cx}" cy="{cy}" r="3.4"/>')
    return "".join(out)


def fern():
    # Wedel als kubische Bézierkurve, Spitze rollt sich ein (Farn-Schnecke)
    P = [(84, 118), (104, 80), (140, 42), (186, 36)]
    def bez(t):
        u = 1 - t
        x = u**3*P[0][0] + 3*u*u*t*P[1][0] + 3*u*t*t*P[2][0] + t**3*P[3][0]
        y = u**3*P[0][1] + 3*u*u*t*P[1][1] + 3*u*t*t*P[2][1] + t**3*P[3][1]
        dx = 3*u*u*(P[1][0]-P[0][0]) + 6*u*t*(P[2][0]-P[1][0]) + 3*t*t*(P[3][0]-P[2][0])
        dy = 3*u*u*(P[1][1]-P[0][1]) + 6*u*t*(P[2][1]-P[1][1]) + 3*t*t*(P[3][1]-P[2][1])
        return x, y, math.atan2(dy, dx)
    out = []
    # Spirale an der Spitze
    ex, ey, ea = bez(1)
    pts, r0 = [], 10
    for i in range(0, 120):
        th = i * 0.09
        r = r0 * math.exp(-0.2 * th)
        # Mittelpunkt so, dass die Spirale tangential an die Kurve anschließt
        pts.append((th, r))
    ccx, ccy = ex + r0 * math.cos(ea + math.pi / 2), ey + r0 * math.sin(ea + math.pi / 2)
    sp = []
    for th, r in pts:
        ang = ea - math.pi / 2 + th
        sp.append((ccx + r * math.cos(ang), ccy + r * math.sin(ang)))
    d = f"M{f(P[0][0])} {f(P[0][1])}C{P[1][0]} {P[1][1]} {P[2][0]} {P[2][1]} {P[3][0]} {P[3][1]}"
    d += "".join(f"L{f(x)} {f(y)}" for x, y in sp)
    out.append(f'<path class="m-line" d="{d}" stroke-width="1.3"/>')
    # Fiederblättchen, nach oben kleiner werdend
    leaves = []
    t = 0.1
    side = 1
    while t < 0.93:
        x, y, a = bez(t)
        L = 25 * (1 - t) ** 0.9 + 3.5
        for sgn in (1, -1):
            b = a + sgn * math.radians(62)
            w = L * 0.3
            tx, ty = x + L * math.cos(b), y + L * math.sin(b)
            nx, ny = -math.sin(b), math.cos(b)
            mx, my = x + 0.5 * L * math.cos(b), y + 0.5 * L * math.sin(b)
            leaves.append(
                f'<path d="M{f(x)} {f(y)}Q{f(mx + nx*w)} {f(my + ny*w)} {f(tx)} {f(ty)}'
                f'Q{f(mx - nx*w)} {f(my - ny*w)} {f(x)} {f(y)}Z"/>')
        t += 0.062 + 0.03 * t
    out.append('<g class="m-leaf">' + "".join(leaves) + "</g>")
    return "".join(out)


if __name__ == "__main__":
    import sys
    print("DANDELION=" + dandelion())
    print("FERN=" + fern())
    print("LOTUS=" + lotus())
    print("CAIRN=" + cairn())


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
    out.append('<path class="m-fill-moon" d="M' + "L".join(f"{f(x)} {f(y)}" for x, y in pts) + 'Z"/>')
    for x, y, rr in [(186, 18, 1.1), (238, 54, 0.9), (196, 52, 0.7)]:
        out.append(f'<circle class="m-dot" cx="{x}" cy="{y}" r="{rr}" opacity="0.7"/>')

    def stem(x0, y0, x1, y1, bend, florets, lean):
        # quadratische Kurve als Stängel
        cx, cy = (x0 + x1) / 2 + bend, (y0 + y1) / 2
        out.append(f'<path class="m-line" d="M{x0} {y0}Q{f(cx)} {f(cy)} {x1} {y1}" stroke-width="1.2"/>')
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
                g.append(f'<ellipse cx="{f((x+ex)/2)}" cy="{f((y+ey)/2)}" rx="{f(size*0.62)}" ry="{f(size*0.34)}" '
                         f'transform="rotate({f(math.degrees(b))} {f((x+ex)/2)} {f((y+ey)/2)})"/>')
        x, y, a = pt(1.0)
        g.append(f'<ellipse cx="{f(x + 1.6*math.cos(a))}" cy="{f(y + 1.6*math.sin(a))}" rx="2.4" ry="1.5" '
                 f'transform="rotate({f(math.degrees(a))} {f(x + 1.6*math.cos(a))} {f(y + 1.6*math.sin(a))})"/>')
        g.append("</g>")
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
        return (f'<path class="{cls}" d="M{cx} {by}Q{f(c1[0])} {f(c1[1])} {f(tx)} {f(ty)}'
                f'Q{f(c2[0])} {f(c2[1])} {cx} {by}Z"/>')
    for ang, ln, w in [(-78, 34, 9), (78, 34, 9), (-52, 42, 11), (52, 42, 11), (-24, 50, 12), (24, 50, 12)]:
        out.append(petal(ang, ln, w))
    out.append(petal(0, 56, 13))
    # Wasserlinien
    out.append(f'<g class="m-line" stroke-width="0.9" stroke-opacity="0.7">'
               f'<path d="M{cx-58} {by+8}C{cx-40} {by+4} {cx-22} {by+12} {cx-4} {by+8}"/>'
               f'<path d="M{cx+6} {by+8}C{cx+24} {by+4} {cx+42} {by+12} {cx+60} {by+8}"/>'
               f'<path d="M{cx-34} {by+18}C{cx-16} {by+14} {cx+14} {by+22} {cx+36} {by+17}" stroke-opacity="0.45"/></g>')
    for x, y, r in [(cx - 46, 22, 1.1), (cx + 50, 28, 0.9), (cx + 30, 12, 0.7)]:
        out.append(f'<circle class="m-dot" cx="{x}" cy="{y}" r="{r}" opacity="0.6"/>')
    return "".join(out)


def cairn():
    """Kleiner Steinturm – für die kurze Pause."""
    cx, gy = 166, 92
    stones = [(44, 12, 0), (34, 10, -3), (25, 8.5, 2), (17, 7, -1), (10, 5.5, 1)]  # Halbachsen, Versatz
    out, y = [], gy
    for rx, ry, dx in stones:
        y -= ry
        out.append(f'<ellipse class="m-fill" cx="{cx + dx}" cy="{f(y)}" rx="{rx/2:.1f}" ry="{ry/2*1.0:.1f}"/>'
                   .replace(f'rx="{rx/2:.1f}"', f'rx="{f(rx/2*1.6)}"').replace(f'ry="{ry/2*1.0:.1f}"', f'ry="{f(ry*0.62)}"'))
        y -= ry * 0.2
    out.append(f'<path class="m-line" d="M{cx-70} {gy}C{cx-30} {gy-2} {cx+30} {gy+2} {cx+70} {gy}" stroke-width="0.9" stroke-opacity="0.7"/>')
    # Grashalme
    out.append(f'<g class="m-line" stroke-width="0.9"><path d="M{cx+44} {gy}Q{cx+46} {gy-10} {cx+52} {gy-16}"/>'
               f'<path d="M{cx+48} {gy}Q{cx+50} {gy-8} {cx+46} {gy-14}"/><path d="M{cx-48} {gy}Q{cx-50} {gy-9} {cx-56} {gy-13}"/></g>')
    for x, yy, r in [(cx + 34, 30, 1.0), (cx - 40, 40, 0.8)]:
        out.append(f'<circle class="m-dot" cx="{x}" cy="{yy}" r="{r}" opacity="0.6"/>')
    return "".join(out)
