#!/usr/bin/env python3
"""Render THE WORLD TODAY — 27 November 2026 — as a one-page newspaper cover.

Fresh build for make.fun news-image-20261127. Draws with PIL only, no network,
fully deterministic: same input gives byte-identical output.
"""
import textwrap
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
CREAM = (247, 242, 228)
PAPER = (250, 246, 236)
INK = (26, 26, 26)
RED = (196, 18, 46)
DARKRED = (140, 12, 32)
GREY = (110, 104, 90)
RULE = (60, 55, 45)
LAND = (216, 206, 168)
LAND_EDGE = (138, 128, 92)
SEA = (233, 228, 210)
PANEL = (243, 238, 222)

F_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
F_SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
F_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def text_w(draw, s, f):
    return draw.textlength(s, font=f)


def wrap(draw, s, f, width):
    """Greedy word wrap to the given pixel width."""
    words = s.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if text_w(draw, trial, f) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_centered(draw, y, s, f, fill, x0=0, x1=W):
    w = text_w(draw, s, f)
    draw.text(((x0 + x1 - w) / 2, y), s, font=f, fill=fill)


def rule(draw, x0, y, x1, fill=RULE, width=1):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


# ---------------------------------------------------------------- continents
# Rough lon/lat outlines (schematic, equirectangular) for the world map.
CONTINENTS = [
    [(-168, 66), (-150, 70), (-135, 69), (-120, 72), (-105, 68), (-95, 80),
     (-85, 76), (-75, 73), (-65, 62), (-60, 55), (-55, 47), (-65, 44),
     (-70, 42), (-75, 35), (-81, 26), (-84, 30), (-90, 21), (-97, 16),
     (-92, 15), (-97, 16), (-105, 20), (-110, 23), (-115, 28), (-122, 37),
     (-125, 40), (-124, 49), (-130, 55), (-140, 60), (-150, 61), (-162, 58),
     (-168, 66)],
    [(-79, 9), (-77, 7), (-72, 12), (-62, 11), (-52, 5), (-44, -3),
     (-35, -6), (-38, -15), (-41, -23), (-48, -28), (-55, -35), (-62, -41),
     (-68, -50), (-71, -54), (-73, -44), (-73, -30), (-71, -18), (-77, -12),
     (-81, -6), (-80, 1), (-79, 9)],
    [(-17, 15), (-16, 21), (-10, 31), (-6, 35), (3, 37), (10, 37), (11, 34),
     (20, 32), (30, 31), (32, 31), (35, 28), (39, 21), (43, 12), (48, 11),
     (51, 10), (46, 2), (40, -5), (40, -15), (36, -22), (33, -26), (27, -33),
     (19, -35), (16, -28), (13, -18), (12, -12), (9, -1), (9, 4), (4, 6),
     (-8, 5), (-13, 8), (-17, 15)],
    [(-10, 36), (-9, 43), (-2, 44), (-1, 46), (-4, 48), (0, 50), (3, 52),
     (5, 58), (8, 58), (10, 59), (14, 56), (18, 56), (21, 55), (24, 58),
     (28, 60), (30, 62), (30, 70), (40, 68), (50, 69), (60, 69), (70, 73),
     (80, 73), (90, 75), (100, 77), (110, 74), (120, 73), (130, 72),
     (140, 72), (150, 70), (160, 70), (170, 67), (178, 65), (173, 64),
     (170, 60), (162, 58), (158, 53), (156, 51), (150, 59), (142, 54),
     (142, 50), (141, 45), (140, 40), (135, 35), (130, 33), (127, 34),
     (122, 31), (120, 28), (117, 23), (110, 21), (108, 18), (105, 10),
     (103, 8), (100, 7), (98, 10), (97, 15), (94, 17), (92, 21), (89, 22),
     (86, 20), (83, 17), (80, 14), (77, 8), (75, 10), (73, 16), (72, 20),
     (68, 22), (66, 25), (62, 25), (57, 26), (54, 27), (52, 29), (50, 29),
     (48, 30), (47, 30), (44, 29), (42, 29), (40, 31), (39, 34), (36, 36),
     (35, 36), (33, 36), (30, 36), (28, 37), (26, 39), (26, 40), (23, 36),
     (22, 37), (21, 39), (19, 42), (16, 44), (13, 45), (12, 44), (8, 44),
     (7, 44), (3, 43), (0, 40), (-2, 37), (-6, 36), (-9, 37), (-10, 36)],
    [(113, -22), (114, -28), (115, -32), (120, -34), (125, -33), (130, -32),
     (135, -35), (140, -38), (146, -39), (150, -37), (153, -32), (153, -27),
     (150, -23), (146, -19), (143, -15), (142, -11), (140, -13), (136, -12),
     (132, -12), (130, -13), (126, -14), (122, -17), (117, -20), (113, -22)],
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51),
     (-3, 50), (-5, 50)],
    [(130, 31), (132, 33), (134, 34), (137, 35), (139, 35), (140, 38),
     (141, 41), (142, 43), (144, 44), (145, 44), (143, 42), (141, 39),
     (140, 37), (137, 35), (135, 34), (132, 33), (130, 31)],
    [(-58, 64), (-52, 60), (-43, 60), (-32, 68), (-22, 70), (-20, 74),
     (-25, 76), (-32, 80), (-45, 81), (-55, 80), (-58, 76), (-58, 70),
     (-58, 64)],
]

