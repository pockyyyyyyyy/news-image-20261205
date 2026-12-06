#!/usr/bin/env python3
"""Draw entry.png for make.fun bounty news-image-20261205.

Saturday 5 December 2026 world news on one 1024x1024 page, drawn entirely
in code with PIL (flat vector infographic: cream paper, navy headers, red
accents, geometric illustrations only -- no photos, no image model).
Deterministic: no randomness, no timestamps, no network. All text rendered
with real DejaVu fonts.
"""
import hashlib
import math
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W = H = 1024
CREAM = (247, 243, 232)
PAPER = (255, 253, 246)
NAVY = (26, 47, 90)
RED = (176, 30, 36)
DARKRED = (120, 20, 20)
INK = (32, 32, 32)
GREY = (96, 96, 96)
TEAL = (14, 122, 107)
GOLD = (217, 164, 65)
SKY = (127, 179, 213)
GREEN = (46, 125, 50)
SLATE = (91, 122, 153)
ORANGE = (201, 106, 30)
PURPLE = (106, 74, 138)
BROWN = (138, 90, 46)
PINK = (176, 74, 122)
LIGHT = (223, 232, 242)
MIDGREY = (138, 151, 168)
WHITE = (255, 255, 255)

FD = "/usr/share/fonts/truetype/dejavu"
SERIF_B = f"{FD}/DejaVuSerif-Bold.ttf"
SANS = f"{FD}/DejaVuSans.ttf"
SANS_B = f"{FD}/DejaVuSans-Bold.ttf"

TRUNCATIONS = []
OVERFLOWS = []


def F(path, size):
    return ImageFont.truetype(path, int(round(size)))


def _ellipsis(d, line, font, max_w):
    while line and d.textlength(line + "\u2026", font=font) > max_w:
        line = line[:-1]
    return line + "\u2026"


def wrap(d, text, font, max_w, max_lines):
    """Greedy word wrap to <= max_lines lines. If the text does not fit,
    the last line is truncated with an ellipsis and the loss is recorded."""
    words = text.split()
    lines = []
    cur = ""
    i = 0
    while i < len(words):
        w = words[i]
        t = (cur + " " + w) if cur else w
        if d.textlength(t, font=font) <= max_w:
            cur = t
            i += 1
        else:
            if cur:
                lines.append(cur)
                cur = ""
                if len(lines) == max_lines:
                    rest = " ".join(words[i:])
                    lines[-1] = _ellipsis(d, lines[-1], font, max_w)
                    TRUNCATIONS.append(
                        f"wrap overflow: {text!r} -> dropped {rest!r}")
                    return lines
            else:
                lines.append(w)  # single word wider than max_w: keep whole
                i += 1
                if len(lines) == max_lines:
                    rest = " ".join(words[i:])
                    TRUNCATIONS.append(
                        f"wrap overflow: {text!r} -> dropped {rest!r}")
                    return lines
    if cur:
        lines.append(cur)
    return lines


def check_fit(d, label, text, font, max_w):
    w = d.textlength(text, font=font)
    if w > max_w:
        OVERFLOWS.append(f"{label}: {w:.0f}px > {max_w}px: {text!r}")
    return w


def fit_size(path, text, start, max_w):
    """Largest font size <= start whose rendered width fits max_w."""
    size = start
    while size > 8:
        f = F(path, size)
        if ImageFont.truetype(path, size).getlength(text) <= max_w:
            return size
        size -= 1
    return size


# ---------------------------------------------------------------- data
BIG_NUMBERS = [
    ("26", "dead in Fujian tunnel fire"),
    ("12", "killed in Ukraine strikes"),
    ("1.6M", "Russian casualties (MI6)"),
    ("$40,907", "Bitcoin Saturday low"),
    ("950+", "rescued at Reko Diq"),
    ("03:59", "UTC Tianwen-2 asteroid sample"),
]

REGIONS = [  # (name, count, colour, label text colour)
    ("EUROPE", 6, NAVY, WHITE),
    ("N. AMERICA", 6, RED, WHITE),
    ("MIDDLE EAST", 6, TEAL, WHITE),
    ("GLOBAL", 7, GOLD, NAVY),
    ("SE ASIA", 4, SKY, NAVY),
    ("OCEANIA", 4, PURPLE, WHITE),
    ("AFRICA", 2, ORANGE, WHITE),
    ("E. ASIA", 1, GREEN, WHITE),
    ("S. ASIA", 1, BROWN, WHITE),
    ("S. AMERICA", 1, PINK, WHITE),
]

TIMELINE = [
    ("03:59", "Tianwen-2 grabs samples"),
    ("09:59", "Ukraine strikes, 12 killed"),
    ("12:03", "World Bank $100bn target"),
    ("13:09", "Bitcoin low $40,906.74"),
    ("15:13", "Hadjar maiden F1 pole"),
    ("17:25", "Water cannon vs PH ship"),
    ("19:17", "Hasan pronounced dead"),
]

