"""브리핑 카드용 만화풍 장면 그림(SVG) 묶음. 돈 드는 이미지 AI 없이 매일 자동으로 쓰기 위한 그림.

  python scenes_svg.py        -> assets/scenes_svg/<이름>.svg 를 다시 만든다

원고에서는 항목에 "scene": "fire" 처럼 이름만 적는다(브리핑 테마). 이름 목록은 SCENES 의 키.
그림은 960x540 웹툰 컷: 굵은 외곽선 · 셀 명암 · 집중선 · 망점. 오른쪽 2/3 에 장면, 왼쪽은 남색(글씨 자리).
사건·사고 장면의 사람은 뒷모습이거나 경찰·소방관 같은 일반 인물만 그린다(얼굴 있는 피의자·피해자 없음).
"""
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "assets" / "scenes_svg"

NAVY = "#0D1629"
INK = "#15151C"
SKIN, SKIN_S = "#FFD7B5", "#EDB48E"


# ---------------------------------------------------------------- 틀 · 효과

def frame(body, c1, c2, focus=(660, 270), rays=True, dots=True):
    """웹툰 컷 바탕: 두 색 집중선 + 망점 + 왼쪽 남색 페이드"""
    fx, fy = focus
    ray = ""
    if rays:
        ps = []
        n = 36
        for k in range(n):
            a1, a2 = 2 * math.pi * k / n, 2 * math.pi * (k + 0.5) / n
            ps.append(f'<path d="M{fx},{fy} L{fx + 1400*math.cos(a1):.0f},{fy + 1400*math.sin(a1):.0f} '
                      f'L{fx + 1400*math.cos(a2):.0f},{fy + 1400*math.sin(a2):.0f} Z" fill="{c2}"/>')
        ray = "".join(ps)
    dot = '<rect width="960" height="540" fill="url(#ht)" opacity=".35"/>' if dots else ""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 540">
