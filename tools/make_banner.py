"""Draw the GitHub profile banner (assets/fig1.svg) in the style of my portfolio.

Usage: python make_banner.py <fonts_dir> <out.svg>

<fonts_dir> holds Newsreader-VF.ttf, Newsreader-Italic-VF.ttf, IBMPlexMono-Regular.ttf
and IBMPlexMono-Medium.ttf (SIL Open Font License 1.1, from github.com/google/fonts).
Text is converted to outlines (no font files are embedded), so the image renders the
same everywhere. Every panel is procedural and illustrative, not data.
"""
import math
import sys
from pathlib import Path

import numpy as np
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.recordingPen import DecomposingRecordingPen

FONTS = Path(sys.argv[1])
OUT = Path(sys.argv[2])
rng = np.random.default_rng(23)

# ---- Direction D "Darkroom" plate tokens (DESIGN_SYSTEM.md) ----
PLATE = "#121110"
SUNK = "#1B1917"
INK = "#ECE6DB"
MUTED = "#A39C90"
RULE = "#3A3530"
SAFE = "#FF7A5C"

MAGMA = ["#000004", "#140e36", "#3b0f70", "#641a80", "#8c2981", "#b73779",
         "#de4968", "#f7705c", "#fe9f6d", "#fecf92", "#fcfdbf"]
CIVIDIS = ["#00224e", "#35456c", "#7c7b78", "#bcaf6f", "#fee838"]


def hex2rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)


def ramp(stops, t):
    t = min(max(t, 0.0), 1.0) * (len(stops) - 1)
    i = min(int(t), len(stops) - 2)
    c = hex2rgb(stops[i]) * (1 - (t - i)) + hex2rgb(stops[i + 1]) * (t - i)
    return "#%02x%02x%02x" % tuple(int(round(v)) for v in c)


def mix(a, b, t):
    c = hex2rgb(a) * (1 - t) + hex2rgb(b) * t
    return "#%02x%02x%02x" % tuple(int(round(v)) for v in c)


def f1(x):
    s = f"{x:.1f}"
    return s[:-2] if s.endswith(".0") else s


# ---------------------------------------------------------------- type
class Face:
    def __init__(self, path, axes=None):
        font = TTFont(path)
        if axes:
            font = instancer.instantiateVariableFont(font, axes)
        self.gs = font.getGlyphSet()
        self.cmap = font.getBestCmap()
        self.hmtx = font["hmtx"]
        self.upm = font["head"].unitsPerEm
        self.kern = self._kerning(font)

    @staticmethod
    def _kerning(font):
        """Pair-adjustment (GPOS type 2) lookups of the 'kern' feature."""
        subtables = []
        if "GPOS" not in font:
            return subtables
        gpos = font["GPOS"].table
        idx = set()
        for fr in gpos.FeatureList.FeatureRecord:
            if fr.FeatureTag == "kern":
                idx.update(fr.Feature.LookupListIndex)
        for i in sorted(idx):
            lk = gpos.LookupList.Lookup[i]
            for st in lk.SubTable:
                if lk.LookupType == 9:
                    if st.ExtensionLookupType != 2:
                        continue
                    st = st.ExtSubTable
                elif lk.LookupType != 2:
                    continue
                subtables.append(st)
        return subtables

    def pair(self, a, b):
        for st in self.kern:
            cov = st.Coverage.glyphs
            if a not in cov:
                continue
            if st.Format == 1:
                for rec in st.PairSet[cov.index(a)].PairValueRecord:
                    if rec.SecondGlyph == b:
                        v = getattr(rec, "Value1", None)
                        return getattr(v, "XAdvance", 0) or 0
            elif st.Format == 2:
                c1 = st.ClassDef1.classDefs.get(a, 0)
                c2 = st.ClassDef2.classDefs.get(b, 0)
                v = getattr(st.Class1Record[c1].Class2Record[c2], "Value1", None)
                x = getattr(v, "XAdvance", 0) or 0
                if x:
                    return x
        return 0

    def glyphs(self, text):
        return [self.cmap.get(ord(ch), ".notdef") for ch in text]

    def width(self, text, size, track=0.0):
        g = self.glyphs(text)
        w = sum(self.hmtx[n][0] for n in g)
        w += sum(self.pair(a, b) for a, b in zip(g, g[1:]))
        return w * size / self.upm + track * size * (len(g) - 1)

    def glyph_id(self, name):
        """Define a glyph once, in font units, and return its id for <use>."""
        key = (id(self), name)
        if key not in GLYPHS:
            rec = DecomposingRecordingPen(self.gs)
            self.gs[name].draw(rec)
            pen = SVGPathPen(None, ntos=lambda v: str(int(round(v))))
            rec.replay(pen)
            d = pen.getCommands()
            GLYPHS[key] = (f"t{len(GLYPHS)}", d)
        gid, d = GLYPHS[key]
        return gid if d else None

    def uses(self, text, x, y, size, fill, track=0.0, anchor="start"):
        if anchor == "end":
            x -= self.width(text, size, track)
        elif anchor == "middle":
            x -= self.width(text, size, track) / 2
        s = size / self.upm
        out = []
        g = self.glyphs(text)
        for i, name in enumerate(g):
            gid = self.glyph_id(name)
            if gid:
                out.append(f'<use href="#{gid}" transform="matrix({s:.5g} 0 0 {-s:.5g} {f1(x)} {f1(y)})"/>')
            x += self.hmtx[name][0] * s + track * size
            if i + 1 < len(g):
                x += self.pair(name, g[i + 1]) * s
        return f'<g fill="{fill}">{"".join(out)}</g>'


