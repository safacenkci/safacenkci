"""Profil README'si için animasyonlu 3D SVG'leri üretir.

Çalıştırma:  python assets/generator/build.py
Çıktılar:    assets/header.svg, assets/tech-stack.svg, assets/footer.svg

SVG'ler yalnızca SMIL/CSS animasyonu kullanır (JavaScript yok), bu yüzden
GitHub README içinde <img> olarak oynar.
"""

import math
import random
from itertools import combinations
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent

PURPLE = "#512BD4"
RED = "#DD0031"
BLUE = "#02569B"
CYAN = "#22D3EE"
PINK = "#FF4D8D"
VIOLET = "#A78BFA"
SKY = "#38BDF8"
FONT = "'Segoe UI', 'Inter', 'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "'Cascadia Code', 'Fira Code', Consolas, 'SFMono-Regular', Menlo, monospace"


# --------------------------------------------------------------------------- yardımcılar
def n(x: float) -> str:
    """Kısa sayı yazımı (dosya boyutu için)."""
    s = f"{x:.1f}"
    if s.endswith(".0"):
        s = s[:-2]
    return "0" if s == "-0" else s


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rgb_hex(c):
    return "#" + "".join(f"{max(0, min(255, round(v))):02x}" for v in c)


def mix(a, b, t):
    a, b = hex_rgb(a), hex_rgb(b)
    return rgb_hex([a[i] + (b[i] - a[i]) * t for i in range(3)])


def shade(h, k):
    """k>0 beyaza, k<0 siyaha doğru."""
    return mix(h, "#ffffff", k) if k >= 0 else mix(h, "#000000", -k)


def stars(w, h, count, seed, max_y=None):
    rnd = random.Random(seed)
    out = []
    for _ in range(count):
        x = rnd.uniform(0, w)
        y = rnd.uniform(0, max_y or h)
        r = rnd.choice([0.6, 0.8, 1.0, 1.3, 1.6])
        dur = rnd.uniform(2.5, 6)
        lo = rnd.uniform(0.1, 0.35)
        hi = rnd.uniform(0.6, 1)
        out.append(
            f'<circle cx="{n(x)}" cy="{n(y)}" r="{r}" fill="#fff" opacity="{lo:.2f}">'
            f'<animate attributeName="opacity" values="{lo:.2f};{hi:.2f};{lo:.2f}" dur="{dur:.1f}s" '
            f'begin="-{rnd.uniform(0, dur):.1f}s" repeatCount="indefinite"/></circle>'
        )
    return "\n".join(out)


def grid_floor(uid, w, horizon, bottom, vpx, color, lines=11, dur=4.0, spacing=95):
    """Ufka doğru akan perspektif ızgara zemin."""
    depth = bottom - horizon
    parts = [
        f'<linearGradient id="{uid}-fade" x1="0" y1="{horizon}" x2="0" y2="{bottom}" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="#fff" stop-opacity="0"/>'
        f'<stop offset="0.35" stop-color="#fff" stop-opacity="0.45"/>'
        f'<stop offset="1" stop-color="#fff" stop-opacity="1"/></linearGradient>'
        f'<mask id="{uid}-mask"><rect x="0" y="{horizon}" width="{w}" height="{depth}" fill="url(#{uid}-fade)"/></mask>'
        f'<linearGradient id="{uid}-floor" x1="0" y1="{horizon}" x2="0" y2="{bottom}" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="{PURPLE}" stop-opacity="0.35"/>'
        f'<stop offset="1" stop-color="#05040c" stop-opacity="0"/></linearGradient>'
    ]
    defs = "".join(parts)
    g = [f'<rect x="0" y="{horizon}" width="{w}" height="{depth}" fill="url(#{uid}-floor)"/>',
         f'<g mask="url(#{uid}-mask)" stroke="{color}" stroke-width="1.2" fill="none">']
    k = int(w / spacing) + 8
    for i in range(-k, k + 1):
        g.append(f'<line x1="{n(vpx)}" y1="{horizon}" x2="{n(vpx + i * spacing * 2.2)}" y2="{bottom}"/>')
    # yatay çizgiler: derinlik d 12'den 1'e lineer akar, ekranda y = ufuk + derinlik/d
    samples = 24
    ys = [horizon + depth / (12 - 11 * (s / samples)) for s in range(samples + 1)]
    vals = ";".join(n(y) for y in ys)
    for i in range(lines):
        begin = -dur * i / lines
        g.append(
            f'<line x1="0" x2="{w}" y1="{horizon}" y2="{horizon}">'
            f'<animate attributeName="y1" values="{vals}" dur="{dur}s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="y2" values="{vals}" dur="{dur}s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
            f'</line>'
        )
    g.append("</g>")
    # ufuk parlaması
    g.append(
        f'<rect x="0" y="{horizon - 1.5}" width="{w}" height="3" fill="url(#{uid}-hz)"/>'
    )
    defs += (
        f'<linearGradient id="{uid}-hz" x1="0" x2="1">'
        f'<stop offset="0" stop-color="{color}" stop-opacity="0"/>'
        f'<stop offset="0.5" stop-color="#fff" stop-opacity="0.9"/>'
        f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></linearGradient>'
    )
    return defs, "\n".join(g)


