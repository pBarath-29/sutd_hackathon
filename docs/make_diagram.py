import sys, os

out_svg = sys.argv[1]
W, H = 1500, 900
s = []
a = s.append

a(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
  'font-family="Segoe UI, Arial, sans-serif">')
a('''<defs>
<linearGradient id="metal" x1="0" y1="0" x2="0" y2="1">
 <stop offset="0" stop-color="#f0f0f0"/><stop offset="0.5" stop-color="#9e9e9e"/><stop offset="1" stop-color="#e0e0e0"/>
</linearGradient>
<filter id="sh" x="-10%" y="-10%" width="120%" height="130%"><feDropShadow dx="0" dy="3" stdDeviation="4" flood-opacity="0.25"/></filter>
</defs>''')
a(f'<rect width="{W}" height="{H}" fill="#e6e6e6"/>')

# ---------- Title ----------
a('<text x="60" y="68" font-size="32" font-weight="700" fill="#1f2937">KampungPing · Hardware Setup</text>')
a('<text x="60" y="100" font-size="17" fill="#4b5563">ESP32-S3-DevKitC-1 + 3 sensors from the 37-in-1 kit · one board, no soldering</text>')

# ---------- Power rail strip (breadboard rail) ----------
RX0, RX1, RY0, RY1 = 598, 664, 150, 745
NEG_X, POS_X = 620, 642
a(f'<rect x="{RX0}" y="{RY0}" width="{RX1-RX0}" height="{RY1-RY0}" rx="8" fill="#f7f7f7" stroke="#cfcfcf" filter="url(#sh)"/>')
a(f'<line x1="{RX0+8}" y1="{RY0+28}" x2="{RX0+8}" y2="{RY1-10}" stroke="#2563eb" stroke-width="2"/>')
a(f'<line x1="{RX1-8}" y1="{RY0+28}" x2="{RX1-8}" y2="{RY1-10}" stroke="#dc2626" stroke-width="2"/>')
a(f'<text x="{NEG_X}" y="{RY0+21}" font-size="20" font-weight="700" fill="#2563eb" text-anchor="middle">−</text>')
a(f'<text x="{POS_X}" y="{RY0+21}" font-size="20" font-weight="700" fill="#dc2626" text-anchor="middle">+</text>')
for y in range(185, 736, 15):
    for x in (NEG_X, POS_X):
        a(f'<rect x="{x-3}" y="{y-3}" width="6" height="6" fill="#8f8f8f"/>')
a(f'<text x="{(RX0+RX1)/2}" y="{RY1+22}" font-size="13" fill="#6b7280" text-anchor="middle">breadboard rails</text>')

# ---------- ESP32-S3 DevKitC-1 ----------
BX, BY, BW, BH = 800, 150, 230, 620
LPX, RPX = 815, 1015
def py(i): return 190 + i * 25
left = ["3V3","3V3","RST","4","5","6","7","15","16","17","18","8","3","46","9","10","11","12","13","14","5V","G"]
right = ["G","TX","RX","1","2","42","41","40","39","38","37","36","35","0","45","48","47","21","20","19","G","G"]
used_left = {0, 5, 6, 8, 21}

# antenna
a(f'<rect x="840" y="110" width="150" height="50" fill="#3d3d3d"/>')
a('<polyline points="850,150 850,122 875,122 875,145 895,145 895,122 915,122 915,145 935,145 935,122 955,122 955,145 975,145 975,125" '
  'fill="none" stroke="#6b6b6b" stroke-width="3"/>')
a(f'<rect x="{BX}" y="{BY}" width="{BW}" height="{BH}" rx="6" fill="#2f2f2f" filter="url(#sh)"/>')
# module shield
a('<text x="915" y="171" font-size="11" fill="#bdbdbd" text-anchor="middle" font-family="Georgia, serif">ESP32-S3-WROOM-1</text>')
a('<rect x="862" y="178" width="106" height="125" fill="#d4d4d4"/>')
a('<circle cx="915" cy="240" r="30" fill="#bdbdbd"/>')
for r in (10, 18, 25):
    a(f'<path d="M {915-r*0.7} {248-r*0.7} A {r} {r} 0 0 1 {915+r*0.7} {248-r*0.7}" fill="none" stroke="#8a8a8a" stroke-width="4" stroke-linecap="round"/>')
