"""True-scale wiring diagram for KampungPing on a 400-point half-size breadboard.

All units are millimetres. The SVG is 297 x 210 mm (A4 landscape), so printing
it at 100% scale gives a 1:1 breadboard you can lay your real one on.

Usage:  python make_breadboard_diagram.py out.svg
"""
import sys

out_svg = sys.argv[1]
P = 2.54                      # hole pitch
W, H = 297, 210               # A4 landscape
s = []
a = s.append

a(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}" '
  'font-family="Segoe UI, Arial, sans-serif">')
a('<defs><filter id="sh" x="-10%" y="-10%" width="120%" height="130%">'
  '<feDropShadow dx="0" dy="0.5" stdDeviation="0.7" flood-opacity="0.25"/></filter></defs>')
a(f'<rect width="{W}" height="{H}" fill="#ffffff"/>')

# ---------------------------------------------------------------- title
a('<text x="12" y="15" font-size="6.5" font-weight="700" fill="#111827">KampungPing · Breadboard Wiring (actual size)</text>')
a('<text x="12" y="21.5" font-size="3.2" fill="#4b5563">400-point half-size breadboard · ESP32-S3-DevKitC-1 · '
  'print on A4 landscape at 100% scale and the breadboard is 1:1</text>')

# ---------------------------------------------------------------- breadboard geometry
BX, BY, BW, BH = 30, 82, 82.5, 54.5
def colx(c):                 # column 1..30
    return BX + 4.5 + (c - 1) * P
ROW = {}
for i, r in enumerate("abcde"):
    ROW[r] = BY + 13.5 + i * P
for i, r in enumerate("fghij"):
    ROW[r] = ROW["e"] + 3 * P + i * P
TOP_POS, TOP_NEG = BY + 4.5, BY + 4.5 + P          # top rails: + (red line side), - (blue line side)
BOT_NEG, BOT_POS = BY + BH - 4.5 - P, BY + BH - 4.5
RAIL_COLS = [c for g in range(5) for c in range(2 + g * 6, 7 + g * 6)]   # 2-6, 8-12, 14-18, 20-24, 26-30

a(f'<rect x="{BX}" y="{BY}" width="{BW}" height="{BH}" rx="1.5" fill="#f4f3ee" stroke="#cfcac0" stroke-width="0.3" filter="url(#sh)"/>')
# rail stripes
a(f'<line x1="{BX+3}" y1="{TOP_POS-2}" x2="{BX+BW-3}" y2="{TOP_POS-2}" stroke="#dc2626" stroke-width="0.4"/>')
a(f'<line x1="{BX+3}" y1="{TOP_NEG+2}" x2="{BX+BW-3}" y2="{TOP_NEG+2}" stroke="#2563eb" stroke-width="0.4"/>')
a(f'<line x1="{BX+3}" y1="{BOT_NEG-2}" x2="{BX+BW-3}" y2="{BOT_NEG-2}" stroke="#2563eb" stroke-width="0.4"/>')
a(f'<line x1="{BX+3}" y1="{BOT_POS+2}" x2="{BX+BW-3}" y2="{BOT_POS+2}" stroke="#dc2626" stroke-width="0.4"/>')
for y, sym, col in ((TOP_POS, "+", "#dc2626"), (TOP_NEG, "−", "#2563eb"), (BOT_NEG, "−", "#2563eb"), (BOT_POS, "+", "#dc2626")):
    a(f'<text x="{BX+1.6}" y="{y+1}" font-size="2.6" font-weight="700" fill="{col}" text-anchor="middle">{sym}</text>')
    a(f'<text x="{BX+BW-1.6}" y="{y+1}" font-size="2.6" font-weight="700" fill="{col}" text-anchor="middle">{sym}</text>')
# centre channel
a(f'<rect x="{BX+2}" y="{ROW["e"]+1.6}" width="{BW-4}" height="{3*P-3.2}" fill="#e4e1d8"/>')
# holes
def hole(x, y):
    a(f'<rect x="{x-0.5}" y="{y-0.5}" width="1" height="1" fill="#5b5b5b"/>')
for c in RAIL_COLS:
    for y in (TOP_POS, TOP_NEG, BOT_NEG, BOT_POS):
        hole(colx(c), y)
for c in range(1, 31):
    for r in "abcdefghij":
        hole(colx(c), ROW[r])