def extruded_text(text, x, y, size, depth, front_fill, side_from, side_to, *, weight=800,
                  anchor="start", text_length=None, spacing=0, extra=""):
    """Katmanlı 'ekstrüzyon' ile 3D görünümlü yazı."""
    tl = f' textLength="{text_length}" lengthAdjust="spacingAndGlyphs"' if text_length else ""
    common = (f'font-family="{FONT}" font-size="{size}" font-weight="{weight}" '
              f'text-anchor="{anchor}" letter-spacing="{spacing}"{tl}')
    out = []
    for k in range(depth, 0, -1):
        c = mix(side_from, side_to, k / depth)
        out.append(f'<text x="{n(x + k * 0.9)}" y="{n(y + k * 0.9)}" fill="{c}" {common}>{text}</text>')
    out.append(f'<text x="{n(x)}" y="{n(y)}" fill="{front_fill}" {common} {extra}>{text}</text>')
    return "\n".join(out)


def shimmer_gradient(uid, stops, dur=6):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return (
        f'<linearGradient id="{uid}" x1="0" y1="0" x2="1" y2="0" spreadMethod="reflect">{s}'
        f'<animateTransform attributeName="gradientTransform" type="translate" '
        f'values="-1 0;1 0;-1 0" dur="{dur}s" repeatCount="indefinite"/></linearGradient>'
    )


# --------------------------------------------------------------------------- 3D çokyüzlü
PHI = (1 + 5 ** 0.5) / 2


def icosahedron():
    v = []
    for a in (-1, 1):
        for b in (-PHI, PHI):
            v += [(0, a, b), (a, b, 0), (b, 0, a)]
    faces = []
    for i, j, k in combinations(range(len(v)), 3):
        if all(abs(dist(v[p], v[q]) - 2) < 1e-6 for p, q in ((i, j), (j, k), (i, k))):
            nrm = cross(sub(v[j], v[i]), sub(v[k], v[i]))
            cen = [(v[i][t] + v[j][t] + v[k][t]) / 3 for t in range(3)]
            faces.append((i, j, k) if dot(nrm, cen) > 0 else (i, k, j))
    return v, faces


def sub(a, b): return [a[i] - b[i] for i in range(3)]
def dot(a, b): return sum(a[i] * b[i] for i in range(3))
def cross(a, b): return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
def dist(a, b): return math.sqrt(dot(sub(a, b), sub(a, b)))
def norm(a):
    L = math.sqrt(dot(a, a))
    return [c / L for c in a]


