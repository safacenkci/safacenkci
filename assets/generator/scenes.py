"""Hakkımda kartları, staj yolculuğu, roller evreni, başlık ve 3D butonlar."""

import math

from build import (CYAN, FONT, MONO, PINK, PURPLE, RED, SKY, VIOLET, extruded_text, mix, n,
                   polyhedron_svg, shade, shimmer_gradient, stars)

GOLD = "#FBBF24"


def scene(uid, W, H, comment, title, body, defs="", aria="", seed=1):
    """Ortak çerçeve: koyu uzay arka planı, yıldızlar, başlık, degrade kenarlık."""
    head = ""
    if title:
        head = (f'<text x="56" y="60" font-family="{MONO}" font-size="15" fill="{CYAN}" letter-spacing="1">{comment}</text>\n'
                + extruded_text(title, 56, 104, 38, 5, f"url(#{uid}-tg)", "#3b1d8f", "#0d0624"))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{aria}">
<defs>
<radialGradient id="{uid}-bg" cx="0.6" cy="0.6" r="0.9">
<stop offset="0" stop-color="#1a1238"/><stop offset="0.6" stop-color="#0b0a1a"/><stop offset="1" stop-color="#05040c"/></radialGradient>
<linearGradient id="{uid}-bar" x1="0" x2="1"><stop offset="0" stop-color="{RED}"/><stop offset="0.5" stop-color="{PURPLE}"/><stop offset="1" stop-color="{SKY}"/></linearGradient>
{shimmer_gradient(f"{uid}-tg", [(0, "#FFFFFF"), (0.5, "#C4B5FD"), (1, "#9BE7FF")], 7)}
<clipPath id="{uid}-frame"><rect width="{W}" height="{H}" rx="22"/></clipPath>
{defs}
</defs>
<g clip-path="url(#{uid}-frame)">
<rect width="{W}" height="{H}" fill="url(#{uid}-bg)"/>
{stars(W, H, int(W * H / 12000), seed)}
{body}
{head}
</g>
<rect x="0.75" y="0.75" width="{W - 1.5}" height="{H - 1.5}" rx="22" fill="none" stroke="url(#{uid}-bar)" stroke-opacity="0.55" stroke-width="1.5"/>
</svg>
'''


def float_anim(dy=8, dur=4.0, begin=0.0):
    return (f'<animateTransform attributeName="transform" type="translate" values="0 0;0 {-dy};0 0" '
            f'dur="{dur}s" begin="{-begin:.1f}s" repeatCount="indefinite" calcMode="spline" '
            f'keyTimes="0;0.5;1" keySplines="0.45 0 0.55 1;0.45 0 0.55 1"/>')


def iso_slab(w, h, t, top, side_l, side_r):
    """Merkezi (0,0) olan izometrik kaide (eşkenar dörtgen üst + iki yan)."""
    a, b = w / 2, h / 2
    return (f'<polygon points="{-a},0 0,{b} 0,{b + t} {-a},{t}" fill="{side_l}"/>'
            f'<polygon points="0,{b} {a},0 {a},{t} 0,{b + t}" fill="{side_r}"/>'
            f'<polygon points="0,{-b} {a},0 0,{b} {-a},0" fill="{top}" stroke="#fff" stroke-opacity="0.35"/>')


# --------------------------------------------------------------------------- ikonlar (merkez 0,0)
def icon_cap():
    return f'''<path d="M-30 0L30 0L27 26Q0 38 -27 26Z" fill="#3b2a8a"/>