# title/body/why are trimmed to fit the card grid (verified by check_fit /
# wrap at runtime; any truncation is printed). Sources and badges are as
# researched; nothing invented.
CARDS = [
    dict(n=1, big=True, place="KYIV / KANIV, UKRAINE \u00b7 EUROPE \u00b7 WAR",
         badge="CONFIRMED", title="Russian attacks kill 12",
         body="Strikes killed 12; missiles hit Kyiv, Kaniv dam. 25 missiles, "
              "123 drones launched.",
         why="Capital, grid under daily attack.", source="Reuters",
         stat="12 KILLED", illu="dam"),
    dict(n=2, big=True, place="FORT HOOD \u00b7 N. AMERICA \u00b7 JUSTICE",
         badge="CONFIRMED", title="Fort Hood execution",
         body="First US military execution since 1961; first by firing squad "
              "since 1945.",
         why="13 killed in 2009; first since 1961.", source="AP / Reuters",
         stat="SINCE 1961", illu="rifles"),
    dict(n=3, big=True, place="RIYADH / FARASAN \u00b7 MIDDLE EAST \u00b7 WAR",
         badge="CONFIRMED", title="Saudi strikes back",
         body="Missile intercepted over Riyadh; one hits Farasan port; raids "
              "on Sanaa, Taiz.",
         why="Houthis strike Saudi almost daily.", source="Reuters",
         stat="DECISIVE", illu="skyline"),
    dict(n=4, big=False, place="DOHA, QATAR \u00b7 EUROPE \u00b7 SECURITY",
         badge="OFFICIAL", title="MI6 chief warns of AI peril",
         body="Warns of 'catastrophic' AI risks; Russia lost 1.6M troops, "
              "~50k a month.",
         why="Russia escalates sabotage instead.",
         source="Reuters / The Guardian", stat="1.6M LOST", illu="ai"),
    dict(n=5, big=False, place="BANJUL \u00b7 AFRICA \u00b7 POLITICS",
         badge="CONFIRMED", title="Gambia votes in key election",
         body="1,146,474 voters cast marbles into drums; Barrow favoured.",
         why="World's only marble-voting system.", source="Reuters",
         stat="1,146,474", illu="drum"),
    dict(n=6, big=False, place="BEIRUT \u00b7 MIDDLE EAST \u00b7 POLITICS",
         badge="CONFIRMED", title="Hezbollah vows campaign",
         body="Qassem vows protests, sit-ins to defend Hezbollah's "
              "'existence'.",
         why="Follows 1 Dec explosives referral.",
         source="Reuters / Al Jazeera", stat="80 INJURED", illu="protest"),
    dict(n=7, big=False, place="FUDING, FUJIAN \u00b7 E. ASIA \u00b7 DISASTERS",
         badge="CONFIRMED", title="Fujian tunnel fire kills 26",
         body="Lorry fire in Jikeng Tunnel trapped a bus of ~40; 26 dead.",
         why="Deadliest tunnel fire in years.",
         source="CCTV / Xinhua / Reuters", stat="26 DEAD", illu="tunnel"),
    dict(n=8, big=False, place="OFF LUZON \u00b7 SE ASIA \u00b7 SECURITY",
         badge="CONFIRMED", title="Water cannon fired at PH ship",
         body="CCG-4304 crossed the bow 11 times, fired twice from ~30 m.",
         why="Ninth day of the standoff.",
         source="Reuters / Philippine Coast Guard", stat="FIRED \u00d72",
         illu="ships"),
    dict(n=9, big=False, place="DEEP SPACE \u00b7 GLOBAL \u00b7 SCIENCE",
         badge="OFFICIAL", title="Tianwen-2 grabs asteroid samples",
         body="Probe touched asteroid 2016 HO3 at 03:59 UTC; samples due 2027.",
         why="May be a chip knocked off the Moon.", source="CNSA / Xinhua",
         stat="03:59 UTC", illu="asteroid"),
    dict(n=10, big=False, place="CHAGAI, PAKISTAN \u00b7 S. ASIA \u00b7 SECURITY",
         badge="CONFIRMED", title="Reko Diq: 950 rescued, 24 held",
         body="Day after the attack: 5 killed, 950+ rescued; ~24 still held.",
         why="The attack itself was 4 Dec.", source="AP / BBC",
         stat="950 SAVED", illu="mine"),
    dict(n=11, big=False, place="GUANARE \u00b7 S. AMERICA \u00b7 POLITICS",
         badge="CONFIRMED", title="Stones thrown at Machado convoy",
         body="Convoy pelted en route to Coromoto shrine; no injuries.",
         why="Gonz\u00e1lez back after two years away.", source="Reuters",
         stat="NO INJURY", illu="convoy"),
    dict(n=12, big=False, place="SIMI VALLEY, USA \u00b7 GLOBAL \u00b7 SECURITY",
         badge="CONFIRMED", title="Admiral: 'brazen' space test",
         body="Paparo reacts to China's first weapon test from orbit: "
              "'brazen'.",
         why="First US reaction to October test.", source="Reuters",
         stat="1ST EVER", illu="satellite"),
]

