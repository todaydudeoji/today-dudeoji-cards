"""브리핑 카드용 장면 그림(SVG) 묶음을 만든다. 돈 드는 이미지 AI 없이 매일 자동으로 쓰기 위한 그림.

  python scenes_svg.py        -> assets/scenes_svg/<이름>.svg 를 다시 만든다

원고에서는 항목에 "scene": "fire" 처럼 이름만 적는다(브리핑 테마). 이름 목록은 SCENES 의 키.
그림은 960x540, 오른쪽 2/3 에 장면, 왼쪽은 남색으로 비워 둔다(글씨 자리).
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "assets" / "scenes_svg"

NAVY = "#0D1629"


def svg(body, sky=("#1B2A4A", "#0D1629"), glow=None, ground="#0A1222"):
    """공통 틀: 하늘 그라데이션 + 빛 번짐 + 바닥 + 왼쪽 남색 페이드"""
    g = ""
    if glow:
        x, y, r, col = glow
        g = f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#glow)"/>'
        glowdef = (f'<radialGradient id="glow"><stop offset="0" stop-color="{col}" stop-opacity=".75"/>'
                   f'<stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>')
    else:
        glowdef = ""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 540">
<defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{sky[0]}"/><stop offset="1" stop-color="{sky[1]}"/></linearGradient>
<linearGradient id="fade" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{NAVY}"/><stop offset=".3" stop-color="{NAVY}" stop-opacity=".85"/><stop offset=".5" stop-color="{NAVY}" stop-opacity="0"/></linearGradient>
<linearGradient id="metal" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F4F6FA"/><stop offset="1" stop-color="#9AA6BA"/></linearGradient>
<filter id="blur"><feGaussianBlur stdDeviation="6"/></filter>
<filter id="soft"><feGaussianBlur stdDeviation="2"/></filter>
{glowdef}
</defs>
<rect width="960" height="540" fill="url(#sky)"/>
{g}
<rect y="430" width="960" height="110" fill="{ground}"/>
{body}
<rect width="960" height="540" fill="url(#fade)"/>
</svg>"""


def city(y=430, col="#142039", seed=0):
    """뒤쪽 빌딩 실루엣 + 창문 불빛"""
    xs = [330, 390, 445, 520, 585, 640, 720, 790, 860, 920]
    hs = [150, 210, 120, 240, 170, 260, 140, 200, 230, 160]
    out = []
    for i, (x, h) in enumerate(zip(xs, hs)):
        h = hs[(i + seed) % len(hs)]
        w = 58
        out.append(f'<rect x="{x}" y="{y-h}" width="{w}" height="{h}" fill="{col}"/>')
        for r in range(y - h + 14, y - 14, 26):
            for c in range(x + 8, x + w - 8, 16):
                if (r * 7 + c * 3 + i) % 5 == 0:
                    out.append(f'<rect x="{c}" y="{r}" width="7" height="10" fill="#F8C977" opacity=".75"/>')
    return "".join(out)


def tape(y1=470, y2=440, text_band=True):
    """노란 폴리스라인 (글자 대신 검은 사선 무늬)"""
    stripes = "".join(f'<rect x="{x}" y="-9" width="10" height="18" fill="#111" transform="skewX(-30)"/>' for x in range(0, 700, 34))
    return (f'<g transform="translate(320 {y1}) rotate({(y2-y1)/6:.1f})">'
            f'<rect x="0" y="-9" width="660" height="18" fill="#F7C81E"/>{stripes}</g>')


def car(x, y, body="#E8ECF3", stripe="#1F4FBF", lights=("#2F6BFF", "#FF2E2E"), scale=1.0):
    """옆모습 자동차 (경찰차·일반차 공통)"""
    lb = ""
    if lights:
        lb = (f'<rect x="78" y="-92" width="22" height="12" rx="3" fill="{lights[0]}"/>'
              f'<rect x="100" y="-92" width="22" height="12" rx="3" fill="{lights[1]}"/>'
              f'<circle cx="89" cy="-86" r="40" fill="{lights[0]}" opacity=".35" filter="url(#blur)"/>'
              f'<circle cx="111" cy="-86" r="40" fill="{lights[1]}" opacity=".35" filter="url(#blur)"/>')
    return f"""<g transform="translate({x} {y}) scale({scale})">
{lb}
<path d="M0 -30 Q4 -52 30 -56 L58 -80 Q100 -92 150 -80 L182 -56 Q214 -52 220 -30 L220 -8 L0 -8 Z" fill="{body}"/>
<path d="M66 -76 L98 -84 L98 -58 L56 -58 Z M106 -84 Q140 -86 156 -76 L174 -58 L106 -58 Z" fill="#26344F"/>
<rect x="0" y="-40" width="220" height="10" fill="{stripe}"/>
<circle cx="50" cy="-6" r="22" fill="#111"/><circle cx="50" cy="-6" r="9" fill="#888"/>
<circle cx="172" cy="-6" r="22" fill="#111"/><circle cx="172" cy="-6" r="9" fill="#888"/>
<rect x="208" y="-46" width="12" height="8" rx="2" fill="#FFE9A8"/>
</g>"""