<path d="M0 0L30 0L27 26Q14 32 0 33Z" fill="#2a1d66"/>
<polygon points="0,-24 54,-2 0,20 -54,-2" fill="#1e1650" transform="translate(0 6)"/>
<polygon points="0,-24 54,-2 0,20 -54,-2" fill="url(#cap-top)" stroke="#fff" stroke-opacity="0.5"/>
<g><animateTransform attributeName="transform" type="rotate" values="-8 0 -2;10 0 -2;-8 0 -2" dur="3s" repeatCount="indefinite"/>
<path d="M0 -2L40 6L40 30" fill="none" stroke="{GOLD}" stroke-width="2.5" stroke-linecap="round"/>
<path d="M35 28h10l2 14h-14z" fill="{GOLD}"/></g>
<circle cx="0" cy="-2" r="4" fill="{GOLD}"/>'''


def icon_browser():
    lines = []
    for k, (w, c) in enumerate(((58, PINK), (40, SKY), (66, VIOLET), (30, GOLD))):
        y = -10 + k * 11
        lines.append(f'<rect x="-40" y="{y}" width="{w}" height="5" rx="2.5" fill="{c}">'
                     f'<animate attributeName="width" values="0;{w};{w};0" keyTimes="0;0.35;0.85;1" dur="5s" '
                     f'begin="{k * 0.5}s" repeatCount="indefinite"/></rect>')
    return f'''<rect x="-50" y="-36" width="104" height="78" rx="10" fill="#120a33" transform="translate(7 7)"/>
<rect x="-50" y="-36" width="104" height="78" rx="10" fill="#1e1650" stroke="{VIOLET}" stroke-width="1.5"/>
<path d="M-50 -26a10 10 0 0 1 10 -10h84a10 10 0 0 1 10 10v6h-104z" fill="{PURPLE}"/>
<circle cx="-40" cy="-28" r="2.6" fill="{RED}"/><circle cx="-32" cy="-28" r="2.6" fill="{GOLD}"/><circle cx="-24" cy="-28" r="2.6" fill="#34D399"/>
{"".join(lines)}'''


def icon_rocket():
    smoke = []
    for k in range(4):
        smoke.append(f'<circle cx="{(-1) ** k * 4}" cy="30" r="4" fill="#cbd5e1">'
                     f'<animate attributeName="cy" values="30;64" dur="1.6s" begin="{k * 0.4}s" repeatCount="indefinite"/>'
                     f'<animate attributeName="r" values="3;9" dur="1.6s" begin="{k * 0.4}s" repeatCount="indefinite"/>'
                     f'<animate attributeName="opacity" values="0.7;0" dur="1.6s" begin="{k * 0.4}s" repeatCount="indefinite"/></circle>')
    return f'''{"".join(smoke)}
<g><animateTransform attributeName="transform" type="translate" values="0 0;0.8 -1;-0.8 0.6;0 0" dur="0.3s" repeatCount="indefinite"/>
<g transform="translate(0 18)"><g><animateTransform attributeName="transform" type="scale" values="1 1;0.85 1.35;1 0.9;0.9 1.2;1 1" dur="0.5s" repeatCount="indefinite"/>
<path d="M-9 0Q0 34 9 0Z" fill="url(#flame)"/></g></g>
<path d="M-12 4L-28 26L-12 20Z" fill="{RED}"/><path d="M12 4L28 26L12 20Z" fill="#9f0024"/>
<path d="M0 -48C17 -32 17 -2 12 20L-12 20C-17 -2 -17 -32 0 -48Z" fill="#F1F5F9"/>
<path d="M0 -48C17 -32 17 -2 12 20L0 20Z" fill="#CBD5E1"/>
<path d="M0 -48C6 -42 10 -36 12 -30L-12 -30C-10 -36 -6 -42 0 -48Z" fill="{RED}"/>
<circle cx="0" cy="-12" r="7" fill="{SKY}" stroke="#475569" stroke-width="2.5"/>
<circle cx="-2" cy="-14" r="2" fill="#fff" opacity="0.8"/></g>'''


def sparkle(x, y, s, begin):
    return (f'<path transform="translate({x} {y}) scale({s})" d="M0 -10L2.5 -2.5L10 0L2.5 2.5L0 10L-2.5 2.5L-10 0L-2.5 -2.5Z" fill="#fff">'
            f'<animate attributeName="opacity" values="0;1;0" dur="2.4s" begin="{begin}s" repeatCount="indefinite"/></path>')


def icon_crown():
    crown = "M-46 16L-50 -22L-24 0L0 -36L24 0L50 -22L46 16Z"
    return f'''<path d="{crown}" fill="#92400e" transform="translate(0 7)"/>