def rot(p, ax, ay, az):
    x, y, z = p
    c, s = math.cos(ay), math.sin(ay)
    x, z = x * c + z * s, -x * s + z * c
    c, s = math.cos(ax), math.sin(ax)
    y, z = y * c - z * s, y * s + z * c
    c, s = math.cos(az), math.sin(az)
    x, y = x * c - y * s, x * s + y * c
    return [x, y, z]


def polyhedron_svg(cx, cy, radius, frames=72, dur=18, palette=(PINK, VIOLET, SKY, PURPLE)):
    verts, faces = icosahedron()
    scale0 = radius / math.sqrt(1 + PHI * PHI)
    cam = 6.0  # kamera uzaklığı (birim)
    light = norm([-0.45, 0.75, 0.9])

    def base_color(nobj):
        t = (math.atan2(nobj[2], nobj[0]) / (2 * math.pi)) % 1
        seg = t * len(palette)
        i = int(seg) % len(palette)
        return mix(palette[i], palette[(i + 1) % len(palette)], seg - int(seg))

    face_d = [[] for _ in faces]
    face_fill = [[] for _ in faces]
    face_fo = [[] for _ in faces]
    face_so = [[] for _ in faces]
    for f in range(frames + 1):
        t = f / frames
        ay = 2 * math.pi * t
        ax = 0.45 + 0.35 * math.sin(2 * math.pi * t)
        az = 0.25 * math.sin(4 * math.pi * t)
        R = [rot(p, ax, ay, az) for p in verts]
        P = []
        for x, y, z in R:
            k = cam / (cam - z / math.sqrt(1 + PHI * PHI))
            P.append((cx + x * scale0 * k, cy - y * scale0 * k))
        for fi, (a, b, c) in enumerate(faces):
            nrm = norm(cross(sub(R[b], R[a]), sub(R[c], R[a])))
            cen = [(R[a][t_] + R[b][t_] + R[c][t_]) / 3 for t_ in range(3)]
            to_cam = sub([0, 0, cam * math.sqrt(1 + PHI * PHI)], cen)
            front = dot(nrm, to_cam) > 0
            nobj = norm(cross(sub(verts[b], verts[a]), sub(verts[c], verts[a])))
            lam = max(0.0, dot(nrm, light))
            spec = max(0.0, dot(nrm, norm([light[0], light[1], light[2] + 1]))) ** 18
            col = shade(base_color(nobj), -0.55 + 0.75 * lam)
            col = mix(col, "#ffffff", min(0.6, spec * 0.7))
            face_d[fi].append(
                f"M{n(P[a][0])} {n(P[a][1])}L{n(P[b][0])} {n(P[b][1])}L{n(P[c][0])} {n(P[c][1])}Z")
            face_fill[fi].append(col)
            face_fo[fi].append("0.93" if front else "0")
            face_so[fi].append("0.9" if front else "0.22")
    out = []
    for fi in range(len(faces)):
        out.append(
            f'<path d="{face_d[fi][0]}" fill="{face_fill[fi][0]}" stroke="#e9e4ff" stroke-width="1" '
            f'stroke-linejoin="round" fill-opacity="{face_fo[fi][0]}" stroke-opacity="{face_so[fi][0]}">'
            f'<animate attributeName="d" values="{";".join(face_d[fi])}" dur="{dur}s" repeatCount="indefinite"/>'
            f'<animate attributeName="fill" values="{";".join(face_fill[fi])}" dur="{dur}s" repeatCount="indefinite"/>'
            f'<animate attributeName="fill-opacity" values="{";".join(face_fo[fi])}" dur="{dur}s" '
            f'calcMode="discrete" repeatCount="indefinite"/>'
            f'<animate attributeName="stroke-opacity" values="{";".join(face_so[fi])}" dur="{dur}s" '
            f'calcMode="discrete" repeatCount="indefinite"/>'
            f'</path>'
        )
    return "\n".join(out)


