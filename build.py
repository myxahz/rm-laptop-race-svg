# -*- coding: utf-8 -*-
"""Builds the RoboMaster infantry robot vs laptop looping SVG race animation."""
import json, math, random, os

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1600, 900
DUR = 12.0
FONT = "'Segoe UI', 'Arial Black', Impact, 'Microsoft YaHei', 'PingFang SC', sans-serif"
MONO = "'Consolas', 'Courier New', monospace"

motion = json.load(open(os.path.join(HERE, "motion.json"), encoding="utf-8"))
KT_MOTION = motion["kt"]

def _xy(vals):
    return ";".join(f"{v} 0" for v in vals.split(";"))

MOTION_R = _xy(motion["vr"])
MOTION_L = _xy(motion["vl"])

# ----------------------------------------------------------------------------
# helpers
# ----------------------------------------------------------------------------

def twinkle_stars():
    rnd = random.Random(7)
    out = []
    n = 58
    for i in range(n):
        x = rnd.uniform(8, 1592)
        y = rnd.uniform(10, 262)
        if 470 < x < 1130 and y < 148:
            continue
        if 690 < x < 910 and 180 < y < 300 and rnd.random() < 0.75:
            continue
        r = rnd.choice([0.9, 1.1, 1.4, 1.8, 2.2, 2.8])
        col = rnd.choice(["#ffffff", "#b9e8ff", "#ffe4f4", "#fff2c0"])
        op = round(rnd.uniform(0.3, 0.9), 2)
        if rnd.random() < 0.45:
            dur = round(rnd.uniform(1.8, 4.2), 2)
            out.append(
                f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{col}" opacity="{op}">'
                f'<animate attributeName="opacity" values="{op};{op * 0.2:.2f};{op}" dur="{dur}s" repeatCount="indefinite"/></circle>'
            )
        else:
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{col}" opacity="{op}"/>')
    # a few larger four-point sparkles
    for (x, y, s, col) in [(250, 120, 7, "#9fe9ff"), (1300, 82, 6, "#ffd0ea"), (1430, 170, 8, "#fff0b8"), (160, 246, 6, "#ffffff")]:
        out.append(
            f'<path d="M {x} {y - s} Q {x} {y} {x + s} {y} Q {x} {y} {x} {y + s} Q {x} {y} {x - s} {y} Q {x} {y} {x} {y - s} Z" fill="{col}" opacity="0.85">'
            f'<animate attributeName="opacity" values="0.9;0.25;0.9" dur="{rnd.uniform(2.2, 3.8):.2f}s" repeatCount="indefinite"/></path>'
        )
    return "\n".join(out)