LIST_ITEMS = [
    "Belgium PM calls budget talks (Reuters)",
    "Iran: US F-16 downed by US jet (Reuters)",
    "IRGC claims US drone boat seized (Iran TV)",
    "Hegseth presses $1.5tn defence bid (Av. Week)",
    "AfD pushes for first state premier (Reuters)",
    "Gaza storm floods 11,130 tents (Gaza GMO)",
    "Al-Sharaa: 3m Syrians returned (Doha News)",
    "Carney named Charlemagne laureate (CBC)",
    "France to halve Russian tourist visas (AFP)",
    "30 killed in Nigeria Plateau attacks (Reuters)",
    "Greece tax portal offline after attack (BBC)",
    "Bitcoin sinks below $41,000 (CNBC)",
    "AI crypto flaws 'not a threat yet' (OpenAI)",
    "World Bank aims for $100bn round (Reuters)",
    "Mangione asks for max 25 years (Reuters)",
    "Man shot by ICE named; critical, stable (AP)",
    "Hadjar takes maiden F1 pole, 1:23.956 (FIA)",
    "Japan FM makes first visit to Tonga (MOFA)",
    "NZ recount confirms Labour win (Reuters)",
    "Marchand smashes 400m record (Reuters)",
    "Douglass breaks 50m free record x2 (Reuters)",
    "Sam Short breaks Hackett's record (WA)",
    "Black Ferns Sevens win 32\u201312 (RugbyPass)",
    "HCMC eatery blast injures six (VnExpress)",
    "Asia Forum eyes $194bn (Media OutReach)",
    "Johor\u2013Singapore zone to next phase (CNA)",
]

DATE_ITEMS = ("29 Nov: Spain election win \u00b7 25 Nov: lenacapavir Zambia "
    "\u00b7 3 Dec: Guatemala Maya tombs \u00b7 2 Dec: NSA crypto warning "
    "\u00b7 Brazil GDP \u22120.4% \u00b7 Nvidia \u22127.81% \u00b7 4 Dec: Bolton "
    "sentence \u00b7 Waltz press secretary \u00b7 Tunisia boat sinking "
    "\u00b7 Ukraine\u2013Poland sabotage \u00b7 Estonia warning \u00b7 WEF offers "
    "Lagarde chair \u00b7 Cuba leaflet plane \u00b7 F-16 crash \u00b7 Gaza 40,000 "
    "shelters \u00b7 Trump $1.5tn keynote \u00b7 US jobs \u22126,000 \u00b7 Sarov "
    "blast kills 5 \u00b7 ICE shooting \u00b7 Greece cyberattack \u00b7 Bitcoin "
    "below $50,000 \u00b7 Kyiv missiles kill 2 \u00b7 Saudi Riyadh intercept "
    "\u00b7 Hezbollah 'Friday of Anger' \u00b7 Papua unrest toll 62 \u00b7 Reko "
    "Diq attack \u00b7 Kuno cheetah cubs \u00b7 Pretorius record \u00b7 Pallister "
    "treble \u00b7 Gukesh\u2013Sindarov G9 \u00b7 N. Korea submarine \u00b7 AirAsia "
    "Move cuts \u00b7 Duterte testimony \u00b7 RBI hike \u00b7 Yoon sentence cut "
    "\u00b7 Satellite weapon test")

FOOTER = ("HOW SURE: OFFICIAL = officials' own words \u00b7 CONFIRMED = 2+ "
    "major outlets \u00b7 REPORTED = one outlet \u00b7 CLAIM = one side's "
    "claim, unverified \u00b7 Scenes are drawn illustrations, not photographs.")

BADGE_FILL = {"OFFICIAL": NAVY, "CONFIRMED": GREEN, "REPORTED": SLATE,
              "CLAIM": RED}