def person(x, y, h=150, col="#0B1120", umbrella=None):
    """뒷모습 실루엣 사람"""
    s = h / 150
    u = ""
    if umbrella:
        u = f'<path d="M-50 -150 Q0 -200 50 -150 Z" fill="{umbrella}"/><rect x="-1.5" y="-152" width="3" height="40" fill="#222"/>'
    return (f'<g transform="translate({x} {y}) scale({s})">{u}'
            f'<circle cx="0" cy="-128" r="17" fill="{col}"/>'
            f'<path d="M-26 -106 Q0 -116 26 -106 L30 -40 L18 -40 L16 0 L4 0 L0 -40 L-4 0 L-16 0 L-18 -40 L-30 -40 Z" fill="{col}"/></g>')


def flame(x, y, s=1.0):
    return (f'<g transform="translate({x} {y}) scale({s})">'
            f'<path d="M0 0 C-50 -40 -30 -90 -10 -130 C-5 -100 10 -95 15 -120 C40 -80 60 -40 0 0 Z" fill="#FF6A1A"/>'
            f'<path d="M0 0 C-28 -26 -16 -62 -4 -86 C0 -66 10 -62 12 -78 C28 -50 34 -24 0 0 Z" fill="#FFB52E"/>'
            f'<path d="M0 0 C-12 -12 -8 -30 -2 -42 C2 -30 8 -30 8 -38 C16 -24 14 -10 0 0 Z" fill="#FFF1A6"/></g>')


def snowflakes(n=60, col="#FFFFFF"):
    out = []
    for i in range(n):
        x = 300 + (i * 97) % 660
        y = (i * 53) % 430
        r = 2 + (i % 3)
        out.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{col}" opacity=".8"/>')
    return "".join(out)


def rain(n=90):
    return "".join(f'<line x1="{300 + (i*71) % 660}" y1="{(i*37) % 430}" x2="{290 + (i*71) % 660}" y2="{(i*37) % 430 + 26}" '
                   f'stroke="#9CC3FF" stroke-width="2" opacity=".5"/>' for i in range(n))


def coin(x, y, r=34):
    return (f'<g transform="translate({x} {y})"><ellipse rx="{r}" ry="{r*0.32}" cy="10" fill="#9A6A0F"/>'
            f'<ellipse rx="{r}" ry="{r*0.32}" fill="#F8C51C"/><ellipse rx="{r*0.7}" ry="{r*0.22}" fill="none" stroke="#C98E12" stroke-width="3"/></g>')


def chart(up=True):
    pts = [(360, 360), (430, 330), (500, 345), (570, 290), (640, 300), (710, 240), (780, 250), (850, 180)]
    if not up:
        pts = [(x, 540 - y + 0) for x, y in pts]
        pts = [(x, y - 30) for x, y in pts]
    col = "#3DFF8B" if up else "#FF3B3B"
    path = " ".join(f"{x},{y}" for x, y in pts)
    ax, ay = pts[-1]
    px, py = pts[-2]
    import math
    ang = math.degrees(math.atan2(ay - py, ax - px))
    bars = "".join(f'<rect x="{x-12}" y="{min(y, 400)}" width="24" height="{430-min(y,400)}" fill="{col}" opacity=".18"/>' for x, y in pts)
    return (f'{bars}<polyline points="{path}" fill="none" stroke="{col}" stroke-width="16" stroke-linejoin="round" opacity=".35" filter="url(#blur)"/>'
            f'<polyline points="{path}" fill="none" stroke="{col}" stroke-width="8" stroke-linejoin="round"/>'
            f'<g transform="translate({ax} {ay}) rotate({ang:.0f})"><path d="M10 0 L-28 -22 L-28 22 Z" fill="{col}"/></g>')