<rect x="-46" y="14" width="92" height="16" rx="3" fill="#92400e" transform="translate(0 6)"/>
<path d="{crown}" fill="url(#gold)" stroke="#FEF3C7" stroke-opacity="0.7"/>
<rect x="-46" y="14" width="92" height="16" rx="3" fill="#D97706"/>
<circle cx="-24" cy="22" r="4.5" fill="{RED}"/><circle cx="0" cy="22" r="5" fill="{VIOLET}"/><circle cx="24" cy="22" r="4.5" fill="{SKY}"/>
<circle cx="-50" cy="-22" r="5" fill="#FDE68A"/><circle cx="0" cy="-36" r="5.5" fill="#FDE68A"/><circle cx="50" cy="-22" r="5" fill="#FDE68A"/>
{sparkle(-58, -40, 0.9, 0)}{sparkle(56, -44, 0.7, 0.8)}{sparkle(30, -58, 0.6, 1.6)}'''


ICON_DEFS = f'''<linearGradient id="cap-top" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#8b5cf6"/><stop offset="1" stop-color="{PURPLE}"/></linearGradient>
<linearGradient id="flame" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FDE68A"/><stop offset="0.5" stop-color="#F97316"/><stop offset="1" stop-color="{RED}" stop-opacity="0"/></linearGradient>
<linearGradient id="gold" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FDE68A"/><stop offset="1" stop-color="#F59E0B"/></linearGradient>
<linearGradient id="card" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1c1445" stop-opacity="0.9"/><stop offset="1" stop-color="#0d0a24" stop-opacity="0.9"/></linearGradient>'''


# --------------------------------------------------------------------------- hakkımda
def about():
    W, H = 1200, 400
    cards = [
        (icon_cap(), "Yazılım Müh.", "Aksaray Üni · 3. sınıf", VIOLET),
        (icon_browser(), "Weblance", "kurucu", SKY),
        (icon_rocket(), "Teknofest", "Gürman İnovasyon", PINK),
        (icon_crown(), "Lider", "topluluk başkanı", GOLD),
    ]
    cw, gap, x0, y0, ch = 255, 24, 54, 136, 236
    body = []
    for k, (icon, title, sub, col) in enumerate(cards):
        x = x0 + k * (cw + gap)
        cx = x + cw / 2
        body.append(f'''<g>
<rect x="{x}" y="{y0}" width="{cw}" height="{ch}" rx="18" fill="url(#card)" stroke="{col}" stroke-opacity="0.45"/>
<rect x="{x + 20}" y="{y0}" width="{cw - 40}" height="2" fill="{col}" opacity="0.8"/>
<g transform="translate({cx} {y0 + 132})">
<ellipse rx="60" ry="17" fill="none" stroke="{col}" stroke-width="1.5">
<animate attributeName="rx" values="40;80" dur="2.8s" begin="{k * 0.6}s" repeatCount="indefinite"/>
<animate attributeName="ry" values="11;23" dur="2.8s" begin="{k * 0.6}s" repeatCount="indefinite"/>
<animate attributeName="opacity" values="0.9;0" dur="2.8s" begin="{k * 0.6}s" repeatCount="indefinite"/></ellipse>
{iso_slab(124, 36, 10, shade(col, -0.55), shade(col, -0.7), shade(col, -0.8))}
</g>
<g transform="translate({cx} {y0 + 82})"><g>{float_anim(8, 4 + k * 0.4, k * 0.9)}
{icon}</g></g>
<text x="{cx}" y="{y0 + 192}" text-anchor="middle" font-family="{FONT}" font-size="21" font-weight="800" fill="#F8FAFC">{title}</text>
<text x="{cx}" y="{y0 + 215}" text-anchor="middle" font-family="{MONO}" font-size="13" fill="{col}">{sub}</text>
</g>''')
    return scene("ab", W, H, "// hakkimda", "Kısaca Ben", "\n".join(body), ICON_DEFS,
                 "Kısaca ben: Aksaray Üniversitesi yazılım mühendisliği 3. sınıf, Weblance kurucusu, "
                 "Teknofest Gürman İnovasyon yazılım ekibi, topluluk başkanı", seed=21)