# dot-matrix world map: land spans per row (44 cols x 16 rows)
MAP_SPANS = {
    0: [(17, 17)],
    1: [(2, 5), (8, 14), (16, 18), (23, 25), (28, 41)],
    2: [(3, 15), (21, 26), (27, 41)],
    3: [(5, 15), (21, 26), (27, 40)],
    4: [(7, 15), (22, 25), (27, 39), (39, 40)],
    5: [(8, 14), (21, 27), (28, 38), (39, 39)],
    6: [(9, 13), (21, 28), (29, 37)],
    7: [(10, 12), (22, 28), (30, 36)],
    8: [(11, 13), (14, 17), (23, 28), (33, 37)],
    9: [(14, 18), (23, 27), (35, 38)],
    10: [(15, 18), (24, 27), (36, 38)],
    11: [(15, 17), (24, 26), (37, 41)],
    12: [(15, 16), (24, 26), (37, 41)],
    13: [(15, 16), (25, 25), (38, 40), (42, 43)],
    14: [(15, 15), (43, 43)],
    15: [],
}
# numbered dots (col, row) for cards 1-12
MAP_DOTS = {1: (26, 3), 2: (10, 5), 3: (28, 6), 4: (29, 5), 5: (20, 8),
            6: (26, 5), 7: (37, 6), 8: (39, 8), 9: (42, 1), 10: (31, 7),
            11: (14, 8), 12: (7, 5)}

# ------------------------------------------------------- illustrations
def _star(d, cx, cy, r, fill):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=fill)


def illu_dam(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=LIGHT)
    d.rectangle([x0, y1 - 8, x1, y1], fill=SKY)  # river
    d.polygon([(x0 + 4, y1 - 8), (x0 + 12, y0 + 6), (x1 - 12, y0 + 6),
               (x1 - 4, y1 - 8)], fill=MIDGREY)  # dam wall
    d.line([(x0 + 4, y0 + 4), (x1 - 10, y0 + 16)], fill=INK, width=2)
    _star(d, x1 - 10, y0 + 10, 6, RED)  # blast


def illu_rifles(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(232, 228, 216))
    for k in range(3):
        yy = y0 + 6 + k * 9
        d.rectangle([x0 + 4, yy, x1 - 16, yy + 2], fill=INK)  # barrel
        d.polygon([(x0 + 4, yy), (x0 + 10, yy + 5), (x0 + 4, yy + 5)],
                  fill=INK)  # stock
    d.ellipse([x1 - 15, y1 - 15, x1 - 3, y1 - 3], outline=INK, width=1,
              fill=WHITE)  # clock
    d.line([(x1 - 9, y1 - 9), (x1 - 9, y1 - 13)], fill=INK, width=1)
    d.line([(x1 - 9, y1 - 9), (x1 - 6, y1 - 8)], fill=INK, width=1)


def illu_skyline(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=LIGHT)
    d.rectangle([x0 + 3, y0 + 16, x0 + 13, y1], fill=NAVY)
    d.rectangle([x0 + 15, y0 + 8, x0 + 27, y1], fill=NAVY)
    d.pieslice([x0 + 16, y0 + 2, x0 + 26, y0 + 12], 180, 360, fill=GOLD)
    d.rectangle([x0 + 29, y0 + 20, x1 - 3, y1], fill=NAVY)
    d.arc([x0 + 2, y0 + 2, x1 - 2, y0 + 22], 200, 340, fill=RED, width=2)
    d.polygon([(x0 + 6, y1 - 2), (x0 + 12, y1 - 10), (x0 + 18, y1 - 2)],
              fill=TEAL)  # shield


def illu_ai(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(230, 226, 240))
    cx, cy = (x0 + x1) // 2, y0 + 12
    d.ellipse([cx - 9, cy - 8, cx + 9, cy + 8], outline=INK, width=2,
              fill=WHITE)  # AI head
    for dx, dy in [(-5, -3), (5, -3), (0, 4)]:
        d.ellipse([cx + dx - 1, cy + dy - 1, cx + dx + 1, cy + dy + 1],
                  fill=RED)
    d.polygon([(x0 + 6, y1), (x0 + 12, y1 - 12), (x1 - 12, y1 - 12),
               (x1 - 6, y1)], fill=NAVY)  # podium
    d.polygon([(x1 - 12, y0 + 2), (x1 - 5, y0 + 2), (x1 - 8, y0 + 9)],
              fill=GOLD)  # warning triangle


def illu_drum(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(240, 232, 216))
    for k, col in enumerate([RED, TEAL, GOLD, NAVY]):
        d.ellipse([x0 + 4 + k * 9, y0 + 3, x0 + 11 + k * 9, y0 + 10],
                  fill=col)  # marbles
    d.rectangle([x0 + 6, y0 + 14, x1 - 6, y1 - 2], fill=BROWN)  # drum
    d.ellipse([x0 + 6, y0 + 10, x1 - 6, y0 + 17], fill=GOLD)
    d.rectangle([x0 + 6, y1 - 6, x0 + 14, y1 - 2], fill=RED)
    d.rectangle([x0 + 16, y1 - 6, x0 + 24, y1 - 2], fill=TEAL)