# numbers + letters
for c in (1, 5, 10, 15, 20, 25, 30):
    a(f'<text x="{colx(c)}" y="{ROW["a"]-1.8}" font-size="1.8" fill="#6b7280" text-anchor="middle">{c}</text>')
    a(f'<text x="{colx(c)}" y="{ROW["j"]+3.3}" font-size="1.8" fill="#6b7280" text-anchor="middle">{c}</text>')
for r in "abcdefghij":
    a(f'<text x="{BX+1.8}" y="{ROW[r]+0.65}" font-size="1.8" fill="#6b7280" text-anchor="middle">{r}</text>')
    a(f'<text x="{BX+BW-1.8}" y="{ROW[r]+0.65}" font-size="1.8" fill="#6b7280" text-anchor="middle">{r}</text>')

# ---------------------------------------------------------------- sensor modules (above the breadboard)
PIN_BOTTOM = 66.0            # module PCB bottom edge
PIN_TIP = 69.5
modules = [
    # name, room tag, colour, pin labels (signal, +, -, [unused]), pin columns, signal target col, size (w,h), kind, tag lift
    ("Button",      "BEDROOM",       "#16a34a", ("S", "+", "−"),         (2, 3, 4),          1,  (15, 18.5), "button", 6.2),
    ("Tracking",    "BATHROOM DOOR", "#2563eb", ("S", "V+", "G"),        (8, 9, 10),         7,  (14, 21),   "track",  10.5),
    ("Touch",       "CALL ME PAD",   "#9333ea", ("D0", "+", "G", "A0"),  (14, 15, 16, 17),   13, (12, 19),   "touch",  19),
    ("Tilt switch", "KETTLE",        "#f59e0b", ("S", "+", "−"),         (20, 21, 22),       19, (13, 18.5), "tilt",   6.2),
]
for name, tag, col, plabels, pcols, scol, (mw, mh), kind, lift in modules:
    cx = (colx(pcols[0]) + colx(pcols[-1])) / 2
    x0, y0 = cx - mw / 2, PIN_BOTTOM - mh
    tw = len(tag) * 1.75 + 3
    ty0 = y0 - lift
    a(f'<rect x="{cx - tw/2}" y="{ty0}" width="{tw}" height="4.2" rx="2.1" fill="{col}"/>')
    a(f'<text x="{cx}" y="{ty0+3.0}" font-size="2.3" font-weight="700" fill="#fff" text-anchor="middle">{tag}</text>')
    a(f'<rect x="{x0}" y="{y0}" width="{mw}" height="{mh}" rx="0.8" fill="#1c1c1c" filter="url(#sh)"/>')
    a(f'<text x="{cx}" y="{PIN_BOTTOM-5.2}" font-size="1.9" fill="#e5e7eb" text-anchor="middle">{name}</text>')
    if kind == "tilt":
        a(f'<rect x="{cx-2.2}" y="{y0+2.5}" width="4.4" height="7.5" rx="2.2" fill="#b5b5b5" stroke="#777" stroke-width="0.2"/>')
    elif kind == "button":
        a(f'<rect x="{cx-3.5}" y="{y0+2.2}" width="7" height="7" fill="#3a3a3a" stroke="#111" stroke-width="0.2"/>')
        a(f'<circle cx="{cx}" cy="{y0+5.7}" r="2.3" fill="#0f0f0f" stroke="#666" stroke-width="0.25"/>')
    elif kind == "track":
        # TCRT5000: black block with a blue + a black "eye" (may be on the underside of your board)
        a(f'<rect x="{cx-4.5}" y="{y0+1.8}" width="9" height="5" rx="0.6" fill="#0b0b0b" stroke="#555" stroke-width="0.2"/>')
        a(f'<circle cx="{cx-2.1}" cy="{y0+4.3}" r="1.6" fill="#2b6cb0"/>')
        a(f'<circle cx="{cx+2.1}" cy="{y0+4.3}" r="1.6" fill="#2b2b2b" stroke="#888" stroke-width="0.2"/>')
        a(f'<text x="{cx}" y="{y0+8.6}" font-size="1.3" fill="#aaa" text-anchor="middle">eyes face the door</text>')
        a(f'<rect x="{cx-1.8}" y="{y0+9.6}" width="3.6" height="3.6" fill="#2b6cb0"/><circle cx="{cx}" cy="{y0+11.4}" r="1.1" fill="#e5e7eb"/>')
    elif kind == "touch":
        # metal touch pad sticking up above the board + sensitivity knob
        a(f'<rect x="{cx-2.6}" y="{y0-7.5}" width="5.2" height="9" rx="2.6" fill="#c0c4cc" stroke="#6b7280" stroke-width="0.25"/>')
        a(f'<line x1="{cx-1.2}" y1="{y0+1.5}" x2="{cx-1.2}" y2="{y0+3.5}" stroke="#9ca3af" stroke-width="0.5"/>')
        a(f'<line x1="{cx+1.2}" y1="{y0+1.5}" x2="{cx+1.2}" y2="{y0+3.5}" stroke="#9ca3af" stroke-width="0.5"/>')
        a(f'<text x="{cx}" y="{y0-8.6}" font-size="1.4" fill="#6b7280" text-anchor="middle">touch here</text>')
        a(f'<rect x="{cx-1.8}" y="{y0+5}" width="3.6" height="3.6" fill="#2b6cb0"/><circle cx="{cx}" cy="{y0+6.8}" r="1.1" fill="#e5e7eb"/>')
        a(f'<text x="{cx}" y="{y0+10.6}" font-size="1.3" fill="#aaa" text-anchor="middle">knob</text>')
    for lbl, c in zip(plabels, pcols):
        x = colx(c)
        a(f'<rect x="{x-0.32}" y="{PIN_BOTTOM}" width="0.64" height="{PIN_TIP-PIN_BOTTOM}" fill="#c9c9c9"/>')
        if len(lbl) > 1:
            a(f'<text transform="translate({x+0.45},{PIN_BOTTOM-0.8}) rotate(-90)" font-size="1.3" font-weight="700" fill="#fff">{lbl}</text>')
        else:
            a(f'<text x="{x}" y="{PIN_BOTTOM-1.2}" font-size="1.6" font-weight="700" fill="#fff" text-anchor="middle">{lbl}</text>')
    if len(pcols) > 3:   # unused pin(s): mark "not connected"
        x = colx(pcols[3])
        a(f'<text transform="translate({x-0.5},{PIN_TIP+0.8}) rotate(90)" font-size="1.4" fill="#6b7280">not used</text>')