# --------------------------------------------------------------------------- staj yolculuğu
def g_gear(c):
    teeth = "".join(f'<rect x="-3" y="-15" width="6" height="7" rx="1" fill="{c}" transform="rotate({a})"/>' for a in range(0, 360, 45))
    return (f'<g><animateTransform attributeName="transform" type="rotate" values="0;360" dur="6s" repeatCount="indefinite"/>'
            f'{teeth}<circle r="10" fill="{c}"/><circle r="4" fill="#0b0a1a"/></g>')


def g_network(c):
    pts = [(-10, 8), (10, 8), (0, -10)]
    lines = "".join(f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="{c}" stroke-width="2"/>'
                    for a, b in ((pts[0], pts[1]), (pts[1], pts[2]), (pts[2], pts[0])))
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="4.5" fill="{c}"><animate attributeName="r" values="4;6;4" dur="1.8s" '
                   f'begin="{k * 0.6}s" repeatCount="indefinite"/></circle>' for k, (x, y) in enumerate(pts))
    return lines + dots


def g_chip(c):
    pins = "".join(f'<rect x="{-9 + k * 7}" y="-15" width="3" height="30" rx="1" fill="{c}"/>'
                   f'<rect x="-15" y="{-9 + k * 7}" width="30" height="3" rx="1" fill="{c}"/>' for k in range(3))
    return (pins + f'<rect x="-10" y="-10" width="20" height="20" rx="3" fill="#0b0a1a" stroke="{c}" stroke-width="2"/>'
            f'<rect x="-4" y="-4" width="8" height="8" fill="{c}"><animate attributeName="opacity" values="1;0.2;1" dur="1.2s" repeatCount="indefinite"/></rect>')


def g_shield(c):
    return (f'<path d="M0 -14L12 -9L12 0Q12 10 0 15Q-12 10 -12 0L-12 -9Z" fill="{c}"/>'
            f'<path d="M-5 0L-1 4L6 -4" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" '
            f'stroke-dasharray="20" stroke-dashoffset="20"><animate attributeName="stroke-dashoffset" values="20;0;0;20" '
            f'keyTimes="0;0.3;0.8;1" dur="2.5s" repeatCount="indefinite"/></path>')


def g_chart(c):
    bars = []
    for k, h in enumerate((10, 17, 24)):
        x = -12 + k * 9
        bars.append(f'<rect x="{x}" y="{12 - h}" width="6" height="{h}" rx="1.5" fill="{c}">'
                    f'<animate attributeName="height" values="2;{h};{h};2" keyTimes="0;0.35;0.85;1" dur="3s" begin="{k * 0.2}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="y" values="10;{12 - h};{12 - h};10" keyTimes="0;0.35;0.85;1" dur="3s" begin="{k * 0.2}s" repeatCount="indefinite"/></rect>')
    return "".join(bars) + f'<path d="M-14 -8L-4 -12L4 -6L14 -14" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round"/>'


