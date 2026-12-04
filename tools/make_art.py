#!/usr/bin/env python3
"""Generates the science-page line illustrations into src/partials/art-*.html.
Deterministic (fixed seed), so rerunning gives identical output."""
import math, random
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "src" / "partials"
VB = "0 0 320 200"

def path(pts):
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)

def svg(name, body):
    s = f'<svg class="art-svg" viewBox="{VB}" aria-hidden="true" focusable="false">\n{body}\n</svg>'
    (OUT / f"art-{name}.html").write_text(s + "\n")

def draw(d, cls, delay=0.0, extra=""):
    return f'<path class="ln draw {cls}" pathLength="1" style="--d:{delay:.2f}s" d="{d}"{extra}/>'

# --- Multi-messenger: binary neutron star inspiral -> merger -> GRB jets ----
def mma():
    cx, cy, incl = 160, 100, 0.5
    turns, r0, r1, n = 2.6, 74, 3, 320
    def spiral(phase):
        pts = []
        for k in range(n + 1):
            t = k / n
            r = r0 * (1 - t) ** 0.9 + r1 * t
            a = phase + t * turns * 2 * math.pi
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a) * incl))
        return pts
    A, B = spiral(0), spiral(math.pi)
    dA, dB = path(A), path(B)
    out = []
    # gravitational-wave ripples (appear at merger)
    for i, r in enumerate((40, 70, 100, 132)):
        out.append(f'<ellipse class="ln c-amber dashed ripple" style="--d:{1.75 + i * .12:.2f}s" cx="{cx}" cy="{cy}" rx="{r}" ry="{r * incl:.1f}"/>')
    # inspiral trails
    out.append(draw(dA, "c-rust trail", 0, ' style="--d:0s;animation-duration:1.8s"'))
    out.append(draw(dB, "c-red trail", 0, ' style="--d:0s;animation-duration:1.8s"'))
    # GRB jets, perpendicular to the orbital plane
    out.append(f'<g class="jet" style="--d:1.85s">'
               f'<path class="fill-amber" opacity=".45" d="M{cx},{cy} L{cx - 11},{cy - 96} L{cx + 11},{cy - 96} Z M{cx},{cy} L{cx - 11},{cy + 96} L{cx + 11},{cy + 96} Z"/>'
               f'<path class="ln c-red thick" d="M{cx},{cy - 4} L{cx},{cy - 96} M{cx},{cy + 4} L{cx},{cy + 96}"/></g>')
    # merger flash + remnant
    out.append(f'<circle class="fill-amber flash" style="--d:1.75s;transform-origin:{cx}px {cy}px" cx="{cx}" cy="{cy}" r="26"/>')
    out.append(f'<circle class="fill-ink remnant" style="--d:1.85s" cx="{cx}" cy="{cy}" r="4.5"/>')
    # the two neutron stars riding the spirals
    for d, cls in ((dA, "fill-rust"), (dB, "fill-red")):
        out.append(f'<circle class="{cls} ns" style="offset-path:path(\'{d}\')" cx="0" cy="0" r="5"/>')
    svg("multi-messenger-astronomy", "\n".join(out))

# --- Cosmology: expanding space, galaxies receding, one hosts a SN Ia ------
def cosmology():
    random.seed(5)
    cx, cy = 160, 100
    out = []
    for i, r in enumerate((30, 58, 88, 120)):
        out.append(f'<circle class="ln c-ink faint dashed expand" style="--d:{i * .08:.2f}s" cx="{cx}" cy="{cy}" r="{r}"/>')
    gal = []
    for k in range(17):
        a = k / 17 * 2 * math.pi + random.uniform(-.2, .2)
        r = random.uniform(24, 118)
        gal.append((cx + r * math.cos(a), cy + r * math.sin(a) * 0.72, a))
    host = max(gal, key=lambda g: g[0] - abs(g[1] - cy))
    for j, (x, y, a) in enumerate(gal):
        fx, fy = (cx - x) * 0.5, (cy - y) * 0.5
        rot = random.uniform(0, 180)
        size = random.uniform(.8, 1.4)
        col = "fill-rust" if j % 3 else "fill-ink"
        out.append(
            f'<g class="recede" style="--fx:{fx:.1f}px;--fy:{fy:.1f}px;--d:{j * .03:.2f}s">'
            f'<ellipse class="{col}" opacity=".85" cx="{x:.1f}" cy="{y:.1f}" rx="{6 * size:.1f}" ry="{2.4 * size:.1f}" transform="rotate({rot:.0f} {x:.1f} {y:.1f})"/>'
            f'<circle class="fill-amber" cx="{x:.1f}" cy="{y:.1f}" r="{1.3 * size:.1f}"/></g>')
    hx, hy, _ = host
    out.append(
        f'<g class="flare" style="--d:1.9s;transform-origin:{hx:.1f}px {hy:.1f}px">'
        f'<circle class="fill-amber" opacity=".35" cx="{hx:.1f}" cy="{hy:.1f}" r="9"/>'
        f'<path class="ln c-red" d="M{hx - 12:.1f},{hy:.1f} L{hx + 12:.1f},{hy:.1f} M{hx:.1f},{hy - 12:.1f} L{hx:.1f},{hy + 12:.1f}"/>'
        f'<circle class="fill-red" cx="{hx:.1f}" cy="{hy:.1f}" r="3"/></g>')
    out.append(f'<circle class="fill-ink" cx="{cx}" cy="{cy}" r="2.5"/>')
    svg("cosmology", "\n".join(out))