SCENES = {
    # ---- 사건·사고 ----
    "police": lambda: svg(city() + tape(475, 455) + car(560, 452, lights=("#2F6BFF", "#FF2E2E"), scale=1.25)
                          + person(870, 470, 150), glow=(700, 300, 330, "#3A5BFF")),
    "fire": lambda: svg(city(seed=3) + f'<rect x="620" y="200" width="220" height="230" fill="#1A1A24"/>'
                        + "".join(f'<rect x="{x}" y="{y}" width="34" height="40" fill="#FF8A2A"/>' for x, y in [(645, 230), (705, 230), (765, 230), (645, 300), (765, 300)])
                        + flame(700, 210, 1.3) + flame(790, 205, 1.0) + flame(650, 230, .8)
                        + '<path d="M600 190 C640 100 760 120 780 40 C820 100 900 60 940 20 L960 0 L560 0 Z" fill="#2A2A33" opacity=".85"/>'
                        + person(470, 480, 150, umbrella=None) + person(540, 485, 140) + tape(482, 470),
                        sky=("#3A1E1A", "#0D1629"), glow=(720, 230, 320, "#FF6A1A")),
    "ambulance": lambda: svg(city(seed=5) +
                             '<g transform="translate(520 450) scale(1.3)"><rect x="0" y="-110" width="250" height="100" rx="10" fill="#F4F6FA"/>'
                             '<rect x="0" y="-62" width="250" height="14" fill="#FF8A1E"/>'
                             '<rect x="186" y="-104" width="58" height="40" rx="6" fill="#26344F"/>'
                             '<rect x="64" y="-104" width="16" height="46" fill="#E3262B"/><rect x="49" y="-89" width="46" height="16" fill="#E3262B"/>'
                             '<rect x="60" y="-122" width="40" height="12" rx="3" fill="#FF2E2E"/><circle cx="80" cy="-116" r="44" fill="#FF2E2E" opacity=".35" filter="url(#blur)"/>'
                             '<circle cx="50" cy="-6" r="22" fill="#111"/><circle cx="200" cy="-6" r="22" fill="#111"/></g>',
                             glow=(700, 300, 300, "#FF3B3B")),
    "accident": lambda: svg(city(seed=2) +
                            car(430, 470, body="#C9D2E2", stripe="#C9D2E2", lights=None, scale=1.1)
                            .replace('translate(430 470) scale(1.1)', 'translate(430 470) scale(1.1) rotate(-8)') +
                            car(690, 470, body="#E05A47", stripe="#E05A47", lights=None, scale=1.1)
                            .replace('translate(690 470) scale(1.1)', 'translate(690 470) scale(1.1) rotate(10)') +
                            "".join(f'<path d="M{x} 485 L{x+14} 440 L{x+28} 485 Z" fill="#FF7A1A"/><rect x="{x+6}" y="455" width="16" height="6" fill="#fff"/>' for x in (360, 900)) +
                            '<path d="M660 420 L670 395 L680 418 L695 400 L692 425 Z" fill="#FFE07A"/>',
                            glow=(670, 360, 280, "#FFB23F")),
    "court": lambda: svg('<g fill="#1C2A47"><rect x="420" y="160" width="480" height="40"/><path d="M400 160 L660 80 L920 160 Z"/>'
                         + "".join(f'<rect x="{x}" y="200" width="34" height="200"/>' for x in range(445, 880, 72)) +
                         '<rect x="410" y="400" width="500" height="30"/></g>'
                         '<g transform="translate(660 330) rotate(-28)"><rect x="-90" y="-26" width="180" height="52" rx="14" fill="#8A5A2E"/>'
                         '<rect x="-96" y="-30" width="22" height="60" rx="6" fill="#C9A15A"/><rect x="74" y="-30" width="22" height="60" rx="6" fill="#C9A15A"/>'
                         '<rect x="-12" y="20" width="24" height="150" rx="8" fill="#6B4220"/></g>'
                         '<rect x="560" y="440" width="200" height="30" rx="8" fill="#6B4220"/>',
                         glow=(660, 280, 300, "#F8C977")),
    "handcuffs": lambda: svg(city(seed=4) +
                             '<g fill="none" stroke="url(#metal)" stroke-width="22"><circle cx="560" cy="300" r="80"/><circle cx="800" cy="300" r="80"/></g>'
                             '<g fill="none" stroke="#9AA6BA" stroke-width="10">' + "".join(f'<ellipse cx="{x}" cy="300" rx="16" ry="10"/>' for x in range(648, 720, 24)) + '</g>'
                             '<rect x="610" y="270" width="40" height="60" rx="6" fill="url(#metal)"/><rect x="710" y="270" width="40" height="60" rx="6" fill="url(#metal)"/>',
                             glow=(680, 300, 300, "#3A5BFF")),
    "investigation": lambda: svg(city(seed=6) + tape(470, 470) +
                                 "".join(f'<g transform="translate({x} 470)"><path d="M-22 0 L0 -50 L22 0 Z" fill="#F7C81E"/><circle cy="-22" r="7" fill="#111"/></g>' for x in (560, 720)) +
                                 '<g transform="translate(820 300) rotate(-20)"><circle r="70" fill="#9CC3FF" opacity=".25" stroke="#D9E2F0" stroke-width="14"/>'
                                 '<rect x="58" y="-12" width="120" height="24" rx="10" fill="#3B2A1A"/></g>' + person(450, 485, 150),
                                 glow=(700, 300, 300, "#9CC3FF")),
    "scam": lambda: svg(city(seed=1) +
                        '<g transform="translate(560 90)"><rect width="200" height="360" rx="30" fill="#111827" stroke="#3B4A66" stroke-width="6"/>'
                        '<rect x="14" y="40" width="172" height="280" rx="10" fill="#1E2A44"/>'
                        '<path d="M100 90 L160 200 L40 200 Z" fill="#FF3B3B"/><rect x="94" y="120" width="12" height="44" rx="4" fill="#fff"/><circle cx="100" cy="180" r="7" fill="#fff"/>'
                        '<rect x="40" y="230" width="120" height="14" rx="6" fill="#3B4A66"/><rect x="40" y="256" width="90" height="14" rx="6" fill="#3B4A66"/></g>'
                        '<path d="M790 160 L860 120 L850 200 Z" fill="#FF3B3B" opacity=".8"/><path d="M800 260 L880 250 L830 320 Z" fill="#FFB23F" opacity=".7"/>',
                        glow=(660, 270, 300, "#FF3B3B")),
    # ---- 날씨·재난 ----
    "snow": lambda: svg(city(seed=2) + snowflakes() + person(600, 480, 150, umbrella="#2F6BFF") + person(720, 485, 140, umbrella="#E3262B")
                        + person(820, 480, 150, umbrella="#F8C51C") + '<rect y="430" width="960" height="14" fill="#E6EEF8" opacity=".9"/>',
                        sky=("#2A3B5C", "#0D1629"), ground="#2A3550"),
    "rain": lambda: svg(city(seed=7) + rain() + person(620, 480, 150, umbrella="#22401F") + person(760, 485, 145, umbrella="#EE7A12")
                        + '<rect y="430" width="960" height="110" fill="#1A2A44"/>' + "".join(f'<ellipse cx="{x}" cy="{y}" rx="40" ry="6" fill="#9CC3FF" opacity=".25"/>' for x, y in [(500, 470), (700, 500), (860, 460)]),
                        sky=("#1F2C44", "#0D1629"), ground="#1A2A44"),
    "quake": lambda: svg('<g fill="#1C2A47">' + "".join(f'<rect x="{x}" y="{y}" width="60" height="{430-y}" transform="rotate({r} {x+30} 430)"/>' for x, y, r in [(420, 230, -6), (500, 180, 4), (600, 260, -3), (680, 150, 7), (780, 210, -5), (860, 260, 3)]) + '</g>'
                         '<path d="M330 440 L420 452 L470 436 L540 460 L600 438 L680 466 L760 440 L840 462 L960 444" stroke="#FFB23F" stroke-width="8" fill="none"/>'
                         '<path d="M560 450 L585 500 L570 540" stroke="#FFB23F" stroke-width="6" fill="none"/>',
                         glow=(680, 330, 300, "#FFB23F")),
    # ---- 정치·경제·국제 ----
    "assembly": lambda: svg('<g fill="#1C2A47"><path d="M450 250 Q660 110 870 250 Z" fill="#2A5A3A"/><rect x="430" y="250" width="460" height="26"/>'
                            + "".join(f'<rect x="{x}" y="276" width="26" height="130"/>' for x in range(450, 880, 46)) + '<rect x="410" y="406" width="500" height="26"/></g>',
                            glow=(660, 240, 300, "#F8C977")),
    "protest": lambda: svg(city(seed=3) + "".join(person(x, 490 + (i % 3) * 8, 130 + (i % 4) * 8) + f'<circle cx="{x+20}" cy="{380 + (i%3)*8}" r="14" fill="#FFD36B" opacity=".9" filter="url(#soft)"/>'
                                                  for i, x in enumerate(range(380, 960, 52))),
                           glow=(680, 380, 320, "#FFB23F")),
    "money": lambda: svg(city(seed=1) + "".join(coin(x, y) for x, y in [(560, 420), (560, 404), (560, 388), (560, 372), (640, 420), (640, 404), (640, 388),
                                                                         (720, 420), (720, 404), (720, 388), (720, 372), (720, 356), (720, 340), (800, 420), (800, 404)])
                         + '<rect x="600" y="180" width="200" height="100" rx="8" fill="#5AA469" transform="rotate(-12 700 230)"/>'
                         + '<circle cx="700" cy="230" r="30" fill="#3E7D4C" transform="rotate(-12 700 230)"/>',
                         glow=(680, 330, 300, "#F8C51C")),
    "stock_up": lambda: svg(city(seed=4) + chart(True), glow=(700, 260, 300, "#3DFF8B")),
    "stock_down": lambda: svg(city(seed=4) + chart(False), glow=(700, 320, 300, "#FF3B3B")),
    "chip": lambda: svg(city(seed=6) + '<g transform="translate(660 300)">'
                        + "".join(f'<rect x="{-130 + i*26}" y="-150" width="10" height="40" fill="#C9A15A"/><rect x="{-130 + i*26}" y="110" width="10" height="40" fill="#C9A15A"/>' for i in range(11))
                        + '<rect x="-130" y="-120" width="260" height="240" rx="18" fill="#1A2238" stroke="#5B7BFF" stroke-width="6"/>'
                        + '<rect x="-80" y="-70" width="160" height="140" rx="10" fill="#3B5BFF"/><rect x="-80" y="-70" width="160" height="140" rx="10" fill="#7FA0FF" opacity=".5" filter="url(#blur)"/></g>',
                        glow=(660, 300, 320, "#3B5BFF")),
    "globe": lambda: svg('<g transform="translate(680 270)"><circle r="170" fill="#1E3A6E"/>'
                         '<path d="M-120 -60 Q-60 -110 0 -80 Q40 -40 -10 0 Q-70 20 -120 -60 Z M30 30 Q90 0 130 50 Q100 120 40 110 Q10 80 30 30 Z M60 -130 Q110 -110 120 -60 Q80 -70 60 -130 Z" fill="#3E8A5A"/>'
                         '<g fill="none" stroke="#9CC3FF" stroke-opacity=".35" stroke-width="3"><ellipse rx="170" ry="60"/><ellipse rx="70" ry="170"/><line x1="-170" x2="170"/></g></g>'
                         '<path d="M420 120 Q680 -20 930 160" stroke="#F8C977" stroke-width="4" fill="none" stroke-dasharray="10 10"/><path d="M930 160 l-24 -4 l10 -18 z" fill="#F8C977"/>',
                         glow=(680, 270, 330, "#5B8BFF")),
    "airplane": lambda: svg(city(seed=5) + '<g transform="translate(680 220) rotate(-14)"><path d="M-200 0 Q-200 -22 -170 -22 L180 -14 Q220 -8 230 0 Q220 8 180 14 L-170 22 Q-200 22 -200 0 Z" fill="url(#metal)"/>'
                            '<path d="M-20 -14 L-110 -140 L-70 -140 L60 -14 Z M-20 14 L-110 140 L-70 140 L60 14 Z M-170 -18 L-200 -80 L-176 -80 L-140 -18 Z" fill="#C7D0DE"/>'
                            + "".join(f'<circle cx="{x}" cy="-4" r="5" fill="#26344F"/>' for x in range(-150, 170, 22)) + '</g>',
                            sky=("#2B4A7A", "#0D1629"), glow=(700, 200, 300, "#F8C977")),
}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in SCENES.items():
        (OUT / f"{name}.svg").write_text(fn(), encoding="utf-8")
    print(f"{len(SCENES)}개 -> {OUT.relative_to(ROOT)}: {', '.join(SCENES)}")


if __name__ == "__main__":
    main()