def illu_protest(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(242, 228, 228))
    for k, col in enumerate([RED, TEAL, GOLD]):
        px = x0 + 6 + k * 12
        d.line([(px, y0 + 4), (px, y1 - 8)], fill=INK, width=1)
        d.polygon([(px, y0 + 4), (px + 9, y0 + 7), (px, y0 + 10)], fill=col)
    for k in range(5):
        d.ellipse([x0 + 5 + k * 7, y1 - 7, x0 + 9 + k * 7, y1 - 3],
                  fill=NAVY)  # crowd
    d.rectangle([x1 - 12, y0 + 16, x1 - 4, y0 + 20], fill=BROWN)  # gavel


def illu_tunnel(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(216, 216, 216))
    d.pieslice([x0 + 4, y0 + 4, x1 - 4, y1 + 6], 180, 360, fill=INK)  # arch
    d.polygon([(x0 + 12, y1 - 4), (x0 + 18, y0 + 12), (x0 + 24, y1 - 4)],
              fill=ORANGE)  # flame
    d.polygon([(x0 + 15, y1 - 4), (x0 + 18, y0 + 18), (x0 + 21, y1 - 4)],
              fill=GOLD)
    d.rectangle([x0 + 26, y1 - 10, x1 - 4, y1 - 2], fill=GOLD)  # bus
    d.rectangle([x0 + 28, y1 - 9, x0 + 32, y1 - 6], fill=NAVY)
    d.rectangle([x0 + 34, y1 - 9, x0 + 38, y1 - 6], fill=NAVY)


def illu_ships(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(223, 238, 247))
    d.polygon([(x0 + 3, y1 - 8), (x0 + 16, y1 - 8), (x0 + 13, y1 - 2),
               (x0 + 6, y1 - 2)], fill=NAVY)  # ship 1
    d.polygon([(x0 + 20, y1 - 6), (x1 - 3, y1 - 6), (x1 - 6, y1 - 1),
               (x0 + 23, y1 - 1)], fill=MIDGREY)  # ship 2
    d.arc([x0 + 14, y0 + 2, x0 + 30, y0 + 18], 300, 60, fill=SKY, width=2)
    d.arc([x0 + 2, y1 - 5, x0 + 14, y1 + 1], 180, 360, fill=SKY, width=1)
    d.arc([x0 + 16, y1 - 4, x0 + 28, y1 + 2], 180, 360, fill=SKY, width=1)


def illu_asteroid(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=NAVY)
    for sx, sy in [(4, 4), (14, 8), (30, 3), (36, 12)]:
        d.ellipse([x0 + sx, y0 + sy, x0 + sx + 1, y0 + sy + 1], fill=WHITE)
    d.polygon([(x0 + 8, y0 + 14), (x0 + 18, y0 + 10), (x0 + 26, y0 + 16),
               (x0 + 22, y0 + 26), (x0 + 12, y0 + 26)], fill=MIDGREY)
    d.rectangle([x1 - 12, y0 + 4, x1 - 4, y0 + 10], fill=GOLD)  # probe
    d.line([(x1 - 8, y0 + 10), (x0 + 20, y0 + 16)], fill=GOLD, width=1)


def illu_mine(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(239, 230, 208))
    d.rectangle([x0 + 3, y0 + 12, x0 + 14, y1 - 2], fill=BROWN)
    d.polygon([(x0 + 16, y1 - 2), (x0 + 23, y0 + 10), (x0 + 30, y1 - 2)],
              fill=TEAL)  # tent
    d.rectangle([x1 - 14, y0 + 4, x1 - 3, y0 + 14], outline=RED, width=1,
                fill=WHITE)  # rescue board
    d.line([(x0 + 3, y1 - 2), (x1 - 3, y1 - 2)], fill=INK, width=1)


def illu_convoy(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(232, 232, 232))
    d.polygon([(x0 + 26, y0 + 2), (x0 + 32, y0 + 8), (x0 + 20, y0 + 8)],
              fill=GOLD)  # shrine roof
    d.rectangle([x0 + 22, y0 + 8, x0 + 30, y0 + 14], fill=GOLD)
    for k, col in enumerate([NAVY, RED, TEAL]):
        cx = x0 + 7 + k * 12
        d.rectangle([cx - 5, y1 - 10, cx + 5, y1 - 5], fill=col)  # car
        d.ellipse([cx - 4, y1 - 5, cx - 1, y1 - 2], fill=INK)
        d.ellipse([cx + 1, y1 - 5, cx + 4, y1 - 2], fill=INK)
    for sx, sy in [(10, 12), (20, 8), (34, 12)]:
        d.polygon([(x0 + sx, y0 + sy), (x0 + sx + 3, y0 + sy + 2),
                   (x0 + sx, y0 + sy + 4)], fill=MIDGREY)  # stones