a('<circle cx="915" cy="250" r="4" fill="#8a8a8a"/>')
# chips & parts
a('<rect x="895" y="345" width="38" height="62" fill="#111"/>')
a('<rect x="952" y="378" width="9" height="15" fill="#e5e5e5"/>')
a('<text x="878" y="462" font-size="10" fill="#e5e5e5" text-anchor="middle">RGB</text>')
a('<rect x="868" y="468" width="20" height="20" fill="#f5f5f5"/><circle cx="878" cy="478" r="5" fill="#d6c6a8"/>')
a('<rect x="900" y="525" width="44" height="44" fill="#151515"/>')
for lbl, x in (("BOOT", 885), ("RESET", 955)):
    a(f'<text x="{x}" y="636" font-size="10" fill="#e5e5e5" text-anchor="middle">{lbl}</text>')
    a(f'<rect x="{x-18}" y="642" width="36" height="24" fill="#9e9e9e"/><rect x="{x-12}" y="649" width="24" height="10" rx="5" fill="#111"/>')
# USB ports
for lbl, x in (("UART", 862), ("USB", 968)):
    a(f'<text x="{x}" y="752" font-size="11" fill="#e5e5e5" text-anchor="middle">{lbl}</text>')
    a(f'<rect x="{x-32}" y="760" width="64" height="42" fill="url(#metal)" stroke="#888"/>')
a('<path d="M 862 812 l -10 18 h 20 z" fill="#16a34a"/>')
a('<text x="862" y="848" font-size="13" font-weight="600" fill="#16a34a" text-anchor="middle">plug cable here</text>')

# pins
for i, lbl in enumerate(left):
    y = py(i)
    hl = i in used_left
    a(f'<rect x="{LPX-9}" y="{y-5}" width="18" height="10" rx="5" fill="#f2c230" stroke="{"#22c55e" if hl else "#b88f16"}" stroke-width="{3 if hl else 1}"/>')
    a(f'<text x="{LPX+14}" y="{y+4}" font-size="11" fill="#f5f5f5" font-weight="{700 if hl else 400}">{lbl}</text>')
for i, lbl in enumerate(right):
    y = py(i)
    a(f'<rect x="{RPX-9}" y="{y-5}" width="18" height="10" rx="5" fill="#f2c230" stroke="#b88f16"/>')
    a(f'<text x="{RPX-14}" y="{y+4}" font-size="11" fill="#f5f5f5" text-anchor="end">{lbl}</text>')