<defs>
<style>.o{{stroke:{INK};stroke-width:5;stroke-linejoin:round;stroke-linecap:round}}.t{{stroke:{INK};stroke-width:3;stroke-linejoin:round;stroke-linecap:round}}</style>
<radialGradient id="vig" cx="{fx/960:.2f}" cy="{fy/540:.2f}" r=".75"><stop offset=".35" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".55"/></radialGradient>
<pattern id="ht" width="12" height="12" patternUnits="userSpaceOnUse" patternTransform="rotate(30)"><circle cx="6" cy="6" r="2.2" fill="#000"/></pattern>
<linearGradient id="fade" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{NAVY}"/><stop offset=".3" stop-color="{NAVY}" stop-opacity=".9"/><stop offset=".52" stop-color="{NAVY}" stop-opacity="0"/></linearGradient>
<filter id="glow"><feGaussianBlur stdDeviation="8"/></filter>
</defs>
<rect width="960" height="540" fill="{c1}"/>
{ray}
{dot}
<rect width="960" height="540" fill="url(#vig)"/>
{body}
<rect width="960" height="540" fill="url(#fade)"/>
</svg>"""


def ground(y=440, col="#2B2F45", shade="#1E2133"):
    return f'<rect x="0" y="{y}" width="960" height="{540-y}" fill="{col}"/><rect x="0" y="{y}" width="960" height="10" fill="{shade}"/>'


def spark(x, y, r=26, col="#FFF3A6"):
    """반짝 (4갈래 별)"""
    return (f'<path class="t" d="M{x},{y-r} Q{x+4},{y-4} {x+r},{y} Q{x+4},{y+4} {x},{y+r} Q{x-4},{y+4} {x-r},{y} Q{x-4},{y-4} {x},{y-r} Z" fill="{col}"/>')


def pow_burst(x, y, r=70, col="#FFE14D", col2="#FF7A1A"):
    """쾅 효과 (뾰족한 폭발 모양, 글자 없음)"""
    pts = []
    for k in range(24):
        a = 2 * math.pi * k / 24
        rr = r if k % 2 == 0 else r * 0.55
        pts.append(f"{x + rr*math.cos(a):.0f},{y + rr*math.sin(a):.0f}")
    pts2 = []
    for k in range(24):
        a = 2 * math.pi * k / 24 + 0.13
        rr = r * 0.6 if k % 2 == 0 else r * 0.33
        pts2.append(f"{x + rr*math.cos(a):.0f},{y + rr*math.sin(a):.0f}")
    return f'<polygon class="o" points="{" ".join(pts)}" fill="{col2}"/><polygon points="{" ".join(pts2)}" fill="{col}"/>'


def sweat(x, y, s=1.0):
    return f'<path class="t" transform="translate({x} {y}) scale({s})" d="M0,-18 Q12,0 0,10 Q-12,0 0,-18 Z" fill="#9FE0FF"/>'


def motion(x, y, n=4, length=70, col="#FFFFFF"):
    return "".join(f'<line x1="{x}" y1="{y + i*16}" x2="{x - length + i*8}" y2="{y + i*16}" stroke="{col}" stroke-width="5" stroke-linecap="round" opacity=".8"/>' for i in range(n))


def limb(points, col, w=16):
    p = " ".join(f"{a},{b}" for a, b in points)
    return (f'<polyline points="{p}" fill="none" stroke="{INK}" stroke-width="{w+10}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<polyline points="{p}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')


# ---------------------------------------------------------------- 사람

def person(x, y, s=1.0, shirt="#3B6FD8", pants="#2A2F45", hair="#2A1C14", expr="smile",
           pose="down", back=False, hat=None, long_hair=False, prop=None):
    """만화 사람. 원점 = 발 가운데. 키 약 230 (s=1)
    expr: smile · happy · worried · shock · serious     pose: down · cheer · phone · umbrella · cheeks · point · hold
    back: 뒷모습(얼굴 없음)  hat: police · fire · None"""
    shirt_s = shade(shirt)
    g = []
    # 다리
    g.append(limb([(-14, -78), (-16, -10)], pants, 20) + limb([(14, -78), (16, -10)], pants, 20))
    g.append(f'<ellipse class="t" cx="-20" cy="-6" rx="18" ry="9" fill="#2A2228"/><ellipse class="t" cx="20" cy="-6" rx="18" ry="9" fill="#2A2228"/>')
    # 팔 (몸 뒤로 가는 쪽 먼저)
    arms = {
        "down": ([(-34, -140), (-44, -95), (-40, -70)], [(34, -140), (44, -95), (40, -70)]),
        "cheer": ([(-34, -140), (-60, -175), (-70, -215)], [(34, -140), (60, -175), (70, -215)]),
        "phone": ([(-34, -140), (-44, -95), (-40, -70)], [(34, -140), (40, -150), (14, -178)]),
        "umbrella": ([(-34, -140), (-44, -95), (-40, -70)], [(34, -140), (40, -150), (20, -160)]),
        "cheeks": ([(-34, -140), (-44, -160), (-30, -180)], [(34, -140), (44, -160), (30, -180)]),
        "point": ([(-34, -140), (-44, -95), (-40, -70)], [(34, -140), (80, -150), (120, -160)]),
        "hold": ([(-34, -140), (-30, -110), (0, -112)], [(34, -140), (30, -110), (0, -112)]),
    }[pose]
    # 몸통
    body = (f'<path class="o" d="M-38,-80 Q-44,-150 -30,-158 Q0,-170 30,-158 Q44,-150 38,-80 Z" fill="{shirt}"/>'
            f'<path d="M10,-160 Q38,-152 36,-82 L18,-82 Q22,-130 10,-160 Z" fill="{shirt_s}"/>')
    if hat == "police":
        body += '<rect x="-34" y="-112" width="68" height="8" fill="#15151C"/><circle cx="-18" cy="-140" r="6" fill="#F8C51C" class="t"/>'
    if hat == "fire":
        body += '<rect x="-38" y="-108" width="76" height="9" fill="#F8E64D"/><rect x="-38" y="-94" width="76" height="9" fill="#C9D2E2"/>'
    g.append(body)
    for a in arms:
        g.append(limb(a, shirt, 16))
        hx, hy = a[-1]
        g.append(f'<circle class="t" cx="{hx}" cy="{hy}" r="10" fill="{SKIN}"/>')
    # 머리
    hy = -200
    if back:
        g.append(f'<circle class="o" cx="0" cy="{hy}" r="36" fill="{hair}"/>')
        if long_hair:
            g.append(f'<path class="o" d="M-34,{hy} Q-40,{hy+52} -20,{hy+60} L20,{hy+60} Q40,{hy+52} 34,{hy} Z" fill="{hair}"/>')
        g.append(f'<path d="M-20,{hy-26} Q0,{hy-34} 18,{hy-28}" stroke="#ffffff" stroke-opacity=".25" stroke-width="6" fill="none" stroke-linecap="round"/>')
    else:
        if long_hair:
            g.append(f'<path class="o" d="M-38,{hy-4} Q-44,{hy+50} -26,{hy+56} L26,{hy+56} Q44,{hy+50} 38,{hy-4} Z" fill="{hair}"/>')
        g.append(f'<circle class="o" cx="0" cy="{hy}" r="36" fill="{SKIN}"/>')
        g.append(f'<path d="M14,{hy-30} Q40,{hy} 16,{hy+32} Q30,{hy} 14,{hy-30} Z" fill="{SKIN_S}" opacity=".7"/>')
        g.append(f'<path class="o" d="M-38,{hy+2} Q-42,{hy-44} 0,{hy-42} Q42,{hy-44} 38,{hy+2} Q30,{hy-18} 12,{hy-20} Q-4,{hy-10} -20,{hy-22} Q-32,{hy-14} -38,{hy+2} Z" fill="{hair}"/>')
        g.append(face(hy, expr))
    if hat == "police":
        g.append(f'<path class="o" d="M-40,{hy-18} Q0,{hy-62} 40,{hy-18} Z" fill="#1F3466"/><rect class="t" x="-44" y="{hy-22}" width="88" height="10" rx="5" fill="#15151C"/>'
                 f'<circle class="t" cx="0" cy="{hy-36}" r="7" fill="#F8C51C"/>')
    if hat == "fire":
        g.append(f'<path class="o" d="M-44,{hy-12} Q-40,{hy-62} 0,{hy-64} Q40,{hy-62} 44,{hy-12} L56,{hy-6} L-56,{hy-6} Z" fill="#F8C51C"/>'
                 f'<path d="M-10,{hy-60} L10,{hy-60} L8,{hy-14} L-8,{hy-14} Z" fill="#E0A800"/>')
    # 소품
    if prop == "phone":
        g.append('<rect class="t" x="2" y="-200" width="22" height="38" rx="5" fill="#2A2F45"/><rect x="6" y="-196" width="14" height="26" fill="#7FD3FF"/>')
    if prop == "umbrella":
        col = shirt if isinstance(shirt, str) else "#3B6FD8"
    if isinstance(prop, tuple) and prop[0] == "umbrella":
        col = prop[1]
        g.append(f'<line x1="20" y1="-160" x2="20" y2="-290" stroke="{INK}" stroke-width="6"/>'
                 f'<path class="o" d="M-70,-280 Q20,-380 110,-280 Q88,-296 65,-280 Q42,-296 20,-280 Q-2,-296 -25,-280 Q-48,-296 -70,-280 Z" fill="{col}"/>'
                 f'<path d="M20,-345 Q60,-330 92,-292 Q70,-300 60,-288 Q50,-320 20,-345 Z" fill="#ffffff" opacity=".25"/>')
    return f'<g transform="translate({x} {y}) scale({s})">{"".join(g)}</g>'


def shade(hexcol):
    h = hexcol.lstrip("#")
    r, g, b = (int(h[i:i+2], 16) for i in (0, 2, 4))
    return "#%02X%02X%02X" % (int(r * .72), int(g * .72), int(b * .72))


def face(hy, expr):
    e = []
    if expr in ("smile", "happy", "serious", "worried"):
        if expr == "happy":
            e.append(f'<path d="M-18,{hy+2} Q-11,{hy-8} -4,{hy+2}" stroke="{INK}" stroke-width="4.5" fill="none" stroke-linecap="round"/>'
                     f'<path d="M4,{hy+2} Q11,{hy-8} 18,{hy+2}" stroke="{INK}" stroke-width="4.5" fill="none" stroke-linecap="round"/>')
        else:
            e.append(f'<ellipse cx="-11" cy="{hy}" rx="4.5" ry="6.5" fill="{INK}"/><ellipse cx="11" cy="{hy}" rx="4.5" ry="6.5" fill="{INK}"/>'
                     f'<circle cx="-9.5" cy="{hy-2.5}" r="1.6" fill="#fff"/><circle cx="12.5" cy="{hy-2.5}" r="1.6" fill="#fff"/>')
        if expr == "worried":
            e.append(f'<path d="M-20,{hy-14} L-4,{hy-10}" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>'
                     f'<path d="M20,{hy-14} L4,{hy-10}" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>'
                     f'<path d="M-9,{hy+20} Q0,{hy+13} 9,{hy+20}" stroke="{INK}" stroke-width="4" fill="none" stroke-linecap="round"/>')
        elif expr == "serious":
            e.append(f'<path d="M-20,{hy-12} L-4,{hy-8}" stroke="{INK}" stroke-width="4.5" stroke-linecap="round"/>'
                     f'<path d="M20,{hy-12} L4,{hy-8}" stroke="{INK}" stroke-width="4.5" stroke-linecap="round"/>'
                     f'<path d="M-8,{hy+18} L8,{hy+18}" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>')
        else:
            e.append(f'<path class="t" d="M-12,{hy+12} Q0,{hy+28} 12,{hy+12} Z" fill="#C8414B"/>')
    elif expr == "shock":
        e.append(f'<circle cx="-12" cy="{hy-2}" r="8" fill="#fff" class="t"/><circle cx="12" cy="{hy-2}" r="8" fill="#fff" class="t"/>'
                 f'<circle cx="-12" cy="{hy-2}" r="2.6" fill="{INK}"/><circle cx="12" cy="{hy-2}" r="2.6" fill="{INK}"/>'
                 f'<ellipse class="t" cx="0" cy="{hy+18}" rx="7" ry="10" fill="#7A2430"/>')
    e.append(f'<ellipse cx="-22" cy="{hy+10}" rx="7" ry="4" fill="#FF8FA0" opacity=".7"/><ellipse cx="22" cy="{hy+10}" rx="7" ry="4" fill="#FF8FA0" opacity=".7"/>')
    return "".join(e)


# ---------------------------------------------------------------- 사물

def building(x, y, w, h, col="#5A6385", win="#FFE08A", lit=0.5):
    s = shade(col)
    out = [f'<rect class="o" x="{x}" y="{y-h}" width="{w}" height="{h}" fill="{col}"/>',
           f'<rect x="{x+w*0.7:.0f}" y="{y-h+3}" width="{w*0.3-3:.0f}" height="{h-6}" fill="{s}"/>']
    k = 0
    for r in range(int(y - h + 16), int(y - 20), 30):
        for c in range(int(x + 10), int(x + w - 18), 22):
            k += 1
            on = (k * 37 % 100) / 100 < lit
            out.append(f'<rect class="t" x="{c}" y="{r}" width="12" height="16" fill="{win if on else "#3A4060"}"/>')
    return "".join(out)


def skyline(y=440, cols=("#4E5A82", "#5E6A94", "#46507A"), seed=0, lit=0.5):
    xs = [340, 410, 470, 555, 620, 700, 780, 850, 905]
    hs = [170, 230, 140, 260, 190, 280, 160, 220, 250]
    out = []
    for i, x in enumerate(xs):
        h = hs[(i + seed) % len(hs)]
        out.append(building(x, y, 62, h, cols[i % len(cols)], lit=lit))
    return "".join(out)


def car(x, y, s=1.0, body="#F2F4F8", stripe=None, lightbar=None, rot=0, face_right=True):
    sh = shade(body)
    lb = ""
    if lightbar:
        lb = (f'<circle cx="84" cy="-112" r="46" fill="{lightbar[0]}" opacity=".55" filter="url(#glow)"/>'
              f'<circle cx="126" cy="-112" r="46" fill="{lightbar[1]}" opacity=".55" filter="url(#glow)"/>'
              f'<rect class="t" x="80" y="-116" width="24" height="16" rx="4" fill="{lightbar[0]}"/>'
              f'<rect class="t" x="104" y="-116" width="24" height="16" rx="4" fill="{lightbar[1]}"/>')
    st = f'<path d="M6,-50 L234,-50 L234,-36 L6,-36 Z" fill="{stripe}"/>' if stripe else ""
    flip = "" if face_right else " scale(-1 1) translate(-240 0)"
    return f"""<g transform="translate({x} {y}) rotate({rot}) scale({s}){flip}">
{lb}
<path class="o" d="M2,-30 Q2,-62 36,-66 L66,-98 Q110,-112 162,-98 L196,-66 Q236,-62 238,-34 L238,-14 L2,-14 Z" fill="{body}"/>
<path d="M2,-30 L238,-30 L238,-14 L2,-14 Z" fill="{sh}"/>
{st}
<path class="t" d="M74,-92 L112,-100 L112,-68 L60,-68 Z" fill="#8FD3FF"/><path class="t" d="M120,-100 Q158,-100 172,-90 L188,-68 L120,-68 Z" fill="#8FD3FF"/>
<path d="M78,-90 L92,-93 L80,-70 L68,-70 Z" fill="#fff" opacity=".6"/>
<rect class="t" x="222" y="-56" width="14" height="10" rx="3" fill="#FFF3B0"/>
<circle class="o" cx="58" cy="-12" r="24" fill="#2A2228"/><circle cx="58" cy="-12" r="10" fill="#C9D2E2"/>
<circle class="o" cx="184" cy="-12" r="24" fill="#2A2228"/><circle cx="184" cy="-12" r="10" fill="#C9D2E2"/>
</g>"""


def flame(x, y, s=1.0):
    return (f'<g transform="translate({x} {y}) scale({s})">'
            f'<path class="o" d="M0,0 C-60,-30 -50,-100 -18,-150 C-14,-112 4,-104 10,-136 C46,-96 70,-36 0,0 Z" fill="#FF5A1F"/>'
            f'<path d="M0,-6 C-34,-24 -26,-70 -8,-100 C-4,-76 8,-70 12,-88 C32,-60 40,-26 0,-6 Z" fill="#FFB02E"/>'
            f'<path d="M0,-10 C-14,-18 -10,-38 -2,-52 C2,-40 8,-38 9,-46 C18,-32 16,-16 0,-10 Z" fill="#FFF4A8"/></g>')


def smoke(x, y, s=1.0, col="#5B5F70"):
    return (f'<g transform="translate({x} {y}) scale({s})" opacity=".95">'
            f'<path class="o" d="M0,0 Q-40,-10 -30,-50 Q-60,-80 -20,-110 Q0,-150 50,-130 Q90,-160 120,-120 Q160,-110 140,-70 Q160,-30 110,-20 Q80,10 40,-6 Q20,10 0,0 Z" fill="{col}"/>'
            f'<path d="M-6,-60 Q10,-100 50,-104" stroke="#ffffff" stroke-opacity=".25" stroke-width="10" fill="none" stroke-linecap="round"/></g>')


def tape(y1=488, y2=468, x0=330):
    stripes = "".join(f'<path d="M{x},-12 L{x+14},-12 L{x-2},12 L{x-16},12 Z" fill="{INK}"/>' for x in range(10, 660, 36))
    ang = math.degrees(math.atan2(y2 - y1, 640))
    return f'<g transform="translate({x0} {y1}) rotate({ang:.1f})"><rect class="t" x="0" y="-12" width="650" height="24" fill="#FFD21F"/>{stripes}</g>'


def cone(x, y, s=1.0):
    return (f'<g transform="translate({x} {y}) scale({s})"><path class="o" d="M-24,0 L-6,-62 L6,-62 L24,0 Z" fill="#FF7A1A"/>'
            f'<path d="M-16,-24 L16,-24 L13,-36 L-13,-36 Z" fill="#fff"/><rect class="t" x="-32" y="-6" width="64" height="10" rx="3" fill="#E65A10"/></g>')


def coin(x, y, r=36):
    return (f'<g transform="translate({x} {y})"><ellipse class="o" rx="{r}" ry="{r*.34:.0f}" cy="12" fill="#C98E12"/>'
            f'<rect x="{-r}" y="0" width="{2*r}" height="12" fill="#C98E12"/>'
            f'<ellipse class="o" rx="{r}" ry="{r*.34:.0f}" fill="#FFD23F"/><ellipse rx="{r*.62:.0f}" ry="{r*.2:.0f}" fill="none" stroke="#E0A800" stroke-width="4"/></g>')


def bill(x, y, rot=0, s=1.0):
    return (f'<g transform="translate({x} {y}) rotate({rot}) scale({s})"><rect class="o" x="-80" y="-40" width="160" height="80" rx="8" fill="#7DCB7A"/>'
            f'<rect x="-66" y="-28" width="132" height="56" rx="4" fill="none" stroke="#3E8A45" stroke-width="4"/>'
            f'<circle class="t" r="18" fill="#A9E3A2"/></g>')


# ---------------------------------------------------------------- 장면

def s_police():
    return frame(ground(440, "#2E3350") + skyline(seed=1, lit=.3)
                 + car(520, 470, 1.35, "#F2F4F8", "#2F5BD8", ("#2F6BFF", "#FF2E3E"))
                 + tape(500, 478) + person(870, 470, .95, "#1F3466", "#15203A", hat="police", expr="serious", pose="point")
                 + spark(560, 170, 22) + spark(860, 130, 16),
                 "#1D2C5A", "#26397A", focus=(680, 330))


def s_fire():
    b = (building(600, 440, 230, 250, "#6B4E5A", "#FF9A3A", lit=.85)
         + flame(650, 250, 1.2) + flame(745, 220, 1.5) + flame(815, 260, 1.0)
         + smoke(640, 110, 1.1) + smoke(780, 90, .9, "#4A4D5C"))
    return frame(ground(440, "#3A2A30") + b
                 + person(450, 470, .9, "#2B2B33", "#2B2B33", hat="fire", back=True, pose="point")
                 + person(540, 478, .85, "#2B2B33", "#2B2B33", hat="fire", back=True)
                 + tape(500, 488) + spark(900, 330, 18, "#FFD36B"),
                 "#7A2A1A", "#A33A1E", focus=(740, 250))


def s_ambulance():
    amb = ('<g transform="translate(470 470) scale(1.25)">'
           '<circle cx="90" cy="-170" r="60" fill="#FF2E3E" opacity=".55" filter="url(#glow)"/>'
           '<rect class="t" x="70" y="-176" width="44" height="16" rx="4" fill="#FF2E3E"/>'
           '<path class="o" d="M0,-160 L240,-160 L240,-110 L300,-110 Q326,-100 330,-60 L330,-14 L0,-14 Z" fill="#F7F8FB"/>'
           '<path d="M0,-40 L330,-40 L330,-14 L0,-14 Z" fill="#D5DAE4"/>'
           '<rect x="0" y="-78" width="330" height="16" fill="#FF7A1A"/>'
           '<path class="t" d="M252,-104 L296,-104 Q314,-96 318,-72 L252,-72 Z" fill="#8FD3FF"/>'
           '<rect x="84" y="-148" width="22" height="62" fill="#E3262B"/><rect x="64" y="-128" width="62" height="22" fill="#E3262B"/>'
           '<circle class="o" cx="70" cy="-12" r="26" fill="#2A2228"/><circle cx="70" cy="-12" r="10" fill="#C9D2E2"/>'
           '<circle class="o" cx="262" cy="-12" r="26" fill="#2A2228"/><circle cx="262" cy="-12" r="10" fill="#C9D2E2"/></g>')
    return frame(ground(440, "#2E3350") + skyline(seed=4, lit=.4) + amb + motion(460, 380, 4, 90),
                 "#5A1E2E", "#7A2638", focus=(700, 300))


def s_accident():
    return frame(ground(440, "#33374D") + skyline(seed=2, lit=.35)
                 + car(360, 480, 1.05, "#BFC8DA", rot=-10)
                 + car(840, 470, 1.05, "#E5533F", rot=12, face_right=False)
                 + pow_burst(640, 380, 80) + cone(330, 500, .9) + cone(910, 500, .9)
                 + sweat(700, 300, 1.2) + spark(560, 300, 18),
                 "#3A2A5A", "#4C3878", focus=(640, 380))


def s_court():
    hall = ('<g>' + f'<path class="o" d="M400,170 L660,80 L920,170 Z" fill="#E8DCC0"/><rect class="o" x="410" y="170" width="500" height="30" fill="#D9CBAA"/>'
            + "".join(f'<rect class="o" x="{x}" y="200" width="36" height="210" fill="#EFE5CE"/><rect x="{x+24}" y="203" width="9" height="204" fill="#CDBE9C"/>' for x in range(434, 880, 72))
            + '<rect class="o" x="396" y="410" width="528" height="30" fill="#D9CBAA"/></g>')
    gavel = ('<g transform="translate(700 330) rotate(-30)">'
             '<rect class="o" x="-14" y="6" width="28" height="170" rx="10" fill="#8A5A2E"/>'
             '<rect class="o" x="-100" y="-34" width="200" height="64" rx="16" fill="#A86A34"/>'
             '<rect class="o" x="-112" y="-40" width="26" height="76" rx="8" fill="#E0B25A"/><rect class="o" x="86" y="-40" width="26" height="76" rx="8" fill="#E0B25A"/>'
             '<path d="M-80,-24 L70,-24" stroke="#fff" stroke-opacity=".35" stroke-width="8" stroke-linecap="round"/></g>')
    return frame(ground(440, "#3A3148") + hall + '<rect class="o" x="580" y="430" width="240" height="34" rx="10" fill="#7A4A22"/>'
                 + gavel + motion(560, 230, 3, 60, "#FFE9A8") + spark(820, 200, 22),
                 "#3A2E1A", "#5A4520", focus=(680, 300))


def s_handcuffs():
    cuffs = ('<g transform="translate(680 300) rotate(-8)">'
             '<circle r="96" cx="-130" fill="none" stroke="' + INK + '" stroke-width="40"/><circle r="96" cx="-130" fill="none" stroke="#D5DCE8" stroke-width="28"/>'
             '<circle r="96" cx="130" fill="none" stroke="' + INK + '" stroke-width="40"/><circle r="96" cx="130" fill="none" stroke="#D5DCE8" stroke-width="28"/>'
             '<path d="M-200,-60 Q-150,-100 -90,-90" stroke="#fff" stroke-width="8" fill="none" stroke-linecap="round"/>'
             '<path d="M60,-60 Q110,-100 170,-90" stroke="#fff" stroke-width="8" fill="none" stroke-linecap="round"/>'
             + "".join(f'<ellipse class="t" cx="{x}" cy="0" rx="16" ry="11" fill="none" stroke-width="8"/>' for x in (-26, 0, 26))
             + '<rect class="o" x="-62" y="-30" width="34" height="60" rx="8" fill="#AEB8CA"/><rect class="o" x="28" y="-30" width="34" height="60" rx="8" fill="#AEB8CA"/></g>')
    return frame(cuffs + spark(500, 160, 24) + spark(860, 420, 20) + spark(880, 170, 14),
                 "#16224A", "#1F3070", focus=(680, 300))


def s_investigation():
    mag = ('<g transform="translate(760 270) rotate(-25)">'
           '<rect class="o" x="70" y="-16" width="150" height="32" rx="14" fill="#5A3A22"/>'
           '<circle r="92" fill="#BFE6FF" fill-opacity=".45" class="o"/><circle r="92" fill="none" stroke="#C9D2E2" stroke-width="14"/>'
           '<path d="M-50,-40 Q-30,-70 10,-72" stroke="#fff" stroke-width="10" fill="none" stroke-linecap="round"/></g>')
    markers = "".join(f'<g transform="translate({x} 486)"><path class="o" d="M-26,0 L0,-56 L26,0 Z" fill="#FFD21F"/><circle cy="-22" r="8" fill="{INK}"/></g>' for x in (560, 680))
    foot = "".join(f'<ellipse cx="{x}" cy="{y}" rx="12" ry="20" fill="#1E2133" transform="rotate(-20 {x} {y})"/>' for x, y in [(600, 510), (640, 494), (720, 514)])
    return frame(ground(440, "#2E3350") + skyline(seed=6, lit=.25) + tape(470, 470) + markers + foot + mag
                 + person(440, 486, .9, "#4A5068", "#2A2F45", back=True, hat="police"),
                 "#14304A", "#1C4466", focus=(740, 290))


def s_scam():
    phone = ('<g transform="translate(600 70) rotate(8)">'
             '<rect class="o" width="210" height="390" rx="34" fill="#2A2F45"/><rect x="16" y="46" width="178" height="300" rx="12" fill="#14324F"/>'
             '<path class="o" d="M105,100 L170,220 L40,220 Z" fill="#FF3B4A"/><rect x="98" y="132" width="14" height="50" rx="5" fill="#fff"/><circle cx="105" cy="200" r="8" fill="#fff"/>'
             '<rect x="44" y="250" width="122" height="16" rx="8" fill="#3C5A80"/><rect x="44" y="280" width="90" height="16" rx="8" fill="#3C5A80"/>'
             '<rect x="80" y="18" width="50" height="10" rx="5" fill="#15151C"/></g>')
    return frame(phone + "".join(f'<path d="M{x},{y} q14,-18 0,-36" stroke="#FFD36B" stroke-width="7" fill="none" stroke-linecap="round"/>' for x, y in [(840, 200), (862, 214), (550, 260)])
                 + pow_burst(870, 120, 46, "#FFE14D", "#FF3B4A")
                 + person(440, 500, .8, "#7A5AA8", "#2A2F45", expr="shock", pose="cheeks", long_hair=True) + sweat(480, 300),
                 "#4A1838", "#6A2050", focus=(700, 260))


def s_snow():
    flakes = "".join(f'<circle cx="{330 + (i*97) % 630}" cy="{(i*53) % 420}" r="{3 + i % 4}" fill="#fff" class="t" stroke-width="2"/>' for i in range(45))
    return frame(skyline(seed=3, cols=("#7A88B0", "#8C99BE", "#6E7BA4"), lit=.4)
                 + '<rect y="430" width="960" height="110" fill="#EAF2FB"/><path class="o" d="M0,430 Q240,416 480,432 T960,428 L960,446 L0,446 Z" fill="#FFFFFF"/>'
                 + person(560, 500, .85, "#3B6FD8", expr="worried", pose="umbrella", prop=("umbrella", "#E3262B"))
                 + person(760, 505, .85, "#EE7A12", expr="shock", pose="umbrella", prop=("umbrella", "#2F6BFF"), long_hair=True)
                 + sweat(800, 300) + flakes,
                 "#5A6E9A", "#6A80B0", focus=(660, 260), dots=False)


def s_rain():
    drops = "".join(f'<line x1="{330 + (i*71) % 630}" y1="{(i*37) % 430}" x2="{318 + (i*71) % 630}" y2="{(i*37) % 430 + 30}" stroke="#BFE3FF" stroke-width="4" stroke-linecap="round"/>' for i in range(70))
    return frame(skyline(seed=7, cols=("#3E4A70", "#4A5680", "#36426A"), lit=.35) + ground(440, "#2A3A5A")
                 + "".join(f'<ellipse cx="{x}" cy="{y}" rx="52" ry="8" fill="#8FC8FF" opacity=".5"/>' for x, y in [(520, 480), (720, 505), (880, 470)])
                 + person(600, 500, .85, "#22401F", expr="worried", pose="umbrella", prop=("umbrella", "#F8C51C"))
                 + person(800, 505, .85, "#8A5A2E", expr="smile", pose="umbrella", prop=("umbrella", "#2F9E6A"), long_hair=True) + drops,
                 "#1E2C4A", "#26385E", focus=(680, 260), dots=False)


def s_quake():
    bs = "".join(f'<g transform="rotate({r} {x+40} 440)">{building(x, 440, 80, h, c, lit=.4)}</g>'
                 for x, h, r, c in [(400, 210, -7, "#6A6F8C"), (500, 260, 5, "#7A6A8C"), (610, 190, -4, "#5E7290"), (700, 280, 8, "#6A6F8C"), (810, 220, -6, "#7A6A8C")])
    crack = '<path class="o" d="M330,450 L430,462 L470,444 L540,470 L600,446 L690,480 L760,450 L850,476 L960,452 L960,470 L330,470 Z" fill="#15151C"/>'
    return frame(ground(440, "#4A3A30") + bs + crack + motion(380, 200, 3, 50) + motion(940, 260, 3, 50)
                 + pow_burst(560, 120, 40) + pow_burst(860, 140, 32),
                 "#5A3A1A", "#7A5020", focus=(660, 300))


def s_assembly():
    dome = ('<path class="o" d="M450,250 Q660,90 870,250 Z" fill="#4FA071"/><path d="M700,140 Q820,170 860,248 L760,248 Q750,180 700,140 Z" fill="#3E8A5A"/>'
            '<rect class="o" x="430" y="250" width="460" height="28" fill="#E8E2D2"/>'
            + "".join(f'<rect class="o" x="{x}" y="278" width="28" height="134" fill="#F3EEE2"/><rect x="{x+18}" y="281" width="7" height="128" fill="#D6CFBE"/>' for x in range(448, 880, 48))
            + '<rect class="o" x="410" y="412" width="500" height="28" fill="#E8E2D2"/>')
    return frame(ground(440, "#2F4A3A") + dome + spark(470, 140, 22) + spark(880, 120, 18),
                 "#1E3A5A", "#26507A", focus=(660, 240))


def s_protest():
    crowd = []
    for i, x in enumerate(range(350, 980, 70)):
        y = 520 + (i % 2) * 14
        crowd.append(person(x, y, .7 + (i % 3) * .05, ["#3B6FD8", "#8A5A2E", "#22401F", "#7A5AA8"][i % 4], back=True,
                            pose="cheer" if i % 3 == 0 else "down", long_hair=i % 2 == 0))
        crowd.append(f'<circle cx="{x + 46}" cy="{y - 150}" r="16" fill="#FFD36B" filter="url(#glow)"/><rect class="t" x="{x+40}" y="{y-150}" width="12" height="26" fill="#fff"/>'
                     f'<path class="t" d="M{x+46},{y-170} q8,10 0,18 q-8,-8 0,-18 Z" fill="#FFB02E"/>')
    return frame(skyline(seed=3, lit=.3) + "".join(crowd), "#3A2A1A", "#5A3E1E", focus=(660, 300))


def s_money():
    stacks = "".join(coin(x, 440 - k * 14) for x, n in [(560, 4), (650, 6), (740, 8), (830, 5)] for k in range(n))
    return frame(ground(440, "#2E3350") + bill(700, 170, -14, 1.2) + bill(560, 240, 12, .9) + stacks
                 + person(440, 490, .85, "#EE7A12", expr="happy", pose="cheer") + spark(620, 120, 22) + spark(880, 200, 26) + spark(780, 330, 14),
                 "#3A3A12", "#5A5418", focus=(700, 300))


def chart(up=True):
    pts = [(380, 380), (450, 350), (520, 365), (590, 300), (660, 315), (730, 250), (800, 262), (880, 180)]
    if not up:
        pts = [(x, 560 - y) for x, y in pts]
    col = "#3DE07A" if up else "#FF3B4A"
    p = " ".join(f"{x},{y}" for x, y in pts)
    (px, py), (ax, ay) = pts[-2], pts[-1]
    ang = math.degrees(math.atan2(ay - py, ax - px))
    bars = "".join(f'<rect class="t" x="{x-16}" y="{y+20}" width="32" height="{440-y-20}" fill="{col}" opacity=".55"/>' for x, y in pts[:-1])
    return (bars + f'<polyline points="{p}" fill="none" stroke="{INK}" stroke-width="26" stroke-linejoin="round" stroke-linecap="round"/>'
            f'<polyline points="{p}" fill="none" stroke="{col}" stroke-width="14" stroke-linejoin="round" stroke-linecap="round"/>'
            f'<g transform="translate({ax} {ay}) rotate({ang:.0f})"><path class="o" d="M30,0 L-24,-34 L-24,34 Z" fill="{col}"/></g>')


def s_stock_up():
    return frame(ground(440, "#22303A") + chart(True) + person(440, 490, .85, "#3B6FD8", expr="happy", pose="cheer") + spark(880, 120, 26) + spark(760, 200, 16),
                 "#123A2A", "#1A5038", focus=(700, 280))


def s_stock_down():
    return frame(ground(440, "#30222A") + chart(False) + person(440, 490, .85, "#5A6385", expr="shock", pose="cheeks") + sweat(480, 290) + sweat(400, 280, .8),
                 "#4A1420", "#6A1C2C", focus=(700, 300))


def s_chip():
    pins = "".join(f'<rect class="t" x="{-138 + i*28}" y="-170" width="14" height="44" fill="#E0B25A"/><rect class="t" x="{-138 + i*28}" y="126" width="14" height="44" fill="#E0B25A"/>' for i in range(10))
    chip = (f'<g transform="translate(690 290) rotate(-6)">{pins}'
            '<rect class="o" x="-150" y="-130" width="300" height="260" rx="20" fill="#2A3150"/>'
            '<rect class="o" x="-90" y="-76" width="180" height="152" rx="12" fill="#4D7BFF"/>'
            '<path d="M-70,-56 L30,-56" stroke="#fff" stroke-opacity=".5" stroke-width="10" stroke-linecap="round"/>'
            '<circle cx="-118" cy="-98" r="8" fill="#9AA6C8"/></g>')
    circuit = "".join(f'<path d="M{x},{y} h{dx} v{dy}" stroke="#7FD3FF" stroke-width="5" fill="none" opacity=".7"/><circle cx="{x+dx}" cy="{y+dy}" r="7" fill="#7FD3FF"/>'
                      for x, y, dx, dy in [(380, 150, 80, 40), (380, 420, 120, -40), (900, 120, -40, 60), (900, 460, -60, -30)])
    return frame(circuit + chip + spark(860, 130, 24) + spark(520, 140, 16), "#10204A", "#162C66", focus=(690, 290))


def s_globe():
    g = ('<g transform="translate(690 280)"><circle class="o" r="180" fill="#3E7BD8"/>'
         '<path class="o" d="M-130,-70 Q-70,-120 -6,-92 Q40,-50 -12,-4 Q-80,20 -130,-70 Z M30,30 Q100,0 140,56 Q110,130 44,120 Q10,86 30,30 Z M64,-140 Q120,-120 128,-66 Q86,-76 64,-140 Z" fill="#5BC27A"/>'
         '<path d="M-150,-30 Q-140,-120 -60,-160" stroke="#fff" stroke-opacity=".45" stroke-width="14" fill="none" stroke-linecap="round"/></g>')
    plane = ('<g transform="translate(860 110) rotate(20) scale(.7)"><path class="o" d="M-60,0 Q-60,-12 -44,-12 L50,-8 Q70,-4 74,0 Q70,4 50,8 L-44,12 Q-60,12 -60,0 Z" fill="#fff"/>'
             '<path class="t" d="M-6,-8 L-40,-56 L-24,-56 L24,-8 Z M-6,8 L-40,56 L-24,56 L24,8 Z" fill="#DCE3EE"/></g>')
    return frame(g + '<path d="M430,140 Q660,0 850,100" stroke="#FFE08A" stroke-width="6" fill="none" stroke-dasharray="14 12"/>' + plane + spark(470, 420, 20),
                 "#12305A", "#1A4078", focus=(690, 280))


def s_airplane():
    plane = ('<g transform="translate(680 240) rotate(-14) scale(1.1)">'
             '<path class="o" d="M-40,-16 L-150,-150 L-100,-150 L60,-16 Z" fill="#DCE3EE"/>'
             '<path class="o" d="M-200,0 Q-200,-26 -168,-26 L180,-16 Q226,-10 236,0 Q226,10 180,16 L-168,26 Q-200,26 -200,0 Z" fill="#FFFFFF"/>'
             '<path d="M-190,10 L200,10 Q220,6 232,2 Q226,14 180,16 L-168,26 Q-196,24 -190,10 Z" fill="#C9D2E2"/>'
             '<path class="o" d="M-40,16 L-150,150 L-100,150 L60,16 Z" fill="#DCE3EE"/>'
             '<path class="o" d="M-168,-20 L-200,-90 L-170,-90 L-130,-20 Z" fill="#2F6BFF"/>'
             + "".join(f'<circle cx="{x}" cy="-4" r="6" fill="#4A7FBF" class="t" stroke-width="2"/>' for x in range(-140, 170, 26))
             + '<path d="M196,-12 Q214,-8 222,-2 L196,-2 Z" fill="#4A7FBF"/></g>')
    clouds = "".join(f'<path class="o" transform="translate({x} {y}) scale({s})" d="M0,0 Q-10,-30 20,-34 Q30,-60 64,-48 Q90,-62 104,-34 Q130,-30 124,0 Z" fill="#fff"/>'
                     for x, y, s in [(420, 420, 1.3), (760, 470, 1.6), (860, 140, .9)])
    return frame(clouds + plane + motion(440, 230, 4, 100), "#2A6AB0", "#3A80C8", focus=(680, 260), dots=False)


SCENES = {
    # 사건·사고
    "police": s_police, "fire": s_fire, "ambulance": s_ambulance, "accident": s_accident,
    "court": s_court, "handcuffs": s_handcuffs, "investigation": s_investigation, "scam": s_scam,
    # 날씨·재난
    "snow": s_snow, "rain": s_rain, "quake": s_quake,
    # 정치·경제·국제
    "assembly": s_assembly, "protest": s_protest, "money": s_money, "stock_up": s_stock_up,
    "stock_down": s_stock_down, "chip": s_chip, "globe": s_globe, "airplane": s_airplane,
}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in SCENES.items():
        (OUT / f"{name}.svg").write_text(fn(), encoding="utf-8")
    print(f"{len(SCENES)}개 -> {OUT.relative_to(ROOT)}: {', '.join(SCENES)}")


if __name__ == "__main__":
    main()
