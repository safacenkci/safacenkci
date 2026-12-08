"""Profil panellerini (animasyonlu SVG) üretir.

    GITHUB_TOKEN=... python generator/build.py --out dist

SVG'ler yalnızca SMIL ve CSS animasyonu kullanır (JavaScript yok); GitHub README'de <img> olarak oynar.
3D sahneler (gezegen, katkı şehri) burada Python ile hesaplanıp kare kare SVG'ye yazılır.
"""

import argparse
import base64
import math
import random
from pathlib import Path

import data as D

HERE = Path(__file__).resolve().parent
W = 1000

TEXT, MUTED, DIM, BORDER = "#e6edf3", "#8b949e", "#5b6577", "#1f2738"
VIO, VIO2, CYAN, ROSE = "#8b5cf6", "#a78bfa", "#22d3ee", "#f472b6"
FONT = "'Segoe UI Variable Display','Segoe UI',Inter,-apple-system,BlinkMacSystemFont,'Helvetica Neue',Arial,sans-serif"
MONO = "ui-monospace,'Cascadia Code','SFMono-Regular',Menlo,Consolas,monospace"

BASE_CSS = (
    ".fu{opacity:0;animation:fu .9s cubic-bezier(.2,.8,.2,1) forwards}"
    "@keyframes fu{from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:translateY(0)}}"
    ".pulse{animation:pulse 2.2s ease-in-out infinite}@keyframes pulse{50%{opacity:.25}}"
)


# --------------------------------------------------------------------------- yardımcılar
def n(x):
    s = f"{x:.1f}"
    s = s[:-2] if s.endswith(".0") else s
    return "0" if s == "-0" else s


def hex_rgb(h):
    h = h.lstrip("#")
    return [int(h[i:i + 2], 16) for i in (0, 2, 4)]


def rgb_hex(c):
    return "#" + "".join(f"{max(0, min(255, round(v))):02x}" for v in c)


def mix(a, b, t):
    a, b = hex_rgb(a), hex_rgb(b)
    return rgb_hex([a[i] + (b[i] - a[i]) * t for i in range(3)])


def shade(h, k):
    return mix(h, "#ffffff", k) if k >= 0 else mix(h, "#000000", -k)


def ramp(stops, t):
    """stops: [(konum, renk)], t konumuna göre doğrusal renk."""
    t = max(stops[0][0], min(stops[-1][0], t))
    for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
        if t <= p1:
            return mix(c0, c1, (t - p0) / (p1 - p0) if p1 > p0 else 0)
    return stops[-1][1]


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def stars(w, h, count, seed, y_max=None):
    rnd = random.Random(seed)
    out = []
    for _ in range(count):
        x, y = rnd.uniform(0, w), rnd.uniform(0, y_max or h)
        r = rnd.choice([0.5, 0.7, 0.9, 1.2])
        dur, lo, hi = rnd.uniform(2.5, 6), rnd.uniform(0.08, 0.3), rnd.uniform(0.55, 1)
        out.append(f'<circle cx="{n(x)}" cy="{n(y)}" r="{r}" fill="#fff" opacity="{lo:.2f}">'
                   f'<animate attributeName="opacity" values="{lo:.2f};{hi:.2f};{lo:.2f}" dur="{dur:.1f}s" '
                   f'begin="-{rnd.uniform(0, dur):.1f}s" repeatCount="indefinite"/></circle>')
    return "".join(out)


