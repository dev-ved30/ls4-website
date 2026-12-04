#!/usr/bin/env python3
"""Generates src/partials/focal-plane.html: the 32-CCD QUEST focal plane,
quadrant filters g, i / i, z. Each CCD carries a --d delay so the panel can
'read out' column by column when it scrolls into view."""
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "src" / "partials" / "focal-plane.html"
W, H, GAP, QGAP, PAD = 44, 46, 3, 10, 10
cols = [c * (W + GAP) + (QGAP if c >= 4 else 0) for c in range(8)]
rows = [r * (H + GAP) + (QGAP if r >= 2 else 0) for r in range(4)]
vw, vh = cols[-1] + W + 2 * PAD, rows[-1] + H + 2 * PAD
band = lambda c, r: [["g", "i"], ["i", "z"]][r >= 2][c >= 4]

out = [f'<svg class="fp" id="fp" viewBox="0 0 {vw} {vh}" role="img" aria-label="g, i, i, z">',
       f'<rect class="frame" x="0.5" y="0.5" width="{vw - 1}" height="{vh - 1}"/>']
for c in range(8):
    for r in range(4):
        d = (c * 4 + r) * 28
        out.append(f'<rect class="ccd {band(c, r)}" style="--d:{d}ms" x="{cols[c] + PAD}" y="{rows[r] + PAD}" width="{W}" height="{H}"/>')
for qc in (0, 1):
    for qr in (0, 1):
        x0, x1 = cols[qc * 4] + PAD, cols[qc * 4 + 3] + W + PAD
        y0, y1 = rows[qr * 2] + PAD, rows[qr * 2 + 1] + H + PAD
        out.append(f'<text x="{(x0 + x1) / 2}" y="{(y0 + y1) / 2}">{[["g", "i"], ["i", "z"]][qr][qc]}</text>')
out.append("</svg>")

OUT.write_text(f'''<div class="fp-panel">
{chr(10).join(out)}
<div class="fp-legend" data-fp-legend="fp">
<button type="button" data-band="g" aria-pressed="false" style="--c:var(--band-g)">g</button>
<button type="button" data-band="i" aria-pressed="false" style="--c:var(--band-i)">i</button>
<button type="button" data-band="z" aria-pressed="false" style="--c:var(--band-z)">z</button>
</div>
</div>
''')
print("focal plane written")