# ---------------------------------------------------------------- ESP32-S3-DevKitC-1 (rotated: antenna right, USB left)
EX, EY, EL, EWID = 40, 160, 62.7, 25.5
left_hdr = ["3V3","3V3","RST","4","5","6","7","15","16","17","18","8","3","46","9","10","11","12","13","14","5V","G"]
right_hdr = ["G","TX","RX","1","2","42","41","40","39","38","37","36","35","0","45","48","47","21","20","19","G","G"]
def epx(i):                  # x of header pin i (0 = antenna end)
    return EX + EL - 5.5 - i * P
TOP_HDR_Y, BOT_HDR_Y = EY + 1.6, EY + EWID - 1.6
used_top = {0: "3V3", 3: "4", 5: "6", 6: "7", 8: "16"}
used_bot = {0: "G"}

a(f'<rect x="{EX}" y="{EY}" width="{EL}" height="{EWID}" rx="0.8" fill="#2f2f2f" filter="url(#sh)"/>')
a(f'<rect x="{EX+EL-4}" y="{EY+4.5}" width="4" height="{EWID-9}" fill="#3d3d3d"/>')
a(f'<rect x="{EX+EL-21}" y="{EY+5.2}" width="15.5" height="{EWID-10.4}" fill="#d4d4d4"/>')
a(f'<text x="{EX+EL-13.25}" y="{EY+EWID/2+0.6}" font-size="1.6" fill="#555" text-anchor="middle">ESP32-S3</text>')
for lbl, yy in (("UART", EY + 5.5), ("USB", EY + EWID - 10.5)):
    a(f'<rect x="{EX-1.5}" y="{yy}" width="6" height="5" fill="#bdbdbd" stroke="#888" stroke-width="0.2"/>')
    a(f'<text x="{EX+6}" y="{yy+3.2}" font-size="1.6" fill="#e5e5e5">{lbl}</text>')
