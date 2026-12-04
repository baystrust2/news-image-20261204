#!/usr/bin/env python3
"""Render THE WORLD TODAY — Friday 4 December 2026.

Fresh PIL renderer for make.fun news-image-20261204. Draws one 1024x1024
poster: 3 lead stories, a world map with 8 dots, 35 more stories in a
5x7 grid, and a UTC timeline. All 38 stories happened or were first
reported on Friday 4 December 2026.
"""

import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 28

# Palette
BG = (13, 27, 44)          # deep navy
PANEL = (22, 39, 61)       # panel navy
PANEL_LINE = (48, 74, 104) # panel outline
INK = (242, 240, 233)      # near-white text
MUTED = (159, 179, 200)    # grey-blue secondary text
GOLD = (232, 180, 74)      # accent gold
RED = (228, 87, 46)        # accent red
LAND = (46, 92, 86)        # map land
LAND_LINE = (120, 170, 158)
DOT = (255, 92, 60)        # map dots

TAG_COLORS = {
    "MIDEAST": (228, 87, 46),
    "EUROPE": (91, 141, 239),
    "US": (232, 180, 74),
    "US POLITICS": (232, 180, 74),
    "US ECONOMY": (232, 180, 74),
    "MARKETS": (78, 203, 113),
    "TECH": (182, 120, 232),
    "CLIMATE": (62, 198, 198),
    "SCIENCE": (242, 240, 233),
    "AFRICA": (232, 139, 74),
    "SPORT": (126, 217, 87),
    "CULTURE": (242, 123, 177),
    "TRADE": (159, 179, 200),
    "AMERICAS": (217, 108, 74),
    "WORLD": (159, 179, 200),
}

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Wrap text into lines that fit max_w pixels."""
    lines = []
    for raw in text.split("\n"):
        words = raw.split()
        if not words:
            lines.append("")
            continue
        cur = words[0]
        for word in words[1:]:
            trial = cur + " " + word
            if draw.textlength(trial, font=fnt) <= max_w:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        lines.append(cur)
    return lines


LEADS = [
    ("01", "US loses 6,000 jobs in November",
     "Payrolls fall 6k vs ~90k expected; jobless rate 4.0%. "
     "Sep/Oct revised down 78k. BLS, 8:30 ET."),
    ("02", "Blast at Russia's Sarov nuclear centre kills five",
     "Explosion at the weapons facility confirmed by Russian officials."),
    ("03", "Houthis claim strikes on Saudi airport, oil pipeline, power plant",
     "Claimed attacks hit the East-West pipeline pumping station."),
]

# (tag, headline) — all 35 happened or were first reported on 4 Dec 2026.
GRID = [
    ("MIDEAST", "Iran hosts Eurasian neighbours' summit as sanctions bite"),
    ("MIDEAST", "Iran claims second tanker hit a mine in Hormuz; US calls claim false"),
    ("MIDEAST", "500-strong international force could deploy to Gaza within 60 days"),
    ("EUROPE", "Rubio tells NATO Russia \u201cisn\u2019t serious\u201d about peace"),
    ("EUROPE", "Moscow doubles down on fake Macron\u2013Burnham transcript"),
    ("EUROPE", "Satellite images show Russia expanding bases on NATO's north-east flank"),
    ("EUROPE", "Polish general warns NATO short of air defences"),
    ("EUROPE", "Kyiv strike kills National Opera bassist Oleksandr Melnyk"),
    ("EUROPE", "Black Sea shipping attacks trap grain harvests"),
    ("AMERICAS", "Haitian, Salvadoran forces retake power plant and coast guard base from gangs"),
    ("US POLITICS", "MAGA Inc spent $471m in midterms, ended with $3.5m (FEC filings)"),
    ("US POLITICS", "Democrats reach 260 House seats"),
    ("US POLITICS", "Senate panel votes to subpoena Lutnick"),
    ("US POLITICS", "John Bolton sentenced over classified records"),
    ("US POLITICS", "Congress sends energy permitting overhaul to Trump"),
    ("US", "US clears Syria for military assistance"),
    ("US ECONOMY", "Jobless claims 181,000 \u2014 lowest since 1969"),
    ("SCIENCE", "NIH to require funded research shared before peer review"),
    ("US", "DOJ seeks to weaken reporter protections in leak cases"),
    ("US", "Commerce gave $35m to Trump Jr.-linked Vulcan Elements despite missed target"),
    ("MARKETS", "SEC chief signals tokenised-securities rules"),
    ("TECH", "TikTok starts removing Senegal migration posts"),
    ("MARKETS", "Bitcoin \u221210% to $52,886, two-year low, after NSA quantum warning"),
    ("MARKETS", "India RBI lifts rates 50bp to 6%"),
    ("MARKETS", "Brent \u22122.5% to $92.94"),
    ("CLIMATE", "IMO shipping carbon-price talks collapse; deal pushed to 2029"),
    ("CLIMATE", "EU extreme summer weather cost \u20ac112bn"),
    ("SCIENCE", "Gaia finds thousands of exoplanet candidates + 23 dormant black holes"),
    ("AFRICA", "Burkina Faso quits extractive transparency initiative"),
    ("AFRICA", "UN condemns drone strike on Sudan aid guesthouse"),
    ("SPORT", "Hakimi keeps CAF African Player of the Year"),
    ("CULTURE", "Netflix premieres first Pakistani original drama (blocked in India)"),
    ("TRADE", "Canada and Mexico strike separate trade deals as US threatens car tariffs"),
    ("WORLD", "1m Afghan children face deadly malnutrition (UN)"),
    ("SPORT", "Tiger Woods shoots 77 in comeback after 867 days; Fitzpatrick leads Hero"),
]

TIMELINE = [
    ("04:30", "India lifts rates"),
    ("08:00", "Sarov deaths confirmed"),
    ("13:30", "US jobs \u22126,000"),
    ("15:00", "Bitcoin below $53,000"),
    ("17:00", "Houthis claim Saudi strikes"),
    ("19:00", "Woods cards 77"),
]

# (name, lon, lat, label side)
DOTS = [
    ("Washington", -77.0, 38.9, "right"),
    ("Port-au-Prince", -72.3, 18.5, "right"),
    ("Kyiv", 30.5, 50.4, "left"),
    ("Sarov", 43.3, 54.9, "right"),
    ("Gaza", 34.5, 31.5, "below"),
    ("Hormuz", 56.5, 26.5, "right"),
    ("New Delhi", 77.2, 28.6, "right"),
    ("Lagos", 3.4, 6.5, "left"),
]

# Coarse continent outlines (lon, lat), equirectangular.
CONTINENTS = [
    [(-168, 66), (-150, 70), (-130, 71), (-115, 68), (-100, 68), (-90, 66),
     (-85, 70), (-78, 71), (-70, 62), (-60, 55), (-55, 47), (-60, 45),
     (-68, 44), (-74, 40), (-76, 35), (-80, 32), (-84, 30), (-88, 29),
     (-91, 19), (-96, 16), (-102, 18), (-108, 23), (-114, 29), (-120, 34),
     (-124, 40), (-124, 48), (-130, 55), (-140, 60), (-152, 58), (-162, 58)],
    [(-79, 9), (-76, 4), (-72, 0), (-68, -4), (-60, -5), (-52, -4),
     (-44, -6), (-38, -10), (-35, -15), (-38, -22), (-42, -28), (-48, -32),
     (-55, -35), (-62, -41), (-66, -47), (-68, -52), (-71, -54), (-73, -48),
     (-73, -38), (-72, -28), (-74, -18), (-77, -10), (-80, -4)],
    [(-9, 36), (-6, 43), (-2, 48), (2, 51), (6, 54), (10, 58), (14, 60),
     (18, 62), (22, 66), (26, 70), (30, 70), (34, 67), (32, 62), (28, 58),
     (24, 55), (20, 52), (16, 48), (12, 44), (8, 42), (4, 40), (0, 38),
     (-4, 36)],
    [(-10, 35), (-2, 35), (8, 37), (12, 34), (20, 32), (28, 31), (33, 28),
     (38, 22), (42, 15), (46, 11), (51, 10), (48, 4), (42, -2), (38, -8),
     (34, -16), (30, -24), (26, -30), (20, -35), (16, -32), (13, -20),
     (11, -10), (9, -2), (6, 4), (0, 6), (-8, 5), (-14, 8), (-17, 14),
     (-16, 20), (-14, 27)],
    [(34, 66), (42, 68), (52, 69), (62, 70), (72, 72), (82, 74), (95, 76),
     (108, 77), (122, 73), (135, 72), (148, 71), (160, 70), (172, 67),
     (178, 65), (172, 62), (162, 58), (156, 52), (148, 46), (140, 40),
     (132, 36), (127, 33), (122, 28), (116, 22), (110, 18), (106, 10),
     (102, 8), (98, 12), (94, 18), (90, 22), (86, 20), (82, 16), (78, 10),
     (74, 14), (70, 22), (66, 25), (60, 25), (56, 26), (52, 29), (48, 32),
     (44, 36), (40, 40), (36, 44)],
    [(113, -22), (118, -16), (126, -14), (134, -12), (142, -14), (148, -19),
     (153, -26), (152, -34), (148, -38), (140, -38), (132, -32), (124, -33),
     (116, -34), (112, -28)],
]


def draw_header(d):
    kicker = font(SANS_BOLD, 13)
    title = font(SANS_BOLD, 46)
    date_f = font(SANS_BOLD, 18)
    d.text((MARGIN, 18), "MAKE.FUN  \u00b7  WORLD NEWS POSTER", font=kicker, fill=GOLD)
    d.text((MARGIN, 38), "THE WORLD TODAY", font=title, fill=INK)
    d.text((MARGIN, 90), "Friday 4 December 2026  \u00b7  38 stories  \u00b7  "
           "every event happened or was first reported on this day",
           font=date_f, fill=MUTED)
    d.line([(MARGIN, 116), (W - MARGIN, 116)], fill=GOLD, width=2)


def draw_leads(d):
    y0, y1 = 126, 256
    box_w = (W - 2 * MARGIN - 20) // 3
    num_f = font(SANS_BOLD, 15)
    head_f = font(SANS_BOLD, 16)
    sub_f = font(SANS, 12)
    for i, (num, head, sub) in enumerate(LEADS):
        x0 = MARGIN + i * (box_w + 10)
        x1 = x0 + box_w
        d.rounded_rectangle([x0, y0, x1, y1], radius=8, fill=PANEL,
                            outline=PANEL_LINE, width=1)
        d.text((x0 + 12, y0 + 10), num, font=num_f, fill=RED)
        lines = wrap(d, head, head_f, box_w - 24)
        y = y0 + 32
        for line in lines[:3]:
            d.text((x0 + 12, y), line, font=head_f, fill=INK)
            y += 19
        sub_lines = wrap(d, sub, sub_f, box_w - 24)
        y += 2
        for line in sub_lines[:3]:
            d.text((x0 + 12, y), line, font=sub_f, fill=MUTED)
            y += 15


def draw_map(d):
    y0, y1 = 266, 402
    cap_f = font(SANS_BOLD, 12)
    lab_f = font(SANS_BOLD, 11)
    d.text((MARGIN, y0), "WHERE IT HAPPENED", font=cap_f, fill=GOLD)
    mx0, my0 = MARGIN, y0 + 20
    mw, mh = W - 2 * MARGIN, y1 - my0
    d.rounded_rectangle([mx0, my0, mx0 + mw, my0 + mh], radius=8,
                        fill=(16, 32, 52), outline=PANEL_LINE, width=1)
    lon0, lon1 = -180.0, 180.0
    lat0, lat1 = 84.0, -58.0
    def proj(lon, lat):
        x = mx0 + (lon - lon0) / (lon1 - lon0) * mw
        y = my0 + (lat0 - lat) / (lat0 - lat1) * mh
        return (x, y)
    for poly in CONTINENTS:
        d.polygon([proj(lon, lat) for lon, lat in poly],
                  fill=LAND, outline=LAND_LINE)
    for name, lon, lat, side in DOTS:
        x, y = proj(lon, lat)
        d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=DOT, outline=INK, width=1)
        tw = d.textlength(name, font=lab_f)
        if side == "right":
            d.text((x + 8, y - 6), name, font=lab_f, fill=INK)
        elif side == "left":
            d.text((x - 8 - tw, y - 6), name, font=lab_f, fill=INK)
        else:
            d.text((x - tw / 2, y + 7), name, font=lab_f, fill=INK)


def draw_grid(d):
    cap_f = font(SANS_BOLD, 12)
    tag_f = font(SANS_BOLD, 9)
    head_f = font(SANS, 11)
    d.text((MARGIN, 414), "THE DAY IN 35 STORIES", font=cap_f, fill=GOLD)
    cols, rows = 5, 7
    gap = 10
    cw = (W - 2 * MARGIN - (cols - 1) * gap) // cols
    ch = 63
    y0 = 434
    for idx, (tag, head) in enumerate(GRID):
        r, c = divmod(idx, cols)
        x0 = MARGIN + c * (cw + gap)
        y = y0 + r * ch
        color = TAG_COLORS.get(tag, MUTED)
        d.text((x0, y), tag, font=tag_f, fill=color)
        lines = wrap(d, head, head_f, cw)
        ly = y + 13
        for line in lines[:3]:
            d.text((x0, ly), line, font=head_f, fill=INK)
            ly += 13


def draw_timeline(d):
    y0 = 896
    cap_f = font(SANS_BOLD, 12)
    time_f = font(SANS_BOLD, 12)
    lab_f = font(SANS, 11)
    d.text((MARGIN, y0), "4 DECEMBER IN UTC", font=cap_f, fill=GOLD)
    line_y = y0 + 38
    x0, x1 = MARGIN + 10, W - MARGIN - 10
    d.line([(x0, line_y), (x1, line_y)], fill=PANEL_LINE, width=2)
    n = len(TIMELINE)
    for i, (t, label) in enumerate(TIMELINE):
        x = x0 + (x1 - x0) * i / (n - 1)
        d.ellipse([x - 5, line_y - 5, x + 5, line_y + 5], fill=GOLD)
        tw = d.textlength(t, font=time_f)
        d.text((x - tw / 2, line_y - 24), t, font=time_f, fill=INK)
        lw = d.textlength(label, font=lab_f)
        lx = min(max(x - lw / 2, MARGIN), W - MARGIN - lw)
        d.text((lx, line_y + 10), label, font=lab_f, fill=MUTED)


def draw_footer(d):
    foot_f = font(SANS, 10)
    d.line([(MARGIN, 982), (W - MARGIN, 982)], fill=PANEL_LINE, width=1)
    d.text((MARGIN, 990),
           "All 38 stories happened or were first reported on Friday 4 December 2026. "
           "Sources: public reporting.",
           font=foot_f, fill=MUTED)
    d.text((MARGIN, 1006), "make.fun  \u00b7  news-image-20261204",
           font=foot_f, fill=GOLD)


def render(out_path):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    draw_header(d)
    draw_leads(d)
    draw_map(d)
    draw_grid(d)
    draw_timeline(d)
    draw_footer(d)
    img.save(out_path, "PNG")
    return out_path


if __name__ == "__main__":
    import sys
    target = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    render(target)
    print("wrote", target, os.path.getsize(target), "bytes")