def journey():
    W, H = 1200, 460
    stops = [
        ("Brisa", "Bridgestone Sabancı", "otomasyon", "#E4002B", g_gear),
        ("Social Office", "", "dijital", "#1DA1F2", g_network),
        ("Locomar", "", "teknoloji", "#00A08A", g_chip),
        ("Bi' Tıkla", "Sigorta", "bilgi teknolojileri", "#FF6F00", g_shield),
        ("DenizBank", "", "finans", "#1E6FD9", g_chart),
    ]
    xs = [150 + i * 225 for i in range(len(stops))]
    ys = [250 + (40 if i % 2 else -10) for i in range(len(stops))]
    d = f"M{xs[0]} {ys[0]}"
    for i in range(len(stops) - 1):
        h = (xs[i + 1] - xs[i]) / 2
        d += f"C{n(xs[i] + h)} {ys[i]} {n(xs[i + 1] - h)} {ys[i + 1]} {xs[i + 1]} {ys[i + 1]}"
    dur = 10
    body = [
        f'<path d="{d}" fill="none" stroke="{PURPLE}" stroke-width="16" stroke-opacity="0.18" stroke-linecap="round"/>',
        f'<path d="{d}" fill="none" stroke="url(#jr-path)" stroke-width="3" stroke-linecap="round" stroke-dasharray="10 10">'
        f'<animate attributeName="stroke-dashoffset" values="0;-40" dur="1.2s" repeatCount="indefinite"/></path>',
    ]
    nodes, comet = [], []
    for i, (name, name2, tag, col, glyph) in enumerate(stops):
        x, y = xs[i], ys[i]
        f = i / (len(stops) - 1)
        t = 14
        nodes.append(f'''<g transform="translate({x} {y})">
<ellipse rx="22" ry="8" cy="2" fill="none" stroke="{col}" stroke-width="2" opacity="0">
<animate attributeName="rx" values="22;70;70" keyTimes="0;0.18;1" dur="{dur}s" begin="{f * dur:.2f}s" repeatCount="indefinite"/>
<animate attributeName="ry" values="8;24;24" keyTimes="0;0.18;1" dur="{dur}s" begin="{f * dur:.2f}s" repeatCount="indefinite"/>
<animate attributeName="opacity" values="1;0;0" keyTimes="0;0.18;1" dur="{dur}s" begin="{f * dur:.2f}s" repeatCount="indefinite"/></ellipse>
<g transform="translate(0 -6)">{iso_slab(64, 30, t, shade(col, 0.25), shade(col, -0.1), shade(col, -0.5))}</g>
<g transform="translate(0 -62)"><g>{float_anim(6, 3.6, i * 0.7)}
<circle r="27" fill="#0b0a1a" stroke="{col}" stroke-width="2"/>
<circle r="27" fill="{col}" opacity="0.12"/>
{glyph(shade(col, 0.15))}
<line x1="0" y1="27" x2="0" y2="44" stroke="{col}" stroke-width="1.5" stroke-dasharray="2 3"/></g></g>
<text y="{42 + t}" text-anchor="middle" font-family="{FONT}" font-size="17" font-weight="800" fill="#F8FAFC">{name}</text>
{f'<text y="{60 + t}" text-anchor="middle" font-family="{FONT}" font-size="13" font-weight="600" fill="#CBD5E1">{name2}</text>' if name2 else ''}
<text y="{(80 if name2 else 62) + t}" text-anchor="middle" font-family="{MONO}" font-size="12.5" fill="{shade(col, 0.3)}">{tag}</text>
</g>''')
    comet.append(f'''<g><circle r="16" fill="url(#jr-glow)"/><circle r="5" fill="#fff"/>
<animateMotion dur="{dur}s" repeatCount="indefinite" path="{d}"/></g>''')
    defs = f'''<linearGradient id="jr-path" x1="0" x2="1"><stop offset="0" stop-color="#E4002B"/><stop offset="0.5" stop-color="{VIOLET}"/><stop offset="1" stop-color="{SKY}"/></linearGradient>
<radialGradient id="jr-glow"><stop offset="0" stop-color="#fff" stop-opacity="0.9"/><stop offset="0.4" stop-color="{CYAN}" stop-opacity="0.5"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></radialGradient>'''
    return scene("jr", W, H, "// staj_yolculugu", "Kurumsal Deneyim", "\n".join(body + nodes + comet), defs,
                 "Staj deneyimi: Brisa Bridgestone Sabancı (otomasyon), Social Office (dijital), Locomar (teknoloji), "
                 "Bi' Tıkla Sigorta (bilgi teknolojileri), DenizBank (finans)", seed=33)