a(f'<text x="{EX-2.5}" y="{EY+8.7}" font-size="2" font-weight="700" fill="#16a34a" text-anchor="end">USB cable → UART port</text>')
a(f'<text x="{EX+EL/2-6}" y="{EY+EWID/2+0.8}" font-size="2.2" fill="#9ca3af" text-anchor="middle">ESP32-S3-DevKitC-1</text>')
for hdr, y, used, ty, anchor_dy in ((left_hdr, TOP_HDR_Y, used_top, TOP_HDR_Y + 2.0, 1), (right_hdr, BOT_HDR_Y, used_bot, BOT_HDR_Y - 2.0, -1)):
    for i, lbl in enumerate(hdr):
        x = epx(i)
        hl = i in used
        a(f'<rect x="{x-0.7}" y="{y-0.45}" width="1.4" height="0.9" rx="0.45" fill="#f2c230" '
          f'stroke="{"#22c55e" if hl else "#b88f16"}" stroke-width="{0.35 if hl else 0.1}"/>')
        anchor = "start" if anchor_dy > 0 else "end"
        a(f'<text transform="translate({x+0.45},{ty}) rotate(90)" font-size="1.25" '
          f'font-weight="{700 if hl else 400}" fill="{"#86efac" if hl else "#e5e5e5"}" text-anchor="{anchor}">{lbl}</text>')

# ---------------------------------------------------------------- wires
RED, BLACK = "#e53935", "#222"
def wire(x1, y1, x2, y2, color):
    m = (y1 + y2) / 2
    a(f'<path d="M {x1} {y1} C {x1} {m}, {x2} {m}, {x2} {y2}" fill="none" stroke="{color}" '
      'stroke-width="0.9" stroke-linecap="round" opacity="0.95"/>')
def end(x, y):
    a(f'<circle cx="{x}" cy="{y}" r="0.85" fill="none" stroke="#16a34a" stroke-width="0.35"/>')
def tag(x, y, text, color, dx=1.5):
    w = len(text) * 1.25 + 1.6
    a(f'<rect x="{x+dx}" y="{y-1.35}" width="{w}" height="2.7" rx="0.6" fill="#fff" stroke="{color}" stroke-width="0.25"/>')
    a(f'<text x="{x+dx+w/2}" y="{y+0.75}" font-size="1.9" font-weight="700" fill="#111" text-anchor="middle">{text}</text>')

esp_for_module = {"Button": 8, "Tracking": 6, "Touch": 3, "Tilt switch": 5}   # top-header pin index
for name, tag_, col, plabels, pcols, scol, _, _, _ in modules:
    sx, px, nx = (colx(c) for c in pcols[:3])
    # power
    wire(px, PIN_TIP, px, TOP_POS, RED);    end(px, TOP_POS)
    wire(nx, PIN_TIP, nx, TOP_NEG, BLACK);  end(nx, TOP_NEG)
    # module signal -> row a
    wire(sx, PIN_TIP, colx(scol), ROW["a"], col); end(colx(scol), ROW["a"])
    tag(colx(scol), ROW["a"], f"a{scol}", col, dx=-(len(f"a{scol}") * 1.25 + 3.1))
    # ESP signal -> row e (same column = same strip, so they connect)
    i = esp_for_module[name]
    wire(epx(i), TOP_HDR_Y, colx(scol), ROW["e"], col); end(colx(scol), ROW["e"])
    tag(colx(scol), ROW["e"], f"e{scol}", col, dx=-(len(f"e{scol}") * 1.25 + 3.1))

# ESP 3V3 -> top + rail col 28 ; ESP G (bottom header, antenna end) -> top - rail col 30
wire(epx(0), TOP_HDR_Y, colx(28), TOP_POS, RED); end(colx(28), TOP_POS)
gx, gy = epx(0), BOT_HDR_Y
rx = colx(30)
a(f'<path d="M {gx} {gy} C {gx} {gy+9}, {BX+BW+4} {gy+9}, {BX+BW+4} {gy-12} L {BX+BW+4} {TOP_NEG+8} '
  f'C {BX+BW+4} {TOP_NEG+2}, {rx} {TOP_NEG+4}, {rx} {TOP_NEG}" fill="none" stroke="{BLACK}" stroke-width="0.9" stroke-linecap="round"/>')
end(rx, TOP_NEG)
tag(colx(28), TOP_POS - 3.2, "+ rail", RED, dx=-4)
tag(rx, TOP_NEG + 3.4, "− rail", "#2563eb", dx=0.6)

# scale bar
SBX, SBY = 12, 140
a(f'<line x1="{SBX}" y1="{SBY}" x2="{SBX+10}" y2="{SBY}" stroke="#111" stroke-width="0.4"/>')
for x in (SBX, SBX + 10):
    a(f'<line x1="{x}" y1="{SBY-1}" x2="{x}" y2="{SBY+1}" stroke="#111" stroke-width="0.4"/>')