def illu_satellite(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=NAVY)
    for sx, sy in [(4, 4), (34, 6), (10, 26), (30, 24)]:
        d.ellipse([x0 + sx, y0 + sy, x0 + sx + 1, y0 + sy + 1], fill=WHITE)
    d.rectangle([x0 + 14, y0 + 6, x0 + 26, y0 + 14], fill=GOLD)  # body
    d.rectangle([x0 + 4, y0 + 8, x0 + 12, y0 + 12], fill=SKY)  # panel
    d.rectangle([x0 + 28, y0 + 8, x0 + 36, y0 + 12], fill=SKY)
    d.line([(x0 + 20, y0 + 14), (x0 + 14, y1 - 4)], fill=RED, width=1)
    d.line([(x0 + 20, y0 + 14), (x0 + 26, y1 - 4)], fill=RED, width=1)
    d.polygon([(x0 + 18, y1 - 6), (x0 + 22, y1 - 6), (x0 + 20, y1 - 1)],
              fill=MIDGREY)  # target missile


ILLUS = {"dam": illu_dam, "rifles": illu_rifles, "skyline": illu_skyline,
         "ai": illu_ai, "drum": illu_drum, "protest": illu_protest,
         "tunnel": illu_tunnel, "ships": illu_ships,
         "asteroid": illu_asteroid, "mine": illu_mine,
         "convoy": illu_convoy, "satellite": illu_satellite}


def draw_illustration(d, key, x0, y0, x1, y1, stat, big):
    d.rectangle([x0, y0, x1, y1], fill=LIGHT, outline=NAVY, width=1)
    sh = 12 if big else 11
    ILLUS[key](d, x0 + 1, y0 + 1, x1 - 1, y1 - sh - 1)
    d.rectangle([x0, y1 - sh, x1, y1], fill=RED)
    fs = F(SANS_B, 8 if big else 7)
    d.text(((x0 + x1) / 2, y1 - sh / 2), stat, font=fs, fill=WHITE,
           anchor="mm")


# ------------------------------------------------------------- cards
CARD_X = [12, 347, 682]
CARD_W = 329


def draw_card(d, x, y, w, h, c):
    big = c["big"]
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=PAPER, outline=NAVY,
                width=1)
    # number badge (circle, top-left)
    cx, cy, r = x + 14, y + 12, 8
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED)
    d.text((cx, cy), str(c["n"]), font=F(SANS_B, 10), fill=WHITE,
           anchor="mm")
    # verification badge (top-right)
    fb = F(SANS_B, 8.5)
    bt = c["badge"]
    bw = d.textlength(bt, font=fb) + 12
    bx1 = x + w - 6
    d.rounded_rectangle([bx1 - bw, y + 4, bx1, y + 17], radius=6,
                        fill=BADGE_FILL[bt])
    d.text((bx1 - bw / 2, y + 10.5), bt, font=fb, fill=WHITE, anchor="mm")
    # place line
    fp = F(SANS_B, 9.5)
    check_fit(d, f"card {c['n']} place", c["place"], fp,
              w - 26 - 8 - bw)
    d.text((x + 26, y + 5), c["place"], font=fp, fill=NAVY, anchor="la")
    # illustration (top-right, spanning the title rows)
    if big:
        ix0, iy0, ix1, iy1 = x + w - 6 - 64, y + 19, x + w - 6, y + 75
        tf = F(SANS_B, 28)
        tlh, tw_max = 29, 247
    else:
        ix0, iy0, ix1, iy1 = x + w - 6 - 44, y + 19, x + w - 6, y + 71
        tf = F(SANS_B, 26)
        tlh, tw_max = 26, 267
    draw_illustration(d, c["illu"], ix0, iy0, ix1, iy1, c["stat"], big)
    # title (2 lines)
    ty = y + 19
    tlines = wrap(d, c["title"], tf, tw_max, 2)
    for k, ln in enumerate(tlines):
        d.text((x + 6, ty + k * tlh), ln, font=tf, fill=INK, anchor="la")
    # body (2 lines, full width)
    fbody = F(SANS, 15)
    by = ty + 2 * tlh + 2
    blines = wrap(d, c["body"], fbody, w - 12, 2)
    for k, ln in enumerate(blines):
        d.text((x + 6, by + k * 16), ln, font=fbody, fill=INK, anchor="la")
    # WHY IT MATTERS (1 line)
    wy = by + 2 * 16 + 2
    flab = F(SANS_B, 8.5)
    fwhy = F(SANS, 11)
    lab = "WHY IT MATTERS"
    lw = d.textlength(lab, font=flab)
    d.text((x + 6, wy), lab, font=flab, fill=RED, anchor="la")
    wlines = wrap(d, c["why"], fwhy, w - 12 - lw - 6, 1)
    if wlines:
        d.text((x + 6 + lw + 6, wy + 1), wlines[0], font=fwhy, fill=NAVY,
               anchor="la")
    # source
    sy = wy + 13 + 2
    d.text((x + 6, sy), "Source: " + c["source"], font=F(SANS, 10),
           fill=GREY, anchor="la")