GLYPHS = {}


serif = Face(FONTS / "Newsreader-VF.ttf", {"wght": 300, "opsz": 72})
italic = Face(FONTS / "Newsreader-Italic-VF.ttf", {"wght": 300, "opsz": 36})
label_italic = Face(FONTS / "Newsreader-Italic-VF.ttf", {"wght": 400, "opsz": 16})
mono = Face(FONTS / "IBMPlexMono-Regular.ttf")
mono_md = Face(FONTS / "IBMPlexMono-Medium.ttf")

W, H, M = 1280, 510, 56
parts = []


def text(face, s, x, y, size, fill, track=0.0, anchor="start"):
    parts.append(face.uses(s, x, y, size, fill, track, anchor))


# ---------------------------------------------------------------- header
TRACK = 0.12
text(mono, "RESEARCHER · ENGINEER · CREATIVE TECHNOLOGIST", M, 54, 14, MUTED, TRACK)
text(mono, "FIG. 1 · ILLUSTRATIVE", W - M, 54, 14, MUTED, TRACK, "end")
parts.append(f'<rect x="{M}" y="73" width="{W - 2 * M}" height="1" fill="{RULE}"/>')
text(serif, "Chirayu Sakarkar", M - 4, 178, 100, INK, -0.005)
text(italic, "Measuring the world in pixels, points and spectrograms.", M, 232, 34, INK)

text(mono, "THE SAME QUESTION, ONE DIMENSION AT A TIME", M, 300, 14, MUTED, TRACK)
arrow_w = mono.width("SPACE", 14, TRACK)
text(mono, "SPACE", W - M, 300, 14, MUTED, TRACK, "end")
text(mono_md, "→", W - M - arrow_w - 10, 300, 14, SAFE, 0, "end")
text(mono, "SIGNAL", W - M - arrow_w - 10 - mono.width("→", 14) - 10, 300, 14, MUTED, TRACK, "end")

# ---------------------------------------------------------------- panels
PY, PH, GAP = 318, 118, 17.6
PW = (W - 2 * M - 5 * GAP) / 6
LABELS = [("1D · SEQUENCE", "Genomes"), ("2D · SPECTROGRAM", "Bird calls"),
          ("2D · IMAGE", "Street scenes"), ("2.5D · RANGE", "Depth & range"),
          ("3D · POINTS", "Point clouds"), ("3D · GAUSSIANS", "Splats")]