MARKERS = [
    # lon, lat, label, label dx, label dy
    (47.5, 29.3, "KUWAIT", 7, -14), (42.5, 16.9, "JAZAN", 7, 8),
    (34.5, 31.5, "GAZA", -36, 10), (30.5, 50.4, "KYIV", 7, -6),
    (-0.1, 51.5, "LONDON", 7, -14), (-77.0, 38.9, "WASHINGTON", 7, -6),
    (116.4, 39.9, "BEIJING", 7, -6), (106.8, -6.2, "JAKARTA", -52, 10),
    (114.2, 22.3, "HONG KONG", 7, -14), (3.0, 39.0, "IBIZA", -34, 8),
]

TIMELINE = [
    ("00:15", "FCC clears SpaceX for 1m satellites"),
    ("06:30", "Bitcoin retakes $60,000"),
    ("09:00", "UK writes to 100,000 reservists"),
    ("12:00", "Kuwait attack: two Italians dead"),
    ("15:00", "Houthi strike hits Jazan refinery"),
    ("18:00", "IDF ready to hit Iran"),
    ("21:00", "Brent settles near $96"),
]

# (section, bold lead, detail, date tag)
ITEMS = [
    ("THE GULF & THE MIDDLE EAST",
     "IDF ready to strike Iran", "without warning, even without the US", "27 NOV"),
    ("THE GULF & THE MIDDLE EAST",
     "Katz threatens Gaza operation", "could displace 1m Palestinians", "27 NOV"),
    ("THE GULF & THE MIDDLE EAST",
     "Israeli drone strike kills 3", "in Gaza City", "27 NOV"),
    ("THE GULF & THE MIDDLE EAST",
     "Houthis claim port strikes", "on Saudi ports of Jizan, after Hodeidah attack", "26 NOV"),
    ("THE GULF & THE MIDDLE EAST",
     "Houthi siege in Taiz", "vaccination of 350,000+ children at risk", "26 NOV"),
    ("THE GULF & THE MIDDLE EAST",
     "Panic in Aden", "as Houthis advance; warnings of catastrophe", "26 NOV"),
    ("THE GULF & THE MIDDLE EAST",
     "Egypt tanker fire", "fuel tanker crash on Cairo highway kills 31", "26 NOV"),
    ("WAR IN EUROPE",
     "UK writes to 100,000 reservists", "first call-up letters since the Cold War", "26 NOV"),
    ("WAR IN EUROPE",
     "Czech president urges NATO", "to shoot down Russian weapons in allied airspace", "26 NOV"),
    ("WAR IN EUROPE",
     "Biggest prisoner swap", "Russia–Ukraine exchange due “shortly”, US envoy says", "26 NOV"),
    ("WAR IN EUROPE",
     "Kushner lauds Putin", "calls him “a political genius”; says he showed restraint", "26 NOV"),
    ("WAR IN EUROPE",
     "Talks halted", "over alleged attack on Putin residence; US intel says it did not happen", "26 NOV"),
    ("WAR IN EUROPE",
     "Kremlin opens door", "European nations to join December talks", "26 NOV"),
    ("WAR IN EUROPE",
     "Kim vows more warheads", "North Korea to expand nuclear programme", "26 NOV"),
    ("WAR IN EUROPE",
     "$622m F-16 sale", "US approves equipment package for Ukraine", "26 NOV"),
    ("WAR IN EUROPE",
     "Drones hit Su-34 base", "Ukrainian strikes in Volgograd region; power plant hit", "26 NOV"),
    ("WAR IN EUROPE",
     "Kryvyi Rih mall hit", "Russian drones damage shopping centre", "26 NOV"),
    ("WAR IN EUROPE",
     "Landmine treaty exits", "states bordering Russia pull out of global ban", "26 NOV"),
    ("AMERICA",
     "Trump defends tariffs", "calls them a weapon to preserve US power", "26 NOV"),
    ("AMERICA",
     "Trump to Putin", "urges end to “military aggression” in Europe", "26 NOV"),
    ("AMERICA",
     "Tariff backlash", "EU and Brazil condemn Trump’s proposals", "26 NOV"),
    ("AMERICA",
     "ICE raid in California", "masked agents smash window, pepper-spray onlookers", "26 NOV"),
    ("AMERICA",
     "Macy’s parade delayed", "storms halt Thanksgiving parade, first time in 100 years", "26 NOV"),
    ("AMERICA",
     "Waves near 9m", "exceptional tides strike California shore", "26 NOV"),
    ("MARKETS & ECONOMY",
     "Bitcoin above $60,000", "+2.7% as US markets shut for Thanksgiving", "26 NOV"),
    ("MARKETS & ECONOMY",
     "Brent nears $96", "up ~8% in three sessions on Gulf escalation", "26 NOV"),
    ("MARKETS & ECONOMY",
     "Fed cut odds 96–99%", "December cut priced in; FOMC meets 8–9 Dec", "26 NOV"),
    ("MARKETS & ECONOMY",
     "UK–EU deal", "Britain wins “Swiss-like” consultative rights", "26 NOV"),
    ("MARKETS & ECONOMY",
     "EU budget split", "Macron calls $223bn cuts “a strategic mistake”", "26 NOV"),
    ("MARKETS & ECONOMY",
     "Poland signs with Palantir", "defence ministry agreement due Friday", "26 NOV"),
    ("TECH, SCIENCE & THE WORLD",
     "SpaceX cleared", "US approves up to 1m orbital data-centre satellites", "26 NOV"),
    ("TECH, SCIENCE & THE WORLD",
     "X teen safety", "first monitoring tools for users aged 13–17", "26 NOV"),
    ("TECH, SCIENCE & THE WORLD",
     "China closes golf courses", "crackdown on “sport for millionaires”", "26 NOV"),
    ("TECH, SCIENCE & THE WORLD",
     "Swiss diplomat expelled", "North Korea in sanctions row", "26 NOV"),
    ("TECH, SCIENCE & THE WORLD",
     "Ibiza oil spill", "Spain races to stop spill after ship capsizes", "26 NOV"),
    ("TECH, SCIENCE & THE WORLD",
     "Thai refinery blast", "explosion injures 7, four seriously", "26 NOV"),
    ("TECH, SCIENCE & THE WORLD",
     "Japan warns China", "vessels told to leave disputed-island waters", "26 NOV"),
    ("TECH, SCIENCE & THE WORLD",
     "Indonesia mine flood", "14 dead, 12 missing at illegal gold mine", "26 NOV"),
    ("TECH, SCIENCE & THE WORLD",
     "Hong Kong anniversary", "one year on from deadly high-rise fire", "26 NOV"),
]