def orbit(uid, cx, cy, rx, ry, angle, color, dur, layer, r_dot=5, reverse=False):
    """Yörünge halkası: layer='back' üst yarıyı, 'front' alt yarıyı çizer (cismin arkası/önü)."""
    clip_y = -ry - 20 if layer == "back" else 0
    path = (f"M{n(-rx)} 0A{n(rx)} {n(ry)} 0 1 {0 if reverse else 1} {n(rx)} 0"
            f"A{n(rx)} {n(ry)} 0 1 {0 if reverse else 1} {n(-rx)} 0")
    op = "0.35" if layer == "back" else "0.85"
    return (
        f'<clipPath id="{uid}-{layer}"><rect x="{-rx - 30}" y="{clip_y}" width="{2 * rx + 60}" height="{ry + 20}"/></clipPath>'
        f'<g transform="translate({cx} {cy}) rotate({angle})" clip-path="url(#{uid}-{layer})">'
        f'<ellipse rx="{rx}" ry="{ry}" fill="none" stroke="{color}" stroke-width="1.4" stroke-opacity="{op}" '
        f'stroke-dasharray="2 6"/>'
        f'<circle r="{r_dot}" fill="{color}" opacity="{1 if layer == "front" else 0.5}">'
        f'<animateMotion dur="{dur}s" repeatCount="indefinite" path="{path}"/></circle>'
        f'<circle r="{r_dot * 2.6}" fill="{color}" opacity="{0.18 if layer == "front" else 0.08}">'
        f'<animateMotion dur="{dur}s" repeatCount="indefinite" path="{path}"/></circle>'
        f'</g>'
    )


# --------------------------------------------------------------------------- header
def header():
    W, H = 1200, 420
    horizon = 300
    gdefs, floor = grid_floor("hd", W, horizon, H, 600, "#7C5CFF")
    cx, cy = 930, 170
    poly = polyhedron_svg(cx, cy, 112)
    name_grad = shimmer_gradient("name-grad", [(0, "#FFFFFF"), (0.35, "#FFD1E0"), (0.65, "#C4B5FD"), (1, "#9BE7FF")], 7)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Safa Rahman Cenkci — Yazılım Mühendisi, Girişimci, Teknoloji Lideri">
<defs>
<radialGradient id="bg" cx="0.72" cy="0.35" r="0.9">
<stop offset="0" stop-color="#1b1240"/><stop offset="0.55" stop-color="#0b0a1a"/><stop offset="1" stop-color="#05040c"/></radialGradient>
<radialGradient id="glow" cx="0.5" cy="0.5" r="0.5">
<stop offset="0" stop-color="{PURPLE}" stop-opacity="0.75"/><stop offset="0.45" stop-color="{RED}" stop-opacity="0.22"/><stop offset="1" stop-color="{RED}" stop-opacity="0"/></radialGradient>
<radialGradient id="glow2" cx="0.5" cy="0.5" r="0.5">
<stop offset="0" stop-color="{SKY}" stop-opacity="0.35"/><stop offset="1" stop-color="{SKY}" stop-opacity="0"/></radialGradient>
<linearGradient id="bar" x1="0" x2="1"><stop offset="0" stop-color="{RED}"/><stop offset="0.5" stop-color="{PURPLE}"/><stop offset="1" stop-color="{SKY}"/></linearGradient>
{name_grad}
<filter id="soft" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="6"/></filter>
<clipPath id="frame"><rect width="{W}" height="{H}" rx="22"/></clipPath>
{gdefs}
</defs>
<g clip-path="url(#frame)">
<rect width="{W}" height="{H}" fill="url(#bg)"/>
{stars(W, H, 70, 7, max_y=horizon - 10)}
{floor}
<ellipse cx="{cx}" cy="{cy + 10}" rx="230" ry="200" fill="url(#glow)">
<animate attributeName="opacity" values="0.75;1;0.75" dur="5s" repeatCount="indefinite"/></ellipse>
<ellipse cx="{cx}" cy="{horizon + 18}" rx="150" ry="14" fill="#000" opacity="0.55" filter="url(#soft)">
<animate attributeName="rx" values="150;125;150" dur="5s" repeatCount="indefinite"/></ellipse>
<circle cx="{cx - 300}" cy="80" r="140" fill="url(#glow2)"/>
{orbit("o1", cx, cy, 190, 46, -16, CYAN, 7, "back")}
{orbit("o2", cx, cy, 165, 38, 28, PINK, 10, "back", r_dot=4, reverse=True)}
<g>
<animateTransform attributeName="transform" type="translate" values="0 0;0 -10;0 0" dur="5s" repeatCount="indefinite"/>
{poly}
</g>
{orbit("o1", cx, cy, 190, 46, -16, CYAN, 7, "front")}
{orbit("o2", cx, cy, 165, 38, 28, PINK, 10, "front", r_dot=4, reverse=True)}

