#!/usr/bin/env python3
"""Make the share-card (OGP) image source tools/og.svg, 1200x630.

public/og.png is a browser rendering of it: open tools/og.svg in a browser at 100% zoom and
save it as a 1200x630 PNG (for example by drawing it onto a canvas and saving the canvas).
Only needed again if the design changes; public/og.png is committed."""
import base64, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# No text: link previews crop the image (often to the centre), and they print the page
# title under it anyway. A centred grid of flags reads well at any crop.
FLAGS = ["jp", "br", "ca", "za", "in", "kr", "mx", "gb",
         "ke", "au", "tr", "ar", "np", "se", "eg", "pe",
         "vn", "fr", "gh", "nz", "us", "ch", "mn", "cu",
         "de", "it", "ng", "th", "cl", "gr", "jm", "fi"]
W, H, COLS = 1200, 630, 8
ROWS = len(FLAGS) // COLS
fw, fh, gap = 124, 93, 16
x0 = (W - COLS * fw - (COLS - 1) * gap) // 2
y0 = (H - ROWS * fh - (ROWS - 1) * gap) // 2
imgs = []
for k, iso in enumerate(FLAGS):
    with open(os.path.join(ROOT, "vendor", "flag-icons", "4x3", f"{iso}.svg"), "rb") as f:
        data = base64.b64encode(f.read()).decode()
    x, y = x0 + (k % COLS) * (fw + gap), y0 + (k // COLS) * (fh + gap)
    imgs.append(f'<rect x="{x-1}" y="{y-1}" width="{fw+2}" height="{fh+2}" rx="5" fill="#ffffff22"/>'
                f'<image x="{x}" y="{y}" width="{fw}" height="{fh}" preserveAspectRatio="xMidYMid slice" href="data:image/svg+xml;base64,{data}"/>')
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<rect width="{W}" height="{H}" fill="#12191d"/>
{"".join(imgs)}
</svg>'''
with open(os.path.join(ROOT, "tools", "og.svg"), "w", encoding="utf-8") as f:
    f.write(svg)
print("wrote tools/og.svg")