# ------------------------------------------------------------ sections
def shear_text(img, cx, y, text, font, fill, slant=0.16):
    """Draw text with a fake-italic shear (no italic DejaVu font on disk)."""
    tmp = Image.new("RGBA", (1200, font.size + 12), (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp)
    tw = td.textlength(text, font=font)
    td.text((20, 2), text, font=font, fill=fill)
    hgt = tmp.height
    sheared = tmp.transform(
        (tmp.width, tmp.height), Image.AFFINE,
        (1, slant, -slant * hgt, 0, 1, 0), resample=Image.BICUBIC)
    img.paste(sheared, (int(cx - (tw + 40) / 2), y), sheared)


def draw_header(img, d):
    # (1) top bar
    d.rectangle([0, 0, W - 1, 22], fill=NAVY)
    fb = F(SANS_B, 12)
    d.text((12, 11), "THE WORLD ON ONE PAGE", font=fb, fill=WHITE,
           anchor="lm")
    d.text((1012, 11), "SATURDAY 5 DECEMBER 2026 \u00b7 ONE PAGE", font=fb,
           fill=WHITE, anchor="rm")
    # (2) big headline -- 64px measured 973px wide, fits 1000px
    hsize = fit_size(SERIF_B, "Saturday 5 December 2026", 58, 1000)
    d.text((512, 18), "Saturday 5 December 2026",
           font=F(SERIF_B, hsize), fill=NAVY, anchor="ma")
    # (3) red subtitle (3 biggest stories)
    shear_text(img, 512, 82,
               "Fujian tunnel fire kills 26 \u00b7 Bitcoin sinks below "
               "$41,000 \u00b7 Ukraine hit again: 12 killed",
               F(SANS, 17), RED)
    # (4) count strip
    d.line([(12, 102), (1012, 102)], fill=RED, width=2)
    d.line([(12, 122), (1012, 122)], fill=RED, width=2)
    cs = ("38 DATED STORIES \u00b7 10 REGIONS \u00b7 17 FIELDS \u00b7 EVERY "
          "ONE FROM SATURDAY 5 DECEMBER 2026")
    check_fit(d, "count strip", cs, F(SANS_B, 15), 1000)
    d.text((512, 104), cs, font=F(SANS_B, 15), fill=NAVY, anchor="ma")
    # (5) big-number strip
    col_w = 1000 / 6
    for i, (fig, cap) in enumerate(BIG_NUMBERS):
        cx = 12 + col_w * (i + 0.5)
        d.text((cx, 124), fig, font=F(SANS_B, 22), fill=RED, anchor="ma")
        check_fit(d, f"big-number caption {fig}", cap, F(SANS, 10), col_w - 4)
        d.text((cx, 149), cap, font=F(SANS, 10), fill=NAVY, anchor="ma")
    # (6) region distribution bar
    total = sum(n for _, n, _, _ in REGIONS)
    rx = 12
    bounds = []
    for name, n, col, tcol in REGIONS:
        wseg = 1000 * n / total
        bounds.append((rx, rx + wseg, name, n, col, tcol))
        rx += wseg
    for (x0, x1, name, n, col, tcol) in bounds:
        d.rectangle([x0, 166, x1 - 1, 184], fill=col)
        lab = f"{name} {n}"
        if x1 - x0 >= 50:
            check_fit(d, f"region label {name}", lab, F(SANS_B, 9),
                      x1 - x0 - 4)
            d.text(((x0 + x1) / 2, 175), lab, font=F(SANS_B, 9), fill=tcol,
                   anchor="mm")
    d.text((1012, 187), "E. ASIA 1 \u00b7 S. ASIA 1 \u00b7 S. AMERICA 1",
           font=F(SANS, 8), fill=NAVY, anchor="ra")
    # (7) UTC timeline
    d.text((12, 200), "SATURDAY IN UTC", font=F(SANS_B, 11), fill=NAVY,
           anchor="la")
    d.line([(130, 211), (1012, 211)], fill=NAVY, width=2)
    for i, (tm, lab) in enumerate(TIMELINE):
        cx = 130 + (i + 0.5) * (882 / 7)
        d.text((cx, 197), tm, font=F(SANS_B, 9), fill=NAVY, anchor="ma")
        d.ellipse([cx - 4, 207, cx + 4, 215], fill=RED)
        check_fit(d, f"timeline label {tm}", lab, F(SANS, 9), 126)
        d.text((cx, 214), lab, font=F(SANS, 9), fill=NAVY, anchor="ma")


def draw_cards(d):
    # big row: 3 cards, y 222..372 (150 tall)
    for j, c in enumerate(CARDS[:3]):
        draw_card(d, CARD_X[j], 224, CARD_W, 150, c)
    # small rows: 9 cards in 3x3, y 375/508/641, 130 tall
    for r in range(3):
        for j, c in enumerate(CARDS[3 + r * 3: 3 + (r + 1) * 3]):
            draw_card(d, CARD_X[j], 377 + r * 133, CARD_W, 130, c)


def draw_map_list(d):
    d.text((12, 777), "WHERE THE 12 BIG STORIES HAPPENED",
           font=F(SANS_B, 13), fill=NAVY, anchor="la")
    d.text((336, 777), "ALSO ON SATURDAY 5 DECEMBER \u2014 26 MORE STORIES",
           font=F(SANS_B, 13), fill=NAVY, anchor="la")
    # dot-matrix world map (44 x 16 cells, 7 x 11 px)
    mx, my, cw, ch = 12, 793, 7, 11
    for r, spans in MAP_SPANS.items():
        for (a, b) in spans:
            for cc in range(a, b + 1):
                cx = mx + cc * cw + cw / 2
                cy = my + r * ch + ch / 2
                d.ellipse([cx - 2.5, cy - 2.5, cx + 2.5, cy + 2.5],
                          fill=NAVY)
    for n, (cc, rr) in MAP_DOTS.items():
        cx = mx + cc * cw + cw / 2
        cy = my + rr * ch + ch / 2
        d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=RED,
                  outline=WHITE, width=1)
        d.text((cx, cy), str(n), font=F(SANS_B, 8), fill=WHITE, anchor="mm")
    # ALSO list: 2 columns x 13 rows
    fnum = F(SANS_B, 13)
    ftx = F(SANS, 13)
    rh = 176 / 13
    for i, item in enumerate(LIST_ITEMS):
        col = 0 if i < 13 else 1
        row = i % 13
        x = 336 + col * 340
        y = 793 + row * rh
        num = f"{i + 1}. "
        nw = d.textlength(num, font=fnum)
        iw = d.textlength(item, font=ftx)
        if nw + iw > 332:
            OVERFLOWS.append(
                f"list {i + 1}: {nw + iw:.0f}px > 332px: {item!r}")
        d.text((x, y), num, font=fnum, fill=RED, anchor="la")
        d.text((x + nw, y), item, font=ftx, fill=NAVY, anchor="la")


