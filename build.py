#!/usr/bin/env python3
"""ONE DAY, ONE WORLD - the world news of Friday 27 November 2026 in one image.

Draws a 1024x1024 front page with Pillow: masthead, a big date band, a large
world map with numbered pins, a lead story, 15 more story cards and a ticker.
Run locally to (re)generate entry.png; the shipped main.py only copies
entry.png to the output directory, using nothing but the standard library.
Every story was verified against dated reporting of 27 Nov 2026 (see the
fact sheet kept beside this repository in the bounty workspace).
"""
import json
import math
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W = H = 1024

SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"

INK = (18, 22, 30)
PAPER = (250, 247, 238)
NAVY = (13, 34, 64)
RED = (178, 24, 32)
GOLD = (198, 148, 32)
MAP_BG = (214, 228, 238)
LAND = (238, 231, 205)
LAND_EDGE = (120, 110, 84)
CARD_BG = (255, 254, 249)
GREY = (86, 92, 102)


def font(path, size):
    return ImageFont.truetype(path, size)


# ---------------------------------------------------------------- world map
# Simplified continent outlines, hand-authored as (lon, lat) polygons.
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 80),
     (-80, 73), (-85, 69), (-92, 66), (-95, 62), (-82, 55), (-79, 51),
     (-76, 47), (-70, 44), (-74, 40), (-76, 35), (-80, 32), (-81, 26),
     (-84, 30), (-89, 30), (-94, 29), (-97, 26), (-97, 22), (-94, 18),
     (-90, 14), (-83, 9), (-79, 9), (-81, 13), (-87, 16), (-92, 15),
     (-97, 16), (-105, 20), (-110, 23), (-114, 29), (-117, 33), (-122, 37),
     (-124, 46), (-130, 55), (-140, 60), (-155, 60), (-165, 60)],
    # Greenland
    [(-45, 60), (-30, 68), (-22, 70), (-20, 76), (-30, 82), (-55, 80),
     (-60, 76), (-55, 70), (-52, 64)],
    # South America
    [(-79, 9), (-72, 12), (-64, 10), (-55, 6), (-50, 0), (-44, -3),
     (-35, -8), (-39, -13), (-40, -20), (-48, -26), (-52, -33), (-58, -39),
     (-62, -41), (-65, -45), (-67, -50), (-69, -54), (-71, -54), (-73, -46),
     (-73, -37), (-71, -30), (-70, -20), (-75, -15), (-77, -11), (-80, -5),
     (-80, 1), (-77, 4)],
    # Africa
    [(-6, 35), (0, 36), (10, 37), (20, 32), (30, 31), (35, 28), (38, 22),
     (40, 15), (43, 12), (48, 11), (51, 12), (46, 5), (42, -2), (40, -10),
     (40, -18), (36, -22), (33, -27), (28, -33), (20, -35), (17, -32),
     (15, -27), (13, -18), (12, -10), (13, -2), (9, 4), (6, 4), (-3, 5),
     (-8, 5), (-13, 8), (-17, 12), (-17, 15), (-16, 20), (-15, 25),
     (-13, 28), (-10, 31)],
    # Eurasia (outer coast, clockwise from Iberia)
    [(-9, 37), (-9, 43), (-2, 48), (-5, 50), (0, 51), (5, 53), (8, 55),
     (8, 57), (5, 58), (5, 60), (10, 59), (18, 56), (21, 55), (24, 58),
     (28, 60), (30, 62), (28, 66), (32, 70), (45, 68), (60, 69), (75, 72),
     (90, 75), (105, 77), (120, 73), (135, 72), (150, 70), (162, 70),
     (170, 66), (178, 65), (178, 62), (162, 60), (158, 52), (150, 45),
     (142, 42), (135, 35), (127, 34), (122, 31), (120, 25), (115, 23),
     (108, 20), (106, 9), (103, 2), (100, 8), (98, 14), (94, 17), (91, 22),
     (88, 22), (86, 20), (80, 15), (77, 8), (72, 20), (66, 25), (61, 25),
     (57, 26), (55, 24), (52, 25), (50, 29), (48, 30), (50, 26), (55, 17),
     (52, 15), (45, 12), (43, 12), (40, 15), (38, 20), (35, 28), (36, 36),
     (30, 36), (27, 37), (23, 36), (19, 40), (15, 40), (16, 38), (12, 44),
     (8, 44), (3, 43), (0, 39), (-2, 37)],
    # Britain
    [(-5, 50), (-3, 53), (-5, 55), (-3, 57), (-1, 57), (0, 54), (1, 52),
     (0, 51)],
    # Japan
    [(130, 31), (133, 34), (137, 35), (140, 36), (141, 40), (142, 44),
     (143, 43), (141, 39), (139, 35), (135, 34), (131, 32)],
    # Sumatra / Borneo / Java / Sulawesi / New Guinea
    [(95, 5), (100, 0), (104, -3), (106, -6), (103, -4), (99, 1), (96, 4)],
    [(109, 1), (113, 4), (117, 6), (119, 1), (117, -2), (113, -3), (110, -1)],
    [(106, -6), (110, -7), (114, -8), (114, -9), (108, -8), (106, -7)],
    [(119, 0), (121, 1), (123, 0), (120, -2), (119, -1)],
    [(131, -1), (136, -2), (141, -3), (146, -6), (150, -9), (147, -9),
     (142, -8), (136, -4), (132, -3)],
    # Australia
    [(114, -22), (113, -26), (115, -32), (118, -35), (124, -33), (129, -32),
     (132, -32), (135, -35), (138, -36), (140, -38), (145, -38), (150, -37),
     (153, -30), (153, -27), (151, -24), (146, -19), (142, -11), (142, -15),
     (140, -18), (136, -15), (135, -12), (132, -11), (130, -13), (126, -14),
     (122, -17), (118, -20)],
    # New Zealand
    [(167, -45), (170, -44), (172, -43), (174, -41), (176, -38), (178, -37),
     (176, -40), (174, -41), (172, -43), (169, -46)],
    # Madagascar
    [(44, -16), (47, -15), (50, -16), (49, -20), (47, -24), (45, -25),
     (44, -22), (43, -18)],
]