# ---------- Sensor modules ----------
MX0, MX1 = 140, 390
PIN_END = 420
mods = [
    # top y, label, pins (name, y), drawing kind, tag, color
    (220, "Tilt switch", [("S", 255), ("+", 280), ("−", 305)], "tilt", "KETTLE", "#f59e0b"),
    (400, "Avoid (IR obstacle)", [("OUT", 435), ("VCC", 460), ("GND", 485)], "avoid", "BATHROOM DOORWAY", "#2563eb"),
    (580, "Button", [("S", 615), ("+", 640), ("−", 665)], "button", "BEDROOM", "#16a34a"),
]
for top, name, pins, kind, tag, col in mods:
    h = 110
    a(f'<rect x="{MX0}" y="{top-34}" rx="13" width="{len(tag)*10.5+30}" height="26" fill="{col}"/>')
    a(f'<text x="{MX0+14}" y="{top-15}" font-size="14" font-weight="700" fill="#fff">{tag}</text>')
    a(f'<rect x="{MX0}" y="{top}" width="{MX1-MX0}" height="{h}" rx="6" fill="#1c1c1c" filter="url(#sh)"/>')
    a(f'<circle cx="{MX0+12}" cy="{top+12}" r="5" fill="#e6e6e6"/><circle cx="{MX0+12}" cy="{top+h-12}" r="5" fill="#e6e6e6"/>')
    a(f'<text x="{MX0+28}" y="{top+h-10}" font-size="13" fill="#e5e5e5">{name}</text>')
    if kind == "tilt":
        a(f'<rect x="{MX0+40}" y="{top+28}" width="120" height="34" rx="17" fill="url(#metal)" stroke="#777"/>')
        a(f'<line x1="{MX0+20}" y1="{top+45}" x2="{MX0+40}" y2="{top+45}" stroke="#bbb" stroke-width="3"/>')
        a(f'<line x1="{MX0+160}" y1="{top+45}" x2="{MX0+185}" y2="{top+45}" stroke="#bbb" stroke-width="3"/>')
    elif kind == "avoid":
        a(f'<rect x="{MX0-28}" y="{top+18}" width="40" height="22" rx="11" fill="#e8e8f0" stroke="#999"/>')
        a(f'<rect x="{MX0-28}" y="{top+50}" width="40" height="22" rx="11" fill="#2b2b2b" stroke="#777"/>')
        a(f'<text x="{MX0+22}" y="{top+33}" font-size="10" fill="#aaa">IR out</text>')
        a(f'<text x="{MX0+22}" y="{top+65}" font-size="10" fill="#aaa">IR in</text>')
        a(f'<rect x="{MX0+95}" y="{top+22}" width="34" height="34" fill="#2b6cb0"/><circle cx="{MX0+112}" cy="{top+39}" r="10" fill="#e5e7eb"/>')
        a(f'<path d="M {MX0+106} {top+39} h 12 M {MX0+112} {top+33} v 12" stroke="#555" stroke-width="2"/>')
        a(f'<text x="{MX0+112}" y="{top+70}" font-size="10" fill="#aaa" text-anchor="middle">range knob</text>')
        a(f'<circle cx="{MX0+165}" cy="{top+38}" r="5" fill="#ef4444"/>')
        a(f'<text x="{MX0+165}" y="{top+58}" font-size="10" fill="#aaa" text-anchor="middle">LED</text>')
    else:
        a(f'<rect x="{MX0+60}" y="{top+16}" width="56" height="56" fill="#3a3a3a" stroke="#111"/>')
        a(f'<circle cx="{MX0+88}" cy="{top+44}" r="19" fill="#0f0f0f" stroke="#555" stroke-width="2"/>')
        for dx, dy in ((6, 6), (50, 6), (6, 50), (50, 50)):
            a(f'<circle cx="{MX0+60+dx}" cy="{top+16+dy}" r="2.5" fill="#111"/>')
    for pname, y in pins:
        a(f'<rect x="{MX1}" y="{y-3}" width="{PIN_END-MX1}" height="6" fill="#c9c9c9"/>')
        a(f'<rect x="{MX1-8}" y="{y-7}" width="10" height="14" fill="#111"/>')
        a(f'<text x="{MX1-14}" y="{y+5}" font-size="13" font-weight="700" fill="#fff" text-anchor="end">{pname}</text>')