def draw_date_check(d):
    d.rectangle([12, 973, 1012, 1013], outline=RED, width=2,
                fill=(253, 240, 240))
    flab = F(SANS_B, 8.5)
    ftx = F(SANS, 8.5)
    label = "DATE CHECK \u2014 LEFT OUT AS OTHER DAYS' NEWS: "
    lw = d.textlength(label, font=flab)
    # wrap items: line 1 shares width with the label, rest full width
    inner = 1012 - 12 - 16
    words = DATE_ITEMS.split(" ")
    lines = []
    cur = ""
    avail = inner - lw
    dropped = None
    for i, w in enumerate(words):
        t = (cur + " " + w).strip()
        if d.textlength(t, font=ftx) <= avail:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
            avail = inner
            if len(lines) == 4:
                dropped = " ".join(words[i:])
                break
    if dropped is None and cur:
        lines.append(cur)
    if dropped is not None:
        TRUNCATIONS.append(f"date check: truncated, dropped {dropped!r}")
        lines = lines[:4]
        lines[-1] = _ellipsis(d, lines[-1], ftx, inner)
    y = 977
    for k, ln in enumerate(lines):
        if k == 0:
            d.text((20, y), label, font=flab, fill=RED, anchor="la")
            d.text((20 + lw, y), ln, font=ftx, fill=DARKRED, anchor="la")
        else:
            d.text((20, y), ln, font=ftx, fill=DARKRED, anchor="la")
        y += 9.5


def draw_footer(d):
    check_fit(d, "footer", FOOTER, F(SANS, 9), 1000)
    d.text((512, 1015), FOOTER, font=F(SANS, 9), fill=NAVY, anchor="ma")


def main():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    draw_header(img, d)
    draw_cards(d)
    draw_map_list(d)
    draw_date_check(d)
    draw_footer(d)
    out = os.path.join(HERE, "entry.png")
    img.save(out, format="PNG")
    data = open(out, "rb").read()
    print(f"entry.png: {len(data)} bytes "
          f"({'OK <= 1 MiB' if len(data) <= 1048576 else 'OVER 1 MiB!'})")
    print(f"sha256: {hashlib.sha256(data).hexdigest()}")
    print(f"size: {img.size}")
    thumb = img.resize((300, 300), Image.LANCZOS)
    thumb.save(os.path.join(HERE, "thumb300.png"), format="PNG")
    print("thumb300.png written")
    print("TRUNCATIONS:", TRUNCATIONS if TRUNCATIONS else "none")
    print("OVERFLOWS:", OVERFLOWS if OVERFLOWS else "none")


if __name__ == "__main__":
    main()