a(f'<text x="{SBX+5}" y="{SBY+4}" font-size="2" fill="#374151" text-anchor="middle">10 mm</text>')
a(f'<text x="{SBX+5}" y="{SBY+6.6}" font-size="1.6" fill="#6b7280" text-anchor="middle">check with a</text>')
a(f'<text x="{SBX+5}" y="{SBY+8.8}" font-size="1.6" fill="#6b7280" text-anchor="middle">ruler when printed</text>')

# ---------------------------------------------------------------- instructions panel
PX, PY, PW, PH = 132, 30, 153, 172
PANEL_IDX = len(s); a('')
y = PY + 9
def line(text, size=3.0, weight=400, color="#111827", x=PX + 6, gap=5.0):
    global y
    a(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}">{text}</text>')
    y += gap
def swatch(color):
    a(f'<rect x="{PX+6}" y="{y-2.6}" width="5" height="2.6" rx="1.3" fill="{color}"/>')

line("Wire it in this order (unplug the ESP32 first)", 3.6, 700, gap=6.5)
line("Use FEMALE-to-MALE jumpers: female end on the module / ESP32 pin,", 2.5, 400, "#4b5563", gap=3.6)
line("male end into the breadboard hole.", 2.5, 400, "#4b5563", gap=6.5)

steps = [
    ("1  Power rails (top of breadboard)", "#111827", [
        ("ESP32  3V3", "+ rail, column 28  (row beside the RED line)"),
        ("ESP32  G  (other header, antenna end)", "− rail, column 30  (row beside the BLUE line)"),
    ]),
    ("2  Bedroom: Button", "#16a34a", [
        ("Button  S", "a1"), ("Button  +", "+ rail, column 3"), ("Button  −", "− rail, column 4"),
        ("ESP32  GPIO 16", "e1"),
    ]),
    ("3  Bathroom door: Tracking (TCRT5000)", "#2563eb", [
        ("Tracking  S", "a7"), ("Tracking  V+", "+ rail, column 9"), ("Tracking  G", "− rail, column 10"),
        ("ESP32  GPIO 7", "e7"),
    ]),
    ("4  Kettle: Tilt switch", "#f59e0b", [
        ("Tilt  S", "a19"), ("Tilt  +", "+ rail, column 21"), ("Tilt  −", "− rail, column 22"),
        ("ESP32  GPIO 6", "e19"),
    ]),
    ("5  Call-me pad: Touch sensor", "#9333ea", [
        ("Touch  D0", "a13"), ("Touch  +", "+ rail, column 15"), ("Touch  G", "− rail, column 16"),
        ("Touch  A0", "leave unconnected"), ("ESP32  GPIO 4", "e13"),
    ]),
]
for title, col, rows in steps:
    swatch(col)
    line(title, 3.0, 700, x=PX + 13, gap=4.6)
    for frm, to in rows:
        a(f'<text x="{PX+13}" y="{y}" font-size="2.5" fill="#374151">{frm}</text>')
        a(f'<text x="{PX+62}" y="{y}" font-size="2.5" font-weight="700" fill="#111827">→  {to}</text>')
        y += 3.9
    y += 2.6

line("Why a1 + e1 (and a7 + e7, a13 + e13, a19 + e19)?", 2.8, 700, gap=4.2)
line("Holes a–e in the same numbered column are joined inside the breadboard,", 2.4, 400, "#4b5563", gap=3.5)
line("so the sensor wire (row a) and the ESP32 wire (row e) are connected.", 2.4, 400, "#4b5563", gap=5.5)
line("Check before power-on", 2.8, 700, gap=4.2)
line("• Modules on 3V3, never 5V   • Follow the pin labels printed on YOUR module", 2.4, 400, "#4b5563", gap=3.5)
line("• Pin order differs between boards: match by the printed label, not the position", 2.4, 400, "#4b5563", gap=3.5)
line("• Rail holes: any hole in the correct row works; columns here just keep it tidy", 2.4, 400, "#4b5563", gap=3.5)

s[PANEL_IDX] = f'<rect x="{PX}" y="{PY}" width="{PW}" height="{y - PY + 2}" rx="3" fill="#f9fafb" stroke="#e5e7eb" stroke-width="0.4"/>'
a('</svg>')
open(out_svg, "w", encoding="utf-8").write("\n".join(s))
print("wrote", out_svg)