# --------------------------------------------------------------------------- roller evreni
def universe():
    W, H = 1200, 560
    cx, cy = 600, 315
    orbits = [
        (290, 78, 36, [
            ("Başkan", "Teknoloji Atölyesi", GOLD),
            ("Kurucu", "Weblance", SKY),
            ("Yazılım Ekibi", "Gürman İnovasyon", PINK),
            ("Kampüs Temsilcisi", "PythianGo", "#34D399"),
            ("Kampüs Temsilcisi", "Etkin Kampüs", VIOLET),
        ]),
        (500, 150, 54, [
            ("Gönüllü", "T3 Vakfı", RED),
            ("Gönüllü", "Ahbap", "#F59E0B"),
        ]),
    ]
    frames = 72
    back, front, defs = [], [], []
    for oi, (rx, ry, dur, planets) in enumerate(orbits):
        ring = (f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="{VIOLET if oi == 0 else RED}" '
                f'stroke-width="1.3" stroke-dasharray="3 7">'
                f'<animate attributeName="stroke-dashoffset" values="0;-100" dur="6s" repeatCount="indefinite"/></ellipse>')
        back.append(ring.replace('stroke-width="1.3"', 'stroke-width="1.3" stroke-opacity="0.35"'))
        front.append(ring.replace('stroke-width="1.3"', 'stroke-width="1.3" stroke-opacity="0.8"'))
        for pi, (role, org, col) in enumerate(planets):
            th0 = 2 * math.pi * pi / len(planets) + (0.4 if oi else 0.2)
            tr, sc, op = [], [], []
            for f in range(frames + 1):
                th = th0 + 2 * math.pi * f / frames
                x, y = cx + rx * math.cos(th), cy + ry * math.sin(th)
                depth = (math.sin(th) + 1) / 2  # 0 arka, 1 ön
                tr.append(f"{n(x)} {n(y)}")
                sc.append(f"{0.72 + 0.33 * depth:.2f}")
                op.append(f"{0.45 + 0.55 * depth:.2f}")
            gid = f"pl{oi}{pi}"
            defs.append(f'<radialGradient id="{gid}" cx="0.35" cy="0.3" r="0.75"><stop offset="0" stop-color="#fff"/>'
                        f'<stop offset="0.25" stop-color="{shade(col, 0.2)}"/><stop offset="1" stop-color="{shade(col, -0.6)}"/></radialGradient>')
            w = max(len(role) * 8.2, len(org) * 7.2) + 26
            planet = f'''<g><animateTransform attributeName="transform" type="translate" values="{";".join(tr)}" dur="{dur}s" repeatCount="indefinite"/>
<animate attributeName="opacity" values="{";".join(op)}" dur="{dur}s" repeatCount="indefinite"/>
<g><animateTransform attributeName="transform" type="scale" values="{";".join(sc)}" dur="{dur}s" repeatCount="indefinite"/>
<circle r="30" fill="{col}" opacity="0.15"/>
<circle r="17" fill="url(#{gid})"/>
{'<ellipse rx="27" ry="7" fill="none" stroke="#fff" stroke-opacity="0.6" stroke-width="1.5" transform="rotate(-18)"/>' if pi % 2 == 0 else ''}
<rect x="{-w / 2:.1f}" y="26" width="{w:.1f}" height="44" rx="12" fill="#0b0a1a" fill-opacity="0.85" stroke="{col}" stroke-opacity="0.7"/>
<text y="45" text-anchor="middle" font-family="{FONT}" font-size="14" font-weight="800" fill="#F8FAFC">{role}</text>
<text y="62" text-anchor="middle" font-family="{MONO}" font-size="11.5" fill="{shade(col, 0.25)}">{org}</text>
</g></g>'''
            back.append(planet)
            front.append(planet)
    core = polyhedron_svg(cx, cy, 58, frames=48, dur=16)
    body = f'''<clipPath id="uv-back"><rect x="0" y="0" width="{W}" height="{cy}"/></clipPath>
<clipPath id="uv-front"><rect x="0" y="{cy}" width="{W}" height="{H - cy}"/></clipPath>
<ellipse cx="{cx}" cy="{cy}" rx="180" ry="150" fill="url(#uv-glow)"/>
<g clip-path="url(#uv-back)">{"".join(back)}</g>
<g>{float_anim(6, 5)}{core}</g>
<g clip-path="url(#uv-front)">{"".join(front)}</g>'''
    defs.append(f'<radialGradient id="uv-glow"><stop offset="0" stop-color="{PURPLE}" stop-opacity="0.8"/>'
                f'<stop offset="0.5" stop-color="{RED}" stop-opacity="0.18"/><stop offset="1" stop-color="{RED}" stop-opacity="0"/></radialGradient>')
    return scene("uv", W, H, "// roller_ve_gonulluluk", "Topluluk Evrenim", body, "\n".join(defs),
                 "Roller: Teknoloji Atölyesi Topluluğu başkanı, Weblance kurucusu, Gürman İnovasyon yazılım ekibi, "
                 "PythianGo ve Etkin Kampüs kampüs temsilcisi. Gönüllülük: T3 Vakfı, Ahbap", seed=44)