<text x="72" y="92" font-family="{MONO}" font-size="16" fill="{CYAN}" letter-spacing="1">&lt;merhaba dünya /&gt;</text>
<text x="72" y="168" font-family="{FONT}" font-size="66" font-weight="800" fill="{PURPLE}" opacity="0.55"
 filter="url(#soft)" textLength="640" lengthAdjust="spacingAndGlyphs">Safa Rahman Cenkci</text>
{extruded_text("Safa Rahman Cenkci", 72, 168, 66, 9, "url(#name-grad)", "#3b1d8f", "#0d0624", text_length=640)}
<rect x="74" y="192" width="180" height="4" rx="2" fill="url(#bar)">
<animate attributeName="width" values="120;300;120" dur="6s" repeatCount="indefinite"/></rect>
<text x="74" y="232" font-family="{FONT}" font-size="19" font-weight="600" fill="#E2E8F0" letter-spacing="3">YAZILIM MÜHENDİSİ  ·  GİRİŞİMCİ  ·  TEKNOLOJİ LİDERİ</text>
<text x="74" y="266" font-family="{MONO}" font-size="15" fill="#94A3B8">
<tspan fill="{PINK}">❯</tspan> weblance.kurucu() <tspan fill="#64748B">&amp;&amp;</tspan> teknofest.gürman_inovasyon()<tspan fill="{CYAN}">▌<animate attributeName="opacity" values="1;0;1" dur="1s" calcMode="discrete" repeatCount="indefinite"/></tspan></text>
</g>
<rect x="0.75" y="0.75" width="{W - 1.5}" height="{H - 1.5}" rx="22" fill="none" stroke="url(#bar)" stroke-opacity="0.55" stroke-width="1.5"/>
</svg>
'''


# --------------------------------------------------------------------------- teknoloji şehri (izometrik)
TECH = [
    # ad, kısaltma, renk
    ("Angular", "NG", "#DD0031"),
    ("React", "RE", "#149ECA"),
    ("TypeScript", "TS", "#3178C6"),
    ("HTML5", "H5", "#E34F26"),
    (".NET", "NET", "#512BD4"),
    ("C#", "C#", "#239120"),
    ("CSS3", "C3", "#1572B6"),
    ("React Native", "RN", "#0EA5C6"),
    ("Flutter", "FL", "#02569B"),
    ("Dart", "DT", "#0175C2"),
    ("PostgreSQL", "PG", "#336791"),
    ("Git", "GIT", "#F05032"),
]
HEIGHTS = [0.95, 0.75, 1.1, 0.6, 1.2, 0.8, 0.65, 0.95, 1.05, 0.7, 0.85, 0.6]


def tech_stack():
    W, H = 1200, 520
    cols, rows = 4, 3
    s = 92  # karo boyu (px)
    c30, s30 = math.cos(math.pi / 6), math.sin(math.pi / 6)
    ox, oy = 860, 140

    def P(x, y, z):
        return (ox + (x - y) * s * c30, oy + (x + y) * s * s30 - z * s)

    def poly(pts, fill, extra=""):
        return f'<polygon points="{" ".join(f"{n(px)},{n(py)}" for px, py in pts)}" fill="{fill}" {extra}/>'

    out = []
    # platform
    a, b, t = -0.25, None, 0.22
    x0, y0, x1, y1 = -0.25, -0.25, cols + 0.25, rows + 0.25
    out.append(poly([P(x0, y1, 0), P(x1, y1, 0), P(x1, y1, -t), P(x0, y1, -t)], "url(#slab-l)"))
    out.append(poly([P(x1, y0, 0), P(x1, y1, 0), P(x1, y1, -t), P(x1, y0, -t)], "url(#slab-r)"))
    out.append(poly([P(x0, y0, 0), P(x1, y0, 0), P(x1, y1, 0), P(x0, y1, 0)], "#120d2b",
                    f'stroke="{VIOLET}" stroke-opacity="0.6" stroke-width="1.2"'))
    # platform ızgarası
    gl = []
    for i in range(cols + 1):
        (ax_, ay_), (bx_, by_) = P(i, y0, 0), P(i, y1, 0)
        gl.append(f"M{n(ax_)} {n(ay_)}L{n(bx_)} {n(by_)}")
    for j in range(rows + 1):
        (ax_, ay_), (bx_, by_) = P(x0, j, 0), P(x1, j, 0)
        gl.append(f"M{n(ax_)} {n(ay_)}L{n(bx_)} {n(by_)}")
    out.append(f'<path d="{"".join(gl)}" stroke="{PURPLE}" stroke-opacity="0.55" stroke-width="1" fill="none"/>')

    gap = 0.14
    labels = []
    order = sorted(((i, j) for j in range(rows) for i in range(cols)), key=lambda p: (p[0] + p[1], p[0]))
    for i, j in order:
        idx = j * cols + i
        name, short, color = TECH[idx]
        h = HEIGHTS[idx]
        bx0, by0, bx1, by1 = i + gap, j + gap, i + 1 - gap, j + 1 - gap
        top = [P(bx0, by0, h), P(bx1, by0, h), P(bx1, by1, h), P(bx0, by1, h)]
        left = [P(bx0, by1, 0), P(bx1, by1, 0), P(bx1, by1, h), P(bx0, by1, h)]
        right = [P(bx1, by0, 0), P(bx1, by1, 0), P(bx1, by1, h), P(bx1, by0, h)]
        dur = 4 + (idx % 4) * 0.6
        begin = -(idx * 0.7) % dur
        bob = (f'<animateTransform attributeName="transform" type="translate" values="0 0;0 -9;0 0" '
               f'dur="{dur:.1f}s" begin="{begin:.1f}s" repeatCount="indefinite"/>')
        g = [f'<g>{bob}']
        g.append(poly(left, shade(color, -0.05)))
        g.append(poly(right, shade(color, -0.45)))
        g.append(poly(top, shade(color, 0.28), f'stroke="#ffffff" stroke-opacity="0.55" stroke-width="1"'))
        # dikey parlak kenar
        (ex, ey), (fx, fy) = P(bx1, by1, 0), P(bx1, by1, h)
        g.append(f'<line x1="{n(ex)}" y1="{n(ey)}" x2="{n(fx)}" y2="{n(fy)}" stroke="#fff" stroke-opacity="0.45"/>')
        # üst yüzde kısaltma (izometrik düzleme yatırılmış)
        cxp, cyp = P((bx0 + bx1) / 2, (by0 + by1) / 2, h)
        fs = 26 if len(short) <= 2 else 20
        g.append(
            f'<text transform="matrix({c30:.4f} {s30:.4f} {-c30:.4f} {s30:.4f} {n(cxp)} {n(cyp)})" '
            f'x="0" y="{fs * 0.35:.1f}" text-anchor="middle" font-family="{FONT}" font-size="{fs}" '
            f'font-weight="800" fill="#ffffff" fill-opacity="0.95" '
            f'transform-origin="0 0">{short}</text>')
        # sol yüzde tam ad
        lx, ly = P(bx0 + 0.08, by1, h * 0.5)
        face_len = (bx1 - bx0 - 0.16) * s
        est = len(name) * 6.6
        tl = f' textLength="{n(face_len)}" lengthAdjust="spacingAndGlyphs"' if est > face_len else ""
        if j == rows - 1:  # yalnızca önü açık sıradaki sütunlarda
            g.append(
                f'<text transform="matrix({c30:.4f} {s30:.4f} 0 1 {n(lx)} {n(ly)})" x="0" y="4" '
                f'font-family="{FONT}" font-size="12" font-weight="700" fill="#ffffff" fill-opacity="0.92"{tl}>{name}</text>')
        g.append("</g>")
        out.append("".join(g))
        # tepede parlayan nokta
        tx, ty = P((bx0 + bx1) / 2, (by0 + by1) / 2, h)
        labels.append((tx, ty, color, dur, begin))

    sparks = []
    for tx, ty, color, dur, begin in labels:
        sparks.append(
            f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -9;0 0" '
            f'dur="{dur:.1f}s" begin="{begin:.1f}s" repeatCount="indefinite"/>'
            f'<circle cx="{n(tx)}" cy="{n(ty - 34)}" r="2.2" fill="#fff">'
            f'<animate attributeName="cy" values="{n(ty - 22)};{n(ty - 60)}" dur="2.6s" begin="{begin:.1f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;1;0" dur="2.6s" begin="{begin:.1f}s" repeatCount="indefinite"/>'
            f'</circle></g>')

    categories = [
        ("Frontend", "Angular · React · TypeScript · HTML5 · CSS3", RED),
        ("Backend", ".NET · C#", VIOLET),
        ("Mobil", "React Native · Flutter · Dart", SKY),
        ("Veri &amp; Araçlar", "PostgreSQL · Git · GitHub · VS Code", "#F59E0B"),
    ]
    cat_svg = []
    for k, (title, items, col) in enumerate(categories):
        y = 250 + k * 58
        cat_svg.append(
            f'<g transform="translate(72 {y})">'
            f'<polygon points="0,6 9,1 18,6 9,11" fill="{shade(col, 0.3)}"/>'
            f'<polygon points="0,6 9,11 9,22 0,17" fill="{col}"/>'
            f'<polygon points="9,11 18,6 18,17 9,22" fill="{shade(col, -0.45)}"/>'
            f'<text x="32" y="12" font-family="{FONT}" font-size="17" font-weight="700" fill="#F1F5F9">{title}</text>'
            f'<text x="32" y="33" font-family="{MONO}" font-size="13.5" fill="#94A3B8">{items}</text>'
            f'</g>')

    title_grad = shimmer_gradient("ts-grad", [(0, "#FFFFFF"), (0.5, "#C4B5FD"), (1, "#9BE7FF")], 7)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Teknoloji yığını: Angular, React, TypeScript, HTML5, CSS3, .NET, C#, React Native, Flutter, Dart, PostgreSQL, Git">
<defs>
<radialGradient id="tbg" cx="0.7" cy="0.55" r="0.85">
<stop offset="0" stop-color="#1a1238"/><stop offset="0.6" stop-color="#0b0a1a"/><stop offset="1" stop-color="#05040c"/></radialGradient>
<radialGradient id="tglow" cx="0.5" cy="0.5" r="0.5">
<stop offset="0" stop-color="{PURPLE}" stop-opacity="0.6"/><stop offset="1" stop-color="{PURPLE}" stop-opacity="0"/></radialGradient>
<linearGradient id="slab-l" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a1c66"/><stop offset="1" stop-color="#120c2e"/></linearGradient>
<linearGradient id="slab-r" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1a1145"/><stop offset="1" stop-color="#0a0720"/></linearGradient>
<linearGradient id="tbar" x1="0" x2="1"><stop offset="0" stop-color="{RED}"/><stop offset="0.5" stop-color="{PURPLE}"/><stop offset="1" stop-color="{SKY}"/></linearGradient>
{title_grad}
<clipPath id="tframe"><rect width="{W}" height="{H}" rx="22"/></clipPath>
</defs>
<g clip-path="url(#tframe)">
<rect width="{W}" height="{H}" fill="url(#tbg)"/>
{stars(W, H, 45, 11)}
<ellipse cx="860" cy="330" rx="420" ry="230" fill="url(#tglow)"/>
{"".join(out)}
{"".join(sparks)}
<text x="72" y="92" font-family="{MONO}" font-size="16" fill="{CYAN}" letter-spacing="1">// tech_stack</text>
{extruded_text("Teknoloji", 72, 152, 54, 7, "url(#ts-grad)", "#3b1d8f", "#0d0624")}
{extruded_text("Yığınım", 72, 210, 54, 7, "url(#ts-grad)", "#3b1d8f", "#0d0624")}
{"".join(cat_svg)}
</g>
<rect x="0.75" y="0.75" width="{W - 1.5}" height="{H - 1.5}" rx="22" fill="none" stroke="url(#tbar)" stroke-opacity="0.55" stroke-width="1.5"/>
</svg>
'''