defs = []


def panel_x(i):
    return M + i * (PW + GAP)


for i in range(6):
    x = panel_x(i)
    defs.append(f'<clipPath id="p{i}"><rect x="{f1(x)}" y="{PY}" width="{f1(PW)}" height="{PH}"/></clipPath>')
    parts.append(f'<rect x="{f1(x)}" y="{PY}" width="{f1(PW)}" height="{PH}" fill="{SUNK}"/>')
    text(mono, LABELS[i][0], x, PY + PH + 28, 13, MUTED, 0.08)
    text(label_italic, LABELS[i][1], x, PY + PH + 54, 20, INK)


def group(i, body):
    parts.append(f'<g clip-path="url(#p{i})">{"".join(body)}</g>')


def cells(x0, y0, cw, rh, colors):
    """One path per colour; horizontal runs of equal colour become one rectangle."""
    by_color = {}
    for r, row in enumerate(colors):
        c = 0
        while c < len(row):
            col = row[c]
            run = 1
            while c + run < len(row) and row[c + run] == col:
                run += 1
            if col is not None:
                x, y = x0 + c * cw, y0 + r * rh
                by_color.setdefault(col, []).append(f"M{f1(x)} {f1(y)}h{f1(run * cw + .3)}v{f1(rh + .3)}h-{f1(run * cw + .3)}z")
            c += run
    return [f'<path fill="{k}" d="{"".join(v)}"/>' for k, v in by_color.items()]


def q(t, levels=28):
    return round(min(max(t, 0.0), 1.0) * (levels - 1)) / (levels - 1)


# 1 · sequence: one stop-codon-free stretch between two stop codons
x0 = panel_x(0)
STOPS = {"TAA", "TAG", "TGA"}
bases = "ACGT"


def codon():
    while True:
        c = "".join(rng.choice(list(bases), 3))
        if c not in STOPS:
            return c


rows = [[codon() for _ in range(4)] for _ in range(6)]
rows[0][2], rows[4][1] = "TAG", "TGA"
body = []
cell, cg = 11.2, 6.4
row_w = 12 * cell + 3 * cg
sx = x0 + (PW - row_w) / 2
for r, row in enumerate(rows):
    y = PY + 25 + r * 16.5
    for c, cod in enumerate(row):
        stop = cod in STOPS
        free = (r, c) > (0, 2) and (r, c) < (4, 1)
        fill = SAFE if stop else (INK if free else "#6E685F")
        for k, ch in enumerate(cod):
            cx = sx + (c * 3 + k) * cell + c * cg + cell / 2
            body.append((mono_md if stop else mono).uses(ch, cx, y, 13, fill, 0, "middle"))
group(0, body)

# 2 · spectrogram: three falling whistles, a trill, a rising note (synthetic)
x0 = panel_x(1)
C, R = 36, 22
cw, rh = PW / C, PH / R
grid = rng.random((R, C)) * 0.10
segments = [(1, 8, .42, .26), (10, 16, .46, .28), (18, 24, .40, .25), (31, 35, .24, .46)]


def put(col, f, amp, width=0.9):
    r0 = (1 - f) * (R - 1)
    for r in range(R):
        grid[r, col] += amp * math.exp(-((r - r0) / width) ** 2)


for a, b, f0, f_end in segments:
    for col in range(a, b + 1):
        t = (col - a) / max(b - a, 1)
        f = f0 + (f_end - f0) * t
        env = math.sin(math.pi * (0.15 + 0.7 * t))
        put(col, f, 0.95 * env)
        put(col, min(f * 1.9, 0.97), 0.32 * env)
for col in range(25, 31):
    put(col, 0.50 + 0.09 * math.sin(col * 2.6), 0.85)
colors = [[ramp(MAGMA, 0.1 + 0.8 * q(min(grid[r, c], 1.0) ** 0.8)) for c in range(C)] for r in range(R)]
group(1, cells(x0, PY, cw, rh, colors))

