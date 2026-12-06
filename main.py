#!/usr/bin/env python3
"""news-image-20261206 - Sum up 6 December's world news in one image.

Draws a 1024x1024 newspaper front page (46 stories, 7 regions) and writes
it to $MAKEFUN_OUTPUT_DIR/entry.png (default /output).

Pure Python standard library only: no PIL, no network, no clock, no
randomness. The picture is drawn into an RGB buffer with a small 5x7
bitmap font written out below, then encoded as PNG by hand with zlib.
Two runs always write the same bytes.
"""

import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (247, 243, 234)
INK = (24, 24, 22)
SOFT_INK = (70, 66, 58)
RULE = (178, 168, 148)
LAND = (146, 168, 186)
SEA = PAPER
ACCENT = (183, 28, 28)

# ---------------------------------------------------------------- font ----
# 5x7 bitmap font, one glyph per printable ASCII char. Each glyph is 7 rows
# of 5 cells; '1' is ink, '0' is empty. Written out by hand for this entry.
FONT = {
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    ",": ("00000", "00000", "00000", "00000", "00100", "00100", "01000"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "<": ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    ">": ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    "\\": ("10000", "01000", "01000", "00100", "00010", "00010", "00001"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    "^": ("00100", "01010", "10001", "00000", "00000", "00000", "00000"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "`": ("01000", "00100", "00010", "00000", "00000", "00000", "00000"),
    "a": ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    "b": ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    "d": ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    "g": ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    "h": ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    "i": ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    "j": ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    "l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": ("00000", "00000", "11110", "10001", "11110", "10000", "10000"),
    "q": ("00000", "00000", "01111", "10001", "01111", "00001", "00001"),
    "r": ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    "s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": ("01000", "01000", "11100", "01000", "01000", "01000", "00110"),
    "u": ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    "v": ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    "x": ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    "y": ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    "z": ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    "{": ("00010", "00100", "00100", "01110", "00100", "00100", "00010"),
    "|": ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
    "}": ("01000", "00100", "00100", "01110", "00100", "00100", "01000"),
    "~": ("00000", "00000", "01001", "10110", "00000", "00000", "00000"),
}

# ------------------------------------------------------------- content ----
# 46 stories, 7 regions. Every headline was checked against two or more
# reports dated 5-6 December 2026 (see the builder's work notes).
REGIONS = [
    {
        "num": 1, "name": "NORTH AMERICA", "color": (31, 78, 121),
        "stories": [
            "Democrats use Iran war as shutdown-talk leverage",
            "Trump threatens 300% tariffs on firms abroad",
            "ICE agents shoot man in San Antonio; he is critical",
            "Mangione lawyers ask for 25-year maximum sentence",
            "Ex-Trump aide John Bolton jailed for six months",
            "U.S. economy lost 6,000 jobs in November",
            "TSMC breaks ground on fifth Arizona fab with Trump",
            "Wake Forest beats Miami 34-31 for first ACC title",
        ],
    },
    {
        "num": 2, "name": "LATIN AMERICA", "color": (46, 125, 50),
        "stories": [
            "Cuba condemns leaflet plane over Havana",
            "Machado caravan attacked on road to Guanare; unhurt",
            "Wildfire smoke blankets Bogota; teacher shot dead",
            "SOUTHCOM reports first boat strike in five weeks",
            "Call of Duty Mobile final played in Mexico City",
        ],
    },
    {
        "num": 3, "name": "EUROPE", "color": (106, 27, 154),
        "stories": [
            "MI6: 600,000+ Russian troops killed in Ukraine",
            "Russian strikes hit Kyiv for a fourth straight day",
            "Russia summons UK, French envoys over fake call",
            "France summons Russian envoy over forged call",
            "Lagarde elected chair of the World Economic Forum",
            "France strike fades as unions await Dec. 11 talks",
            "Greece tax website knocked offline by cyber-attack",
            "Chelsea beat Liverpool 3-0; Man Utd win 3-1",
        ],
    },
    {
        "num": 4, "name": "MIDDLE EAST", "color": (183, 28, 28),
        "stories": [
            "Eisenkot signs coalition deal, short of majority",
            "Iran says U.S. war goals failed, urges talks",
            "UN chief: Hormuz can reopen if Iran rights kept",
            "U.S. probes if friendly fire downed F-16 near Iran",
            "500 troops could deploy to Gaza within 60 days",
            "Gaza floods swamp 20,000 tents in driving rain",
            "Hezbollah launches political movement",
        ],
    },
    {
        "num": 5, "name": "AFRICA", "color": (230, 81, 0),
        "stories": [
            "UN compound attacked in Sudan after civilian deaths",
            "El Nino threatens 162m children in eastern Africa",
            "Guinea-Bissau vote delayed two years; was due today",
            "Somalia: airstrike killed Al-Shabaab bomb commander",
            "Nigeria warned of poll violence; 1,000 homes burnt",
        ],
    },
    {
        "num": 6, "name": "ASIA-PACIFIC", "color": (0, 105, 92),
        "stories": [
            "China tested satellite missile interception",
            "Nvidia delays quarterly filing over control lapses",
            "OpenAI, Anthropic warn of flaws in web crypto",
            "Bitcoin below $50,000 after eighth weekly loss",
            "Taiwan premier refuses to sign bills for 11th time",
            "Foreign firms grow wary in China as US warns risks",
            "Record El Nino to peak in Dec-Jan, WMO says",
            "Pakistan mine attack kills eight, three foreigners",
        ],
    },
    {
        "num": 7, "name": "OCEANIA", "color": (194, 24, 91),
        "stories": [
            "Australia v NZ in Oceania Cup basketball final",
            "DoorDash: AI used to hack users in Australia, NZ",
        ],
    },
]

LEADS = [
    {
        "region": 1,
        "head": "Fort Hood gunman executed by firing squad",
        "body": "Nidal Hasan, who killed 13 in 2009, is put to death "
                "- the first U.S. military execution since 1961.",
    },
    {
        "region": 4,
        "head": "Saudi coalition hits back as Houthis threaten Riyadh",
        "body": "The coalition says it launched a 'decisive response' "
                "to Houthi attacks on Saudi soil.",
    },
    {
        "region": 6,
        "head": "Truck fire in China tunnel kills 26",
        "body": "A blaze traps drivers in a Fujian expressway tunnel; "
                "26 people die, Chinese state media report.",
    },
]

# Simplified world map, 56 x 22 cells, '#' is land. Hand-drawn grid.
MAP = [
    "                                                        ",
    "   ##########                                         ",
    "  #############            ######                      ",
    "  ##############          #########    ############    ",
    "   ############           ##########  ##############  ",
    "    ##########            #########   ############### ",
    "     ########              ########   #####  ######   ",
    "      ######               #########   ###    ####     ",
    "       ####   ##           #########    ##     ###     ",
    "        ##   ####           ########    ##     ##      ",
    "            ######          #######     #       #      ",
    "            ######          ######                     ",
    "            #####           #####                      ",
    "            ####            ####                       ",
    "            ###             ###                        ",
    "            ##              ##                         ",
    "                                              ######  ",
    "                                             ######## ",
    "                                              ######  ",
    "                                                        ",
    "                                                        ",
    "                                                        ",
]

# Region marker dots on the map: (grid column, grid row).
MAP_DOTS = {1: (8, 4), 2: (15, 10), 3: (30, 3), 4: (39, 6),
            5: (31, 10), 6: (47, 5), 7: (50, 17)}

# Brief columns: which regions go in each of the 3 columns.
COLUMNS = [[1, 2], [3, 4], [6, 5, 7]]

FOOTER = [
    "DATE CHECK: every story verified in two or more reports dated 5-6 December 2026.",
    "Sources include BBC, Reuters, AP, SCMP, Japan Today, PBS, FIBA, Al Jazeera and others.",
]

# -------------------------------------------------------------- canvas ----
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bytes(bg) * (w * h))

    def fill_rect(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def hline(self, x, y, w, c):
        self.fill_rect(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.fill_rect(x, y, 1, h, c)

    def circle(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.hline(cx - dx, cy + dy, 2 * dx + 1, c)

    def text_w(self, s, scale, tracking=None):
        if tracking is None:
            tracking = scale
        if not s:
            return 0
        return len(s) * (5 * scale + tracking) - tracking

    def text(self, x, y, s, scale, c, tracking=None):
        if tracking is None:
            tracking = scale
        adv = 5 * scale + tracking
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT["?"])
            for r in range(7):
                row = glyph[r]
                for cc in range(5):
                    if row[cc] == "1":
                        self.fill_rect(cx + cc * scale, y + r * scale,
                                       scale, scale, c)
            cx += adv
        return cx

    def text_center(self, cx, y, s, scale, c, tracking=None):
        w = self.text_w(s, scale, tracking)
        self.text(cx - w // 2, y, s, scale, c, tracking)

    def wrap(self, s, max_w, scale, tracking=None):
        if tracking is None:
            tracking = scale
        adv = 5 * scale + tracking
        lines = []
        cur = ""
        for word in s.split(" "):
            trial = word if not cur else cur + " " + word
            if len(trial) * adv - tracking <= max_w:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines


def region_by_num(n):
    for r in REGIONS:
        if r["num"] == n:
            return r
    raise KeyError(n)


# -------------------------------------------------------------- drawing ----
def draw_masthead(c):
    # Top bar: seven region colours, one segment each.
    widths = [146, 146, 146, 146, 146, 147, 147]
    x = 0
    for region, w in zip(REGIONS, widths):
        c.fill_rect(x, 0, w, 6, region["color"])
        x += w
    c.text_center(512, 14, "THE WORLD IN ONE PAGE", 6, INK)
    c.text_center(512, 60, "SUNDAY 6 DECEMBER 2026", 3, ACCENT)
    c.text_center(512, 84, "46 STORIES  -  7 REGIONS  -  DATE-CHECKED", 2, SOFT_INK)
    c.hline(24, 102, 976, RULE)
    c.hline(24, 104, 976, RULE)


def draw_leads(c):
    col_w = 314
    xs = [24, 354, 684]
    for x, lead in zip(xs, LEADS):
        region = region_by_num(lead["region"])
        c.text(x, 112, "LEAD - " + region["name"], 2, region["color"])
        head_lines = c.wrap(lead["head"], col_w, 3)
        y = 132
        for line in head_lines:
            c.text(x, y, line, 3, INK)
            y += 21
        body_lines = c.wrap(lead["body"], col_w, 2)
        y += 6
        for line in body_lines:
            c.text(x, y, line, 2, SOFT_INK)
            y += 15
    c.hline(24, 282, 976, RULE)


def draw_map(c):
    ox, oy = 24, 288
    cw, ch = 10, 5
    for r, row in enumerate(MAP):
        for col, cell in enumerate(row.ljust(56)[:56]):
            if cell == "#":
                c.fill_rect(ox + col * cw, oy + r * ch, cw, ch, LAND)
    for num, (col, row) in MAP_DOTS.items():
        region = region_by_num(num)
        cx = ox + col * cw + cw // 2
        cy = oy + row * ch + ch // 2
        c.circle(cx, cy, 9, region["color"])
        c.circle(cx, cy, 9, INK)  # ring redrawn below by dot fill order
        c.circle(cx, cy, 8, region["color"])
        c.text(cx - 6, cy - 7, str(num), 2, (255, 255, 255))
    c.text(ox, 402, "THE DAY ON THE MAP - 7 REGIONS, 46 STORIES", 2, SOFT_INK)
    # Region tally on the right.
    tx = 560
    c.text(tx, 288, "REGION TALLY", 2, INK)
    y = 308
    for region in REGIONS:
        n = len(region["stories"]) + (1 if region["num"] in (1, 4, 6) else 0)
        c.fill_rect(tx, y + 1, 12, 12, region["color"])
        c.text(tx + 20, y, str(region["num"]) + "  " + region["name"], 2, INK)
        count = str(n) + " STORIES"
        c.text(1000 - c.text_w(count, 2), y, count, 2, SOFT_INK)
        y += 16


def draw_briefs(c):
    col_w = 314
    xs = [24, 354, 684]
    for x, nums in zip(xs, COLUMNS):
        y = 428
        for num in nums:
            region = region_by_num(num)
            total = len(region["stories"]) + (1 if num in (1, 4, 6) else 0)
            c.fill_rect(x, y + 2, 10, 10, region["color"])
            c.text(x + 16, y, region["name"] + " - " + str(total), 2,
                   region["color"])
            y += 19
            for story in region["stories"]:
                lines = c.wrap(story, col_w - 12, 2, tracking=1)
                if len(lines) > 2:
                    raise ValueError("headline wraps to 3 lines: " + story)
                c.fill_rect(x, y + 3, 7, 7, region["color"])
                ly = y
                for line in lines:
                    c.text(x + 12, ly, line, 2, INK, tracking=1)
                    ly += 14
                y = ly + 4
            y += 4
        if y > 986:
            raise ValueError("brief column overflows: ends at y=" + str(y))


def draw_footer(c):
    # Footer block shifted 8px up: the second line used to start at y=1011,
    # so its 14px-tall glyphs ran to y=1025 and were clipped by the 1024px
    # canvas edge. Briefs end at y=968, so the rule can sit at 982 with
    # room to spare; the last line now ends at y=1016 (7px bottom margin).
    c.hline(24, 982, 976, RULE)
    c.text(24, 988, FOOTER[0], 2, SOFT_INK, tracking=1)
    c.text(24, 1003, FOOTER[1], 2, SOFT_INK, tracking=1)


def draw():
    c = Canvas(W, H, PAPER)
    draw_masthead(c)
    draw_leads(c)
    draw_map(c)
    draw_briefs(c)
    draw_footer(c)
    return c


# ------------------------------------------------------------------ png ----
def png_bytes(c):
    raw = bytearray()
    for y in range(c.h):
        raw.append(0)
        raw += c.px[y * c.w * 3:(y + 1) * c.w * 3]
    idat = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", c.w, c.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", idat) + chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    canvas = draw()
    data = png_bytes(canvas)
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