# --------------------------------------------------------------------------- bölüm başlığı
def section_title(comment, title, uid):
    W, H = 1200, 130
    cubes = []
    for k in range(6):
        x = 860 + k * 50
        col = [RED, PINK, VIOLET, PURPLE, SKY, CYAN][k]
        cubes.append(f'<g transform="translate({x} 78)"><g>{float_anim(10, 2.4, k * 0.4)}'
                     f'{iso_slab(34, 18, 16, shade(col, 0.3), col, shade(col, -0.45))}</g></g>')
    return scene(uid, W, H, comment, title, "".join(cubes), aria=title, seed=55)


# --------------------------------------------------------------------------- 3D butonlar
def button(label, col, glyph, uid):
    W, H = 300, 92
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{label}">
<defs>
<linearGradient id="{uid}-f" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{shade(col, 0.18)}"/><stop offset="1" stop-color="{shade(col, -0.2)}"/></linearGradient>
<linearGradient id="{uid}-s" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="0.5" stop-color="#fff" stop-opacity="0.45"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<clipPath id="{uid}-c"><rect x="10" y="8" width="{W - 20}" height="62" rx="31"/></clipPath>
</defs>
<ellipse cx="{W / 2}" cy="84" rx="{W / 2 - 30}" ry="6" fill="#000" opacity="0.35"/>
<g><animateTransform attributeName="transform" type="translate" values="0 0;0 3;0 0;0 0" keyTimes="0;0.06;0.12;1" dur="4s" repeatCount="indefinite"/>
<rect x="10" y="18" width="{W - 20}" height="62" rx="31" fill="{shade(col, -0.55)}"/>
<rect x="10" y="8" width="{W - 20}" height="62" rx="31" fill="url(#{uid}-f)" stroke="#fff" stroke-opacity="0.35"/>
<g clip-path="url(#{uid}-c)"><rect x="-120" y="0" width="80" height="90" fill="url(#{uid}-s)" transform="skewX(-20)">
<animate attributeName="x" values="-120;-120;{W + 60}" keyTimes="0;0.55;1" dur="4s" repeatCount="indefinite"/></rect></g>
<circle cx="52" cy="39" r="22" fill="#fff" fill-opacity="0.16"/>
<g transform="translate(52 39)">{glyph}</g>
<text x="{W / 2 + 22}" y="46" text-anchor="middle" font-family="{FONT}" font-size="21" font-weight="800" fill="#fff">{label}</text>
</g>
</svg>
'''


GLYPH_IN = f'<text x="0" y="8" text-anchor="middle" font-family="{FONT}" font-size="22" font-weight="900" fill="#fff">in</text>'
GLYPH_MAIL = ('<rect x="-13" y="-9" width="26" height="18" rx="3" fill="none" stroke="#fff" stroke-width="2.4"/>'
              '<path d="M-12 -7L0 3L12 -7" fill="none" stroke="#fff" stroke-width="2.4" stroke-linejoin="round"/>')
GLYPH_GLOBE = ('<circle r="12" fill="none" stroke="#fff" stroke-width="2.2"/>'
               '<line x1="-12" x2="12" stroke="#fff" stroke-width="1.6"/>'
               '<ellipse rx="5" ry="12" fill="none" stroke="#fff" stroke-width="1.6">'
               '<animate attributeName="rx" values="12;0.5;12" dur="3s" repeatCount="indefinite"/></ellipse>')
