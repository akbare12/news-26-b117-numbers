#!/usr/bin/env python3
"""Render entry.png for news-26-b117-numbers (make.fun news-image-20261126).

Layout V113 (fresh for this account, unlike V105-V112):
  masthead -> DATE CHECK -> 10 cards 5x2 on TOP -> hero 3 columns ->
  ALSO 3 columns (37 items) -> full-width map -> timeline -> footer.
Numbers-only mode: every card and hero carries a big stat badge.
Canvas 1024x1024, max 1 MiB. All text English. Thursday 26 November 2026.
Build-time only: run `python3 gen.py` to (re)render entry.png.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

# ---- palette: paper background, navy ink, red + gold + teal accents ----
PAPER = (251, 247, 238)
INK = (20, 33, 61)
NAVY = (20, 33, 61)
RED = (192, 57, 43)
GOLD = (184, 134, 11)
TEAL = (14, 124, 123)
SKY = (174, 214, 241)
SEA = (46, 111, 164)
LAND = (214, 205, 178)
LAND_EDGE = (120, 110, 80)
WHITE = (255, 255, 255)
GREY = (90, 96, 110)
LIGHT = (238, 232, 218)
CARD_BG = (255, 255, 255)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


F_TITLE = font("DejaVuSerif-Bold.ttf", 36)
F_MAST_SUB = font("DejaVuSans-Bold.ttf", 13)
F_SEC = font("DejaVuSans-Bold.ttf", 13)
F_DATE = font("DejaVuSans.ttf", 12)
F_DATE_B = font("DejaVuSans-Bold.ttf", 12)
F_CARD_H = font("DejaVuSans-Bold.ttf", 11)
F_CARD_T = font("DejaVuSans.ttf", 9)
F_STAT = font("DejaVuSans-Bold.ttf", 13)
F_HERO_H = font("DejaVuSans-Bold.ttf", 17)
F_HERO_T = font("DejaVuSans.ttf", 10)
F_HERO_W = font("DejaVuSans-Bold.ttf", 10)
F_ALSO = font("DejaVuSans.ttf", 10)
F_ALSO_B = font("DejaVuSans-Bold.ttf", 10)
F_MAP_L = font("DejaVuSans-Bold.ttf", 9)
F_TIME_H = font("DejaVuSans-Bold.ttf", 9)
F_TIME_T = font("DejaVuSans.ttf", 9)
F_FOOT = font("DejaVuSans.ttf", 9)


def text_w(draw, s, f):
    return draw.textlength(s, font=f)


def wrap(draw, text, f, max_w):
    """Greedy wrap; asserts no word is dropped and every line fits."""
    words = text.split()
    lines, cur = [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if text_w(draw, trial, f) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    rejoined = " ".join(" ".join(lines).split())
    assert rejoined == " ".join(text.split()), "wrap lost words: %r" % text
    for ln in lines:
        assert text_w(draw, ln, f) <= max_w + 0.5, "line too wide: %r" % ln
    return lines


def draw_wrapped(draw, x, y, text, f, max_w, fill, leading):
    lines = wrap(draw, text, f, max_w)
    for ln in lines:
        draw.text((x, y), ln, font=f, fill=fill)
        y += leading
    return y


def point_in_poly(lon, lat, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > lat) != (yj > lat)) and (
            lon < (xj - xi) * (lat - yi) / (yj - yi) + xi
        ):
            inside = not inside
        j = i
    return inside


# ---- simplified world continents (lon, lat), equirectangular ----
N_AMERICA = [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-80, 73), (-65, 60),
             (-55, 47), (-70, 42), (-75, 35), (-80, 26), (-90, 21), (-97, 16),
             (-105, 20), (-115, 28), (-125, 40), (-125, 49), (-145, 60), (-168, 66)]
S_AMERICA = [(-80, 10), (-60, 8), (-50, 0), (-35, -8), (-40, -20), (-48, -28),
             (-58, -35), (-65, -41), (-70, -52), (-73, -40), (-75, -20), (-80, -5), (-80, 10)]
AFRICA = [(-17, 15), (-10, 30), (0, 35), (10, 37), (20, 32), (30, 31), (35, 28),
          (43, 12), (51, 11), (48, 0), (40, -10), (35, -20), (30, -30), (20, -35),
          (15, -27), (12, -18), (13, -10), (9, 4), (-8, 5), (-17, 15)]
EUROPE = [(-10, 36), (-9, 43), (-2, 48), (-5, 50), (-3, 54), (0, 57), (5, 57),
          (8, 57), (10, 58), (18, 56), (21, 55), (24, 59), (28, 60), (30, 62),
          (38, 64), (42, 60), (40, 55), (38, 52), (35, 48), (30, 46), (28, 44),
          (23, 40), (19, 42), (12, 44), (8, 44), (3, 43), (-2, 37), (-9, 37),
          (-10, 36)]
ASIA = [(28, 36), (34, 36), (35, 33), (34, 31), (35, 29), (39, 29), (43, 29),
        (48, 29), (50, 26), (54, 26), (57, 26), (58, 25), (61, 25), (66, 25),
        (68, 23), (72, 20), (75, 12), (77, 8), (80, 13), (85, 19), (89, 22),
        (92, 21), (95, 16), (98, 14), (100, 10), (101, 7), (103, 5), (104, 2),
        (103, 6), (105, 9), (106, 11), (109, 13), (106, 20), (108, 18), (110, 20),
        (114, 22), (118, 25), (120, 28), (122, 32), (120, 35), (122, 38), (126, 39),
        (130, 41), (132, 43), (135, 44), (138, 46), (140, 48), (142, 50),
        (141, 52), (142, 55), (145, 59), (150, 60), (156, 52), (158, 52), (160, 55),
        (162, 58), (165, 60), (170, 60), (178, 65), (178, 68), (170, 70), (160, 70),
        (150, 72), (140, 72), (130, 72), (120, 73), (110, 74), (100, 77), (90, 75),
        (80, 73), (70, 72), (60, 69), (50, 68), (45, 68), (40, 66), (35, 65),
        (32, 62), (30, 60), (28, 55), (28, 45), (28, 36)]
JAVA = [(95, 5), (98, 3), (100, 0), (103, -3), (106, -6), (110, -7), (114, -8),
        (114, -9), (110, -8), (106, -7), (102, -4), (99, 0), (96, 4), (95, 5)]
AUSTRALIA = [(113, -22), (114, -30), (115, -35), (124, -33), (130, -32), (137, -35),
             (140, -38), (145, -38), (150, -37), (153, -27), (150, -22), (146, -19),
             (142, -11), (136, -12), (132, -12), (126, -14), (122, -17), (118, -20),
             (113, -22)]
CONTINENTS = [N_AMERICA, S_AMERICA, AFRICA, EUROPE, ASIA, JAVA, AUSTRALIA]


def on_land(lon, lat):
    return any(point_in_poly(lon, lat, p) for p in CONTINENTS)

# ============================ CONTENT (KANON 26 NOV 2026) ============================
# Tags are literal: [C] confirmed, [R] reported, [CL] claim (unverified).
# Every card + every ALSO item carries its tag. No hero stat (STOXX / Brent)
# is repeated in ALSO. The banned-word guard in main() scans the rendered
# text for disallowed strings before drawing.

CARDS = [
    ("GAZA", "[C]", "Israel kills senior Hamas education official",
     "Airstrike on a Deir al-Balah flat kills Khaled Abu Nada and his wife; "
     "9 killed overnight, third straight night of strikes.", "9 KILLED"),
    ("KYIV", "[C]", "Russian missiles hit Kyiv mall, 7 hurt",
     "Ballistic strikes plus 113 drones hit a Desnianskyi mall; 7 wounded, "
     "2 seriously. 18 hurt in Kryvyi Rih.", "113 DRONES"),
    ("BOGOR", "[C]", "Flooded illegal gold mine: 13 dead, 13 missing",
     "Bogor mine floods about 100m underground after heavy rain; toll "
     "updated 26 Nov.", "13 DEAD · 13 MISSING"),
    ("NETANYAHU", "[C]", "Judge urges prosecutors to drop bribery charge",
     "Judge in Netanyahu's corruption trial recommends dropping Case 4000, "
     "the only bribery count.", "CASE 4000"),
    ("N. KOREA", "[C]", "Kim tours nuclear plant, pushes tactical nukes",
     "Kim Jong Un visits a nuclear-materials factory and urges wider use "
     "of tactical nuclear weapons.",
     "TACTICAL NUKES"),
    ("SPACEX", "[C]", "FCC clears 1M SpaceX orbital data satellites",
     "FCC authorises up to 1 million orbital compute modules (Starmind), a "
     "first for space data centres.",
     "1,000,000"),
    ("UK", "[C]", "UK net migration falls to 77,000",
     "Net migration in the year to June 2026 drops to 77,000, the lowest "
     "since 1997 outside the pandemic.", "77,000"),
    ("RUSSIA", "[C]", "Russia approves record post-Soviet military budget",
     "Moscow approves its biggest military budget since the Soviet era as "
     "the war grinds into another winter.", "RECORD"),
    ("BANGKOK", "[C]", "Bangkok oil depot blast injures 7",
     "Explosion at a Bangkok oil depot injures 7 and triggers evacuation "
     "warnings; fire out in about 30 minutes.", "7 INJURED"),
    ("GERMANY", "[C]", "2 Iraqis held over synagogue attack plot",
     "German police arrest 2 Iraqi suspects in Cologne and Heidelberg over "
     "a plot to attack synagogues in late March.",
     "2 HELD"),
]

HEROES = [
    dict(
        num="1", tag="[C]", kicker="NEW YORK · THANKSGIVING",
        head="MACY'S 100TH PARADE POSTPONED",
        deck="Thanksgiving parade delayed by weather for the first time ever; "
             "rescheduled Sat 28 Nov, 08:30 ET. NYC high wind warning from "
             "10:00 Thu; gusts to 60 mph. Philadelphia's parade, the oldest "
             "in the US, also cancelled.",
        why="WHY IT MATTERS: a century-old American ritual bends to the storm "
            "— the first weather postponement in 100 years.",
        stats=("100TH", "60 MPH GUSTS"), color=RED, scene="balloon"),
    dict(
        num="2", tag="[CL]", kicker="STRAIT OF HORMUZ · IRAN WAR",
        head="IRGC CLAIMS 2 TANKERS HIT BY MINES",
        deck="Iran's IRGC claims two tankers exploded and burned after hitting "
             "sea mines north of Khasab, Oman; one a supertanker carrying 2M+ "
             "barrels. Claim unverified; UKMTO confirms a projectile blast "
             "50 nm west of Dubai, crew safe.",
        why="WHY IT MATTERS: the Iran war widens onto the world's busiest oil "
            "chokepoint — Brent jumped as tankers burned.",
        stats=("2M BARRELS", "2 TANKERS"), color=TEAL, scene="tanker"),
    dict(
        num="3", tag="[C]", kicker="TRADE · GLOBAL MARKETS",
        head="TRUMP TARIFFS: MARKETS REBOUND",
        deck="Global stocks rebound as Trump's new tariff salvo on 14 partners "
             "lands softer than feared — levies won't stack on July rates. "
             "STOXX 600 +1.6%, MSCI +0.4%; S&P futures +0.5% as Wall Street "
             "shuts for Thanksgiving.",
        why="WHY IT MATTERS: relief, not panic — investors read the 14-partner "
            "salvo as negotiable, with implementation likely Feb/Mar.",
        stats=("14 PARTNERS", "+1.6% STOXX"), color=GOLD, scene="chart"),
]

# 37 ALSO items: 13 from the kanon + 24 verified live 27 Nov (Reuters etc.).
ALSO = [
    ("Eisenkot seals first Israeli coalition deal", "[C]"),
    ("Merz warns Russia's ambitions go beyond Ukraine", "[C]"),
    ("UK on alert over drone threat to air bases", "[C]"),
    ("Norse Atlantic halts all flights, warns of bankruptcy", "[C]"),
    ("Poundland enters administration; 11,000 jobs at risk", "[C]"),
    ("Malaysia sues Google for $146m over harmful content", "[C]"),
    ("Kenya court halts US-backed Ebola facility", "[C]"),
    ("Belarus offers to fly Zelensky to Moscow; he declines", "[R]"),
    ("Kushner calls Putin \u201cgrandmaster of politics\u201d", "[C]"),
    ("Estonia decides to close its border", "[C]"),
    ("Copernicus: longest stretch above 2\u00b0C warming", "[C]"),
    ("Nvidia halts AI server shipments to 4 countries", "[C]"),
    ("US Bitcoin funds hit record $4.94bn", "[C]"),
    ("Two Italians killed in Iran drone attack in Kuwait", "[C]"),
    ("Guinea-Bissau delays elections to November 2028", "[C]"),
    ("Kenya convicts cult chief Mackenzie on terror counts", "[C]"),
    ("US urges citizens to leave Iran amid warning", "[C]"),
    ("DR Congo Ebola outbreak passes 12,000 cases", "[C]"),
    ("Myanmar rejects parts of ICJ genocide ruling", "[C]"),
    ("Trump asks Putin to \u201cpull back\u201d in Europe", "[C]"),
    ("Storm cuts power to ~900,000; 2,000+ flights delayed", "[C]"),
    ("UK signs \u00a38bn Babcock nuclear submarine deal", "[C]"),
    ("Hernandez de Cos picked as next ECB chief", "[C]"),
    ("Pakistan, Saudi, Turkey plan defence pact talks", "[C]"),
    ("Beijing urges Japan to cool South China Sea tensions", "[C]"),
    ("Bangladesh police tear-gas protesting garment workers", "[C]"),
    ("Five European nations buy 430 CV90 combat vehicles", "[C]"),
    ("Bank of Korea raises rates to 3.25%", "[C]"),
    ("ESA images stadium-size crater from NASA's DART hit", "[C]"),
    ("NFL: Bears 39\u201335 Lions; Eagles 39\u201338 Cowboys", "[C]"),
    ("Duran Duran guitarist Andy Taylor dies at 65", "[C]"),
    ("Abrego Garcia lands in Spain after US case dismissed", "[C]"),
    ("Trump disputes Q3 GDP revised up to 4.3%", "[C]"),
    ("Judge blocks early FCC review of ABC licences", "[C]"),
    ("Canary Islands migrant arrivals break daily record", "[C]"),
    ("China's industrial profits grow fastest in five months", "[C]"),
    ("S&P puts Nvidia rating on downgrade watch", "[C]"),
]

# DATE CHECK: 2 lines, 7 excluded stories (all NOT 26 Nov).
DATE_L1 = ("DATE CHECK \u2014 NOT 26 NOV:  COP31 no-deal (22 Nov)  \u00b7  "
           "Shenzhou-24 launch (25 Nov)  \u00b7  Cairo tanker fire, 31 dead "
           "(25 Nov)")
DATE_L2 = ("Cartagena hostages freed (25 Nov) - Australia-Solomon pact "
           "(25 Nov) - UK energy +26% (25 Nov) - Huawei verdict (24 Nov): "
           "excluded.")

# Map dots: (label, lon, lat). 10 regions, dots >= 18 px apart, all on land.
DOTS = [
    ("NEW YORK", -74.0, 40.7),
    ("HORMUZ", 56.5, 26.5),
    ("KYIV", 30.5, 50.4),
    ("GAZA", 34.5, 31.5),
    ("BOGOR", 106.8, -6.6),
    ("BANGKOK", 100.5, 13.7),
    ("LONDON", -0.1, 51.5),
    ("BERLIN", 13.4, 52.5),
    ("PYONGYANG", 125.8, 39.0),
    ("MOSCOW", 37.6, 55.7),
]

TIMELINE = [
    ("00:30", "Saudi defences down 2 missiles over Riyadh"),
    ("EARLY", "Russian missiles hit Kyiv mall; 7 wounded"),
    ("10:00", "NYC high wind warning begins; gusts 60 mph"),
    ("MORNING", "Gaza overnight strikes kill 9"),
    ("MIDDAY", "Global markets rebound on tariff relief"),
    ("EVENING", "Guinea-Bissau delays elections to 2028"),
]

# ============================ DRAWING ============================

def draw_masthead(d):
    d.rectangle([0, 0, W, 56], fill=NAVY)
    d.rectangle([0, 56, W, 60], fill=GOLD)
    title = "THE WORLD IN ONE DAY"
    tw = text_w(d, title, F_TITLE)
    d.text(((W - tw) / 2, 3), title, font=F_TITLE, fill=WHITE)
    sub = "THURSDAY 26 NOVEMBER 2026  \u00b7  50 STORIES  \u00b7  10 REGIONS"
    sw = text_w(d, sub, F_MAST_SUB)
    d.text((W - sw - 14, 41), sub, font=F_MAST_SUB, fill=(255, 214, 120))
    d.text((14, 41), "NEWS-IMAGE-20261126", font=F_MAST_SUB, fill=(255, 214, 120))


def draw_datecheck(d):
    y = 66
    d.rectangle([8, 62, W - 8, 102], outline=RED, width=2)
    d.text((16, y), DATE_L1, font=F_DATE_B, fill=RED)
    d.text((16, y + 19), DATE_L2, font=F_DATE, fill=INK)


def draw_cards(d):
    x0, y0 = 8, 108
    cw, ch, gx, gy = 198, 96, 6, 6
    for i, (region, tag, head, deck, stat) in enumerate(CARDS):
        cx = x0 + (i % 5) * (cw + gx)
        cy = y0 + (i // 5) * (ch + gy)
        d.rectangle([cx, cy, cx + cw, cy + ch], fill=CARD_BG, outline=(200, 192, 172))
        d.rectangle([cx, cy, cx + cw, cy + 4], fill=NAVY)
        d.text((cx + 6, cy + 8), region, font=F_CARD_H, fill=NAVY)
        tw = text_w(d, tag, F_CARD_H)
        d.text((cx + cw - 6 - tw, cy + 8), tag, font=F_CARD_H, fill=RED)
        y = draw_wrapped(d, cx + 6, cy + 24, head, F_CARD_H, cw - 12, INK, 13)
        assert y <= cy + 50, "card headline too tall: %s" % head
        y = draw_wrapped(d, cx + 6, cy + 49, deck, F_CARD_T, cw - 12, GREY, 10)
        assert y <= cy + 80, "card deck overflows: %s" % head
        d.text((cx + 6, cy + ch - 14), stat, font=F_STAT, fill=TEAL)


def draw_scene(d, kind, x, y, w, h, color):
    """Small drawn scene strip inside each hero column."""
    if kind == "balloon":
        d.rectangle([x, y, x + w, y + h], fill=SKY)
        for bx in range(x, x + w, 26):
            d.rectangle([bx + 4, y + h - 26, bx + 22, y + h], fill=(120, 130, 145))
        d.ellipse([x + w // 2 - 52, y + 6, x + w // 2 + 52, y + h - 34],
                  fill=RED, outline=WHITE, width=2)
        d.line([x + w // 2 - 30, y + h - 34, x + w // 2 - 30, y + h - 26],
               fill=INK, width=2)
        d.line([x + w // 2 + 30, y + h - 34, x + w // 2 + 30, y + h - 26],
               fill=INK, width=2)
        for sx in (x + 14, x + w - 40):
            d.line([sx, y + 12, sx + 26, y + 18], fill=WHITE, width=3)
            d.line([sx, y + 24, sx + 26, y + 30], fill=WHITE, width=3)
    elif kind == "tanker":
        d.rectangle([x, y, x + w, y + h], fill=(18, 52, 86))
        d.rectangle([x, y + h - 30, x + w, y + h], fill=SEA)
        d.rectangle([x + 30, y + h - 62, x + w - 30, y + h - 30], fill=(60, 60, 66))
        d.rectangle([x + w - 70, y + h - 84, x + w - 40, y + h - 62], fill=(80, 80, 88))
        d.ellipse([x + 44, y + 8, x + 84, y + 40], fill=(255, 140, 40))
        d.ellipse([x + 64, y + 2, x + 96, y + 26], fill=(255, 200, 60))
        for mx, my in ((x + 18, y + h - 14), (x + w - 22, y + h - 10)):
            d.ellipse([mx - 5, my - 5, mx + 5, my + 5], fill=INK, outline=WHITE)
    else:  # chart
        d.rectangle([x, y, x + w, y + h], fill=(232, 244, 232))
        base = y + h - 12
        bars = [18, 26, 22, 34, 30, 44, 40, 56]
        bw = w // len(bars)
        for i, bh in enumerate(bars):
            d.rectangle([x + 8 + i * bw, base - bh, x + 8 + (i + 1) * bw - 4, base],
                        fill=TEAL)
        d.line([x + 8, base - 56, x + w - 8, base - 62], fill=RED, width=3)
        d.polygon([(x + w - 8, base - 62), (x + w - 20, base - 66),
                   (x + w - 20, base - 56)], fill=RED)


def draw_heroes(d):
    x0, y0 = 8, 310
    cw, ch, gx = 330, 232, 8
    for i, hero in enumerate(HEROES):
        cx = x0 + i * (cw + gx)
        d.rectangle([cx, y0, cx + cw, y0 + ch], fill=CARD_BG,
                    outline=(200, 192, 172))
        d.rectangle([cx, y0, cx + cw, y0 + 5], fill=hero["color"])
        num = hero["num"]
        d.ellipse([cx + 8, y0 + 12, cx + 34, y0 + 38], fill=hero["color"])
        nw = text_w(d, num, F_STAT)
        d.text((cx + 21 - nw / 2, y0 + 17), num, font=F_STAT, fill=WHITE)
        d.text((cx + 40, y0 + 13), hero["kicker"], font=F_CARD_H, fill=GREY)
        tw = text_w(d, hero["tag"], F_CARD_H)
        d.text((cx + cw - 8 - tw, y0 + 13), hero["tag"], font=F_CARD_H, fill=RED)
        draw_scene(d, hero["scene"], cx + 8, y0 + 42, cw - 16, 62, hero["color"])
        y = draw_wrapped(d, cx + 8, y0 + 108, hero["head"], F_HERO_H, cw - 16,
                         INK, 19)
        assert y <= y0 + 148, "hero headline too tall"
        y = draw_wrapped(d, cx + 8, y0 + 148, hero["deck"], F_HERO_T, cw - 16,
                         GREY, 11.5)
        assert y <= y0 + ch - 34, "hero deck overflows"
        d.rectangle([cx + 8, y0 + ch - 32, cx + cw - 8, y0 + ch - 6], fill=LIGHT)
        draw_wrapped(d, cx + 12, y0 + ch - 30, hero["why"], F_HERO_W, cw - 24,
                     INK, 11.5)
        # stat badges sit on the scene strip (top-right), big numbers
        sx = cx + cw - 8
        for stat in hero["stats"]:
            sw = text_w(d, stat, F_STAT)
            d.rectangle([sx - sw - 10, y0 + 46, sx, y0 + 66], fill=NAVY)
            d.text((sx - sw - 5, y0 + 50), stat, font=F_STAT, fill=(255, 214, 120))
            sx -= sw + 16

def draw_also(d):
    y0 = 548
    d.rectangle([8, y0, W - 8, y0 + 20], fill=NAVY)
    d.text((14, y0 + 4), "ALSO ON 26 NOVEMBER \u2014 37 MORE STORIES",
           font=F_SEC, fill=WHITE)
    legend = "[C] CONFIRMED  \u00b7  [R] REPORTED  \u00b7  [CL] CLAIM"
    lw = text_w(d, legend, F_CARD_T)
    d.text((W - 14 - lw, y0 + 5), legend, font=F_CARD_T, fill=(255, 214, 120))
    cols = [ALSO[i::3] for i in range(3)]
    assert sum(len(c) for c in cols) == 37, "ALSO must be 37 items"
    for ci, col in enumerate(cols):
        cx = 8 + ci * (330 + 8)
        cy = y0 + 26
        for text, tag in col:
            full = "\u2022 " + text + " " + tag
            lines = wrap(d, full, F_ALSO, 326)
            assert len(lines) == 1, "ALSO item wraps to 2 lines: %r" % full
            d.text((cx, cy), "\u2022 " + text + " ", font=F_ALSO, fill=INK)
            tw = text_w(d, "\u2022 " + text + " ", F_ALSO)
            d.text((cx + tw, cy), tag, font=F_ALSO_B, fill=RED)
            cy += 17
        assert cy <= 800, "ALSO column overflows"


def draw_map(d):
    mx0, my0, mw, mh = 8, 800, 1008, 116
    d.rectangle([mx0, my0, mx0 + mw, my0 + mh], fill=(178, 214, 235))
    def proj(lon, lat):
        return (mx0 + (lon + 170) / 360.0 * mw,
                my0 + (85 - lat) / 145.0 * mh)
    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_EDGE)
    # header drawn AFTER the polygons, so it sits on top
    d.rectangle([mx0 + 4, my0 + 4, mx0 + 268, my0 + 22], fill=NAVY)
    d.text((mx0 + 10, my0 + 8), "WHERE IT HAPPENED \u2014 10 REGIONS",
           font=F_MAP_L, fill=WHITE)
    # dots: on land, >= 18 px apart, labels >= 9 px, no label overlap
    placed = []
    for label, lon, lat in DOTS:
        assert on_land(lon, lat), "dot not on land: %s" % label
        px, py = proj(lon, lat)
        for (ox, oy, _ol) in placed:
            dist = math.hypot(px - ox, py - oy)
            assert dist >= 18, "dots too close: %s (%.1f px)" % (label, dist)
        placed.append((px, py, label))
    label_boxes = []
    place = {"NEW YORK": ("r", "b"), "HORMUZ": ("r", "b"), "KYIV": ("r", "a"),
             "GAZA": ("l", "b"), "BOGOR": ("r", "b"), "BANGKOK": ("l", "a"),
             "LONDON": ("r", "a"), "BERLIN": ("r", "b"), "PYONGYANG": ("l", "a"),
             "MOSCOW": ("r", "b")}
    for (px, py, label) in placed:
        d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=RED, outline=WHITE,
                  width=2)
        side, vpos = place[label]
        lw = text_w(d, label, F_MAP_L)
        lx = px + 7 if side == "r" else px - 7 - lw
        ly = py - 16 if vpos == "a" else py + 6
        box = (lx, ly, lx + lw, ly + 11)
        for (ax0, ay0, ax1, ay1) in label_boxes:
            assert not (box[0] < ax1 and ax0 < box[2] and box[1] < ay1
                        and ay0 < box[3]), "map labels overlap: %s" % label
        label_boxes.append(box)
        d.text((lx, ly), label, font=F_MAP_L, fill=NAVY,
               stroke_width=2, stroke_fill=WHITE)


def draw_timeline(d):
    y0 = 920
    d.text((8, y0), "THE DAY IN ORDER", font=F_SEC, fill=NAVY)
    # Header spans x 8..~146; the timeline line starts at x=160 so the first
    # time label ("00:30", centred on the first dot) can never touch it.
    d.line([160, y0 + 28, W - 14, y0 + 28], fill=NAVY, width=2)
    seg = (W - 14 - 160) / len(TIMELINE)
    for i, (when, what) in enumerate(TIMELINE):
        cx = 160 + seg * i + seg / 2
        d.ellipse([cx - 5, y0 + 23, cx + 5, y0 + 33], fill=RED, outline=WHITE,
                  width=2)
        tw = text_w(d, when, F_TIME_H)
        d.text((cx - tw / 2, y0 + 6), when, font=F_TIME_H, fill=RED)
        lines = wrap(d, what, F_TIME_T, seg - 12)
        assert len(lines) <= 2, "timeline item too long: %r" % what
        ly = y0 + 36
        for ln in lines:
            lw = text_w(d, ln, F_TIME_T)
            d.text((cx - lw / 2, ly), ln, font=F_TIME_T, fill=INK)
            ly += 11


def draw_footer(d):
    d.rectangle([0, 978, W, H], fill=NAVY)
    l1 = ("SOURCES: REUTERS \u00b7 AP \u00b7 BBC \u00b7 CNN \u00b7 UKMTO \u00b7 ONS "
          "\u00b7 KCNA \u00b7 FCC  \u2014  ALL STORIES 26 NOV 2026, VERIFIED 27 NOV 2026")
    l2 = "THE WORLD IN ONE DAY  \u00b7  NEWS-IMAGE-20261126  \u00b7  50 STORIES \u00b7 10 REGIONS"
    for i, ln in enumerate((l1, l2)):
        lw = text_w(d, ln, F_FOOT)
        d.text(((W - lw) / 2, 984 + i * 16), ln, font=F_FOOT, fill=WHITE)


def main():
    # ---- content self-checks before drawing ----
    assert len(CARDS) == 10 and len(ALSO) == 37 and len(HEROES) == 3
    assert len(DOTS) == 10
    all_text = " ".join(
        [c[2] + " " + c[3] for c in CARDS]
        + [h["head"] + " " + h["deck"] + " " + h["why"] for h in HEROES]
        + [t for t, _ in ALSO] + [DATE_L1, DATE_L2])
    for banned in ("Bangchak", "third senior", "Ras Tanura", "186", "161", "720"):
        assert banned not in all_text, "banned string present: %s" % banned
    assert all_text.count("Philadelphia") == 1, "Philadelphia must appear once"
    assert all_text.count("Kryvyi Rih") == 1
    assert "grandmaster of politics" in all_text
    for text, tag in ALSO:
        assert tag in ("[C]", "[R]", "[CL]"), "ALSO item missing tag: %r" % text
    for _, tag, _, _, _ in CARDS:
        assert tag in ("[C]", "[R]", "[CL]")
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    assert text_w(d, DATE_L1, F_DATE_B) <= 992, "DATE CHECK line 1 too wide"
    assert text_w(d, DATE_L2, F_DATE) <= 992, "DATE CHECK line 2 too wide"
    draw_masthead(d)
    draw_datecheck(d)
    draw_cards(d)
    draw_heroes(d)
    draw_also(d)
    draw_map(d)
    draw_timeline(d)
    draw_footer(d)
    img.save(OUT, optimize=True)
    import hashlib
    data = open(OUT, "rb").read()
    size = len(data)
    assert size <= 1024 * 1024, "entry.png over 1 MiB: %d" % size
    print("entry.png %dx%d %d bytes sha256=%s" % (W, H, size,
          hashlib.sha256(data).hexdigest()))
    print("stories: 3 heroes + 10 cards + 37 ALSO = 50; regions: 10")


if __name__ == "__main__":
    main()