def svg_open(w, h, aria, css=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{esc(aria)}"><style>{BASE_CSS}{css}</style>')


def panel(uid, h, title, right, body, aria, defs="", css=""):
    """Ortak panel: koyu zemin, köşe parıltısı, yavaş dönen küplü başlık."""
    cube = (f'<g transform="translate(37 39)"><g>'
            f'<animateTransform attributeName="transform" type="translate" values="0 0;0 -2.5;0 0" dur="3s" repeatCount="indefinite"/>'
            f'<polygon points="0,-8 7,-4 0,0 -7,-4" fill="{VIO2}"/><polygon points="-7,-4 0,0 0,8 -7,4" fill="{VIO}"/>'
            f'<polygon points="0,0 7,-4 7,4 0,8" fill="#5b21b6"/></g></g>')
    return f'''{svg_open(W, h, aria, css)}
<defs>
<linearGradient id="{uid}-bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#101624"/><stop offset="1" stop-color="#0b0f19"/></linearGradient>
<radialGradient id="{uid}-cg" cx="0" cy="0" r="1"><stop offset="0" stop-color="{VIO}" stop-opacity=".18"/><stop offset="1" stop-color="{VIO}" stop-opacity="0"/></radialGradient>
<linearGradient id="{uid}-bd" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{VIO}" stop-opacity=".6"/><stop offset=".3" stop-color="{BORDER}"/><stop offset=".8" stop-color="{BORDER}"/><stop offset="1" stop-color="{CYAN}" stop-opacity=".35"/></linearGradient>
<clipPath id="{uid}-clip"><rect x=".5" y=".5" width="{W - 1}" height="{h - 1}" rx="18"/></clipPath>
{defs}
</defs>
<g clip-path="url(#{uid}-clip)">
<rect width="{W}" height="{h}" fill="url(#{uid}-bg)"/>
<rect width="{W * 0.7}" height="{h}" fill="url(#{uid}-cg)"/>
{cube}
<text x="56" y="45" font-family="{FONT}" font-size="17" font-weight="650" fill="{TEXT}">{esc(title)}</text>
<circle cx="{W - 34}" cy="40" r="3.5" fill="{CYAN}" class="pulse"/>
<text x="{W - 46}" y="44" text-anchor="end" font-family="{MONO}" font-size="12" fill="{MUTED}">{esc(right)}</text>
{body}
</g>
<rect x=".5" y=".5" width="{W - 1}" height="{h - 1}" rx="18" fill="none" stroke="url(#{uid}-bd)"/>
</svg>
'''


def roll_number(uid, x, y, value, size, fill=TEXT, begin=0.4, weight=800):
    """Kayan rakamlı sayaç. (svg, bitiş_x) döndürür."""
    s = f"{value:,}".replace(",", ".")
    cw, lh = size * 0.6, size * 1.2
    out, cx = [], x
    for k, ch in enumerate(s):
        if ch.isdigit():
            seq = list(range(10)) + list(range(int(ch) + 1))
            cid = f"{uid}-r{k}"
            texts = "".join(f'<text x="{n(cx)}" y="{n(y + i * lh)}">{v}</text>' for i, v in enumerate(seq))
            out.append(
                f'<clipPath id="{cid}"><rect x="{n(cx - 3)}" y="{n(y - size * 0.92)}" width="{n(cw + 6)}" height="{n(size * 1.16)}"/></clipPath>'
                f'<g clip-path="url(#{cid})"><g>{texts}'
                f'<animateTransform attributeName="transform" type="translate" from="0 0" to="0 {n(-(len(seq) - 1) * lh)}" '
                f'dur="{1.5 + 0.15 * k:.2f}s" begin="{begin}s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".12 .75 .25 1"/>'
                f'</g></g>')
            cx += cw
        else:
            out.append(f'<text x="{n(cx)}" y="{n(y)}">{ch}</text>')
            cx += size * 0.28
    g = (f'<g font-family="{FONT}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
         f'style="font-variant-numeric:tabular-nums">{"".join(out)}</g>')
    return g, cx


# --------------------------------------------------------------------------- 3D matematik
def add(a, b): return [a[i] + b[i] for i in range(3)]
def sub(a, b): return [a[i] - b[i] for i in range(3)]
def dot(a, b): return sum(a[i] * b[i] for i in range(3))
def cross(a, b): return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def norm(a):
    L = math.sqrt(dot(a, a))
    return [c / L for c in a]


def mm(A, B): return [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
def mv(M, v): return [sum(M[i][k] * v[k] for k in range(3)) for i in range(3)]


def rot_x(a):
    c, s = math.cos(a), math.sin(a)
    return [[1, 0, 0], [0, c, -s], [0, s, c]]


def rot_y(a):
    c, s = math.cos(a), math.sin(a)
    return [[c, 0, s], [0, 1, 0], [-s, 0, c]]


def rot_z(a):
    c, s = math.cos(a), math.sin(a)
    return [[c, -s, 0], [s, c, 0], [0, 0, 1]]


def align(a, b):
    """a birim vektörünü b'ye döndüren matris (Rodrigues)."""
    v, c = cross(a, b), dot(a, b)
    s2 = dot(v, v)
    K = [[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]
    K2 = mm(K, K)
    f = (1 - c) / s2
    return [[(1 if i == j else 0) + K[i][j] + K2[i][j] * f for j in range(3)] for i in range(3)]


def geodesic():
    """İkosahedronun bir kez bölünmesiyle 80 yüzlü küre (dışa dönük yüzler)."""
    phi = (1 + 5 ** 0.5) / 2
    V = []
    for a in (-1, 1):
        for b in (-phi, phi):
            V += [norm([0, a, b]), norm([a, b, 0]), norm([b, 0, a])]
    edge = min(math.dist(V[0], V[j]) for j in range(1, 12))
    F = []
    for i in range(12):
        for j in range(i + 1, 12):
            for k in range(j + 1, 12):
                if all(abs(math.dist(V[p], V[q]) - edge) < 1e-6 for p, q in ((i, j), (j, k), (i, k))):
                    nr = cross(sub(V[j], V[i]), sub(V[k], V[i]))
                    F.append((i, j, k) if dot(nr, V[i]) > 0 else (i, k, j))
    cache = {}

    def mid(i, j):
        key = (min(i, j), max(i, j))
        if key not in cache:
            V.append(norm(add(V[i], V[j])))
            cache[key] = len(V) - 1
        return cache[key]

    out = []
    for a, b, c in F:
        ab, bc, ca = mid(a, b), mid(b, c), mid(c, a)
        out += [(a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca)]
    return V, out


# --------------------------------------------------------------------------- hero: halkalı gezegen
PLANET_BANDS = [(-1, "#0c2d5e"), (-0.6, "#0e7490"), (-0.25, "#22d3ee"), (0.02, "#5b21b6"),
                (0.35, "#8b5cf6"), (0.7, "#c084fc"), (1, "#e9d5ff")]


def planet(cx, cy, R, tilt, frames=24, dur=4.0):
    """İkosahedral simetri sayesinde 72° dönüş kusursuz döngü verir: yalnızca 24 kare gerekir."""
    V, F = geodesic()
    A = align(V[0], [0, 1, 0])
    Vo = [mv(A, v) for v in V]  # nesne uzayı: kutup ekseni +y
    cam = 6.0
    L = norm([-0.55, 0.5, 0.67])

    def proj(p):
        k = cam / (cam - p[2])
        return cx + p[0] * R * k, cy - p[1] * R * k

    paths = [[] for _ in F]
    fills = [[] for _ in F]
    vis = [[] for _ in F]
    for f in range(frames + 1):
        M = mm(tilt, rot_y(2 * math.pi / 5 * f / frames))
        P = [mv(M, v) for v in Vo]
        S = [proj(p) for p in P]
        for i, (a, b, c) in enumerate(F):
            nr = norm(cross(sub(P[b], P[a]), sub(P[c], P[a])))
            cen = [(P[a][t] + P[b][t] + P[c][t]) / 3 for t in range(3)]
            view = norm(sub([0, 0, cam], cen))
            front = dot(nr, view) > 0
            co = norm([(Vo[a][t] + Vo[b][t] + Vo[c][t]) for t in range(3)])
            lon = math.atan2(co[2], co[0])
            base = hex_rgb(ramp(PLANET_BANDS, co[1] + 0.07 * math.cos(5 * lon)))
            lam = max(0.0, dot(nr, L))
            k = 0.13 + 0.95 * lam
            rim = (1 - max(0.0, dot(nr, view))) ** 2.4
            spec = max(0.0, dot(nr, norm(add(L, view)))) ** 28
            cy_ = hex_rgb(CYAN)
            col = [base[t] * k + cy_[t] * rim * 0.55 + 255 * spec * 0.3 for t in range(3)]
            paths[i].append(f"M{n(S[a][0])} {n(S[a][1])}L{n(S[b][0])} {n(S[b][1])}L{n(S[c][0])} {n(S[c][1])}Z")
            fills[i].append(rgb_hex(col))
            vis[i].append("1" if front else "0")
    out = []
    for i in range(len(F)):
        out.append(
            f'<path d="{paths[i][0]}" fill="{fills[i][0]}" fill-opacity="{vis[i][0]}">'
            f'<animate attributeName="d" values="{";".join(paths[i])}" dur="{dur}s" repeatCount="indefinite"/>'
            f'<animate attributeName="fill" values="{";".join(fills[i])}" dur="{dur}s" repeatCount="indefinite"/>'
            f'<animate attributeName="fill-opacity" values="{";".join(vis[i])}" dur="{dur}s" calcMode="discrete" repeatCount="indefinite"/>'
            f'</path>')
    return "".join(out)


def ring_bands(cx, cy, R, tilt, bands):
    """Halka bantları: kamera tarafındaki yarı gezegenin önüne, diğer yarı arkasına çizilir."""
    cam = 6.0

    def proj(p):
        k = cam / (cam - p[2])
        return cx + p[0] * R * k, cy - p[1] * R * k

    zc, zs = tilt[2][0], tilt[2][2]
    delta = math.atan2(zs, zc)
    halves = {"back": (delta + math.pi / 2, delta + 3 * math.pi / 2), "front": (delta - math.pi / 2, delta + math.pi / 2)}
    out = {"back": [], "front": []}
    for side, (s, e) in halves.items():
        for r1, r2, col, op in bands:
            pts = []
            steps = 48
            for q in range(steps + 1):
                ph = s + (e - s) * q / steps
                pts.append(proj(mv(tilt, [r2 * math.cos(ph), 0, r2 * math.sin(ph)])))
            for q in range(steps, -1, -1):
                ph = s + (e - s) * q / steps
                pts.append(proj(mv(tilt, [r1 * math.cos(ph), 0, r1 * math.sin(ph)])))
            o = op * (0.65 if side == "back" else 1)
            out[side].append(f'<polygon points="{" ".join(f"{n(x)},{n(y)}" for x, y in pts)}" fill="{col}" fill-opacity="{o:.2f}"/>')
    return "".join(out["back"]), "".join(out["front"])


def ring_particles(cx, cy, R, tilt, rings):
    """Halka parçacıkları. Her parçacık yalnızca komşusunun yerine kayar; döngü kesintisiz görünür."""
    cam = 6.0
    back, front = [], []
    for radius, count, period, col, size in rings:
        step = 2 * math.pi / count
        for k in range(count):
            cxs, cys, rs, ops = [], [], [], []
            for q in range(5):
                ph = k * step + step * q / 4
                p = mv(tilt, [radius * math.cos(ph), 0, radius * math.sin(ph)])
                kk = cam / (cam - p[2])
                cxs.append(n(cx + p[0] * R * kk))
                cys.append(n(cy - p[1] * R * kk))
                depth = (p[2] / radius + 1) / 2
                rs.append(f"{size * (0.55 + 0.7 * depth):.2f}")
                ops.append(f"{0.25 + 0.75 * depth:.2f}")
            mid = mv(tilt, [math.cos(k * step + step / 2), 0, math.sin(k * step + step / 2)])
            el = (f'<circle cx="{cxs[0]}" cy="{cys[0]}" r="{rs[0]}" fill="{col}" opacity="{ops[0]}">'
                  f'<animate attributeName="cx" values="{";".join(cxs)}" dur="{period}s" repeatCount="indefinite"/>'
                  f'<animate attributeName="cy" values="{";".join(cys)}" dur="{period}s" repeatCount="indefinite"/>'
                  f'<animate attributeName="r" values="{";".join(rs)}" dur="{period}s" repeatCount="indefinite"/>'
                  f'<animate attributeName="opacity" values="{";".join(ops)}" dur="{period}s" repeatCount="indefinite"/></circle>')
            (front if mid[2] >= 0 else back).append(el)
    return "".join(back), "".join(front)


def moon(cx, cy, R, orbit_tilt, radius, dur, frames=60):
    cam = 6.0
    xs, ys, rs, vis_b, vis_f = [], [], [], [], []
    for f in range(frames + 1):
        ph = 2 * math.pi * f / frames
        p = mv(orbit_tilt, [radius * math.cos(ph), 0, radius * math.sin(ph)])
        k = cam / (cam - p[2])
        xs.append(n(cx + p[0] * R * k))
        ys.append(n(cy - p[1] * R * k))
        rs.append(f"{9 * k:.2f}")
        vis_b.append("0" if p[2] >= 0 else "1")
        vis_f.append("1" if p[2] >= 0 else "0")

    def body(vis):
        return (f'<g opacity="{vis[0]}"><animate attributeName="opacity" values="{";".join(vis)}" dur="{dur}s" calcMode="discrete" repeatCount="indefinite"/>'
                f'<circle r="9" fill="url(#moon)" cx="{xs[0]}" cy="{ys[0]}">'
                f'<animate attributeName="cx" values="{";".join(xs)}" dur="{dur}s" repeatCount="indefinite"/>'
                f'<animate attributeName="cy" values="{";".join(ys)}" dur="{dur}s" repeatCount="indefinite"/>'
                f'<animate attributeName="r" values="{";".join(rs)}" dur="{dur}s" repeatCount="indefinite"/></circle></g>')
    return body(vis_b), body(vis_f)


def hero(d):
    H = 420
    cx, cy, R = 748, 212, 96
    tilt = mm(rot_z(0.32), rot_x(0.38))
    ring_back, ring_front = ring_bands(cx, cy, R, tilt, [
        (1.38, 1.6, VIO2, 0.30), (1.66, 1.74, ROSE, 0.22), (1.8, 2.05, CYAN, 0.14)])
    part_back, part_front = ring_particles(cx, cy, R, tilt, [
        (1.5, 64, 0.55, "#ede9fe", 1.5), (1.92, 90, 0.95, "#a5f3fc", 1.3), (2.3, 36, 1.6, "#ffffff", 1.6)])
    moon_back, moon_front = moon(cx, cy, R, mm(rot_z(-0.22), rot_x(0.12)), 2.45, 16)
    sphere = planet(cx, cy, R, tilt)
    css = (".sh{animation:sh 9s linear infinite}@keyframes sh{0%,82%{transform:translate(0,0);opacity:0}"
           "84%{opacity:1}100%{transform:translate(-420px,180px);opacity:0}}")
    return f'''{svg_open(W, H, "Safa Rahman Cenkci — Yazılım Mühendisi ve Girişimci", css)}
<defs>
<linearGradient id="hbg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0b1020"/><stop offset="1" stop-color="#070a12"/></linearGradient>
<radialGradient id="neb1"><stop offset="0" stop-color="{VIO}" stop-opacity=".38"/><stop offset="1" stop-color="{VIO}" stop-opacity="0"/></radialGradient>
<radialGradient id="neb2"><stop offset="0" stop-color="{CYAN}" stop-opacity=".18"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></radialGradient>
<radialGradient id="atm" cx=".5" cy=".5" r=".5"><stop offset=".84" stop-color="{CYAN}" stop-opacity="0"/><stop offset=".9" stop-color="#a5f3fc" stop-opacity=".45"/><stop offset="1" stop-color="{VIO}" stop-opacity="0"/></radialGradient>
<radialGradient id="moon" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#ffffff"/><stop offset=".4" stop-color="#cbd5e1"/><stop offset="1" stop-color="#334155"/></radialGradient>
<linearGradient id="nameg" x1="0" x2="1"><stop offset="0" stop-color="{VIO2}"/><stop offset=".55" stop-color="#c4b5fd"/><stop offset="1" stop-color="{CYAN}"/></linearGradient>
<linearGradient id="star" x1="1" x2="0"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<linearGradient id="hbd" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{VIO}" stop-opacity=".6"/><stop offset=".35" stop-color="{BORDER}"/><stop offset=".75" stop-color="{BORDER}"/><stop offset="1" stop-color="{CYAN}" stop-opacity=".45"/></linearGradient>
<clipPath id="hclip"><rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="18"/></clipPath>
</defs>
<g clip-path="url(#hclip)">
<rect width="{W}" height="{H}" fill="url(#hbg)"/>
<ellipse cx="{cx}" cy="{cy}" rx="330" ry="260" fill="url(#neb1)"><animateTransform attributeName="transform" type="translate" values="0 0;-30 14;0 0" dur="22s" repeatCount="indefinite"/></ellipse>
<ellipse cx="{cx + 120}" cy="{cy + 150}" rx="260" ry="160" fill="url(#neb2)"><animateTransform attributeName="transform" type="translate" values="0 0;24 -10;0 0" dur="18s" repeatCount="indefinite"/></ellipse>
{stars(W, H, 110, 7)}
<g class="sh"><line x1="{W - 40}" y1="40" x2="{W + 80}" y2="-12" stroke="url(#star)" stroke-width="1.6" stroke-linecap="round"/></g>
{moon_back}{ring_back}{part_back}
<g>{sphere}</g>
<circle cx="{cx}" cy="{cy}" r="{R * 1.12:.1f}" fill="url(#atm)"/>
{ring_front}{part_front}{moon_front}
<g class="fu" style="animation-delay:.1s"><text x="56" y="120" font-family="{MONO}" font-size="12.5" fill="{VIO2}" letter-spacing="3">YAZILIM MÜHENDİSİ · GİRİŞİMCİ</text></g>
<g class="fu" style="animation-delay:.25s"><text x="54" y="186" font-family="{FONT}" font-size="60" font-weight="800" fill="{TEXT}" letter-spacing="-1">Safa Rahman</text></g>
<g class="fu" style="animation-delay:.4s"><text x="54" y="252" font-family="{FONT}" font-size="60" font-weight="800" fill="url(#nameg)" letter-spacing="-1">Cenkci</text></g>
<g class="fu" style="animation-delay:.6s"><text x="56" y="300" font-family="{FONT}" font-size="17" fill="{MUTED}">Web, mobil ve otomasyon üzerine ürünler geliştiriyorum.</text></g>
<g class="fu" style="animation-delay:.75s"><text x="56" y="346" font-family="{MONO}" font-size="12" fill="{DIM}" letter-spacing="1">Weblance   ·   Aksaray Üniversitesi   ·   Türkiye</text></g>
</g>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="18" fill="none" stroke="url(#hbd)"/>
</svg>
'''


# --------------------------------------------------------------------------- istatistikler
def stats(d):
    H = 300
    body = []

    def card(x, y, w, h):
        return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="#0d1320" stroke="{BORDER}"/>'
                f'<rect x="{x + 16}" y="{y}" width="{w - 32}" height="1" fill="#fff" opacity=".06"/>')

    def label(x, y, text, col):
        return (f'<rect x="{x}" y="{y - 8}" width="6" height="6" rx="1.5" fill="{col}"/>'
                f'<text x="{x + 13}" y="{y - 1.5}" font-family="{MONO}" font-size="11" fill="{MUTED}" letter-spacing="1.6">{esc(text)}</text>')

    # büyük kart
    body.append(f'<g class="fu" style="animation-delay:.05s">{card(24, 70, 440, 206)}{label(46, 104, "SON 12 AY", VIO)}</g>')
    num, ex = roll_number("st0", 44, 176, d["total"], 64)
    body.append(num)
    body.append(f'<text x="{n(ex + 10)}" y="176" font-family="{MONO}" font-size="14" fill="{MUTED}">katkı</text>')
    wk = [sum(w) for w in d["weeks"]]
    mx = max(wk) or 1
    bw = 392 / len(wk)
    bars = []
    for i, v in enumerate(wk):
        h = 3 + 38 * math.sqrt(v / mx)
        bars.append(f'<rect class="bar" style="animation-delay:{0.5 + i * 0.012:.2f}s" x="{n(46 + i * bw)}" y="{n(244 - h)}" '
                    f'width="{n(bw - 1.8)}" height="{n(h)}" rx="1.2" fill="url(#wkg)" opacity="{0.35 if v == 0 else 1}"/>')
    body.append("".join(bars))
    body.append(f'<text x="46" y="264" font-family="{MONO}" font-size="11" fill="{DIM}">aktif gün: {d["active_days"]} / {d["n_days"]}</text>')

    cards = [
        ("PULL REQUEST", d["prs"], "", CYAN),
        ("AÇIK DEPO", d["repos"], "", VIO2),
        ("EN UZUN SERİ", d["longest"], "gün", ROSE),
        (f"EN İYİ GÜN · {d['best_date']}", d["best"], "katkı", "#fbbf24"),
    ]
    cw, chh = 240, 98
    for i, (lab, val, unit, col) in enumerate(cards):
        x = 480 + (i % 2) * (cw + 16)
        y = 70 + (i // 2) * (chh + 10)
        body.append(f'<g class="fu" style="animation-delay:{0.12 + i * 0.08:.2f}s">{card(x, y, cw, chh)}{label(x + 20, y + 32, lab, col)}</g>')
        num, ex = roll_number(f"st{i + 1}", x + 18, y + 80, val, 36, begin=0.5 + i * 0.1)
        body.append(num)
        if unit:
            body.append(f'<text x="{n(ex + 8)}" y="{y + 80}" font-family="{MONO}" font-size="13" fill="{MUTED}">{unit}</text>')
    defs = f'<linearGradient id="wkg" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#4c1d95"/><stop offset="1" stop-color="{CYAN}"/></linearGradient>'
    css = (".bar{transform-box:fill-box;transform-origin:50% 100%;animation:bar 1s cubic-bezier(.2,1.3,.3,1) both}"
           "@keyframes bar{from{transform:scaleY(0)}}")
    return panel("st", H, "GitHub'da", f"güncellendi {d['updated']}", "\n".join(body),
                 f"GitHub istatistikleri: son 12 ayda {d['total']} katkı, {d['prs']} pull request, {d['repos']} açık depo, "
                 f"en uzun seri {d['longest']} gün, en iyi gün {d['best']} katkı", defs, css)


# --------------------------------------------------------------------------- 3D katkı şehri
CITY_RAMP = [(0, "#3730a3"), (0.35, "#6d28d9"), (0.6, "#8b5cf6"), (0.82, "#c084fc"), (1, "#67e8f9")]


def city(d):
    H = 470
    weeks = d["weeks"]
    nw = len(weeks)
    ex, ey = (13.0, -3.4), (4.6, 5.6)
    ox, oy = 140, 384

    def P(X, Y, Z=0):
        return ox + X * ex[0] + Y * ey[0], oy + X * ex[1] + Y * ey[1] - Z

    def poly(pts, fill):
        return f'<polygon points="{" ".join(f"{n(x)},{n(y)}" for x, y in pts)}" fill="{fill}"/>'

    cells = []
    for X, week in enumerate(weeks):
        for i, c in enumerate(week):
            Y = i if X else i + (7 - len(week))  # ilk hafta eksik başlayabilir
            cells.append((X, Y, c))
    mx = max((c for _, _, c in cells), default=1) or 1
    best = max(cells, key=lambda t: t[2]) if cells else None
    g = 0.1
    towers = []
    for X, Y, c in sorted(cells, key=lambda t: (t[1] - t[0], -t[0])):
        r = math.sqrt(c / mx)
        h = 3 if c == 0 else 8 + 96 * r
        if c == 0:
            top, front, left = "#1b2234", "#141a29", "#0f1420"
        else:
            col = ramp(CITY_RAMP, r)
            top, front, left = shade(col, 0.25), col, shade(col, -0.4)
        x0, x1, y0, y1 = X + g, X + 1 - g, Y + g, Y + 1 - g
        delay = 0.15 + X * 0.022 + Y * 0.012
        towers.append(
            f'<g class="tw" style="animation-delay:{delay:.2f}s">'
            + poly([P(x0, y0, 0), P(x0, y1, 0), P(x0, y1, h), P(x0, y0, h)], left)
            + poly([P(x0, y1, 0), P(x1, y1, 0), P(x1, y1, h), P(x0, y1, h)], front)
            + poly([P(x0, y0, h), P(x1, y0, h), P(x1, y1, h), P(x0, y1, h)], top)
            + "</g>")

    # ay etiketleri (ön kenar boyunca)
    import datetime as dt
    labels = []
    if d.get("first_date"):
        start = dt.date.fromisoformat(d["first_date"])
        seen = set()
        for X in range(nw):
            day = start + dt.timedelta(days=7 * X)
            if day.day <= 7 and day.month not in seen:
                seen.add(day.month)
                lx, ly = P(X + 0.3, 7.9)
                labels.append(f'<text x="{n(lx)}" y="{n(ly + 10)}" font-family="{MONO}" font-size="10" fill="{DIM}">{D.MONTHS[day.month - 1]}</text>')

    # en iyi gün işareti
    beacon = ""
    if best and best[2] > 0:
        X, Y, c = best
        h = 8 + 96 * math.sqrt(c / mx)
        tx, ty = P(X + 0.5, Y + 0.5, h)
        anchor, dx = ("end", -10) if tx > 700 else ("start", 10)
        beacon = (f'<g class="fu" style="animation-delay:2.2s">'
                  f'<line x1="{n(tx)}" y1="{n(ty - 4)}" x2="{n(tx)}" y2="{n(ty - 52)}" stroke="#fff" stroke-opacity=".6" stroke-dasharray="2 3"/>'
                  f'<circle cx="{n(tx)}" cy="{n(ty - 56)}" r="3.5" fill="#fff"/>'
                  f'<circle cx="{n(tx)}" cy="{n(ty - 56)}" r="4" fill="none" stroke="#fff"><animate attributeName="r" values="4;14" dur="2s" repeatCount="indefinite"/>'
                  f'<animate attributeName="opacity" values="1;0" dur="2s" repeatCount="indefinite"/></circle>'
                  f'<text x="{n(tx + dx)}" y="{n(ty - 52)}" text-anchor="{anchor}" font-family="{MONO}" font-size="11.5" fill="{TEXT}">'
                  f'en iyi gün · {c} katkı · {d["best_date"]}</text></g>')

    # tarayıcı ışık perdesi (şehrin üzerinden geçer)
    a, b = P(0, -0.6), P(2.2, -0.6)
    c_, d_ = P(2.2, 7.6), P(0, 7.6)
    beam = (f'<g style="mix-blend-mode:screen"><polygon points="{n(a[0])},{n(a[1] - 150)} {n(b[0])},{n(b[1] - 150)} {n(c_[0])},{n(c_[1])} {n(d_[0])},{n(d_[1])}" fill="url(#beam)">'
            f'<animateTransform attributeName="transform" type="translate" values="{n(-4 * ex[0])} {n(-4 * ex[1])};{n((nw + 2) * ex[0])} {n((nw + 2) * ex[1])};{n((nw + 2) * ex[0])} {n((nw + 2) * ex[1])}" '
            f'keyTimes="0;.55;1" dur="9s" begin="2.5s" repeatCount="indefinite"/></polygon></g>')

    legend = []
    lx = W - 32 - 5 * 16 - 26
    legend.append(f'<text x="{lx - 8}" y="446" text-anchor="end" font-family="{MONO}" font-size="11" fill="{DIM}">az</text>')
    for k, col in enumerate(["#1b2234", "#3730a3", "#6d28d9", "#a78bfa", "#67e8f9"]):
        legend.append(f'<rect x="{lx + k * 16}" y="436" width="12" height="12" rx="2.5" fill="{col}"/>')
    legend.append(f'<text x="{lx + 5 * 16 + 4}" y="446" font-family="{MONO}" font-size="11" fill="{DIM}">çok</text>')

    num, ex_ = roll_number("ct", 32, 128, d["total"], 46)
    body = (f'{num}<text x="34" y="154" font-family="{MONO}" font-size="12" fill="{MUTED}">katkı · her gün bir kule</text>'
            + "".join(towers) + beam + "".join(labels) + beacon + "".join(legend))
    beam_def = (f'<linearGradient id="beam" gradientUnits="userSpaceOnUse" x1="{n(a[0])}" y1="0" x2="{n(b[0])}" y2="0">'
                f'<stop offset="0" stop-color="{CYAN}" stop-opacity="0"/><stop offset=".5" stop-color="{CYAN}" stop-opacity=".22"/>'
                f'<stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></linearGradient>')
    css = (".tw{transform-box:fill-box;transform-origin:50% 100%;animation:rise 1.1s cubic-bezier(.2,1.25,.35,1) both}"
           "@keyframes rise{from{transform:scaleY(0)}}")
    return panel("ct", H, "Katkı Şehri", "son 12 ay", body,
                 f"Katkı şehri: son 12 ayda {d['total']} katkı, her gün için bir 3D kule", beam_def, css)


# --------------------------------------------------------------------------- diller
def languages(d):
    langs = d["languages"][:6]
    H = 84 + len(langs) * 46
    x0, maxw, bh, dx, dy = 176, 640, 14, 8, -6
    top = max((p for _, p, _ in langs), default=1) or 1
    rows = []
    for i, (name, p, col) in enumerate(langs):
        y = 92 + i * 46
        w = max(6, maxw * p / top)
        track = (f'<polygon points="{x0},{y} {x0 + maxw},{y} {x0 + maxw + dx},{y + dy} {x0 + dx},{y + dy}" fill="#141b2a"/>'
                 f'<rect x="{x0}" y="{y}" width="{maxw}" height="{bh}" fill="#111725"/>')
        bar = (f'<g class="gr" style="animation-delay:{0.2 + i * 0.1:.2f}s">'
               f'<polygon points="{x0 + w},{y} {x0 + w + dx},{y + dy} {x0 + w + dx},{y + dy + bh} {x0 + w},{y + bh}" fill="{shade(col, -0.45)}"/>'
               f'<polygon points="{x0},{y} {n(x0 + w)},{y} {n(x0 + w + dx)},{y + dy} {x0 + dx},{y + dy}" fill="{shade(col, 0.3)}"/>'
               f'<rect x="{x0}" y="{y}" width="{n(w)}" height="{bh}" fill="{col}"/>'
               f'<rect x="{x0}" y="{y}" width="{n(w)}" height="{bh}" fill="url(#lgs)"/></g>')
        rows.append(
            f'<g class="fu" style="animation-delay:{0.1 + i * 0.08:.2f}s">'
            f'<circle cx="38" cy="{y + 7}" r="4.5" fill="{col}"/>'
            f'<text x="52" y="{y + 12}" font-family="{FONT}" font-size="14.5" font-weight="600" fill="{TEXT}">{esc(name)}</text>'
            f'<text x="{W - 32}" y="{y + 12}" text-anchor="end" font-family="{MONO}" font-size="12.5" fill="{MUTED}">{p * 100:.1f}%</text>'
            f'{track}</g>{bar}')
    defs = ('<linearGradient id="lgs" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".22"/>'
            '<stop offset=".5" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".18"/></linearGradient>')
    css = (".gr{transform-box:fill-box;transform-origin:0 50%;animation:gr 1.3s cubic-bezier(.2,.8,.2,1) both}"
           "@keyframes gr{from{transform:scaleX(0)}}")
    return panel("lg", H, "Diller", "açık depolardaki kod", "".join(rows),
                 "En çok kullanılan diller: " + ", ".join(f"{k} %{p * 100:.0f}" for k, p, _ in langs), defs, css)


# --------------------------------------------------------------------------- teknoloji yığını
STACK = [
    ("WEB", [("angular", "Angular"), ("react", "React"), ("typescript", "TypeScript"), ("html5", "HTML5"), ("css3", "CSS3")]),
    ("BACKEND", [("dotnet", ".NET"), ("csharp", "C#"), ("python", "Python")]),
    ("MOBİL", [("flutter", "Flutter"), ("dart", "Dart"), ("react", "React Native")]),
    ("VERİ & ARAÇ", [("postgresql", "PostgreSQL"), ("git", "Git"), ("vscode", "VS Code"), ("visualstudio", "Visual Studio")]),
]


def icon_uri(name):
    data = (HERE / "icons" / f"{name}.svg").read_bytes()
    return "data:image/svg+xml;base64," + base64.b64encode(data).decode()


def stack(d):
    H = 84 + len(STACK) * 58
    cache = {}
    rows = []
    k = 0
    for r, (title, items) in enumerate(STACK):
        y = 74 + r * 58
        rows.append(f'<g class="fu" style="animation-delay:{0.05 + r * 0.08:.2f}s"><text x="32" y="{y + 26}" font-family="{MONO}" '
                    f'font-size="11" fill="{DIM}" letter-spacing="1.6">{esc(title)}</text></g>')
        for i, (icon, label) in enumerate(items):
            x = 168 + i * 160
            if icon not in cache:
                cache[icon] = icon_uri(icon)
            rows.append(
                f'<g class="fu" style="animation-delay:{0.15 + k * 0.05:.2f}s">'
                f'<rect x="{x}" y="{y + 4}" width="148" height="42" rx="11" fill="#070a12"/>'
                f'<rect x="{x}" y="{y}" width="148" height="42" rx="11" fill="#121a2a" stroke="{BORDER}"/>'
                f'<rect x="{x + 14}" y="{y}" width="120" height="1" fill="#fff" opacity=".07"/>'
                f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -2;0 0" dur="{3 + (k % 4) * 0.4:.1f}s" begin="-{k * 0.37:.2f}s" repeatCount="indefinite"/>'
                f'<image href="{cache[icon]}" x="{x + 13}" y="{y + 10}" width="22" height="22"/></g>'
                f'<text x="{x + 45}" y="{y + 26}" font-family="{FONT}" font-size="13.5" font-weight="600" fill="{TEXT}">{esc(label)}</text></g>')
            k += 1
    return panel("sk", H, "Teknolojiler", "her gün kullandıklarım", "".join(rows),
                 "Teknolojiler: " + ", ".join(lbl for _, items in STACK for _, lbl in items))


# --------------------------------------------------------------------------- butonlar
def button(uid, kind, label, value, color, glyph):
    Wb, Hb = 300, 62
    return f'''{svg_open(Wb, Hb, f"{label}: {value}")}
<defs>
<linearGradient id="{uid}b" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{color}" stop-opacity=".9"/><stop offset=".45" stop-color="{BORDER}"/><stop offset="1" stop-color="{BORDER}"/></linearGradient>
<linearGradient id="{uid}s" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".09"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<linearGradient id="{uid}i" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{shade(color, 0.15)}"/><stop offset="1" stop-color="{shade(color, -0.25)}"/></linearGradient>
<clipPath id="{uid}c"><rect x="1" y="1" width="{Wb - 2}" height="{Hb - 6}" rx="13"/></clipPath>
</defs>
<rect x="1" y="5" width="{Wb - 2}" height="{Hb - 6}" rx="13" fill="#05070c"/>
<rect x="1" y="1" width="{Wb - 2}" height="{Hb - 6}" rx="13" fill="#0f1521"/>
<g clip-path="url(#{uid}c)"><rect x="-140" y="0" width="120" height="{Hb}" fill="url(#{uid}s)" transform="skewX(-18)">
<animate attributeName="x" values="-140;-140;{Wb + 60}" keyTimes="0;.6;1" dur="5s" repeatCount="indefinite"/></rect></g>
<rect x="1" y="1" width="{Wb - 2}" height="{Hb - 6}" rx="13" fill="none" stroke="url(#{uid}b)"/>
<rect x="12" y="10" width="36" height="36" rx="9" fill="#05070c" transform="translate(0 2.5)"/>
<rect x="12" y="10" width="36" height="36" rx="9" fill="url(#{uid}i)"/>
<g transform="translate(30 28)">{glyph}</g>
<text x="62" y="24" font-family="{MONO}" font-size="10" fill="{MUTED}" letter-spacing="1.8">{kind}</text>
<text x="62" y="43" font-family="{FONT}" font-size="14.5" font-weight="650" fill="{TEXT}">{esc(value)}</text>
<path d="M{Wb - 30} 33l8 -8m-6 0h6v6" fill="none" stroke="{MUTED}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
</svg>
'''


GLYPH_IN = f'<text x="0" y="7" text-anchor="middle" font-family="{FONT}" font-size="19" font-weight="900" fill="#fff">in</text>'
GLYPH_MAIL = ('<rect x="-10" y="-7" width="20" height="14" rx="2.5" fill="none" stroke="#fff" stroke-width="2"/>'
              '<path d="M-9 -5.5L0 1.5L9 -5.5" fill="none" stroke="#fff" stroke-width="2" stroke-linejoin="round"/>')


# --------------------------------------------------------------------------- footer
def footer(d):
    H = 210
    return f'''{svg_open(W, H, "Teknolojiyle değer üretmeye devam.")}
<defs>
<linearGradient id="fbg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#070a12"/><stop offset="1" stop-color="#0d1222"/></linearGradient>
<radialGradient id="hz" cx="500" cy="1150" r="1000" gradientUnits="userSpaceOnUse"><stop offset=".965" stop-color="#0a0e1a"/><stop offset=".992" stop-color="#4c1d95"/><stop offset="1" stop-color="{CYAN}"/></radialGradient>
<radialGradient id="glow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{VIO}" stop-opacity=".45"/><stop offset="1" stop-color="{VIO}" stop-opacity="0"/></radialGradient>
<radialGradient id="sun" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#fff"/><stop offset=".25" stop-color="#a5f3fc" stop-opacity=".8"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></radialGradient>
<linearGradient id="fbd" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{VIO}" stop-opacity=".5"/><stop offset=".4" stop-color="{BORDER}"/><stop offset="1" stop-color="{CYAN}" stop-opacity=".4"/></linearGradient>
<clipPath id="fclip"><rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="18"/></clipPath>
</defs>
<g clip-path="url(#fclip)">
<rect width="{W}" height="{H}" fill="url(#fbg)"/>
{stars(W, H, 60, 3, y_max=150)}
<ellipse cx="500" cy="152" rx="460" ry="70" fill="url(#glow)"/>
<circle cx="500" cy="1150" r="1000" fill="url(#hz)"/>
<ellipse cx="500" cy="150" rx="120" ry="9" fill="url(#sun)"><animate attributeName="rx" values="100;150;100" dur="6s" repeatCount="indefinite"/>
<animate attributeName="opacity" values=".7;1;.7" dur="6s" repeatCount="indefinite"/></ellipse>
<g class="fu" style="animation-delay:.1s"><text x="500" y="80" text-anchor="middle" font-family="{FONT}" font-size="26" font-weight="700" fill="{TEXT}">Teknolojiyle değer üretmeye devam.</text></g>
<g class="fu" style="animation-delay:.3s"><text x="500" y="110" text-anchor="middle" font-family="{MONO}" font-size="11.5" fill="{DIM}" letter-spacing="3">SAFACENKCI</text></g>
</g>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="18" fill="none" stroke="url(#fbd)"/>
</svg>
'''


# --------------------------------------------------------------------------- ana akış
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="dist")
    ap.add_argument("--user", default="safacenkci")
    ap.add_argument("--cache", default=None, help="API yanıtını yaz/oku (yerel deneme için)")
    a = ap.parse_args()
    d = D.load(a.user, a.cache)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    files = {
        "hero.svg": hero(d),
        "stats.svg": stats(d),
        "city.svg": city(d),
        "languages.svg": languages(d),
        "stack.svg": stack(d),
        "btn-linkedin.svg": button("li", "LINKEDIN", "LinkedIn", "Safa Rahman Cenkci", "#0A66C2", GLYPH_IN),
        "btn-email.svg": button("em", "E-POSTA", "E-posta", "safacenkci@gmail.com", "#DD0031", GLYPH_MAIL),
        "footer.svg": footer(d),
    }
    for name, svg in files.items():
        (out / name).write_text(svg, encoding="utf-8")
        print(f"{name:18s} {len(svg.encode()) / 1024:6.1f} KB")


if __name__ == "__main__":
    main()