# --- Massive black holes: tidal disruption ---------------------------------
def mbh():
    cx, cy = 200, 106
    sx, sy = 52, 50
    a_start = math.atan2((sy - cy) / 0.6, sx - cx)
    r_start = math.hypot(sx - cx, (sy - cy) / 0.6)
    pts = []
    n = 260
    for k in range(n + 1):
        t = k / n
        r = r_start * (1 - t) ** 1.4 + 30 * (1 - (1 - t) ** 1.4)
        a = a_start + t * 1.75 * 2 * math.pi
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a) * 0.6))
    out = [
        f'<ellipse class="ln c-amber faint" cx="{cx}" cy="{cy}" rx="30" ry="18"/>',
        draw(path(pts), "c-rust thick", 0.3),
        f'<circle class="fill-night" cx="{cx}" cy="{cy}" r="14"/>',
        f'<circle class="ln c-amber" cx="{cx}" cy="{cy}" r="19"/>',
        f'<ellipse class="pop fill-amber" style="--d:0s" cx="{sx}" cy="{sy}" rx="10" ry="7" transform="rotate(-28 {sx} {sy})"/>',
    ]
    svg("massive-black-holes", "\n".join(out))

# --- Galactic variables: a pulsating star ---------------------------------
def galactic():
    cx, cy = 160, 100
    out = [
        f'<circle class="ln c-ink faint dashed" cx="{cx}" cy="{cy}" r="30"/>',
        f'<circle class="ln c-ink faint dashed" cx="{cx}" cy="{cy}" r="52"/>',
        f'<g class="pulse" style="transform-origin:{cx}px {cy}px">'
        f'<circle class="fill-amber pulse-glow" cx="{cx}" cy="{cy}" r="58"/>'
        f'<circle class="fill-amber" opacity=".35" cx="{cx}" cy="{cy}" r="48"/>'
        f'<circle class="pulse-core" cx="{cx}" cy="{cy}" r="40"/></g>',
    ]
    svg("galactic-variables-and-transients", "\n".join(out))

# --- Supernovae: a star that swells, collapses and explodes ----------------
def sne():
    random.seed(11)
    cx, cy = 160, 100
    out = [f'<g style="transform-origin:{cx}px {cy}px">']
    # ejecta streaks
    for k in range(34):
        a = k / 22 * 2 * math.pi + random.uniform(-.12, .12)
        r0 = random.uniform(30, 52)
        r1 = r0 + random.uniform(10, 26)
        x0, y0 = cx + r0 * math.cos(a), cy + r0 * math.sin(a)
        x1, y1 = cx + r1 * math.cos(a), cy + r1 * math.sin(a)
        col = random.choice(("c-red", "c-rust", "c-amber"))
        bend = random.uniform(-.25, .25)
        mx, my = cx + (r0 + r1) / 2 * math.cos(a + bend * .3), cy + (r0 + r1) / 2 * math.sin(a + bend * .3)
        out.append(f'<path class="ln {col} ejecta" style="--d:{1.18 + random.uniform(0, .12):.2f}s" d="M{x0:.1f},{y0:.1f} Q{mx:.1f},{my:.1f} {x1:.1f},{y1:.1f}"/>')
    # debris knots flying outward
    for k in range(30):
        a = random.uniform(0, 2 * math.pi)
        r = random.uniform(40, 96)
        tx, ty = r * math.cos(a), r * math.sin(a)
        col = random.choice(("fill-red", "fill-rust", "fill-amber", "fill-ink"))
        out.append(f'<circle class="{col} debris" style="--tx:{tx:.1f}px;--ty:{ty:.1f}px;--d:{1.2 + random.uniform(0, .2):.2f}s" cx="{cx}" cy="{cy}" r="{random.uniform(1, 2.4):.1f}"/>')
    out.append('</g>')
    # expanding shells (remnant)
    for i, (r, col) in enumerate(((70, "c-red"), (52, "c-amber"))):
        out.append(f'<circle class="ln {col} shell" style="--d:{1.2 + i * .1:.2f}s;transform-origin:{cx}px {cy}px" cx="{cx}" cy="{cy}" r="{r}"/>')
    # flash
    out.append(f'<circle class="fill-amber flash" style="--d:1.15s;transform-origin:{cx}px {cy}px" cx="{cx}" cy="{cy}" r="40"/>')
    # the progenitor star
    out.append(f'<g class="progenitor" style="transform-origin:{cx}px {cy}px">'
               f'<circle class="fill-amber" opacity=".3" cx="{cx}" cy="{cy}" r="22"/>'
               f'<circle class="fill-rust" cx="{cx}" cy="{cy}" r="14"/></g>')
    # compact remnant left behind
    out.append(f'<circle class="fill-ink remnant" style="--d:1.6s" cx="{cx}" cy="{cy}" r="3"/>')
    svg("physics-of-supernovae-and-extragalactic-transients", "\n".join(out))

for fn in (mma, cosmology, mbh, galactic, sne):
    fn()
print("art written")