MAP_X0, MAP_Y0, MAP_X1, MAP_Y1 = 12, 176, 1012, 472
LAT_TOP, LAT_BOT = 80, -60


def project(lon, lat):
    x = MAP_X0 + (lon + 180) / 360 * (MAP_X1 - MAP_X0)
    y = MAP_Y0 + (LAT_TOP - lat) / (LAT_TOP - LAT_BOT) * (MAP_Y1 - MAP_Y0)
    return x, y


# ------------------------------------------------------------------- stories
# (number, place, headline, detail, lon, lat, pin_dx, pin_dy)
STORIES = [
    (1, "UKRAINE", "Russian strikes hit rail, energy and homes in 9 regions",
     "155 drones overnight into Friday - at least 1 killed, 6 wounded",
     36.2, 49.9, 9, 3),
    (2, "BRUSSELS", "EU summit closes early Friday, no budget deal",
     "Costa: 24 of 27 back the EUR 45bn Ukraine loan",
     4.35, 50.85, -6, -4),
    (3, "KYIV", "Zelenskyy: the US must press Putin harder",
     "BBC interview aired Friday - 'friend' remark called strange",
     30.52, 50.45, 0, 0),
    (4, "US EAST COAST", "Storm cleanup under way as the rain eases",
     "Outages halved by Friday - 900,000+ at Thursday peak",
     -74.0, 40.71, 0, 0),
    (5, "ISLAMABAD", "Pakistan & Turkey back Saudi under Mecca pact",
     "Friday talks condemn Houthi attacks on the kingdom",
     73.14, 33.73, 0, 0),
    (6, "WELLINGTON", "NZ election deadlocked on the final count",
     "Coalition holds 65 of 130 seats, one short - newcomers decide",
     174.78, -41.29, 0, 0),
    (7, "CANARY ISLANDS", "8 migrants found dead on boat off El Hierro",
     "Boat found Friday - 6 people airlifted to hospital",
     -18.0, 27.7, 0, 0),
    (8, "KARACHI", "Building collapse death toll rises to 8",
     "About 10 still missing in the rubble in Pakistan",
     67.0, 24.86, 0, 0),
    (9, "GULF OF OMAN", "US disables ship running its Iran blockade",
     "Announced Friday - Tehran vows to keep Hormuz shut",
     58.5, 24.8, 0, 0),
    (10, "SHANGHAI", "Stocks jump on every continent",
     "Wall Street's best week in a year - Shanghai +3.7%",
     121.47, 31.23, 0, 0),
    (11, "CHICAGO", "Black Friday brings the shoppers back",
     "Record spending tipped despite inflation worries",
     -87.63, 41.88, 0, 0),
    (12, "MEDITERRANEAN", "Russian flotilla turns back from Libya",
     "Ukrainian sea drones sank a Russian corvette at Benghazi",
     15.0, 37.5, 0, 0),
    (13, "MEXICO CITY", "Mexico files complaint over DEA tip line",
     "Formal protest lodged Friday over the Sinaloa hotline",
     -99.13, 19.43, 0, 0),
    (14, "OTTAWA", "Top court upholds Quebec symbols law",
     "Religious-symbols ban for public servants largely stands",
     -75.7, 45.42, -16, -10),
    (15, "JOHANNESBURG", "Purple Group probes EasyEquities cyber incident",
     "Said Friday: platforms offline, client funds secure",
     28.05, -26.2, 0, 0),
    (16, "BEIRUT", "UN force may stay on in south Lebanon",
     "Proposal underway as the mandate nears its end",
     35.5, 33.89, 12, -12),
]