# --------------------------------------------------------------------------- footer
def footer():
    W, H = 1200, 220
    horizon = 120
    gdefs, floor = grid_floor("ft", W, horizon, H, 600, "#7C5CFF", lines=8, dur=3.5)
    grad = shimmer_gradient("ft-grad", [(0, "#FFFFFF"), (0.5, "#FFD1E0"), (1, "#9BE7FF")], 7)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Teknolojiyle değer üretmeye devam">
<defs>
<linearGradient id="fbg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#05040c"/><stop offset="1" stop-color="#140d33"/></linearGradient>
<linearGradient id="fbar" x1="0" x2="1"><stop offset="0" stop-color="{RED}"/><stop offset="0.5" stop-color="{PURPLE}"/><stop offset="1" stop-color="{SKY}"/></linearGradient>
<radialGradient id="sun" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="{RED}" stop-opacity="0.75"/><stop offset="0.55" stop-color="{PURPLE}" stop-opacity="0.25"/><stop offset="1" stop-color="{PURPLE}" stop-opacity="0"/></radialGradient>
{grad}
<clipPath id="fframe"><rect width="{W}" height="{H}" rx="22"/></clipPath>
{gdefs}
</defs>
<g clip-path="url(#fframe)">
<rect width="{W}" height="{H}" fill="url(#fbg)"/>
{stars(W, H, 40, 3, max_y=horizon - 6)}
<ellipse cx="600" cy="{horizon}" rx="520" ry="150" fill="url(#sun)"/>
{floor}
{extruded_text("Teknolojiyle değer üretmeye devam.", 600, 72, 34, 6, "url(#ft-grad)", "#3b1d8f", "#0d0624", anchor="middle")}
<text x="600" y="100" text-anchor="middle" font-family="{MONO}" font-size="14" fill="#94A3B8">github.com/safacenkci  ·  okuduğun için teşekkürler ✦</text>
</g>
<rect x="0.75" y="0.75" width="{W - 1.5}" height="{H - 1.5}" rx="22" fill="none" stroke="url(#fbar)" stroke-opacity="0.55" stroke-width="1.5"/>
</svg>
'''


if __name__ == "__main__":
    for name, fn in (("header.svg", header), ("tech-stack.svg", tech_stack), ("footer.svg", footer)):
        data = fn()
        (OUT / name).write_text(data, encoding="utf-8")
        print(f"{name}: {len(data.encode()) / 1024:.0f} KB")
