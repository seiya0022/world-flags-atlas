#!/usr/bin/env python3
"""Make the share-card (OGP) image source tools/og.svg, 1200x630.

public/og.png is a browser rendering of it: open tools/og.svg in a browser at 100% zoom and
save it as a 1200x630 PNG (for example by drawing it onto a canvas and saving the canvas).
Only needed again if the design changes; public/og.png is committed."""
import base64, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FLAGS = ["jp", "br", "ca", "za", "in", "kr", "mx", "gb", "ke", "au", "tr", "ar",
         "np", "se", "eg", "pe", "vn", "fr", "gh", "nz", "us", "ch", "mn", "cu"]
W, H, COLS = 1200, 630, 6
fw, fh, gap = 92, 69, 14
x0 = W - 60 - COLS * fw - (COLS - 1) * gap
y0 = (H - 4 * fh - 3 * gap) // 2
imgs = []
for k, iso in enumerate(FLAGS):
    with open(os.path.join(ROOT, "vendor", "flag-icons", "4x3", f"{iso}.svg"), "rb") as f:
        data = base64.b64encode(f.read()).decode()
    x, y = x0 + (k % COLS) * (fw + gap), y0 + (k // COLS) * (fh + gap)
    imgs.append(f'<rect x="{x-1}" y="{y-1}" width="{fw+2}" height="{fh+2}" rx="5" fill="#ffffff22"/>'
                f'<image x="{x}" y="{y}" width="{fw}" height="{fh}" preserveAspectRatio="xMidYMid slice" href="data:image/svg+xml;base64,{data}"/>')
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<rect width="{W}" height="{H}" fill="#12191d"/>
<rect x="0" y="0" width="14" height="{H}" fill="#d2462a"/>
<text x="70" y="250" font-family="Hiragino Mincho ProN, serif" font-weight="800" font-size="62" fill="#e8ecea">国名と国旗の</text>
<text x="70" y="330" font-family="Hiragino Mincho ProN, serif" font-weight="800" font-size="62" fill="#e8ecea">地図帳</text>
<text x="72" y="392" font-family="Menlo, monospace" font-size="22" letter-spacing="3" fill="#6cc0d2">FLAGS &amp; NATIONS ATLAS</text>
<text x="72" y="450" font-family="Hiragino Sans, sans-serif" font-size="24" fill="#9aa8ae">197か国の国名・国旗・地図クイズ</text>
{"".join(imgs)}
</svg>'''
with open(os.path.join(ROOT, "tools", "og.svg"), "w", encoding="utf-8") as f:
    f.write(svg)
print("wrote tools/og.svg")