TICKER = ("SPAIN VOTES SUNDAY IN A SNAP ELECTION, CONSERVATIVES AHEAD  <>  "
          "OIL HEADS FOR ITS FIRST WEEKLY GAIN IN NOVEMBER ON SUPPLY FEARS  <>  "
          "RUGBY: FRANCE FACE SOUTH AFRICA IN THE FIRST NATIONS CHAMPIONSHIP FINAL")


def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def pin(draw, x, y, num):
    r = 11
    draw.ellipse([x - r, y - r, x + r, y + r], fill=RED, outline=(255, 255, 255), width=2)
    f = font(SANS_B, 12 if num < 10 else 10)
    t = str(num)
    w_ = draw.textlength(t, font=f)
    draw.text((x - w_ / 2, y - 7), t, font=f, fill=(255, 255, 255))


def draw_card(draw, x, y, w_, h, story):
    num, place, head, detail = story[0], story[1], story[2], story[3]
    draw.rectangle([x, y, x + w_, y + h], fill=CARD_BG, outline=(196, 188, 168), width=1)
    draw.rectangle([x, y, x + 4, y + h], fill=RED)
    r = 10
    cx, cy = x + 20, y + 17
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=NAVY)
    f_num = font(SANS_B, 11 if num < 10 else 9)
    t = str(num)
    draw.text((cx - draw.textlength(t, font=f_num) / 2, cy - 7), t, font=f_num,
              fill=(255, 255, 255))
    draw.text((x + 38, y + 9), place, font=font(SANS_B, 12), fill=RED)
    f_head = font(SANS_B, 14)
    lines = wrap(draw, head, f_head, w_ - 48)[:2]
    ly = y + 27
    for ln in lines:
        draw.text((x + 10, ly), ln, font=f_head, fill=INK)
        ly += 16
    f_det = font(SANS, 11)
    d = detail
    while draw.textlength(d, font=f_det) > w_ - 20 and " " in d:
        d = d.rsplit(" ", 1)[0]
    if d != detail:
        d = d.rstrip(" ,-") + "..."
    draw.text((x + 10, y + h - 15), d, font=f_det, fill=GREY)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    # Masthead (fresh name, navy band, gold rule)
    draw.rectangle([0, 0, W, 100], fill=NAVY)
    draw.rectangle([0, 100, W, 104], fill=GOLD)
    draw.text((28, 10), "THE WORLD'S NEWS - ONE PAGE - SIXTEEN STORIES",
              font=font(SANS_B, 13), fill=(232, 197, 110))
    draw.text((26, 30), "ONE DAY, ONE WORLD", font=font(SERIF_B, 52),
              fill=(255, 255, 255))
    # small globe emblem, top right
    gx, gy, gr = 956, 50, 34
    draw.ellipse([gx - gr, gy - gr, gx + gr, gy + gr], outline=(232, 197, 110), width=2)
    draw.ellipse([gx - 13, gy - gr, gx + 13, gy + gr], outline=(232, 197, 110), width=1)
    draw.line([gx - gr, gy, gx + gr, gy], fill=(232, 197, 110), width=1)
    draw.line([gx - 30, gy - 18, gx + 30, gy - 18], fill=(232, 197, 110), width=1)
    draw.line([gx - 30, gy + 18, gx + 30, gy + 18], fill=(232, 197, 110), width=1)

    # Date band - the day, big and unmissable
    draw.rectangle([0, 104, W, 152], fill=RED)
    f_date = font(SANS_B, 38)
    date_txt = "FRIDAY 27 NOVEMBER 2026"
    dw = draw.textlength(date_txt, font=f_date)
    draw.text(((W - dw) / 2, 108), date_txt, font=f_date, fill=(255, 255, 255))
    f_sub = font(SERIF, 15)
    sub = "Every story on this page happened, or was first reported, on Friday 27 November 2026"
    sw = draw.textlength(sub, font=f_sub)
    draw.text(((W - sw) / 2, 156), sub, font=f_sub, fill=INK)

    # World map
    draw.rectangle([MAP_X0, MAP_Y0, MAP_X1, MAP_Y1], fill=MAP_BG,
                   outline=NAVY, width=2)
    for lon in range(-150, 180, 30):
        x, _ = project(lon, 0)
        draw.line([x, MAP_Y0, x, MAP_Y1], fill=(196, 214, 228), width=1)
    for lat in range(-40, 80, 20):
        _, y = project(0, lat)
        draw.line([MAP_X0, y, MAP_X1, y], fill=(196, 214, 228), width=1)
    for poly in CONTINENTS:
        pts = [project(lon, lat) for lon, lat in poly]
        draw.polygon(pts, fill=LAND, outline=LAND_EDGE)
    draw.text((MAP_X0 + 10, MAP_Y1 - 40), "WHERE IT HAPPENED",
              font=font(SANS_B, 12), fill=NAVY)
    draw.text((MAP_X0 + 10, MAP_Y1 - 24), "pins = story numbers",
              font=font(SANS, 11), fill=NAVY)
    for s in STORIES:
        tx, ty = project(s[4], s[5])
        px, py = tx + s[6], ty + s[7]
        if s[6] or s[7]:
            draw.line([tx, ty, px, py], fill=RED, width=1)
            draw.ellipse([tx - 2, ty - 2, tx + 2, ty + 2], fill=RED)
        pin(draw, px, py, s[0])

    # Lead story bar (story 1)
    lead = STORIES[0]
    draw.rectangle([12, 480, 1012, 550], fill=NAVY)
    draw.rectangle([12, 480, 1012, 484], fill=GOLD)
    draw.text((26, 490), "LEAD STORY  1 - " + lead[1], font=font(SANS_B, 13),
              fill=(232, 197, 110))
    draw.text((26, 506), lead[2], font=font(SERIF_B, 24), fill=(255, 255, 255))
    draw.text((26, 536), lead[3], font=font(SANS, 12), fill=(206, 216, 232))

    # Story grid: stories 2..16, three columns by five rows
    grid = STORIES[1:]
    gx0, gy0, gw, gh, gap = 12, 558, 329, 77, 6
    for i, s in enumerate(grid):
        col, row = i % 3, i // 3
        draw_card(draw, gx0 + col * (gw + gap), gy0 + row * (gh + 3), gw, gh, s)

    # Ticker
    draw.rectangle([0, 954, W, 1002], fill=INK)
    draw.text((16, 958), "ALSO ON FRIDAY 27 NOV 2026:", font=font(SANS_B, 11),
              fill=(232, 197, 110))
    f_tick = font(SANS_B, 11)
    tlines = wrap(draw, TICKER, f_tick, W - 32)[:2]
    ty = 973
    for ln in tlines:
        draw.text((16, ty), ln, font=f_tick, fill=(255, 255, 255))
        ty += 13
    f_foot = font(SANS, 11)
    foot = "One image - 16 stories - drawn from the day's reporting of Friday 27 November 2026"
    fw = draw.textlength(foot, font=f_foot)
    draw.text(((W - fw) / 2, 1007), foot, font=f_foot, fill=GREY)

    out = os.path.join(HERE, "entry.png")
    img.save(out, optimize=True)
    if os.path.getsize(out) > 1_000_000:
        img.quantize(colors=256).save(out, optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