# 3 · image: a coarse street scene, one easy detection and one rare one
x0 = panel_x(2)
C, R = 24, 16
cw, rh = PW / C, PH / R
lum = np.zeros((R, C))
for r in range(R):
    for c in range(C):
        if r < 5:
            v = 0.50 - r * 0.03
        elif r < 9:
            v = 0.26 + 0.10 * ((c // 3) % 2) + rng.normal(0, .03)
        else:
            v = 0.20 + rng.normal(0, .025)
            if r == 12 and c % 4 < 2:
                v = 0.55
        lum[r, c] = v
lum[7:12, 3:10] = 0.11
lum[8, 4:9] = 0.33
lum[11, 4] = lum[11, 8] = 0.05
lum[10:13, 16:19] = 0.62
lum[9, 18] = 0.62
body = cells(x0, PY, cw, rh, [[mix(SUNK, INK, q(float(lum[r, c]), 20)) for c in range(C)] for r in range(R)])


def box(c0, r0, c1, r1, color, label, sw):
    bx, by = x0 + c0 * cw, PY + r0 * rh
    bw, bh = (c1 - c0) * cw, (r1 - r0) * rh
    body.append(f'<rect x="{f1(bx)}" y="{f1(by)}" width="{f1(bw)}" height="{f1(bh)}" fill="none" stroke="{color}" stroke-width="{sw}"/>')
    tw = mono_md.width(label, 9.5) + 6
    body.append(f'<rect x="{f1(bx - sw / 2)}" y="{f1(by - 13)}" width="{f1(tw)}" height="13" fill="{color}"/>')
    body.append(mono_md.uses(label, bx + 3 - sw / 2, by - 3.2, 9.5, PLATE))


box(2.6, 6.6, 10.4, 12.4, MUTED, "car .91", 1.2)
box(15.5, 8.6, 19.5, 13.4, SAFE, "dog .41", 1.6)
group(2, body)

# 4 · range image of a tree, cividis, no-return cells left empty
x0 = panel_x(3)
C, R = 36, 22
cw, rh = PW / C, PH / R
colors = []
for r in range(R):
    row = []
    for c in range(C):
        u, v = (c + .5) / C, (r + .5) / R
        d = None
        if 0.12 < v < 0.80 and rng.random() < 0.45:
            d = 0.92 + rng.normal(0, .03)   # far wall, patchy returns
        if v > 0.80:                        # ground: near at the bottom, far at the horizon
            d = 0.30 + (1 - (v - 0.80) / 0.20) * 0.45
        if abs(u - 0.5) < 0.04 and v > 0.50:
            d = 0.42                        # trunk
        ex, ey = (u - 0.5) / 0.27, (v - 0.36) / 0.27
        e = ex * ex + ey * ey
        if e < 1 + rng.normal(0, .10):
            d = 0.30 + 0.30 * min(e, 1) + rng.normal(0, .025)   # canopy: centre nearest
        row.append(None if d is None else ramp(CIVIDIS, 0.12 + 0.88 * q(1 - d, 20)))
    colors.append(row)
group(3, cells(x0, PY, cw, rh, colors))

# 5 · point cloud of the same tree, coloured by height
x0 = panel_x(4)
pts = []
for _ in range(520):                       # canopy: noisy ellipsoid shell
    th, ph = rng.uniform(0, 2 * math.pi), math.acos(rng.uniform(-1, 1))
    rr = rng.uniform(0.75, 1.0)
    pts.append((0.42 * rr * math.sin(ph) * math.cos(th), 0.62 + 0.30 * rr * math.cos(ph), 0.42 * rr * math.sin(ph) * math.sin(th)))
for _ in range(90):                        # trunk
    th = rng.uniform(0, 2 * math.pi)
    pts.append((0.035 * math.cos(th), rng.uniform(0, 0.42), 0.035 * math.sin(th)))
for _ in range(170):                       # ground disc
    a, rr = rng.uniform(0, 2 * math.pi), 0.7 * math.sqrt(rng.random())
    pts.append((rr * math.cos(a), rng.normal(0, .008), rr * math.sin(a)))
yaw, tilt = 0.5, 0.32
proj = []
for px, py, pz in pts:
    xr = px * math.cos(yaw) + pz * math.sin(yaw)
    zr = -px * math.sin(yaw) + pz * math.cos(yaw)
    yv = py * math.cos(tilt) - zr * math.sin(tilt)
    depth = py * math.sin(tilt) + zr * math.cos(tilt)
    proj.append((depth, x0 + PW / 2 + xr * 118, PY + PH - 16 - yv * 92, py))
by_color = {}
for depth, sx, sy, h in sorted(proj, reverse=True):
    col = ramp(MAGMA, 0.25 + 0.65 * q(min(h / 0.95, 1), 16))
    by_color.setdefault(col, []).append(f"M{f1(sx - 1.15)} {f1(sy)}a1.15 1.15 0 1 0 2.3 0a1.15 1.15 0 1 0-2.3 0")
group(4, [f'<path fill="{k}" d="{"".join(v)}"/>' for k, v in by_color.items()])

# 6 · Gaussian splats: anisotropic, soft-edged, overlapping
x0 = panel_x(5)
greens = ["#4E8F6A", "#6FBFA0", "#3E7457", "#8DB58A", "#5C9E77"]
for k, col in enumerate(greens + ["#9C9182", "#7A6A58"]):
    defs.append(f'<radialGradient id="g{k}"><stop offset="0" stop-color="{col}" stop-opacity=".95"/>'
                f'<stop offset=".55" stop-color="{col}" stop-opacity=".45"/>'
                f'<stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>')
body = []
splats = []
for _ in range(70):
    a, rr = rng.uniform(0, 2 * math.pi), math.sqrt(rng.random())
    splats.append((PW / 2 + 54 * rr * math.cos(a), 46 + 34 * rr * math.sin(a), rng.integers(0, 5), rng.uniform(7, 17), rng.uniform(3, 8)))
for _ in range(8):
    splats.append((PW / 2 + rng.normal(0, 2), rng.uniform(72, 104), 5, rng.uniform(3, 5), rng.uniform(6, 11)))
for _ in range(14):
    splats.append((PW / 2 + rng.uniform(-70, 70), rng.uniform(104, 114), 6, rng.uniform(10, 18), rng.uniform(2, 4)))
for cx, cy, g, rx, ry in splats:
    ang = rng.uniform(-60, 60) if g < 5 else rng.uniform(-8, 8)
    body.append(f'<ellipse cx="{f1(x0 + cx)}" cy="{f1(PY + cy)}" rx="{f1(rx)}" ry="{f1(ry)}" fill="url(#g{g})" transform="rotate({f1(ang)} {f1(x0 + cx)} {f1(PY + cy)})"/>')
group(5, body)

# ---------------------------------------------------------------- write
title = "Chirayu Sakarkar: measuring the world in pixels, points and spectrograms"
desc = ("Banner in the style of the portfolio. Six small illustrative panels show the same question one "
        "dimension at a time: a DNA sequence with two stop codons, a synthetic bird-call spectrogram, "
        "a street scene with a confident car detection and a hesitant dog detection, a range image of "
        "a tree, a point cloud of the tree and Gaussian splats. All panels are procedural, not data.")
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t d">'
       f'<title id="t">{title}</title><desc id="d">{desc}</desc>'
       f'<!-- Type: Newsreader and IBM Plex Mono (SIL Open Font License 1.1), converted to outlines. Panels are procedural. -->'
       f'<defs>{"".join(defs)}{"".join(f"<path id={chr(34)}{gid}{chr(34)} d={chr(34)}{d}{chr(34)}/>" for gid, d in GLYPHS.values() if d)}</defs>'
       f'<rect width="{W}" height="{H}" fill="{PLATE}"/>{"".join(parts)}</svg>')
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(svg, encoding="utf-8")
print(f"wrote {OUT} ({len(svg.encode()) / 1024:.0f} KB)")