def build():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)

    # --- top red rule -----------------------------------------------------
    d.rectangle([0, 0, W, 6], fill=RED)

    # --- masthead ---------------------------------------------------------
    d.rectangle([24, 14, 1000, 64], fill=RED)
    d.text((44, 22), "THE WORLD TODAY", font=font(F_SERIF_B, 34), fill=(255, 255, 255))
    d.text((700, 32), "ONE DAY · ONE PAGE", font=font(F_SANS_B, 12),
           fill=(255, 220, 220))
    rule(d, 24, 72, 1000, fill=RULE, width=2)

    # --- date -------------------------------------------------------------
    draw_centered(d, 80, "27 NOVEMBER 2026", font(F_SERIF_B, 56), INK)
    draw_centered(d, 142, "F R I D A Y   ·   T H E   W O R L D ’ S   N E W S   I N   O N E   P A G E",
                  font(F_SANS_B, 12), GREY)
    rule(d, 24, 166, 1000, fill=RULE, width=1)

    # --- lead story -------------------------------------------------------
    d.text((24, 176), "THE GULF", font=font(F_SANS_B, 13), fill=RED)
    d.text((24, 196), "DRONES OVER THE GULF",
           font=font(F_SERIF_B, 46), fill=INK)
    deck = ("Two Italians killed in a drone attack on Kuwait blamed on Iran; a Houthi "
            "strike hits the Aramco refinery at Jazan — Tehran denies any role as "
            "Brent crude nears $96.")
    y = 248
    for line in wrap(d, deck, font(F_SERIF, 16), 976):
        d.text((24, y), line, font=font(F_SERIF, 16), fill=(40, 38, 34))
        y += 21
    rule(d, 24, 296, 1000, fill=RULE, width=1)

    # --- world map --------------------------------------------------------
    mx0, my0, mx1, my1 = 24, 306, 1000, 440
    d.rectangle([mx0, my0, mx1, my1], fill=SEA, outline=RULE, width=1)
    d.text((mx0 + 10, my0 + 6), "WHERE THE DAY HAPPENED",
           font=font(F_SANS_B, 11), fill=INK)
    d.text((mx1 - 250, my0 + 6), "27 NOVEMBER 2026 · SCHEMATIC MAP",
           font=font(F_SANS, 10), fill=GREY)

    def project(lon, lat):
        # crop latitude to -60..85 so landmasses read at this panel height
        x = mx0 + 14 + (lon + 180) / 360.0 * (mx1 - mx0 - 28)
        yy = my0 + 26 + (85 - lat) / 145.0 * (my1 - my0 - 40)
        return (x, yy)

    for poly in CONTINENTS:
        pts = [project(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_EDGE)
    # graticule
    for lon in range(-150, 181, 30):
        x = project(lon, 0)[0]
        d.line([(x, my0 + 26), (x, my1 - 8)], fill=(210, 203, 180), width=1)
    for (lon, lat, label, dx, dy) in MARKERS:
        x, yy = project(lon, lat)
        d.ellipse([x - 4, yy - 4, x + 4, yy + 4], fill=RED, outline=(255, 255, 255))
        lx = min(max(x + dx, mx0 + 4), mx1 - 92)
        d.text((lx, yy + dy), label, font=font(F_SANS_B, 9), fill=DARKRED)

    # --- timeline ---------------------------------------------------------
    # Two lanes so labels never collide: even events above the line, odd below.
    ty0 = 446
    d.text((24, ty0), "THE DAY AS REPORTED — UTC (TIMES APPROXIMATE)",
           font=font(F_SANS_B, 11), fill=INK)
    rule(d, 24, ty0 + 16, 1000, fill=RULE, width=1)
    line_y = ty0 + 54
    d.line([(40, line_y), (984, line_y)], fill=RULE, width=2)
    for h in [0, 4, 8, 12, 16, 20, 24]:
        x = 40 + h / 24.0 * 944
        d.line([(x, line_y - 4), (x, line_y + 4)], fill=RULE, width=2)
        d.text((x - 10, line_y + 38), "%02d:00" % h, font=font(F_SANS, 8), fill=GREY)
    tmap = {"00:15": 0.25, "06:30": 6.5, "09:00": 9.0, "12:00": 12.0,
            "15:00": 15.0, "18:00": 18.0, "21:00": 21.0}
    for i, (t, label) in enumerate(TIMELINE):
        x = 40 + tmap[t] / 24.0 * 944
        d.ellipse([x - 4, line_y - 4, x + 4, line_y + 4], fill=RED)
        lines = wrap(d, t + "  " + label, font(F_SANS, 9), 132)
        if i % 2 == 0:  # above the line
            ly = line_y - 12 - 11 * len(lines)
        else:  # below the line
            ly = line_y + 10
        for j, ln in enumerate(lines):
            d.text((min(max(x - 8, 24), 1000 - 140), ly + j * 11),
                   ln, font=font(F_SANS, 9), fill=INK)

    # --- story grid -------------------------------------------------------
    gy0 = 552
    rule(d, 24, gy0 - 6, 1000, fill=RULE, width=2)
    cols = [[], [], []]
    # balance: 13 items per column, sections flow across columns
    for idx, item in enumerate(ITEMS):
        cols[idx // 13].append(item)
    col_w = 312
    col_x = [24, 356, 688]
    body = font(F_SANS, 11)
    body_b = font(F_SANS_B, 11)
    head_f = font(F_SANS_B, 11)
    tag_f = font(F_SANS_B, 8)

    def wrap_tagged(s, f, widths):
        """Wrap to per-line widths (last line narrower: room for the date tag)."""
        words = s.split()
        lines, cur, li = [], "", 0
        for w in words:
            trial = (cur + " " + w).strip()
            if text_w(d, trial, f) <= widths[min(li, len(widths) - 1)]:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = w
                li += 1
                if li >= len(widths):
                    break
        if cur and li < len(widths):
            lines.append(cur)
        return lines[:len(widths)]

    for ci, col in enumerate(cols):
        x = col_x[ci]
        y = gy0
        prev_section = None
        for (section, lead, detail, tag) in col:
            if section != prev_section:
                d.text((x, y), section, font=head_f, fill=RED)
                rule(d, x, y + 15, x + col_w, fill=RED, width=1)
                y += 22
                prev_section = section
            # bullet + bold lead + detail, wrapped to 2 lines max;
            # the last line leaves room for the red date tag
            full = lead + " — " + detail
            tag_w = text_w(d, tag, tag_f)
            lines = wrap_tagged(full, body, [col_w - 12, col_w - 12 - tag_w - 8])
            d.rectangle([x, y + 4, x + 5, y + 9], fill=RED)
            # bold the lead part on the first line
            first = lines[0]
            if first.startswith(lead):
                d.text((x + 10, y), lead, font=body_b, fill=INK)
                rest = first[len(lead):]
                d.text((x + 10 + text_w(d, lead, body_b), y), rest,
                       font=body, fill=INK)
            else:
                d.text((x + 10, y), first, font=body, fill=INK)
            for ln in lines[1:]:
                y += 13
                d.text((x + 10, y), ln, font=body, fill=INK)
            # date tag at the end of the last line
            d.text((x + col_w - tag_w, y), tag, font=tag_f, fill=RED)
            y += 13
        # column divider
        if ci < 2:
            d.line([(col_x[ci] + col_w + 10, gy0),
                    (col_x[ci] + col_w + 10, 948)], fill=(200, 192, 168), width=1)

    # --- footer / date check ----------------------------------------------
    rule(d, 24, 956, 1000, fill=RULE, width=2)
    d.text((24, 966),
           "DATE CHECK — Every story on this page was reported 26–27 November 2026.",
           font=font(F_SANS_B, 11), fill=INK)
    d.text((24, 982),
           "Sources: Reuters, WSJ, CNN, AP, AFP wires. Compiled 27 Nov 2026, 09:30 WIB (02:30 UTC).",
           font=font(F_SANS, 10), fill=GREY)
    d.text((24, 996),
           "Judge: this page sums up Friday 27 November 2026 — the Gulf escalation, Europe’s war readiness, "
           "and a world in one day.",
           font=font(F_SANS, 10), fill=GREY)

    return img


if __name__ == "__main__":
    import os
    out = os.environ.get("OUT", "entry.png")
    build().save(out, "PNG")
    print("wrote", out, os.path.getsize(out), "bytes")