# ---------- Wires ----------
RED, BLACK = "#e53935", "#222222"
def wire(points, color):
    d = "M " + " L ".join(f"{x} {y}" for x, y in points)
    a(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>')
def dot(x, y):
    a(f'<circle cx="{x}" cy="{y}" r="5" fill="#22c55e" stroke="#15803d" stroke-width="1.5"/>')

# power from modules to rails (drawn first, under signal wires)
for top, name, pins, kind, tag, col in mods:
    (_, ys), (_, yp), (_, yn) = pins
    wire([(PIN_END, yp), (POS_X, yp)], RED); dot(PIN_END, yp); dot(POS_X, yp)
    wire([(PIN_END, yn), (NEG_X, yn)], BLACK); dot(PIN_END, yn); dot(NEG_X, yn)

# ESP 3V3 -> + rail, G -> - rail
wire([(LPX, py(0)), (POS_X, py(0))], RED); dot(LPX, py(0)); dot(POS_X, py(0))
wire([(LPX, py(21)), (NEG_X, py(21))], BLACK); dot(LPX, py(21)); dot(NEG_X, py(21))

# signal wires
sig = [(mods[0], 5, 720), (mods[1], 6, 742), (mods[2], 8, 764)]
for (top, name, pins, kind, tag, col), pin_idx, turn_x in sig:
    ys = pins[0][1]
    wire([(PIN_END, ys), (turn_x, ys), (turn_x, py(pin_idx)), (LPX, py(pin_idx))], col)
    dot(PIN_END, ys); dot(LPX, py(pin_idx))

# ---------- Connections card ----------
CX, CY, CW, CH = 1085, 150, 380, 590
a(f'<rect x="{CX}" y="{CY}" width="{CW}" height="{CH}" rx="14" fill="#ffffff" filter="url(#sh)"/>')
a(f'<text x="{CX+24}" y="{CY+42}" font-size="21" font-weight="700" fill="#1f2937">Connections</text>')
rows = [
    ("#f59e0b", "Tilt  S", "GPIO 6", "kettle"),
    ("#2563eb", "Avoid  OUT", "GPIO 7", "bathroom"),
    ("#16a34a", "Button  S", "GPIO 16", "bedroom"),
    (RED, "every  + / VCC", "+ rail ← 3V3", ""),
    (BLACK, "every  − / GND", "− rail ← G", ""),
]
y = CY + 82
for col, frm, to, note in rows:
    a(f'<rect x="{CX+24}" y="{y-12}" width="30" height="8" rx="4" fill="{col}"/>')
    a(f'<text x="{CX+66}" y="{y-3}" font-size="15" font-weight="600" fill="#111827">{frm}</text>')
    a(f'<text x="{CX+CW-24}" y="{y-3}" font-size="15" font-weight="700" fill="#111827" text-anchor="end">→ {to}</text>')
    if note:
        a(f'<text x="{CX+66}" y="{y+15}" font-size="12" fill="#6b7280">{note}</text>')
    y += 44
a(f'<line x1="{CX+24}" y1="{y-6}" x2="{CX+CW-24}" y2="{y-6}" stroke="#e5e7eb" stroke-width="2"/>')
a(f'<text x="{CX+24}" y="{y+22}" font-size="16" font-weight="700" fill="#1f2937">Before you power on</text>')
tips = [
    "Use 3V3, NOT 5V (pins are 3.3 V only)",
    "Pin order differs between modules: follow",
    "   the labels printed on each board",
    "Cable goes in the UART port",
    "Press RESET with the kettle upright, the",
    "   button released, nothing at the doorway",
    "Unplug the board while rewiring",
]
ty = y + 50
for t in tips:
    bullet = not t.startswith("   ")
    if bullet:
        a(f'<circle cx="{CX+30}" cy="{ty-5}" r="3.5" fill="#22c55e"/>')
    a(f'<text x="{CX+42}" y="{ty}" font-size="14" fill="#374151">{t.strip()}</text>')
    ty += 24

# data flow strip
fy = CY + CH - 58
a(f'<rect x="{CX+16}" y="{fy}" width="{CW-32}" height="44" rx="10" fill="#f0fdf4" stroke="#bbf7d0"/>')
a(f'<text x="{CX+CW/2}" y="{fy+28}" font-size="14" font-weight="600" fill="#166534" text-anchor="middle">ESP32 → phone hotspot (2.4 GHz) → Telegram</text>')

a('</svg>')
open(out_svg, "w", encoding="utf-8").write("\n".join(s))
print("wrote", out_svg)