def make_building(x, w, top, base, fill, seed, lit=True, cell_w=11, cell_h=13, win_w=5, win_h=7, density=0.42, edge="#8a62ff"):
    rnd = random.Random(seed)
    parts = [f'<rect x="{x}" y="{top}" width="{w}" height="{base - top}" fill="{fill}"/>']
    if edge:
        parts.append(f'<rect x="{x}" y="{top}" width="{w}" height="2.5" fill="{edge}" opacity="0.38"/>')
    if lit:
        cols = int((w - 8) // cell_w)
        rows = int((base - top - 12) // cell_h)
        if cols > 0 and rows > 0:
            padx = (w - (cols * cell_w - (cell_w - win_w))) / 2.0
            for r in range(rows):
                for c in range(cols):
                    if rnd.random() < density:
                        wx = x + padx + c * cell_w
                        wy = top + 9 + r * cell_h
                        col = rnd.choice(["#ffd27a", "#ffd27a", "#6ff5ff", "#ff8ec7", "#9e7bff", "#ffb36b"])
                        op = round(rnd.uniform(0.3, 0.92), 2)
                        parts.append(f'<rect x="{wx:.1f}" y="{wy:.1f}" width="{win_w}" height="{win_h}" rx="1" fill="{col}" opacity="{op}"/>')
    return "\n".join(parts)


def skyline_svg():
    rnd = random.Random(21)
    out = []
    # far skyline
    x = -12
    while x < 1612:
        w = rnd.randint(28, 78)
        center = 760 < x + w / 2 < 850
        top = rnd.randint(322, 372) + (22 if center else 0) - (18 if (x < 500 or x > 1120) else 0)
        col = rnd.choice(["#2c185c", "#311a66", "#271552"])
        out.append(f'<rect x="{x}" y="{top}" width="{w}" height="{408 - top}" fill="{col}"/>')
        if rnd.random() < 0.35:
            out.append(f'<rect x="{x + w * 0.3:.1f}" y="{top - 12}" width="{w * 0.35:.1f}" height="12" fill="{col}"/>')
            if rnd.random() < 0.5:
                out.append(f'<rect x="{x + w * 0.47:.1f}" y="{top - 30}" width="2" height="20" fill="{col}"/>')
        x += w + rnd.randint(-6, 4)
    # near towers with lit windows
    towers = [
        (18, 64, 268), (98, 46, 308), (166, 80, 292), (386, 54, 314),
        (448, 38, 332), (1114, 52, 316), (1182, 70, 286), (1280, 48, 304),
        (1408, 58, 272), (1502, 86, 298), (1568, 44, 322),
    ]
    for i, (tx, tw, ttop) in enumerate(towers):
        out.append(make_building(tx, tw, ttop, 408, "#170c38", 100 + i, density=0.4, cell_w=10, cell_h=12, win_w=4, win_h=6))
        if i in (0, 5, 8):
            # roof antenna + blinking beacon
            ax = tx + tw / 2
            out.append(f'<rect x="{ax - 1.5}" y="{ttop - 22}" width="3" height="22" fill="#170c38"/>')
            out.append(
                f'<circle cx="{ax}" cy="{ttop - 24}" r="3.5" fill="#ff4e6a"><animate attributeName="opacity" values="1;0.15;1" dur="1.6s" repeatCount="indefinite"/></circle>'
            )
    return "\n".join(out)


def crowd_patterns():
    rnd = random.Random(33)
    palette = [
        ("#ffd27a", "#b96a2c"), ("#ff7fb3", "#a33668"), ("#66e9ff", "#247c9c"),
        ("#b896ff", "#6043aa"), ("#ffa25c", "#a85324"), ("#f5f8ff", "#8697c9"),
        ("#7dffc4", "#2a9a70"), ("#ff5f7e", "#9a2740"),
    ]
    out = []
    for pid, off in (("crowdA", 0), ("crowdB", 14)):
        tilew, tileh = 96, 30
        parts = [f'<pattern id="{pid}" width="{tilew}" height="{tileh}" patternUnits="userSpaceOnUse">']
        for i in range(8):
            cx = off + 6 + i * 12
            if cx > tilew - 3:
                cx -= tilew
            head, body = palette[(i * 3 + (0 if pid == "crowdA" else 2)) % len(palette)]
            cy = 11 + rnd.uniform(-1.2, 1.2)
            parts.append(f'<path d="M {cx - 5.6:.1f} 30 Q {cx - 5.6:.1f} 18.5 {cx:.1f} 18.5 Q {cx + 5.6:.1f} 18.5 {cx + 5.6:.1f} 30 Z" fill="{body}"/>')
            parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="4" fill="{head}"/>')
            # little raised hands / light sticks for some fans
            if i % 3 == (0 if pid == "crowdA" else 1):
                parts.append(f'<rect x="{cx + 3.5:.1f}" y="{cy - 10:.1f}" width="1.8" height="8" rx="0.9" fill="#fff2a8" opacity="0.9"/>')
        parts.append("</pattern>")
        out.append("\n".join(parts))
    return "\n".join(out)


def floodlight_svg(side):
    if side == "left":
        cx, rot, sx = 108, 8, 1
    else:
        cx, rot, sx = 1492, -8, -1
    lamps = [-48, -24, 0, 24, 48]
    lamp_svg = "".join(
        f'<circle cx="{cx + dx}" cy="229" r="25" fill="url(#lampGlow)"/>'
        f'<circle cx="{cx + dx}" cy="229" r="8" fill="#fff6c8"/>'
        f'<circle cx="{cx + dx}" cy="229" r="4.5" fill="#ffffff"/>'
        for dx in lamps
    )
    mast = []
    for xx in (cx - 7, cx + 7):
        mast.append(f'<line x1="{xx}" y1="246" x2="{xx}" y2="392" stroke="#2b3c75" stroke-width="5"/>')
    for yy in range(258, 390, 22):
        mast.append(f'<line x1="{cx - 7}" y1="{yy}" x2="{cx + 7}" y2="{yy + 18}" stroke="#33488a" stroke-width="2.5"/>')
        mast.append(f'<line x1="{cx + 7}" y1="{yy}" x2="{cx - 7}" y2="{yy + 18}" stroke="#33488a" stroke-width="2.5"/>')
    return f'''
    <g id="flood-{side}">
      {''.join(mast)}
      <g transform="rotate({rot} {cx} 242)">
        <rect x="{cx - 66}" y="212" width="132" height="34" rx="9" fill="#0a1230" stroke="#4c61b5" stroke-width="2.5"/>
        <rect x="{cx - 60}" y="216" width="120" height="4" rx="2" fill="#6a82d8" opacity="0.6"/>
        {lamp_svg}
      </g>
      <rect x="{cx - 15}" y="388" width="30" height="10" rx="3" fill="#0a1230" stroke="#4c61b5" stroke-width="2"/>
    </g>'''


def stadium_svg():
    out = []
    # roof canopy
    out.append('''
    <path d="M -30 402 L -30 388 Q 370 360 800 371 Q 1230 360 1630 388 L 1630 402 Z" fill="url(#roofGrad)"/>
    <path d="M -30 388 Q 370 360 800 371 Q 1230 360 1630 388" fill="none" stroke="url(#roofEdge)" stroke-width="3.5"/>
    <path d="M -30 396 Q 370 368 800 379 Q 1230 368 1630 396" fill="none" stroke="#ff7a5c" stroke-width="1.4" opacity="0.55"/>
    ''')
    # roof panel seams and little eave lights
    for x in range(40, 1600, 64):
        y = 388 + 18 * ((x - 40) / 1560.0) ** 2 * 4 - 14 * math.sin(math.pi * (x - 40) / 1560.0) - 2
        # keep lights simple along the arc line
        out.append(f'<rect x="{x}" y="{380 - 10 * math.sin(math.pi * x / 1600):.1f}" width="18" height="3.5" rx="1.75" fill="#fff0b8" opacity="0.55"/>')
    # crowd tiers (opening)
    out.append('<rect x="-20" y="398" width="1640" height="92" fill="#120b33"/>')
    out.append('<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -1.6;0 0" dur="0.9s" repeatCount="indefinite"/><rect x="-20" y="394" width="1640" height="32" fill="url(#crowdA)"/><rect x="-34" y="394" width="1640" height="32" fill="url(#crowdA)" transform="translate(34 0)"/></g>')
    out.append('<g><animateTransform attributeName="transform" type="translate" values="0 -1.2;0 0.8;0 -1.2" dur="1.1s" repeatCount="indefinite"/><rect x="-20" y="425" width="1640" height="32" fill="url(#crowdB)"/><rect x="-46" y="425" width="1640" height="32" fill="url(#crowdB)" transform="translate(46 0)"/></g>')
    out.append('<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -1.4;0 0" dur="1.0s" repeatCount="indefinite"/><rect x="-20" y="456" width="1640" height="34" fill="url(#crowdA)"/><rect x="-26" y="456" width="1640" height="34" fill="url(#crowdA)" transform="translate(26 0)"/></g>')
    out.append('<rect x="-20" y="397" width="1640" height="94" fill="url(#standShade)"/>')
    out.append('<line x1="0" y1="427" x2="1600" y2="427" stroke="#060818" stroke-width="2.5" opacity="0.55"/>')
    out.append('<line x1="0" y1="458" x2="1600" y2="458" stroke="#060818" stroke-width="2.5" opacity="0.55"/>')
    # aisle stairways with rail posts
    for ax in (188, 566, 1032, 1402):
        out.append(f'<rect x="{ax}" y="398" width="30" height="91" fill="#0c0d2a" opacity="0.92"/>')
        for sy in range(404, 488, 12):
            out.append(f'<line x1="{ax + 3}" y1="{sy}" x2="{ax + 27}" y2="{sy}" stroke="#3a4a88" stroke-width="2" opacity="0.65"/>')
        out.append(f'<rect x="{ax + 13}" y="382" width="4" height="108" fill="#0a0f2a"/>')
        out.append(f'<circle cx="{ax + 15}" cy="382" r="4.5" fill="#65f4ff"/>')
    # glass front rail
    out.append('<rect x="-20" y="474" width="1640" height="16" fill="#0a1332" opacity="0.72"/>')
    out.append('<line x1="0" y1="474" x2="1600" y2="474" stroke="#55e9ff" stroke-width="2" opacity="0.55"/>')
    for x in range(20, 1600, 84):
        out.append(f'<line x1="{x}" y1="474" x2="{x}" y2="490" stroke="#7fe9ff" stroke-width="1.5" opacity="0.3"/>')
    # front LED ribbon wall
    out.append('<rect x="-10" y="489" width="1620" height="34" fill="#070b22"/>')
    out.append('<line x1="0" y1="490" x2="1600" y2="490" stroke="#39e7ff" stroke-width="2.5" opacity="0.65"/>')
    out.append('<line x1="0" y1="522" x2="1600" y2="522" stroke="#ff5c9e" stroke-width="2.5" opacity="0.55"/>')
    panels = [
        (20, 238, "ROBOMASTER", "#dffaff", "#35e8ff", "#0b1b44"),
        (282, 222, "SPEED DUEL", "#ffe3ef", "#ff5f9e", "#33113a"),
        (528, 196, "AI GRAND PRIX", "#fff2c6", "#ffb347", "#2d2035"),
        (748, 156, "CHASE", "#e6f4ff", "#6a8cff", "#101a48"),
        (928, 232, "ROBOMASTER", "#dffaff", "#35e8ff", "#0b1b44"),
        (1184, 184, "LAPTOP", "#dffbff", "#46e6ff", "#0c243f"),
        (1392, 184, "INFANTRY", "#ffe4d6", "#ff7a3d", "#351a25"),
    ]
    for (px, pw, label, fg, stroke, bg) in panels:
        out.append(f'<rect x="{px}" y="494" width="{pw}" height="23" rx="6" fill="{bg}" stroke="{stroke}" stroke-width="1.3" opacity="0.92"/>')
        out.append(f'<text x="{px + pw / 2:.1f}" y="511" text-anchor="middle" font-family="{FONT}" font-size="14.5" font-weight="800" font-style="italic" letter-spacing="2.4" fill="{fg}">{label}</text>')
        for dx in (8, pw - 8):
            out.append(f'<circle cx="{px + dx}" cy="505.5" r="2" fill="{stroke}"/>')
    return "\n".join(out)


def track_svg():
    out = []
    out.append('<rect x="0" y="520" width="1600" height="304" fill="url(#trackGrad)"/>')
    # faint surface reflections
    out.append('<ellipse cx="300" cy="670" rx="260" ry="118" fill="url(#startAura)"/>')
    out.append('<ellipse cx="1335" cy="670" rx="250" ry="120" fill="url(#finishAura)"/>')
    # subtle horizontal streaks / gloss on asphalt
    for y, x1, x2, col, op, w in [
        (556, 120, 680, "#7c8cff", .10, 3), (590, 880, 1510, "#ff7aa8", .09, 4),
        (600, 320, 540, "#66f4ff", .10, 2), (668, 60, 420, "#ffb36b", .08, 3),
        (740, 420, 980, "#66f4ff", .08, 3), (795, 1020, 1450, "#ff7aa8", .09, 4),
        (782, 120, 560, "#9b8cff", .07, 2),
    ]:
        out.append(f'<rect x="{x1}" y="{y}" width="{x2 - x1}" height="{w}" rx="{w / 2}" fill="{col}" opacity="{op}"/>')
    out.append('<polygon points="0,620 360,536 520,536 110,680 0,680" fill="#ffffff" opacity="0.035"/>')
    out.append('<polygon points="760,536 1010,536 1480,760 1180,760" fill="#ffffff" opacity="0.03"/>')
    # lane divider and guides
    out.append('<line x1="0" y1="712" x2="1600" y2="712" stroke="#9fe8ff" stroke-width="4" stroke-dasharray="30 26" opacity="0.42"/>')
    out.append('<line x1="0" y1="704" x2="1600" y2="704" stroke="#5f8cff" stroke-width="1.5" opacity="0.32"/>')
    out.append('<line x1="0" y1="720" x2="1600" y2="720" stroke="#ff6fa8" stroke-width="1.5" opacity="0.28"/>')
    # lane stencil text + chevrons (faded, on the track)
    out.append(f'<text x="372" y="574" font-family="{FONT}" font-size="20" font-weight="800" font-style="italic" letter-spacing="3" fill="#cfe2ff" opacity="0.16">LANE 01 // LAPTOP</text>')
    out.append(f'<text x="372" y="766" font-family="{FONT}" font-size="20" font-weight="800" font-style="italic" letter-spacing="3" fill="#cfe2ff" opacity="0.16">LANE 02 // INFANTRY</text>')
    for base_x, base_y in [(628, 618), (628, 752), (956, 618), (956, 752)]:
        for k in range(3):
            xx = base_x + k * 26
            out.append(f'<path d="M {xx} {base_y - 22} L {xx + 20} {base_y} L {xx} {base_y + 22}" fill="none" stroke="#b9d8ff" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" opacity="0.07"/>')
    # curbs (red / white)
    out.append('<rect x="0" y="520" width="1600" height="18" fill="url(#curb)"/>')
    out.append('<rect x="0" y="520" width="1600" height="18" fill="url(#curbShade)"/>')
    out.append('<rect x="0" y="807" width="1600" height="17" fill="url(#curb)"/>')
    out.append('<rect x="0" y="807" width="1600" height="17" fill="url(#curbShade)"/>')
    out.append('<line x1="0" y1="538" x2="1600" y2="538" stroke="#050817" stroke-width="4" opacity="0.75"/>')
    out.append('<line x1="0" y1="807" x2="1600" y2="807" stroke="#050817" stroke-width="4" opacity="0.75"/>')
    out.append('<line x1="0" y1="538.5" x2="1600" y2="538.5" stroke="#7cf5ff" stroke-width="1.3" opacity="0.35"/>')
    # foreground apron
    out.append('<rect x="0" y="824" width="1600" height="76" fill="url(#floorGrad)"/>')
    out.append('<rect x="0" y="824" width="1600" height="4" fill="#ff4b8a" opacity="0.75"/>')
    out.append('<rect x="0" y="828" width="1600" height="2" fill="#ffd86b" opacity="0.65"/>')
    out.append('<line x1="0" y1="862" x2="1600" y2="862" stroke="#6177ff" stroke-width="1.5" opacity="0.25"/>')
    for xx in range(36, 1600, 88):
        out.append(f'<polygon points="{xx},900 {xx + 28},900 {xx + 52},876 {xx + 24},876" fill="#5cf2ff" opacity="0.07"/>')
    out.append(f'<text x="800" y="878" text-anchor="middle" font-family="{FONT}" font-size="17" font-weight="800" font-style="italic" letter-spacing="8" fill="#dbe8ff" opacity="0.36">ROBOMASTER GRAND PRIX  //  SPEED DUEL  //  2026</text>')
    return "\n".join(out)


def start_finish_lines_svg():
    glow = "url(#lineGlow)"
    # grid brackets at the start
    out = []
    for (y1, y2) in ((568, 692), (726, 798)):
        out.append(f'<path d="M 104 {y1 + 14} V {y1} H 128 M 86 {y2 - 12} V {y2} H 110" fill="none" stroke="#6ff4ff" stroke-width="3" opacity="0.24" stroke-linecap="round"/>')
    # start checker
    out.append('''
    <g transform="translate(288 534) skewX(4)">
      <rect x="-7" y="-3" width="54" height="280" fill="#4ff2ff" opacity="0.16"/>
      <rect x="0" y="0" width="40" height="274" fill="url(#checker)" stroke="#f4fbff" stroke-width="2"/>
      <rect x="-4" y="0" width="3" height="274" fill="#4ff2ff" opacity="0.85"/>
      <rect x="41" y="0" width="3" height="274" fill="#4ff2ff" opacity="0.85"/>
      <rect x="16" y="-28" width="8" height="22" rx="2" fill="#4ff2ff" opacity="0.75"/>
    </g>''')
    # finish checker
    out.append('''
    <g transform="translate(1326 534) skewX(-4)">
      <rect x="-7" y="-3" width="54" height="280" fill="#ffc24a" opacity="0.20"/>
      <rect x="0" y="0" width="40" height="274" fill="url(#checker)" stroke="#fff8dd" stroke-width="2.5"/>
      <rect x="-4" y="0" width="3" height="274" fill="#ffb347" opacity="0.95"/>
      <rect x="41" y="0" width="3" height="274" fill="#ffb347" opacity="0.95"/>
    </g>''')
    return "\n".join(out)


def start_lights_svg():
    # red -> amber -> green (launch at ~0.56s, green from 0.57s)
    return '''
    <g id="start-lights">
      <rect x="296" y="398" width="8" height="126" fill="url(#postGrad)"/>
      <rect x="285" y="396" width="30" height="10" rx="3" fill="#0a1230" stroke="#3e579e" stroke-width="1.5"/>
      <rect x="263" y="318" width="74" height="86" rx="11" fill="#070f2a" stroke="#4de9ff" stroke-width="2.5"/>
      <rect x="268" y="323" width="64" height="76" rx="8" fill="none" stroke="#ffffff" stroke-opacity="0.10"/>
      <text x="300" y="337" text-anchor="middle" font-family="''' + FONT + '''" font-size="10.5" font-weight="800" font-style="italic" letter-spacing="2.2" fill="#b9eaff">START</text>
      <line x1="274" y1="343" x2="326" y2="343" stroke="#5f86d8" stroke-width="1.5" opacity="0.5"/>
      <circle cx="300" cy="355" r="8" fill="#3a0f1f" stroke="#ff6b81" stroke-opacity="0.35" stroke-width="1.5"/>
      <circle cx="300" cy="374" r="8" fill="#3a2a0f" stroke="#ffd36b" stroke-opacity="0.35" stroke-width="1.5"/>
      <circle cx="300" cy="393" r="8" fill="#0e3328" stroke="#5fffc0" stroke-opacity="0.35" stroke-width="1.5"/>
      <g>
        <circle cx="300" cy="355" r="27" fill="url(#redGlow)" opacity="0.9"><animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.044;0.045;1" calcMode="discrete" dur="12s" repeatCount="indefinite"/></circle>
        <circle cx="300" cy="355" r="8.5" fill="#ff3b55"><animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.044;0.045;1" calcMode="discrete" dur="12s" repeatCount="indefinite"/></circle>
      </g>
      <circle cx="300" cy="374" r="27" fill="url(#amberGlow)" opacity="0">
        <animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;0.044;0.045;0.047;0.0475;1" calcMode="discrete" dur="12s" repeatCount="indefinite"/>
      </circle>
      <circle cx="300" cy="374" r="8.5" fill="#ffd23f" opacity="0">
        <animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;0.044;0.045;0.047;0.0475;1" calcMode="discrete" dur="12s" repeatCount="indefinite"/>
      </circle>
      <g opacity="0">
        <animate attributeName="opacity" values="0;0;1;1" keyTimes="0;0.047;0.0475;1" calcMode="discrete" dur="12s" repeatCount="indefinite"/>
        <circle cx="300" cy="393" r="30" fill="url(#greenGlow)"/>
        <circle cx="300" cy="393" r="8.5" fill="#3bffad"/>
        <circle cx="300" cy="393" r="4" fill="#eafff6"/>
      </g>
      <circle cx="264" cy="336" r="3" fill="#4de9ff"/><circle cx="336" cy="336" r="3" fill="#4de9ff"/>
    </g>'''


def finish_gantry_svg():
    out = []
    # posts (truss)
    for px in (1210, 1432):
        out.append(f'<rect x="{px}" y="410" width="28" height="116" fill="url(#postGrad)" stroke="#3e579e" stroke-width="2"/>')
        for yy in range(420, 520, 18):
            out.append(f'<line x1="{px + 2}" y1="{yy}" x2="{px + 26}" y2="{yy + 14}" stroke="#4b67b6" stroke-width="2" opacity="0.8"/>')
            out.append(f'<line x1="{px + 26}" y1="{yy}" x2="{px + 2}" y2="{yy + 14}" stroke="#4b67b6" stroke-width="2" opacity="0.8"/>')
        out.append(f'<rect x="{px - 5}" y="512" width="38" height="12" rx="3" fill="#0a1230" stroke="#3e579e" stroke-width="2"/>')
    # flag pole
    out.append('<rect x="1439" y="282" width="5" height="72" rx="2.5" fill="#b9c9f4"/>')
    out.append('<circle cx="1441.5" cy="280" r="6" fill="#ffd34d" stroke="#fff3bd" stroke-width="2"/>')
    # waving checkered flag
    out.append('''
    <g transform="translate(1444 286)">
      <path fill="url(#checker)" stroke="#0a1230" stroke-width="2" d="M 0 0 Q 18 -6 36 0 T 72 0 L 72 40 Q 54 46 36 40 T 0 40 Z">
        <animate attributeName="d" dur="1.15s" repeatCount="indefinite"
          values="M 0 0 Q 18 -6 36 0 T 72 0 L 72 40 Q 54 46 36 40 T 0 40 Z;
                  M 0 -2 Q 18 7 36 0 T 72 0 L 72 40 Q 54 49 36 40 T 0 42 Z;
                  M 0 0 Q 18 -6 36 0 T 72 0 L 72 40 Q 54 46 36 40 T 0 40 Z"/>
      </path>
    </g>''')
    # overhead beam
    out.append('''
    <g id="finish-beam">
      <rect x="1186" y="352" width="298" height="68" rx="14" fill="#ff8a3d" opacity="0.20"/>
      <rect x="1196" y="348" width="278" height="62" rx="13" fill="#07102b" stroke="url(#beamStroke)" stroke-width="3.5"/>
      <rect x="1202" y="354" width="266" height="50" rx="9" fill="none" stroke="#ffffff" stroke-opacity="0.10" stroke-width="1.5"/>
      <rect x="1204" y="352" width="42" height="54" rx="8" fill="url(#checker)" opacity="0.95"/>
      <rect x="1424" y="352" width="42" height="54" rx="8" fill="url(#checker)" opacity="0.95"/>
      <text x="1335" y="394" text-anchor="middle" font-family="''' + FONT + '''" font-size="37" font-weight="900" font-style="italic" letter-spacing="2" fill="#ff7a3d" opacity="0.85">FINISH</text>
      <text x="1335" y="391" text-anchor="middle" font-family="''' + FONT + '''" font-size="37" font-weight="900" font-style="italic" letter-spacing="2" fill="#fff6d8" stroke="#ffe6a8" stroke-width="0.8">FINISH</text>
      <circle cx="1262" cy="368" r="4" fill="#4ff2ff"><animate attributeName="opacity" values="1;0.25;1" dur="0.9s" repeatCount="indefinite"/></circle>
      <circle cx="1408" cy="368" r="4" fill="#4ff2ff"><animate attributeName="opacity" values="0.25;1;0.25" dur="0.9s" repeatCount="indefinite"/></circle>
      <rect x="1300" y="338" width="70" height="9" rx="4.5" fill="#141d3a" stroke="#3c579c" stroke-width="1.5"/>
      <circle cx="1318" cy="342.5" r="2.5" fill="#ffd34d"/><circle cx="1335" cy="342.5" r="2.5" fill="#4ff2ff"/><circle cx="1352" cy="342.5" r="2.5" fill="#ff6fa8"/>
    </g>''')
    return "\n".join(out)


def wind_streaks_svg():
    rnd = random.Random(51)
    specs = []
    for i in range(9):
        y = rnd.choice([150, 185, 230, 262, 286, 315, 342, 414, 450, 470]) + rnd.uniform(-8, 8)
        ln = rnd.randint(90, 240)
        w = rnd.choice([1.6, 2, 2.6, 3.2])
        col = rnd.choice(["#ffffff", "#8ceeff", "#ffb4df", "#ffe3a1"])
        op = round(rnd.uniform(0.10, 0.26), 2)
        dur = round(rnd.uniform(3.2, 6.4), 2)
        begin = -round(rnd.uniform(0, dur), 2)
        specs.append((y, ln, w, col, op, dur, begin))
    out = ['<g id="wind-streaks">']
    for (y, ln, w, col, op, dur, begin) in specs:
        x0 = rnd.uniform(100, 1150)
        out.append(
            f'<rect x="{x0:.1f}" y="{y:.1f}" width="{ln}" height="{w}" rx="{w / 2}" fill="{col}" opacity="{op}">'
            f'<animateTransform attributeName="transform" type="translate" values="200 0;-1900 0" dur="{dur}s" begin="{begin}s" repeatCount="indefinite"/></rect>'
        )
    out.append("</g>")
    return "\n".join(out)


def background_svg():
    return f'''
  <!-- ================= SKY ================= -->
  <g id="sky">
    <rect x="0" y="0" width="1600" height="900" fill="#05071a"/>
    <rect x="0" y="0" width="1600" height="532" fill="url(#skyGrad)"/>
    <circle cx="800" cy="322" r="430" fill="url(#sunGlow)"/>
    <g id="sun">
      <circle cx="800" cy="322" r="160" fill="none" stroke="#ffd36b" stroke-width="2" stroke-dasharray="3 11" opacity="0.45"/>
      <circle cx="800" cy="322" r="186" fill="none" stroke="#ff8ab0" stroke-width="1.5" opacity="0.25"/>
      <circle cx="800" cy="322" r="116" fill="url(#sunGrad)" mask="url(#sunMask)"/>
    </g>
    <g id="stars">
      {twinkle_stars()}
    </g>
  </g>

  <!-- ================= SKYLINE ================= -->
  <g id="skyline">
    {skyline_svg()}
  </g>

  <!-- ================= FLOODLIGHTS ================= -->
  <g id="floodlights">
    {floodlight_svg("left")}
    {floodlight_svg("right")}
  </g>

  <!-- ================= GRANDSTAND ================= -->
  <g id="grandstand">
    {stadium_svg()}
  </g>
  <g id="light-beams" opacity="0.9">
    <polygon points="62,250 190,236 610,532 320,532" fill="url(#beamGrad)"/>
    <polygon points="1538,250 1410,236 990,532 1280,532" fill="url(#beamGrad)"/>
  </g>
  {wind_streaks_svg()}

  <!-- ================= TRACK ================= -->
  <g id="track">
    {track_svg()}
    {start_finish_lines_svg()}
  </g>
  <g id="start-lights-wrap">
    {start_lights_svg()}
  </g>
  <g id="finish-gantry">
    {finish_gantry_svg()}
  </g>
'''

# ----------------------------------------------------------------------------
# Racer gradients
# ----------------------------------------------------------------------------

def racer_defs_svg():
    return '''
    <linearGradient id="bodyGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#5c6787"/>
      <stop offset="0.35" stop-color="#353e59"/>
      <stop offset="1" stop-color="#111528"/>
    </linearGradient>
    <linearGradient id="armorGrad" x1="0" y1="0" x2="0.2" y2="1">
      <stop offset="0" stop-color="#ff9b3d"/>
      <stop offset="0.45" stop-color="#ff5a1f"/>
      <stop offset="1" stop-color="#ae1d1a"/>
    </linearGradient>
    <linearGradient id="armorLightGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#ffd36b"/>
      <stop offset="0.5" stop-color="#ff8a2a"/>
      <stop offset="1" stop-color="#de341d"/>
    </linearGradient>
    <linearGradient id="tireGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#343a4d"/>
      <stop offset="0.5" stop-color="#1b1e2c"/>
      <stop offset="1" stop-color="#080a12"/>
    </linearGradient>
    <linearGradient id="rollerGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#7d8498"/>
      <stop offset="0.5" stop-color="#454b61"/>
      <stop offset="1" stop-color="#161a28"/>
    </linearGradient>
    <linearGradient id="hubGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#ffe27a"/>
      <stop offset="0.5" stop-color="#ff8a2a"/>
      <stop offset="1" stop-color="#d5321a"/>
    </linearGradient>
    <linearGradient id="hubGradDark" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#5b6684"/>
      <stop offset="1" stop-color="#1d2336"/>
    </linearGradient>
    <linearGradient id="barrelGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#f6f9ff"/>
      <stop offset="0.45" stop-color="#aab6d2"/>
      <stop offset="1" stop-color="#525e7d"/>
    </linearGradient>
    <linearGradient id="flameGrad" x1="1" y1="0" x2="0" y2="0">
      <stop offset="0" stop-color="#fff7b0"/>
      <stop offset="0.35" stop-color="#ffb03a"/>
      <stop offset="0.75" stop-color="#ff5a2b"/>
      <stop offset="1" stop-color="#ff2b5a" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="robotTrailCyan" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#35e8ff" stop-opacity="0"/>
      <stop offset="0.55" stop-color="#35e8ff" stop-opacity="0.28"/>
      <stop offset="1" stop-color="#9ff8ff" stop-opacity="0.8"/>
    </linearGradient>
    <linearGradient id="robotTrailWarm" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#ff5a1f" stop-opacity="0"/>
      <stop offset="0.5" stop-color="#ff8a2a" stop-opacity="0.35"/>
      <stop offset="1" stop-color="#ffe27a" stop-opacity="0.92"/>
    </linearGradient>
    <linearGradient id="trailCyan" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#2be4ff" stop-opacity="0"/>
      <stop offset="0.5" stop-color="#2be4ff" stop-opacity="0.25"/>
      <stop offset="1" stop-color="#a5f8ff" stop-opacity="0.85"/>
    </linearGradient>
    <linearGradient id="trailPink" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#ff4fa3" stop-opacity="0"/>
      <stop offset="0.5" stop-color="#ff4fa3" stop-opacity="0.28"/>
      <stop offset="1" stop-color="#ffd1ea" stop-opacity="0.85"/>
    </linearGradient>
    <linearGradient id="lidGrad" x1="0" y1="0" x2="0.2" y2="1">
      <stop offset="0" stop-color="#ffffff"/>
      <stop offset="0.45" stop-color="#d9e6fb"/>
      <stop offset="1" stop-color="#8798c4"/>
    </linearGradient>
    <linearGradient id="screenGrad" x1="0" y1="0" x2="0.3" y2="1">
      <stop offset="0" stop-color="#08143e"/>
      <stop offset="0.45" stop-color="#101d5a"/>
      <stop offset="0.8" stop-color="#221466"/>
      <stop offset="1" stop-color="#3a1175"/>
    </linearGradient>
    <pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect width="4" height="1.5" fill="#ffffff" opacity="0.07"/>
    </pattern>
    <linearGradient id="deckGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#fbfdff"/>
      <stop offset="0.55" stop-color="#cdd9f2"/>
      <stop offset="1" stop-color="#8c9cc4"/>
    </linearGradient>
    <linearGradient id="limbGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#ffffff"/>
      <stop offset="0.55" stop-color="#d7e4fa"/>
      <stop offset="1" stop-color="#8fa2cc"/>
    </linearGradient>
    <linearGradient id="limbGradFar" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#a8b8dd"/>
      <stop offset="1" stop-color="#5f6f9c"/>
    </linearGradient>
    <linearGradient id="gloveGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#ffffff"/>
      <stop offset="1" stop-color="#9fb2da"/>
    </linearGradient>
    <linearGradient id="gloveGradFar" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#b4c2e2"/>
      <stop offset="1" stop-color="#64759f"/>
    </linearGradient>
    <linearGradient id="shoeGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#ffffff"/>
      <stop offset="0.6" stop-color="#cfe0ff"/>
      <stop offset="1" stop-color="#899ed0"/>
    </linearGradient>
    <linearGradient id="shoeGradFar" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#aebadf"/>
      <stop offset="1" stop-color="#6575a0"/>
    </linearGradient>
    <linearGradient id="rgbGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#2be4ff"/>
      <stop offset="0.33" stop-color="#7a7bff"/>
      <stop offset="0.66" stop-color="#ff4fa3"/>
      <stop offset="1" stop-color="#ffd23f"/>
    </linearGradient>
    <radialGradient id="muzzleGlow" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stop-color="#fff7c0" stop-opacity="0.95"/>
      <stop offset="0.4" stop-color="#ffb03a" stop-opacity="0.5"/>
      <stop offset="1" stop-color="#ff5a2b" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="burstGrad" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stop-color="#fff8c9" stop-opacity="0.95"/>
      <stop offset="0.4" stop-color="#ffc24a" stop-opacity="0.45"/>
      <stop offset="1" stop-color="#ff5f9e" stop-opacity="0"/>
    </radialGradient>
    '''


# ----------------------------------------------------------------------------
# Robot
# ----------------------------------------------------------------------------

def wheel_svg(cx, cy, r=42, dark=False, dur="0.5s", spokes=8):
    tire = "#11141f" if dark else "url(#tireGrad)"
    roller_fill = "#262b3c" if dark else "url(#rollerGrad)"
    rim_col = "#2b3248" if dark else "#3d4868"
    hub = "url(#hubGradDark)" if dark else "url(#hubGrad)"
    parts = [f'<g transform="translate({cx} {cy})">']
    parts.append(f'<circle r="{r}" fill="{tire}" stroke="#04060c" stroke-width="3"/>')
    parts.append(f'<circle r="{r - 3:.1f}" fill="none" stroke="{rim_col}" stroke-width="2.2" opacity="0.9"/>')
    parts.append(f'<g><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="{dur}" repeatCount="indefinite"/>')
    parts.append(f'<circle r="{r - 8:.1f}" fill="#090c16" opacity="0.92"/>')
    for k in range(spokes):
        base = k * 360.0 / spokes
        ang = math.radians(base)
        px = (r - 13.5) * math.cos(ang)
        py = (r - 13.5) * math.sin(ang)
        rot = base + 135.0
        parts.append(
            f'<g transform="translate({px:.2f} {py:.2f}) rotate({rot:.1f})">'
            f'<rect x="-8.6" y="-11.5" width="17.2" height="23" rx="8.6" fill="{roller_fill}" stroke="#04060c" stroke-width="2"/>'
            f'<rect x="-4.8" y="-8.2" width="4" height="16" rx="2" fill="#ffffff" opacity="0.12"/>'
            f'</g>'
        )
    parts.append('</g>')
    parts.append(f'<circle r="{r * 0.35:.1f}" fill="{hub}" stroke="#0a0d18" stroke-width="2.5"/>')
    parts.append(f'<circle r="{r * 0.14:.1f}" fill="#0e1220"/>')
    for k in range(5):
        a = math.radians(k * 72 + 18)
        parts.append(
            f'<circle cx="{math.cos(a) * r * 0.25:.1f}" cy="{math.sin(a) * r * 0.25:.1f}" r="{max(1.5, r * 0.045):.1f}" fill="#0e1220"/>'
        )
    parts.append(f'<path d="M {-r * 0.62:.1f} {-r * 0.62:.1f} A {r * 0.87:.1f} {r * 0.87:.1f} 0 0 1 {r * 0.25:.1f} {-r * 0.84:.1f}" fill="none" stroke="#ffffff" stroke-width="2" opacity="0.16" stroke-linecap="round"/>')
    parts.append('</g>')
    return "".join(parts)


def shock_svg(x1, y1, x2, y2, coils=4, width=13, color="#c3cee8", sw=3.0):
    dx, dy = x2 - x1, y2 - y1
    length = math.hypot(dx, dy) or 1.0
    px, py = -dy / length, dx / length
    pts = [(x1, y1)]
    n = coils * 2
    for i in range(1, n):
        f = i / n
        side = 1 if i % 2 else -1
        pts.append((x1 + dx * f + px * side * width / 2.0, y1 + dy * f + py * side * width / 2.0))
    pts.append((x2, y2))
    d = "M " + " L ".join(f"{px_:.1f} {py_:.1f}" for px_, py_ in pts)
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"/>'


FLAME_KT = "0;0.046;0.052;0.105;0.115;0.655;0.662;0.845;0.86;1"
FLAME_VAL = "0;0;1;1;0;0;1;1;0;0"


def robot_trail_svg():
    return '''
    <g id="robot-trail" opacity="0">
      <animate attributeName="opacity" values="0;0;0.55;0.85;0.85;1;1;0.25;0.25" keyTimes="0;0.045;0.052;0.075;0.655;0.675;0.842;0.895;1" dur="12s" repeatCount="indefinite"/>
      <rect x="-372" y="-196" width="264" height="13" rx="6.5" fill="url(#robotTrailCyan)" opacity="0.5"/>
      <rect x="-338" y="-156" width="236" height="9" rx="4.5" fill="url(#robotTrailWarm)"/>
      <rect x="-404" y="-114" width="306" height="17" rx="8.5" fill="url(#robotTrailWarm)" opacity="0.75"/>
      <rect x="-316" y="-72" width="222" height="8" rx="4" fill="url(#robotTrailCyan)"/>
      <rect x="-296" y="-28" width="184" height="7" rx="3.5" fill="url(#robotTrailCyan)" opacity="0.55"/>
      <g opacity="0.8">
        <path d="M -330 -180 l 26 -12 v 24 Z" fill="#ffe27a"/>
        <path d="M -380 -96 l 26 -12 v 24 Z" fill="#ffb03a"/>
        <path d="M -310 -62 l 22 -10 v 20 Z" fill="#7ff4ff"/>
        <animateTransform attributeName="transform" type="translate" values="40 0;-40 0;40 0" dur="0.6s" repeatCount="indefinite"/>
      </g>
    </g>'''


def robot_svg():
    flames = []
    for (fx, fy, sc) in [(-104, -108, 1.0), (-100, -88, 0.78)]:
        flames.append(f'''
      <g transform="translate({fx} {fy}) scale({sc})">
        <g>
          <animateTransform attributeName="transform" type="scale" values="1 1;0.86 0.92;1.07 1.08;0.9 0.9;1 1" dur="0.15s" repeatCount="indefinite"/>
          <path d="M 0 -9 C -24 -20 -48 -17 -78 -4 C -50 3 -26 14 0 9 Z" fill="url(#flameGrad)"/>
          <path d="M -3 -4 C -20 -9 -36 -7 -52 -2 C -36 2 -18 7 -3 4 Z" fill="#fff3b0" opacity="0.9"/>
        </g>
      </g>''')
    flames_svg = f'''
    <g id="robot-exhaust-flames" opacity="0">
      <animate attributeName="opacity" values="{FLAME_VAL}" keyTimes="{FLAME_KT}" dur="12s" repeatCount="indefinite"/>
      {''.join(flames)}
    </g>'''

    vents = "".join(
        f'<rect x="{x}" y="-173" width="6" height="9" rx="2" fill="#182036" opacity="0.82"/>'
        for x in (52, 64, 76, 88)
    )
    return f'''
  <!-- ================= ROBOT (RoboMaster infantry) ================= -->
  <g id="robot" transform="translate(0, 780)">
    <g id="robot-motion">
      <animateTransform attributeName="transform" type="translate" dur="12s" repeatCount="indefinite" calcMode="linear" keyTimes="{KT_MOTION}" values="{MOTION_R}"/>
      {robot_trail_svg()}

      <!-- ground shadow -->
      <ellipse cx="8" cy="7" rx="172" ry="21" fill="url(#shadowGrad)"/>
      <ellipse cx="8" cy="5" rx="118" ry="11" fill="#01030c" opacity="0.38"/>

      <!-- far-side wheels -->
      {wheel_svg(-46, -53, 32, dark=True)}
      {wheel_svg(78, -53, 32, dark=True)}

      <!-- suspension + undercarriage -->
      <g id="robot-suspension">
        <line x1="-58" y1="-40" x2="62" y2="-40" stroke="#3c4763" stroke-width="11" stroke-linecap="round"/>
        <line x1="-58" y1="-43" x2="62" y2="-43" stroke="#8a97b8" stroke-width="2.5" stroke-linecap="round" opacity="0.7"/>
        <path d="M -26 -68 L -44 -46 M 28 -68 L 46 -46" stroke="#9eabc9" stroke-width="7" stroke-linecap="round" fill="none"/>
        {shock_svg(-22, -68, -17, -42, coils=3, width=12)}
        {shock_svg(26, -68, 21, -42, coils=3, width=12)}
        <circle cx="-17" cy="-42" r="6" fill="#313b55" stroke="#04060c" stroke-width="2"/>
        <circle cx="21" cy="-42" r="6" fill="#313b55" stroke="#04060c" stroke-width="2"/>
      </g>

      {flames_svg}

      <!-- bobbing hull + turret -->
      <g id="robot-bob">
        <animateTransform attributeName="transform" type="translate" values="0 0;0 -2.5;0 0" dur="0.25s" repeatCount="indefinite"/>

        <!-- exhaust pipes -->
        <rect x="-108" y="-115" width="34" height="15" rx="7" fill="url(#barrelGrad)" stroke="#04060e" stroke-width="2.5"/>
        <rect x="-110" y="-113" width="7" height="11" rx="2.5" fill="#0a0e1c"/>
        <rect x="-102" y="-96" width="30" height="13" rx="6" fill="url(#barrelGrad)" stroke="#04060e" stroke-width="2.5"/>
        <rect x="-104" y="-94" width="7" height="9" rx="2.5" fill="#0a0e1c"/>

        <!-- lower pan + rear box -->
        <path d="M -88 -64 L 92 -64 L 104 -82 L -80 -82 Z" fill="#151a2b" stroke="#04060e" stroke-width="3" stroke-linejoin="round"/>
        <rect x="-98" y="-80" width="26" height="20" rx="6" fill="#0f1322" stroke="#04060e" stroke-width="2.5"/>
        <rect x="-94" y="-76" width="12" height="4" rx="2" fill="#ffb347" opacity="0.8"/>

        <!-- main hull -->
        <rect x="-74" y="-134" width="156" height="72" rx="16" fill="url(#bodyGrad)" stroke="#04060e" stroke-width="4"/>
        <rect x="-66" y="-128" width="136" height="5" rx="2.5" fill="#aab6d8" opacity="0.35"/>
        <path d="M -70 -118 L -56 -118 L -62 -102 L -76 -102 Z" fill="#0a0e1b" opacity="0.9"/>
        <path d="M -66 -112 L -52 -112 M -70 -106 L -56 -106" stroke="#2c3550" stroke-width="2.2" stroke-linecap="round"/>

        <!-- red-orange armor plate -->
        <path d="M -62 -125 L 52 -125 L 72 -108 L 66 -86 L -44 -86 L -68 -102 Z" fill="url(#armorGrad)" stroke="#420d0a" stroke-width="3" stroke-linejoin="round"/>
        <path d="M -55 -120 L 47 -120 L 60 -109" fill="none" stroke="#ffe0b0" stroke-width="2.5" opacity="0.55" stroke-linejoin="round"/>
        <path d="M -44 -91 L 58 -91" stroke="#7a140f" stroke-width="3" opacity="0.5" stroke-linecap="round"/>
        <path d="M 58 -127 L 86 -116 L 96 -92 L 78 -66 L 67 -80 L 74 -104 Z" fill="url(#armorLightGrad)" stroke="#420d0a" stroke-width="3" stroke-linejoin="round"/>
        <path d="M 80 -110 L 90 -104 L 84 -92" fill="none" stroke="#fff1c9" stroke-width="2.6" opacity="0.65" stroke-linecap="round" stroke-linejoin="round"/>
        <rect x="-58" y="-114" width="24" height="22" rx="5" fill="#160f16" stroke="#ffd36b" stroke-width="1.5"/>
        <text x="-46" y="-98.5" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="900" fill="#ffd36b">07</text>
        <text x="8" y="-99" text-anchor="middle" font-family="{FONT}" font-size="28" font-weight="900" font-style="italic" fill="#1c0a08" opacity="0.55">RM</text>
        <text x="6" y="-101" text-anchor="middle" font-family="{FONT}" font-size="28" font-weight="900" font-style="italic" fill="#fff7e8">RM</text>

        <!-- cyan light strip + stencil -->
        <g>
          <rect x="-46" y="-82" width="106" height="8" rx="4" fill="#37e9ff" opacity="0.2"/>
          <rect x="-46" y="-80" width="106" height="4" rx="2" fill="#63f4ff">
            <animate attributeName="opacity" values="0.55;1;0.55" dur="0.8s" repeatCount="indefinite"/>
          </rect>
        </g>
        <text x="-36" y="-67" font-family="{FONT}" font-size="8.5" font-weight="800" font-style="italic" letter-spacing="1.6" fill="#cfe4ff" opacity="0.85">INFANTRY // RM-07</text>
        <circle cx="68" cy="-112" r="3" fill="#63f4ff" opacity="0.85"/>

        <!-- top deck -->
        <rect x="-62" y="-140" width="122" height="10" rx="5" fill="#39435f" stroke="#04060e" stroke-width="2.5"/>
        <rect x="-24" y="-137" width="52" height="4" rx="2" fill="#63f4ff" opacity="0.8"/>
        <circle cx="-54" cy="-135" r="2.2" fill="#9eabc9"/>
        <circle cx="52" cy="-135" r="2.2" fill="#9eabc9"/>

        <!-- turret yaw ring + base -->
        <ellipse cx="2" cy="-136" rx="46" ry="11" fill="#0b1020" stroke="#4b5d8f" stroke-width="2.5"/>
        <rect x="-36" y="-170" width="78" height="36" rx="12" fill="url(#bodyGrad)" stroke="#04060e" stroke-width="3.5"/>
        <path d="M -28 -164 L 16 -164 L 26 -152 L 18 -140 L -28 -140 Z" fill="url(#armorGrad)" stroke="#420d0a" stroke-width="2.5" stroke-linejoin="round"/>
        <text x="-7" y="-147.5" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="900" font-style="italic" fill="#fff7e8">RM</text>
        <circle cx="30" cy="-152" r="6.5" fill="#0b1226" stroke="#4ff2ff" stroke-width="2"/>
        <circle cx="30" cy="-152" r="2.5" fill="#63f4ff">
          <animate attributeName="opacity" values="0.4;1;0.4" dur="0.6s" repeatCount="indefinite"/>
        </circle>
        <circle cx="-32" cy="-164" r="2.2" fill="#8a97b8"/>
        <circle cx="38" cy="-164" r="2.2" fill="#8a97b8"/>

        <!-- gimbal head -->
        <g id="robot-head">
          <animateTransform attributeName="transform" type="rotate" values="-1 4 -162;-6 4 -162;-1 4 -162" dur="1.5s" repeatCount="indefinite"/>
          <!-- antenna / flag -->
          <g>
            <animateTransform attributeName="transform" type="rotate" values="0 -22 -192;-5 -22 -192;3 -22 -192;0 -22 -192" dur="1.2s" repeatCount="indefinite"/>
            <line x1="-22" y1="-192" x2="-27" y2="-222" stroke="#c8d4f0" stroke-width="3" stroke-linecap="round"/>
            <path d="M -27 -222 L -4 -229 L -12 -213 L -26 -216 Z" fill="#ff8a2a" stroke="#421308" stroke-width="1.6" stroke-linejoin="round"/>
            <circle cx="-27" cy="-222" r="4" fill="#fff0a8" stroke="#ff8a2a" stroke-width="1.5"/>
          </g>
          <!-- neck -->
          <circle cx="4" cy="-162" r="15" fill="#1a2032" stroke="#04060e" stroke-width="2.5"/>
          <!-- head block -->
          <rect x="-28" y="-194" width="76" height="36" rx="11" fill="url(#bodyGrad)" stroke="#04060e" stroke-width="3.5"/>
          <path d="M -22 -188 L 18 -188 L 28 -178 L 20 -162 L -22 -162 Z" fill="url(#armorGrad)" stroke="#420d0a" stroke-width="2.5" stroke-linejoin="round"/>
          <path d="M -16 -183 L 14 -183" stroke="#ffe0b0" stroke-width="2" opacity="0.5" stroke-linecap="round"/>
          <rect x="-14" y="-200" width="44" height="7" rx="3.5" fill="#1a2033" stroke="#04060e" stroke-width="2"/>
          <rect x="-6" y="-197.5" width="22" height="2.6" rx="1.3" fill="#63f4ff" opacity="0.85"/>
          <text x="-2" y="-169" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="900" font-style="italic" fill="#fff7e8">07</text>
          <circle cx="-20" cy="-192" r="2.2" fill="#9eabc9"/>
          <!-- camera eye -->
          <circle cx="43" cy="-185" r="9.5" fill="#0b1226" stroke="#4ff2ff" stroke-width="2.2"/>
          <circle cx="44.5" cy="-185" r="4.3" fill="#65f4ff">
            <animate attributeName="opacity" values="0.55;1;0.55" dur="0.6s" repeatCount="indefinite"/>
          </circle>
          <circle cx="46" cy="-186.5" r="1.4" fill="#ffffff"/>
          <!-- barrel assembly -->
          <g transform="rotate(-6 38 -168)">
            <g>
              <animateTransform attributeName="transform" type="translate" values="0 0;-3 0;0 0;0 0;-3 0;0 0" keyTimes="0;0.2;0.4;0.6;0.8;1" dur="0.5s" repeatCount="indefinite"/>
              <circle cx="38" cy="-168" r="12" fill="#1e2438" stroke="#04060e" stroke-width="2.5"/>
              <!-- barrel -->
              <rect x="38" y="-177" width="98" height="17" rx="8" fill="url(#barrelGrad)" stroke="#04060e" stroke-width="3"/>
              <rect x="46" y="-161" width="66" height="5" rx="2.5" fill="#1b2236" opacity="0.85"/>
              <rect x="46" y="-174" width="66" height="3" rx="1.5" fill="#ffffff" opacity="0.5"/>
              {vents}
              <rect x="100" y="-180" width="8" height="23" rx="4" fill="#3b4664" stroke="#04060e" stroke-width="2"/>
              <!-- friction wheels -->
              <g>
                <circle cx="115" cy="-188" r="10.5" fill="#1a2033" stroke="#04060e" stroke-width="2.5"/>
                <g transform="translate(115 -188)">
                  <g>
                    <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="0.3s" repeatCount="indefinite"/>
                    <circle r="6.5" fill="url(#hubGradDark)"/>
                    <path d="M -6 0 H 6 M 0 -6 V 6" stroke="#0e1220" stroke-width="2" stroke-linecap="round"/>
                  </g>
                </g>
                <circle cx="115" cy="-150" r="10.5" fill="#1a2033" stroke="#04060e" stroke-width="2.5"/>
                <g transform="translate(115 -150)">
                  <g>
                    <animateTransform attributeName="transform" type="rotate" from="360" to="0" dur="0.3s" repeatCount="indefinite"/>
                    <circle r="6.5" fill="url(#hubGradDark)"/>
                    <path d="M -6 0 H 6 M 0 -6 V 6" stroke="#0e1220" stroke-width="2" stroke-linecap="round"/>
                  </g>
                </g>
                <rect x="108" y="-199" width="15" height="12" rx="4" fill="#2e3853" stroke="#04060e" stroke-width="2.5"/>
                <rect x="108" y="-150" width="15" height="11" rx="4" fill="#2e3853" stroke="#04060e" stroke-width="2.5"/>
                <rect x="113" y="-181" width="4" height="9" rx="2" fill="#63f4ff" opacity="0.9"/>
                <rect x="113" y="-163" width="4" height="9" rx="2" fill="#63f4ff" opacity="0.9"/>
              </g>
              <!-- muzzle brake -->
              <rect x="124" y="-182" width="28" height="27" rx="8" fill="url(#barrelGrad)" stroke="#04060e" stroke-width="3"/>
              <rect x="130" y="-177" width="16" height="4" rx="2" fill="#0c1222"/>
              <rect x="130" y="-170" width="16" height="4" rx="2" fill="#0c1222"/>
              <rect x="130" y="-163" width="16" height="4" rx="2" fill="#0c1222"/>
              <rect x="130" y="-181" width="14" height="3" rx="1.5" fill="#ffffff" opacity="0.5"/>
              <!-- muzzle flash -->
              <g transform="translate(152 -169)">
                <g opacity="0">
                  <animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;0.05;0.058;0.845;0.86;1" dur="12s" repeatCount="indefinite"/>
                  <circle r="24" fill="url(#muzzleGlow)"/>
                  <g>
                    <animateTransform attributeName="transform" type="scale" values="0.2 0.2;1.15 1.15;0.75 0.75;1 1;0.2 0.2" keyTimes="0;0.2;0.45;0.6;1" dur="0.3s" repeatCount="indefinite"/>
                    <path d="M 0 -9 L 44 -17 L 14 -3 L 50 0 L 14 3 L 44 17 L 0 9 L 8 0 Z" fill="#fff3b0" opacity="0.95"/>
                    <circle r="8" fill="#ffd23f"/>
                    <circle r="4" fill="#ffffff"/>
                  </g>
                </g>
              </g>
            </g>
          </g>
        </g>
      </g>

      <!-- near-side mecanum wheels -->
      <g id="robot-wheels">
        {wheel_svg(-62, -42, 42)}
        {wheel_svg(64, -42, 42)}
      </g>
      <!-- fenders -->
      <g id="robot-fenders" fill="none" stroke-linecap="round">
        <path d="M -115 -46 A 53 53 0 0 1 -9 -46" stroke="#04060e" stroke-width="14" opacity="0.65"/>
        <path d="M 11 -46 A 53 53 0 0 1 117 -46" stroke="#04060e" stroke-width="14" opacity="0.65"/>
        <path d="M -113 -48 A 51 51 0 0 1 -11 -48" stroke="url(#armorLightGrad)" stroke-width="10"/>
        <path d="M 13 -48 A 51 51 0 0 1 115 -48" stroke="url(#armorLightGrad)" stroke-width="10"/>
        <path d="M -106 -57 A 42 42 0 0 1 -42 -75" stroke="#fff0c9" stroke-width="2.5" opacity="0.55"/>
        <path d="M 22 -57 A 42 42 0 0 1 86 -75" stroke="#fff0c9" stroke-width="2.5" opacity="0.55"/>
        <circle cx="-113" cy="-47" r="4" fill="#ffd36b" stroke="#3d0c09" stroke-width="1.5"/>
        <circle cx="-11" cy="-47" r="4" fill="#ffd36b" stroke="#3d0c09" stroke-width="1.5"/>
        <circle cx="13" cy="-47" r="4" fill="#ffd36b" stroke="#3d0c09" stroke-width="1.5"/>
        <circle cx="115" cy="-47" r="4" fill="#ffd36b" stroke="#3d0c09" stroke-width="1.5"/>
      </g>
    </g>
  </g>'''


# ----------------------------------------------------------------------------
# Laptop
# ----------------------------------------------------------------------------

def laptop_keys_svg():
    parts = []
    base_fill = "#1b2439"
    edge = "#42547d"

    def key(x, y, w, h=5.0, fill=base_fill, stroke=edge, accent=False):
        s = [f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="1" fill="{fill}" stroke="{stroke}" stroke-width="0.55"/>']
        if accent:
            s.append(f'<rect x="{x + 0.9:.2f}" y="{y + 0.8:.2f}" width="{w - 1.8:.2f}" height="0.8" rx="0.4" fill="#ffffff" opacity="0.35"/>')
        elif w > 4:
            s.append(f'<rect x="{x + 0.9:.2f}" y="{y + 0.8:.2f}" width="{w - 1.8:.2f}" height="0.6" rx="0.3" fill="#ffffff" opacity="0.22"/>')
        return "".join(s)

    n = 14
    gap = 1.2
    w = (150 - gap * (n - 1)) / n
    for i in range(n):
        x = 5 + i * (w + gap)
        accent = i == 0 or i == n - 1
        fill = "#ff7a2f" if i == 0 else ("#1f6f8f" if i == n - 1 else base_fill)
        parts.append(key(x, 5.0, w, fill=fill, accent=accent))
    for i in range(n):
        x = 5 + i * (w + gap)
        parts.append(key(x, 11.2, w))
    n2 = 13
    w2 = (150 - gap * (n2 - 1)) / n2
    for i in range(n2):
        x = 5 + i * (w2 + gap)
        accent = i == n2 - 1
        fill = "#ff4f9e" if accent else base_fill
        parts.append(key(x, 17.4, w2, fill=fill, accent=accent))
    widths = [13.5] + [10.83] * 10 + [15.0]
    x = 5.0
    for kw in widths:
        parts.append(key(x, 23.6, kw))
        x += kw + gap
    widths = [10, 10, 10, 67, 10, 10, 10, 10]
    x = 5.0
    for i, kw in enumerate(widths):
        if i == 3:
            parts.append(key(x, 29.8, kw, fill="#26355a", accent=True))
            parts.append(f'<rect x="{x + 6:.2f}" y="31.6" width="{kw - 12:.2f}" height="1.0" rx="0.5" fill="#63f4ff" opacity="0.75"/>')
        else:
            parts.append(key(x, 29.8, kw))
        x += kw + gap
    parts.append('<rect x="62" y="37.2" width="42" height="6.4" rx="1.6" fill="#24304c" stroke="#7085b0" stroke-width="0.7" opacity="0.95"/>')
    parts.append('<rect x="64" y="38.2" width="38" height="4.4" rx="1.1" fill="#18213a" opacity="0.8"/>')
    return "".join(parts)


def laptop_arm_svg(sx, sy, upper_vals, elbow_vals, far=False, dur="0.48s"):
    limb = "url(#limbGradFar)" if far else "url(#limbGrad)"
    glove = "url(#gloveGradFar)" if far else "url(#gloveGrad)"
    cuff = "#7f8fb8" if far else "#46577f"
    return f'''
      <g transform="translate({sx} {sy})">
        <g>
          <animateTransform attributeName="transform" type="rotate" values="{upper_vals}" dur="{dur}" repeatCount="indefinite"/>
          <circle r="10" fill="#28324d" stroke="#04060e" stroke-width="2.5"/>
          <circle r="4" fill="#63f4ff" opacity="{0.45 if far else 0.9}"/>
          <rect x="-8.5" y="-4" width="17" height="42" rx="8.5" fill="{limb}" stroke="#04060e" stroke-width="2.5"/>
          <rect x="-8.5" y="27" width="17" height="6" fill="{cuff}"/>
          <g transform="translate(0 34)">
            <g>
              <animateTransform attributeName="transform" type="rotate" values="{elbow_vals}" dur="{dur}" repeatCount="indefinite"/>
              <rect x="-7.5" y="-2" width="15" height="31" rx="7.5" fill="{limb}" stroke="#04060e" stroke-width="2.5"/>
              <rect x="-7.5" y="21" width="15" height="5" fill="{cuff}"/>
              <circle cy="30" r="9.5" fill="{glove}" stroke="#04060e" stroke-width="2.5"/>
              <path d="M -4 27 Q 0 24 4 27" fill="none" stroke="#5a6b98" stroke-width="1.6" stroke-linecap="round"/>
            </g>
          </g>
        </g>
      </g>'''


def laptop_leg_svg(hx, hy, phase="near", dur="0.48s"):
    far = phase == "far"
    if not far:
        thigh_vals = "-20;10;34;-10;-20"
        knee_vals = "12;6;30;62;12"
        ankle_vals = "8;-16;-64;-52;8"
    else:
        thigh_vals = "34;-10;-20;10;34"
        knee_vals = "30;62;12;6;30"
        ankle_vals = "-64;-52;8;-16;-64"
    limb = "url(#limbGradFar)" if far else "url(#limbGrad)"
    shoe = "url(#shoeGradFar)" if far else "url(#shoeGrad)"
    cuff = "#7383ad" if far else "#2be4ff"
    sole = "#c96a2c" if far else "#ff7a2f"
    return f'''
      <g transform="translate({hx} {hy})">
        <g>
          <animateTransform attributeName="transform" type="rotate" values="{thigh_vals}" dur="{dur}" repeatCount="indefinite"/>
          <rect x="-10.5" y="-6" width="21" height="52" rx="10.5" fill="{limb}" stroke="#04060e" stroke-width="2.8"/>
          <rect x="-10.5" y="33" width="21" height="6" fill="{cuff}" opacity="0.92"/>
          <circle cx="0" cy="46" r="8.5" fill="#28324d" stroke="#04060e" stroke-width="2.5"/>
          <g transform="translate(0 46)">
            <g>
              <animateTransform attributeName="transform" type="rotate" values="{knee_vals}" dur="{dur}" repeatCount="indefinite"/>
              <rect x="-9" y="-4" width="18" height="44" rx="9" fill="{limb}" stroke="#04060e" stroke-width="2.8"/>
              <rect x="-9" y="27" width="18" height="5" fill="{cuff}" opacity="0.85"/>
              <g transform="translate(0 40)">
                <g>
                  <animateTransform attributeName="transform" type="rotate" values="{ankle_vals}" dur="{dur}" repeatCount="indefinite"/>
                  <circle r="7.5" fill="#28324d" stroke="#04060e" stroke-width="2.4"/>
                  <path d="M -12 2 Q -12 -4 -4 -4 L 18 -4 Q 26 -4 32 2 L 42 6 Q 46 9 44 14 L -10 14 Q -14 8 -12 2 Z" fill="{shoe}" stroke="#04060e" stroke-width="2.8" stroke-linejoin="round"/>
                  <rect x="-11" y="12" width="56" height="6" rx="3" fill="{sole}" stroke="#04060e" stroke-width="2"/>
                  <path d="M 8 -1 L 15 6 M 14 -2 L 21 5" stroke="#5f719d" stroke-width="1.8" stroke-linecap="round"/>
                  <path d="M 24 3 Q 32 4 38 9" fill="none" stroke="#2be4ff" stroke-width="2.2" stroke-linecap="round" opacity="{0.45 if far else 0.9}"/>
                </g>
              </g>
            </g>
          </g>
        </g>
      </g>'''


def laptop_trail_svg():
    rnd = random.Random(77)
    particles = []
    palette = ["#63f4ff", "#ff5fa8", "#ffd23f", "#b48cff", "#ffffff"]
    for i in range(14):
        y = rnd.uniform(-250, -30)
        x = rnd.uniform(-30, 20)
        s = rnd.uniform(3, 7.5)
        col = rnd.choice(palette)
        dur = rnd.choice([1.2, 1.5])
        begin = -round(rnd.uniform(0, dur), 2)
        op = round(rnd.uniform(0.35, 0.85), 2)
        if i % 3 == 0:
            particles.append(
                f'<rect x="{x:.1f}" y="{y:.1f}" width="2.6" height="{s * 2:.1f}" rx="1.3" fill="{col}" opacity="{op}">'
                f'<animateTransform attributeName="transform" type="translate" from="0 0" to="-320 0" dur="{dur}s" begin="{begin}s" repeatCount="indefinite"/></rect>'
            )
        else:
            particles.append(
                f'<rect x="{x:.1f}" y="{y:.1f}" width="{s:.1f}" height="{s:.1f}" rx="1.6" fill="{col}" opacity="{op}">'
                f'<animateTransform attributeName="transform" type="translate" from="0 0" to="-360 0" dur="{dur}s" begin="{begin}s" repeatCount="indefinite"/></rect>'
            )
    return f'''
    <g id="laptop-trail" opacity="0">
      <animate attributeName="opacity" values="0;0;0.6;0.85;0.85;1;1;0.8;0.8;0.2;0.2" keyTimes="0;0.045;0.052;0.075;0.56;0.58;0.70;0.715;0.886;0.905;1" dur="12s" repeatCount="indefinite"/>
      <rect x="-304" y="-232" width="224" height="12" rx="6" fill="url(#trailCyan)"/>
      <rect x="-344" y="-152" width="264" height="16" rx="8" fill="url(#trailPink)"/>
      <rect x="-264" y="-92" width="204" height="10" rx="5" fill="url(#trailCyan)" opacity="0.8"/>
      <rect x="-334" y="-46" width="254" height="8" rx="4" fill="url(#trailPink)" opacity="0.7"/>
      {''.join(particles)}
    </g>'''


def laptop_svg():
    keys = laptop_keys_svg()
    far_arm = laptop_arm_svg(-64, -116, "-34;36;-34", "-8;-58;-8", far=True)
    near_arm = laptop_arm_svg(100, -110, "36;-34;36", "-58;-8;-58", far=False)
    far_leg = laptop_leg_svg(-34, -100, "far")
    near_leg = laptop_leg_svg(44, -100, "near")
    lid_code = f'''
        <!-- lid / screen -->
        <g transform="rotate(-9 0 -138)">
          <rect x="-86" y="-292" width="172" height="156" rx="16" fill="url(#lidGrad)" stroke="#04060e" stroke-width="4"/>
          <rect x="-79" y="-285" width="158" height="132" rx="9" fill="#0b1026" stroke="#2a3a6b" stroke-width="2.5"/>
          <rect x="-77" y="-283" width="154" height="128" rx="7" fill="url(#screenGrad)"/>
          <!-- screen glints + scanlines -->
          <path d="M -77 -256 L -47 -283 L -27 -283 L -77 -226 Z" fill="#ffffff" opacity="0.055"/>
          <path d="M 48 -283 L 77 -246 L 77 -228 L 34 -283 Z" fill="#ffffff" opacity="0.035"/>
          <!-- title bar -->
          <rect x="-77" y="-283" width="154" height="15" fill="#07122e" opacity="0.9"/>
          <circle cx="-69" cy="-275.5" r="2.3" fill="#ff5f7e"/>
          <circle cx="-62" cy="-275.5" r="2.3" fill="#ffd23f"/>
          <circle cx="-55" cy="-275.5" r="2.3" fill="#3bffad"/>
          <text x="-47" y="-272.7" font-family="{MONO}" font-size="7.2" fill="#9fd9ff">run_race.exe</text>
          <!-- code lines -->
          <rect x="-68" y="-260.5" width="26" height="3.2" rx="1.6" fill="#63f4ff" opacity="0.9"/>
          <rect x="-38" y="-260.5" width="26" height="3.2" rx="1.6" fill="#ff5fa8" opacity="0.75"/>
          <rect x="-68" y="-253.5" width="44" height="3.2" rx="1.6" fill="#b48cff" opacity="0.8"/>
          <rect x="-68" y="-246.5" width="20" height="3.2" rx="1.6" fill="#3bffad" opacity="0.85"/>
          <rect x="-44" y="-246.5" width="30" height="3.2" rx="1.6" fill="#ffd23f" opacity="0.75"/>
          <rect x="-68" y="-239.5" width="32" height="3.2" rx="1.6" fill="#63f4ff" opacity="0.55"/>
          <rect x="-31" y="-241.5" width="4" height="7" rx="1" fill="#ffffff" opacity="0.9">
            <animate attributeName="opacity" values="0.9;0.9;0;0;0.9" keyTimes="0;0.45;0.5;0.95;1" dur="1.2s" repeatCount="indefinite"/>
          </rect>
          <!-- face -->
          <g>
            <path d="M -44 -236 L -12 -229" fill="none" stroke="#eaf6ff" stroke-width="4" stroke-linecap="round"/>
            <path d="M 12 -229 L 44 -236" fill="none" stroke="#eaf6ff" stroke-width="4" stroke-linecap="round"/>
            <rect x="-43" y="-229" width="31" height="31" rx="14.5" fill="#f7fbff" stroke="#8fd8ff" stroke-width="1.6"/>
            <rect x="12" y="-229" width="31" height="31" rx="14.5" fill="#f7fbff" stroke="#8fd8ff" stroke-width="1.6"/>
            <ellipse cx="-20.5" cy="-211.5" rx="7.5" ry="11" fill="#0d1948"/>
            <ellipse cx="34.5" cy="-211.5" rx="7.5" ry="11" fill="#0d1948"/>
            <circle cx="-23.5" cy="-216.5" r="3" fill="#ffffff"/>
            <circle cx="-17" cy="-207.5" r="1.6" fill="#ffffff" opacity="0.7"/>
            <circle cx="31.5" cy="-216.5" r="3" fill="#ffffff"/>
            <circle cx="38" cy="-207.5" r="1.6" fill="#ffffff" opacity="0.7"/>
            <ellipse cx="-52" cy="-198" rx="7" ry="4" fill="#ff5fa8" opacity="0.55"/>
            <ellipse cx="52" cy="-198" rx="7" ry="4" fill="#ff5fa8" opacity="0.55"/>
            <path d="M -15 -192 Q 1 -174 18 -191" fill="none" stroke="#f7fbff" stroke-width="4.6" stroke-linecap="round"/>
            <path d="M 10 -184 Q 15 -180 18 -191" fill="#ff7fb3" opacity="0.9"/>
          </g>
          <!-- tiny bottom HUD on screen -->
          <text x="-68" y="-160" font-family="{MONO}" font-size="6.4" fill="#9fd9ff" opacity="0.85">AI:CHALLENGER</text>
          <rect x="30" y="-166" width="38" height="4" rx="2" fill="#ffffff" opacity="0.16"/>
          <rect x="30" y="-166" width="26" height="4" rx="2" fill="#63f4ff" opacity="0.9">
            <animate attributeName="width" values="26;38;26" dur="1.6s" repeatCount="indefinite"/>
          </rect>
          <rect x="-77" y="-283" width="154" height="128" rx="7" fill="url(#scan)" opacity="0.55"/>
          <circle cx="0" cy="-288" r="2.2" fill="#0a1020"/>
          <text x="0" y="-143.2" text-anchor="middle" font-family="{FONT}" font-size="8" font-weight="800" letter-spacing="2.2" fill="#5f709c">NEONBOOK</text>
          <circle cx="70" cy="-144" r="2.2" fill="#3bffad">
            <animate attributeName="opacity" values="0.3;1;0.3" dur="0.8s" repeatCount="indefinite"/>
          </circle>
        </g>
        <!-- sweat drops -->
        <g fill="#8ff2ff" stroke="#ffffff" stroke-width="0.8" opacity="0">
          <animate attributeName="opacity" values="0;0;0.95;0.45;0.95;0.4;0.95;0;0" keyTimes="0;0.70;0.72;0.75;0.80;0.84;0.88;0.90;1" dur="12s" repeatCount="indefinite"/>
          <g transform="translate(58 -276)">
            <path d="M 0 -7 Q 4 0 0 5 Q -4 0 0 -7 Z">
              <animateTransform attributeName="transform" type="translate" values="0 0;10 -15;15 -29" dur="0.6s" repeatCount="indefinite"/>
              <animate attributeName="opacity" values="0.95;0.8;0" dur="0.6s" repeatCount="indefinite"/>
            </path>
          </g>
          <g transform="translate(67 -268)">
            <path d="M 0 -6 Q 3.5 0 0 4 Q -3.5 0 0 -6 Z">
              <animateTransform attributeName="transform" type="translate" values="0 0;9 -17;13 -28" dur="0.6s" begin="-0.2s" repeatCount="indefinite"/>
              <animate attributeName="opacity" values="0.9;0.7;0" dur="0.6s" begin="-0.2s" repeatCount="indefinite"/>
            </path>
          </g>
          <g transform="translate(50 -264)">
            <path d="M 0 -5 Q 3 0 0 3.5 Q -3 0 0 -5 Z">
              <animateTransform attributeName="transform" type="translate" values="0 0;8 -14;11 -24" dur="0.6s" begin="-0.4s" repeatCount="indefinite"/>
              <animate attributeName="opacity" values="0.85;0.65;0" dur="0.6s" begin="-0.4s" repeatCount="indefinite"/>
            </path>
          </g>
        </g>'''
    return f'''
  <!-- ================= LAPTOP (AI notebook runner) ================= -->
  <g id="laptop" transform="translate(0, 650)">
    <g id="laptop-motion">
      <animateTransform attributeName="transform" type="translate" dur="12s" repeatCount="indefinite" calcMode="linear" keyTimes="{KT_MOTION}" values="{MOTION_L}"/>
      {laptop_trail_svg()}
      <ellipse cx="8" cy="7" rx="144" ry="21" fill="url(#shadowGrad)"/>
      <ellipse cx="8" cy="4" rx="98" ry="10" fill="#01030c" opacity="0.36"/>

      <!-- legs (behind deck) -->
      <g id="laptop-legs">
        {far_leg}
        {near_leg}
      </g>

      <!-- body bobbing -->
      <g id="laptop-bob">
        <animateTransform attributeName="transform" type="translate" values="0 0;0 -4;0 0" dur="0.24s" repeatCount="indefinite"/>
        <g id="laptop-tilt">
          <animateTransform attributeName="transform" type="rotate" values="-3.6 0 -120;-6 0 -120;-3.6 0 -120" dur="0.48s" repeatCount="indefinite"/>
          <!-- far arm -->
          {far_arm}
          {lid_code}
          <!-- deck -->
          <g id="laptop-deck">
            <polygon points="-84,-134 82,-134 126,-88 -40,-88" fill="#04060e" opacity="0.45"/>
            <polygon points="-82,-138 80,-138 124,-92 -38,-92" fill="url(#deckGrad)" stroke="#04060e" stroke-width="4" stroke-linejoin="round"/>
            <polygon points="-75,-134 74,-134 111,-96 -43,-96" fill="#aebcdb" opacity="0.3"/>
            <!-- hinge -->
            <rect x="-88" y="-146" width="176" height="14" rx="7" fill="url(#barrelGrad)" stroke="#04060e" stroke-width="3"/>
            <line x1="-80" y1="-141" x2="80" y2="-141" stroke="#0c1222" stroke-width="2" opacity="0.5"/>
            <!-- keys and trackpad -->
            <g transform="matrix(0.95 0 0.95 0.92 -78 -136)">{keys}</g>
            <!-- front lip / RGB strip -->
            <path d="M -38 -92 L 124 -92 L 121 -80 Q 120 -76 116 -76 L -32 -76 Q -36 -76 -36 -80 Z" fill="#e9f1ff" stroke="#04060e" stroke-width="3.5" stroke-linejoin="round"/>
            <rect x="-28" y="-86" width="140" height="5" rx="2.5" fill="url(#rgbGrad)">
              <animate attributeName="opacity" values="0.65;1;0.7;1;0.65" dur="1.2s" repeatCount="indefinite"/>
            </rect>
            <circle cx="112" cy="-82" r="2" fill="#ffffff" opacity="0.85"/>
          </g>
          <!-- near arm -->
          {near_arm}
        </g>
      </g>
    </g>
  </g>'''


_VR = [float(v) for v in motion["vr"].split(";")]
_VL = [float(v) for v in motion["vl"].split(";")]
ROBOT_START_X, LAPTOP_START_X, FINISH_ANCHOR_X = 205.0, 222.0, 1320.0
BAR_W = 346.0


def _progress_values(vals, start_x, width=BAR_W):
    return ";".join(
        f"{max(0.0, min(1.0, (v - start_x) / (FINISH_ANCHOR_X - start_x))) * width:.1f}"
        for v in vals
    )


def polar_polygon(cx, cy, n, inner, outer, phase=0.0):
    pts = []
    for i in range(n * 2):
        a = math.radians(phase + i * 180.0 / n)
        r = outer if i % 2 == 0 else inner
        pts.append(f"{cx + r * math.cos(a):.1f} {cy + r * math.sin(a):.1f}")
    return " ".join(pts)


def star4(cx, cy, s):
    return (
        f"M {cx} {cy - s} Q {cx} {cy} {cx + s} {cy} Q {cx} {cy} {cx} {cy + s} "
        f"Q {cx} {cy} {cx - s} {cy} Q {cx} {cy} {cx} {cy - s} Z"
    )


def ui_defs_svg():
    return '''
    <linearGradient id="hudShade" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#03051a" stop-opacity="0.72"/>
      <stop offset="0.65" stop-color="#03051a" stop-opacity="0.28"/>
      <stop offset="1" stop-color="#03051a" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="panelGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#0d1846" stop-opacity="0.88"/>
      <stop offset="1" stop-color="#060a24" stop-opacity="0.82"/>
    </linearGradient>
    <linearGradient id="barRobot" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#4de9ff"/>
      <stop offset="0.45" stop-color="#ffb347"/>
      <stop offset="1" stop-color="#ff6a2a"/>
    </linearGradient>
    <linearGradient id="barLaptop" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#b48cff"/>
      <stop offset="0.45" stop-color="#ff5fa8"/>
      <stop offset="1" stop-color="#ffd23f"/>
    </linearGradient>
    <linearGradient id="goGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#fff9b8"/>
      <stop offset="0.5" stop-color="#ffc24a"/>
      <stop offset="1" stop-color="#ff5a3c"/>
    </linearGradient>
    <linearGradient id="winRibbon" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#ff8a2a"/>
      <stop offset="0.5" stop-color="#ff3d7f"/>
      <stop offset="1" stop-color="#a238ff"/>
    </linearGradient>
    <radialGradient id="finishFlash" gradientUnits="userSpaceOnUse" cx="1340" cy="580" r="760">
      <stop offset="0" stop-color="#fff8d0" stop-opacity="0.9"/>
      <stop offset="0.3" stop-color="#ffc24a" stop-opacity="0.45"/>
      <stop offset="0.65" stop-color="#ff5fa8" stop-opacity="0.15"/>
      <stop offset="1" stop-color="#ff5fa8" stop-opacity="0"/>
    </radialGradient>
    '''


def hud_svg():
    bar_r = _progress_values(_VR, ROBOT_START_X)
    bar_l = _progress_values(_VL, LAPTOP_START_X)
    return f'''
  <!-- ================= HUD / TITLE ================= -->
  <g id="hud">
    <rect x="0" y="0" width="1600" height="178" fill="url(#hudShade)"/>

    <!-- title block -->
    <g id="title-block" transform="translate(48 32)">
      <rect x="0" y="0" width="372" height="28" rx="14" fill="#060c2a" fill-opacity="0.78" stroke="#4de9ff" stroke-opacity="0.45" stroke-width="1.2"/>
      <circle cx="17" cy="14" r="4" fill="#ff4f6d">
        <animate attributeName="opacity" values="1;0.25;1" dur="1.2s" repeatCount="indefinite"/>
      </circle>
      <text x="28" y="18.5" font-family="{FONT}" font-size="11.5" font-weight="800" letter-spacing="2.6" fill="#bfefff">ROBOMASTER GRAND PRIX // 2026</text>
      <g transform="translate(2 98) skewX(-9)">
        <text x="5" y="6" font-family="{FONT}" font-size="62" font-weight="900" font-style="italic" letter-spacing="0.5" fill="#070a28" opacity="0.78">SPEED DUEL</text>
        <text x="0" y="0" font-family="{FONT}" font-size="62" font-weight="900" font-style="italic" letter-spacing="0.5" fill="url(#titleTextGrad)" stroke="#0a1133" stroke-width="1.2" paint-order="stroke">SPEED DUEL</text>
      </g>
      <rect x="0" y="104" width="430" height="2.6" rx="1.3" fill="url(#titleStroke)" opacity="0.88"/>
      <text x="2" y="131" font-family="{FONT}" font-size="15.5" font-weight="700" letter-spacing="1.4" fill="#d9edff">步兵机器人 × 笔记本电脑 · 极速追逐赛</text>
    </g>

    <!-- live telemetry board -->
    <g id="telemetry">
      <rect x="544" y="28" width="500" height="108" rx="20" fill="url(#panelGrad)" stroke="#6ee7ff" stroke-opacity="0.35" stroke-width="1.4"/>
      <rect x="566" y="34" width="456" height="2.4" rx="1.2" fill="url(#titleStroke)" opacity="0.55"/>
      <circle cx="564" cy="48" r="3.5" fill="#4de9ff">
        <animate attributeName="opacity" values="1;0.3;1" dur="0.8s" repeatCount="indefinite"/>
      </circle>
      <text x="574" y="52" font-family="{MONO}" font-size="10.5" font-weight="700" letter-spacing="2.2" fill="#9fd9ff">LIVE TRACKING</text>
      <text x="1026" y="52" text-anchor="end" font-family="{MONO}" font-size="10.5" font-weight="700" letter-spacing="1.6" fill="#ffd8e8">LAP 01 / 01</text>

      <!-- robot row -->
      <circle cx="577" cy="72" r="13" fill="#ff7a2f" stroke="#ffd88a" stroke-width="1.5"/>
      <text x="577" y="76" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="900" fill="#1c0a08">RM</text>
      <text x="598" y="69" font-family="{FONT}" font-size="14" font-weight="800" fill="#ffffff">RM-07 <tspan fill="#ffc46b">步兵</tspan></text>
      <text x="599" y="81.5" font-family="{MONO}" font-size="8.5" font-weight="700" letter-spacing="1.4" fill="#9bb7e8">INFANTRY</text>
      <rect x="680" y="63.5" width="{BAR_W}" height="12" rx="6" fill="#ffffff" fill-opacity="0.09"/>
      <path d="M 766.5 63.5 V 75.5 M 853 63.5 V 75.5 M 939.5 63.5 V 75.5" stroke="#ffffff" stroke-opacity="0.13" stroke-width="1.2"/>
      <rect x="680" y="63.5" width="0" height="12" rx="6" fill="url(#barRobot)">
        <animate attributeName="width" values="{bar_r}" keyTimes="{KT_MOTION}" dur="12s" repeatCount="indefinite"/>
      </rect>
      <rect x="683" y="65.6" width="40" height="2" rx="1" fill="#ffffff" opacity="0.35"/>

      <!-- laptop row -->
      <circle cx="577" cy="107" r="13" fill="#ff5fa8" stroke="#ffd1ea" stroke-width="1.5"/>
      <text x="577" y="111" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="900" fill="#260c1c">AI</text>
      <text x="598" y="104" font-family="{FONT}" font-size="14" font-weight="800" fill="#ffffff">NEONBOOK</text>
      <text x="599" y="116.5" font-family="{MONO}" font-size="8.5" font-weight="700" letter-spacing="1.4" fill="#9bb7e8">AI CHALLENGER</text>
      <rect x="680" y="98.5" width="{BAR_W}" height="12" rx="6" fill="#ffffff" fill-opacity="0.09"/>
      <path d="M 766.5 98.5 V 110.5 M 853 98.5 V 110.5 M 939.5 98.5 V 110.5" stroke="#ffffff" stroke-opacity="0.13" stroke-width="1.2"/>
      <rect x="680" y="98.5" width="0" height="12" rx="6" fill="url(#barLaptop)">
        <animate attributeName="width" values="{bar_l}" keyTimes="{KT_MOTION}" dur="12s" repeatCount="indefinite"/>
      </rect>
      <rect x="683" y="100.6" width="40" height="2" rx="1" fill="#ffffff" opacity="0.35"/>
    </g>

    <!-- live camera panel -->
    <g id="live-panel">
      <rect x="1322" y="28" width="230" height="84" rx="18" fill="url(#panelGrad)" stroke="#ff7fb3" stroke-opacity="0.35" stroke-width="1.4"/>
      <circle cx="1346" cy="51" r="5.5" fill="#ff4f6d">
        <animate attributeName="opacity" values="1;0.35;1" dur="1.2s" repeatCount="indefinite"/>
      </circle>
      <circle cx="1346" cy="51" r="8" fill="none" stroke="#ff4f6d" stroke-width="2">
        <animate attributeName="r" values="6;14;6" dur="1.2s" repeatCount="indefinite"/>
        <animate attributeName="opacity" values="0.8;0;0.8" dur="1.2s" repeatCount="indefinite"/>
      </circle>
      <text x="1360" y="56" font-family="{FONT}" font-size="14" font-weight="900" letter-spacing="2.5" fill="#ff8fa8">LIVE</text>
      <text x="1532" y="56" text-anchor="end" font-family="{FONT}" font-size="17" font-weight="900" font-style="italic" fill="#ffffff">LAP 01 / 01</text>
      <line x1="1338" y1="67" x2="1536" y2="67" stroke="#ffffff" stroke-opacity="0.12"/>
      <text x="1338" y="88" font-family="{MONO}" font-size="9.5" font-weight="700" letter-spacing="1.1" fill="#a9c4f0">FINAL SPRINT // 12s LOOP</text>
      <g transform="translate(1516 82)" fill="#8fe9ff" opacity="0.85">
        <rect x="0" y="4" width="4" height="5" rx="1"/>
        <rect x="6" y="1" width="4" height="8" rx="1"/>
        <rect x="12" y="-2" width="4" height="11" rx="1"/>
      </g>
    </g>
  </g>'''


def go_svg():
    return f'''
  <!-- GO! launch pop -->
  <g id="go-burst" transform="translate(800 248)">
    <g>
      <animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;0.040;0.042;0.058;0.068;1" dur="12s" repeatCount="indefinite"/>
      <g>
        <animateTransform attributeName="transform" type="scale" values="0.45;0.45;1.25;0.92;1.02;1.02" keyTimes="0;0.040;0.046;0.052;0.058;1" dur="12s" repeatCount="indefinite"/>
        <g transform="rotate(-6)">
          <!-- speed streaks -->
          <g fill="#ffd23f" opacity="0.85">
            <rect x="-252" y="-30" width="64" height="9" rx="4.5"/>
            <rect x="-276" y="-6" width="46" height="8" rx="4"/>
            <rect x="-234" y="18" width="52" height="8" rx="4"/>
            <rect x="186" y="-30" width="64" height="9" rx="4.5"/>
            <rect x="222" y="-6" width="46" height="8" rx="4"/>
            <rect x="186" y="18" width="52" height="8" rx="4"/>
          </g>
          <text x="6" y="52" text-anchor="middle" font-family="{FONT}" font-size="132" font-weight="900" font-style="italic" letter-spacing="2" fill="#360a20" opacity="0.65" stroke="#360a20" stroke-width="12" stroke-linejoin="round">GO!</text>
          <text x="0" y="44" text-anchor="middle" font-family="{FONT}" font-size="132" font-weight="900" font-style="italic" letter-spacing="2" fill="url(#goGrad)" stroke="#fff7dc" stroke-width="3.5" stroke-linejoin="round" paint-order="stroke">GO!</text>
        </g>
      </g>
    </g>
  </g>'''


def finish_burst_svg():
    rays = polar_polygon(0, 0, 20, 118, 334, phase=-90)
    inner = polar_polygon(0, 0, 20, 88, 252, phase=-81)
    sparks = [
        (-300, -90, 18), (-255, 95, 12), (268, -150, 16), (305, 60, 20),
        (92, -262, 14), (-95, -232, 11), (212, 185, 13), (-185, 200, 10),
    ]
    spark_svg = "".join(
        f'<g transform="translate({x} {y})"><path d="{star4(0, 0, s)}" fill="#fff4c2" stroke="#ffd23f" stroke-width="1">'
        f'<animateTransform attributeName="transform" type="scale" values="0.55;1.2;0.7;1.1;0.55" dur="0.6s" repeatCount="indefinite"/>'
        f'</path></g>'
        for (x, y, s) in sparks
    )
    return f'''
  <!-- ================= FINISH FLASH + BURST (behind racers) ================= -->
  <g id="finish-burst">
    <rect x="0" y="0" width="1600" height="900" fill="url(#finishFlash)" opacity="0">
      <animate attributeName="opacity" values="0;0;0.85;0.35;0;0" keyTimes="0;0.822;0.827;0.842;0.875;1" dur="12s" repeatCount="indefinite"/>
    </rect>
    <g transform="translate(1340 620)" opacity="0">
      <animate attributeName="opacity" values="0;0;0.95;0.8;0.45;0;0" keyTimes="0;0.820;0.829;0.86;0.93;0.975;1" dur="12s" repeatCount="indefinite"/>
      <g>
        <animateTransform attributeName="transform" type="rotate" from="0" to="30" dur="12s" repeatCount="indefinite"/>
        <g>
          <animateTransform attributeName="transform" type="scale" values="0.2;0.2;1.15;1;1.03;1.03" keyTimes="0;0.82;0.838;0.86;0.95;1" dur="12s" repeatCount="indefinite"/>
          <polygon points="{rays}" fill="url(#burstGrad)" opacity="0.9"/>
          <polygon points="{inner}" fill="none" stroke="#ffe9a8" stroke-width="2.5" stroke-dasharray="10 14" opacity="0.5"/>
        </g>
      </g>
      <g>
        <animateTransform attributeName="transform" type="scale" values="0.2;0.2;1.45;1.65;1.65" keyTimes="0;0.82;0.89;0.96;1" dur="12s" repeatCount="indefinite"/>
        <circle r="150" fill="none" stroke="#fff3b0" stroke-width="5" opacity="0.7"/>
        <circle r="210" fill="none" stroke="#ff7fb3" stroke-width="3" opacity="0.45"/>
      </g>
      {spark_svg}
    </g>
  </g>'''


def winner_banner_svg():
    return f'''
  <!-- ================= WINNER RIBBON ================= -->
  <g id="winner-banner" transform="translate(1284 190) rotate(-2)">
    <g>
      <animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;0.824;0.829;0.975;0.992;1" dur="12s" repeatCount="indefinite"/>
      <g>
        <animateTransform attributeName="transform" type="scale" values="0.25;0.25;1.18;0.93;1.04;1;1" keyTimes="0;0.824;0.834;0.844;0.853;0.863;1" dur="12s" repeatCount="indefinite"/>
        <path d="M -226 -20 L -176 -20 L -176 26 L -226 26 L -206 3 Z" fill="#ff4f9e" stroke="#2b0c22" stroke-width="3" stroke-linejoin="round"/>
        <path d="M 226 -20 L 176 -20 L 176 26 L 226 26 L 206 3 Z" fill="#ff4f9e" stroke="#2b0c22" stroke-width="3" stroke-linejoin="round"/>
        <rect x="-184" y="-34" width="368" height="64" rx="14" fill="url(#winRibbon)" stroke="#2b0c22" stroke-width="4"/>
        <rect x="-174" y="-27" width="348" height="5" rx="2.5" fill="#fff6dc" opacity="0.45"/>
        <path d="{star4(-154, 0, 11)}" fill="#fff3b0"/>
        <path d="{star4(154, 0, 11)}" fill="#fff3b0"/>
        <text x="4" y="16" text-anchor="middle" font-family="{FONT}" font-size="35" font-weight="900" font-style="italic" letter-spacing="0.5" fill="#2b0c22" opacity="0.55">RM-07 WINS!</text>
        <text x="0" y="12" text-anchor="middle" font-family="{FONT}" font-size="35" font-weight="900" font-style="italic" letter-spacing="0.5" fill="#ffffff">RM-07 WINS!</text>
        <rect x="-160" y="38" width="320" height="26" rx="13" fill="#07102e" fill-opacity="0.94" stroke="#7fe9ff" stroke-opacity="0.6" stroke-width="1.2"/>
        <text x="0" y="55.5" text-anchor="middle" font-family="{FONT}" font-size="13" font-weight="700" letter-spacing="1" fill="#eaf7ff">步兵机器人率先冲线 · 09.9s</text>
      </g>
    </g>
  </g>'''


def confetti_svg():
    rnd = random.Random(2026)
    cols = ["#ffd23f", "#ff5fa8", "#4de9ff", "#ffffff", "#ff8a2a", "#b48cff", "#3bffad"]
    pieces = []
    for i in range(46):
        sx = rnd.uniform(1000, 1545)
        sy = rnd.uniform(335, 445)
        k = rnd.uniform(0.824, 0.850)
        k2 = k + rnd.uniform(0.015, 0.022)
        k3 = min(0.984, k + rnd.uniform(0.105, 0.150))
        ux = rnd.uniform(-80, 80)
        uy = rnd.uniform(-155, -85)
        ex = ux + rnd.uniform(-170, 230)
        ey = rnd.uniform(190, 455)
        col = rnd.choice(cols)
        a0 = rnd.uniform(0, 360)
        spin = rnd.uniform(360, 1080) * rnd.choice([-1, 1])
        if i % 6 == 0:
            w, h = rnd.uniform(4, 7), rnd.uniform(17, 31)
        elif i % 7 == 3:
            w, h = rnd.uniform(7, 11), rnd.uniform(7, 11)
            col = rnd.choice(["#ffd23f", "#4de9ff", "#ff5fa8"])
            pieces.append(f'''
    <g transform="translate({sx:.1f} {sy:.1f})">
      <g>
        <animateTransform attributeName="transform" type="translate" dur="12s" repeatCount="indefinite" keyTimes="0;{k:.4f};{k2:.4f};{k3:.4f};1" values="0 0;0 0;{ux:.1f} {uy:.1f};{ex:.1f} {ey:.1f};{ex:.1f} {ey:.1f}"/>
        <circle r="{w * 0.5:.1f}" fill="{col}" opacity="0.95"/>
      </g>
    </g>''')
            continue
        if i % 9 == 5:
            shape = f'<polygon points="0,{-w * 0.8:.1f} {w * 0.8:.1f},{w * 0.6:.1f} {-w * 0.8:.1f},{w * 0.6:.1f}" fill="{col}" opacity="0.95"/>'
        else:
            shape = f'<rect x="{-w / 2:.1f}" y="{-h / 2:.1f}" width="{w:.1f}" height="{h:.1f}" rx="1.2" fill="{col}" opacity="0.95"/>'
        pieces.append(f'''
    <g transform="translate({sx:.1f} {sy:.1f})">
      <g>
        <animateTransform attributeName="transform" type="translate" dur="12s" repeatCount="indefinite" keyTimes="0;{k:.4f};{k2:.4f};{k3:.4f};1" values="0 0;0 0;{ux:.1f} {uy:.1f};{ex:.1f} {ey:.1f};{ex:.1f} {ey:.1f}"/>
        <g>
          <animateTransform attributeName="transform" type="rotate" dur="12s" repeatCount="indefinite" keyTimes="0;{k:.4f};1" values="{a0:.0f};{a0:.0f};{a0 + spin:.0f}"/>
          {shape}
        </g>
      </g>
    </g>''')
    return f'''
  <!-- ================= CONFETTI ================= -->
  <g id="confetti" opacity="0">
    <animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;0.825;0.834;0.955;0.975;1" dur="12s" repeatCount="indefinite"/>
    {''.join(pieces)}
  </g>'''


def loop_overlay_svg():
    return f'''
  <!-- ================= LOOP TRANSITION CARD ================= -->
  <g id="loop-wipe">
    <g>
      <animateTransform attributeName="transform" type="translate" dur="12s" repeatCount="indefinite" keyTimes="0;0.900;0.955;1" values="-2240 0;-2240 0;0 0;0 0"/>
      <polygon points="-240,0 1660,0 1900,900 -20,900" fill="url(#wipeGrad)"/>
      <polygon points="-240,0 1660,0 1900,900 -20,900" fill="url(#checker)" opacity="0.035"/>
      <circle cx="800" cy="430" r="430" fill="url(#sunGlow)" opacity="0.45"/>
      <polygon points="1660,0 1700,0 1940,900 1900,900" fill="url(#titleStroke)"/>
      <polygon points="1598,0 1632,0 1872,900 1838,900" fill="#ffffff" opacity="0.08"/>
      <g opacity="0.5" fill="none" stroke-linecap="round">
        <path d="M 80 740 H 660 M 80 772 H 520 M 80 804 H 700" stroke="#4de9ff" stroke-width="2.5" opacity="0.35"/>
        <path d="M 920 130 H 1500 M 1060 162 H 1500 M 880 194 H 1380" stroke="#ff7fb3" stroke-width="2.5" opacity="0.28"/>
      </g>
      <g>
        <animate attributeName="opacity" values="0;0;1;1" keyTimes="0;0.955;0.966;1" dur="12s" repeatCount="indefinite"/>
        <g transform="translate(800 190)">
          <rect x="-122" y="-14" width="244" height="28" rx="14" fill="#07102e" stroke="#4de9ff" stroke-opacity="0.5" stroke-width="1.2"/>
          <text x="0" y="5" text-anchor="middle" font-family="{MONO}" font-size="11.5" font-weight="700" letter-spacing="2.4" fill="#bfefff">NEXT HEAT // LOOP</text>
        </g>
        <g transform="translate(800 402)">
          <text x="6" y="30" text-anchor="middle" font-family="{FONT}" font-size="122" font-weight="900" font-style="italic" letter-spacing="2" fill="#04061a" opacity="0.6">NEXT LAP</text>
          <text x="0" y="24" text-anchor="middle" font-family="{FONT}" font-size="122" font-weight="900" font-style="italic" letter-spacing="2" fill="url(#titleTextGrad)" stroke="#0a1133" stroke-width="1.5" paint-order="stroke">NEXT LAP</text>
        </g>
        <text x="800" y="492" text-anchor="middle" font-family="{FONT}" font-size="24" font-weight="800" letter-spacing="8" fill="#bfeaff">下一轮发车准备中</text>
        <rect x="620" y="548" width="360" height="10" rx="5" fill="#ffffff" fill-opacity="0.12" stroke="#6ee7ff" stroke-opacity="0.35"/>
        <rect x="620" y="548" width="0" height="10" rx="5" fill="url(#titleStroke)">
          <animate attributeName="width" values="0;0;360;360" keyTimes="0;0.958;0.992;1" dur="12s" repeatCount="indefinite"/>
        </rect>
        <text x="800" y="588" text-anchor="middle" font-family="{MONO}" font-size="12" font-weight="700" letter-spacing="3" fill="#8fc7ff">RESETTING TRACK // STARTING GRID</text>
        <g transform="translate(800 668)" fill="none" stroke="#4de9ff" stroke-width="2.5" stroke-linecap="round" opacity="0.8">
          <path d="M -170 0 H -110 M -100 0 H -40 M 90 0 H 150 M 160 0 H 220"/>
          <path d="M 232 0 l -12 -8 v 16 Z" fill="#4de9ff" stroke="none"/>
        </g>
      </g>
    </g>
  </g>'''


RACERS_SVG = laptop_svg() + robot_svg()
BURST_SVG = finish_burst_svg() + winner_banner_svg()
CONFETTI_SVG = confetti_svg()
HUD_SVG = hud_svg() + go_svg()
OVERLAY_SVG = loop_overlay_svg()


def defs_svg():
    return f'''
  <defs>
    <!-- sky + atmosphere -->
    <linearGradient id="skyGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#04061a"/>
      <stop offset="0.24" stop-color="#10103e"/>
      <stop offset="0.47" stop-color="#361368"/>
      <stop offset="0.67" stop-color="#7b1f78"/>
      <stop offset="0.84" stop-color="#d93a76"/>
      <stop offset="1" stop-color="#ff9a58"/>
    </linearGradient>
    <radialGradient id="sunGlow" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stop-color="#ffe27a" stop-opacity="0.62"/>
      <stop offset="0.32" stop-color="#ff7d64" stop-opacity="0.34"/>
      <stop offset="0.65" stop-color="#a12d92" stop-opacity="0.16"/>
      <stop offset="1" stop-color="#a12d92" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="sunGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#fff9a8"/>
      <stop offset="0.45" stop-color="#ffc24a"/>
      <stop offset="1" stop-color="#ff5f78"/>
    </linearGradient>
    <mask id="sunMask" maskUnits="userSpaceOnUse" x="640" y="180" width="320" height="300">
      <circle cx="800" cy="322" r="116" fill="#ffffff"/>
      <g fill="#000000">
        <rect x="660" y="350" width="280" height="6"/>
        <rect x="660" y="365" width="280" height="8"/>
        <rect x="660" y="382" width="280" height="10"/>
        <rect x="660" y="401" width="280" height="12"/>
        <rect x="660" y="422" width="280" height="15"/>
      </g>
    </mask>
    <radialGradient id="lampGlow" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stop-color="#fff8cf" stop-opacity="0.95"/>
      <stop offset="0.35" stop-color="#ffe28a" stop-opacity="0.55"/>
      <stop offset="1" stop-color="#ffcf5c" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="roofGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#33236f"/>
      <stop offset="0.55" stop-color="#191341"/>
      <stop offset="1" stop-color="#080d24"/>
    </linearGradient>
    <linearGradient id="roofEdge" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#5a3dff"/>
      <stop offset="0.5" stop-color="#ff5c9e"/>
      <stop offset="1" stop-color="#38e8ff"/>
    </linearGradient>
    <linearGradient id="standShade" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#04061a" stop-opacity="0.72"/>
      <stop offset="0.22" stop-color="#04061a" stop-opacity="0.08"/>
      <stop offset="0.72" stop-color="#04061a" stop-opacity="0.04"/>
      <stop offset="1" stop-color="#04061a" stop-opacity="0.62"/>
    </linearGradient>
    <linearGradient id="beamGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#fff2b8" stop-opacity="0.30"/>
      <stop offset="0.6" stop-color="#ffe9a8" stop-opacity="0.08"/>
      <stop offset="1" stop-color="#ffe9a8" stop-opacity="0"/>
    </linearGradient>
    {crowd_patterns()}

    <!-- track -->
    <linearGradient id="trackGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#202250"/>
      <stop offset="0.42" stop-color="#161940"/>
      <stop offset="1" stop-color="#0a0d26"/>
    </linearGradient>
    <linearGradient id="floorGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#0a0e27"/>
      <stop offset="1" stop-color="#030512"/>
    </linearGradient>
    <radialGradient id="startAura" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stop-color="#4ff2ff" stop-opacity="0.16"/>
      <stop offset="1" stop-color="#4ff2ff" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="finishAura" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stop-color="#ffb347" stop-opacity="0.20"/>
      <stop offset="1" stop-color="#ffb347" stop-opacity="0"/>
    </radialGradient>
    <pattern id="checker" width="20" height="20" patternUnits="userSpaceOnUse">
      <rect width="20" height="20" fill="#f4f8ff"/>
      <rect width="10" height="10" fill="#0b1230"/>
      <rect x="10" y="10" width="10" height="10" fill="#0b1230"/>
    </pattern>
    <pattern id="curb" width="72" height="18" patternUnits="userSpaceOnUse">
      <rect width="72" height="18" fill="#f7f2ec"/>
      <polygon points="0,18 17,0 53,0 36,18" fill="#ff3b57"/>
      <polygon points="0,18 17,0 20,0 3,18" fill="#ffffff" opacity="0.3"/>
    </pattern>
    <linearGradient id="curbShade" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#ffffff" stop-opacity="0.18"/>
      <stop offset="0.5" stop-color="#000000" stop-opacity="0"/>
      <stop offset="1" stop-color="#000000" stop-opacity="0.30"/>
    </linearGradient>
    <linearGradient id="postGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#0b1434"/>
      <stop offset="0.5" stop-color="#2a3c72"/>
      <stop offset="1" stop-color="#0b1434"/>
    </linearGradient>
    <linearGradient id="beamStroke" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#4ff2ff"/>
      <stop offset="0.5" stop-color="#ffb347"/>
      <stop offset="1" stop-color="#ff5f9e"/>
    </linearGradient>
    <radialGradient id="redGlow" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stop-color="#ff3b55" stop-opacity="0.9"/>
      <stop offset="0.45" stop-color="#ff3b55" stop-opacity="0.32"/>
      <stop offset="1" stop-color="#ff3b55" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="amberGlow" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stop-color="#ffd23f" stop-opacity="0.9"/>
      <stop offset="0.45" stop-color="#ffd23f" stop-opacity="0.32"/>
      <stop offset="1" stop-color="#ffd23f" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="greenGlow" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stop-color="#3bffad" stop-opacity="0.95"/>
      <stop offset="0.45" stop-color="#3bffad" stop-opacity="0.34"/>
      <stop offset="1" stop-color="#3bffad" stop-opacity="0"/>
    </radialGradient>

    <!-- UI -->
    <linearGradient id="titleStroke" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#4ff2ff"/>
      <stop offset="0.5" stop-color="#ff6fb5"/>
      <stop offset="1" stop-color="#ffb347"/>
    </linearGradient>
    <linearGradient id="titleTextGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#ffffff"/>
      <stop offset="0.55" stop-color="#e6f6ff"/>
      <stop offset="1" stop-color="#9fd9ff"/>
    </linearGradient>
    <linearGradient id="wipeGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#060b26"/>
      <stop offset="0.52" stop-color="#1a0f4e"/>
      <stop offset="1" stop-color="#3a1160"/>
    </linearGradient>

    <!-- shared racer bits -->
    <radialGradient id="shadowGrad" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stop-color="#02040f" stop-opacity="0.62"/>
      <stop offset="0.65" stop-color="#02040f" stop-opacity="0.34"/>
      <stop offset="1" stop-color="#02040f" stop-opacity="0"/>
    </radialGradient>
    {ui_defs_svg()}
    {racer_defs_svg()}
  </defs>'''


def build():
    parts = [
        f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 900" width="1600" height="900" role="img" aria-labelledby="svgTitle svgDesc">
  <title id="svgTitle">RoboMaster 步兵机器人与笔记本电脑赛道竞速循环动画</title>
  <desc id="svgDesc">一台结构清晰的 RoboMaster 步兵机器人与一台拟人化笔记本电脑在霓虹赛道上你追我赶，最终机器人率先冲过终点线。循环动画，全部由 SVG 绘制。</desc>
  {defs_svg()}
  {background_svg()}
  {BURST_SVG}
  {RACERS_SVG}
  {CONFETTI_SVG}
  {HUD_SVG}
  {OVERLAY_SVG}
</svg>''',
    ]
    return "\n".join(parts)


if __name__ == "__main__":
    svg = build()
    out = os.path.join(HERE, "robomaster-race.svg")
    with open(out, "w", encoding="utf-8") as f:
        f.write(svg)
    print("wrote", out, len(svg), "chars")
