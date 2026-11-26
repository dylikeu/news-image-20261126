#!/usr/bin/env python3
"""Draw the news-image-20261126 front page: one day of world news,
Thursday 26 November 2026, as a 1024x1024 PNG.

Every scene is painted on its own layer exactly the size of its box
and then pasted in, so no drawn pixel can spill outside its box.
Every text block is wrapped at a FIXED font size and cut off with an
ellipsis as a safety net, so no text can overflow its box either.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "news.png")

PAPER = (247, 243, 234, 255)
INK = (26, 26, 26, 255)
MUTED = (90, 86, 78, 255)
RULE = (180, 172, 158, 255)
RED = (176, 42, 32, 255)
NAVY = (31, 58, 95, 255)
GREEN = (46, 125, 50, 255)
AMBER = (176, 124, 0, 255)
CARD = (255, 255, 255, 255)
EDGE = (205, 198, 186, 255)
GOLD = (255, 210, 90, 255)

FONTDIR = "/usr/share/fonts/truetype/dejavu/"


def _load(name, size):
    return ImageFont.truetype(FONTDIR + name, size)


def serif_b(s):
    return _load("DejaVuSerif-Bold.ttf", s)


def sans_b(s):
    return _load("DejaVuSans-Bold.ttf", s)


def sans(s):
    return _load("DejaVuSans.ttf", s)


def serif(s):
    return _load("DejaVuSerif.ttf", s)


def wrap_lines(d, text, fnt, max_w):
    """Greedy word wrap to lines that fit max_w at a fixed size."""
    out, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=fnt) <= max_w:
            cur = t
        else:
            if cur:
                out.append(cur)
            cur = w
    if cur:
        out.append(cur)
    return out


def fit(d, text, fnt, max_w, max_n):
    """Wrap to at most max_n lines; cut the last with an ellipsis."""
    lines = wrap_lines(d, text, fnt, max_w)
    if len(lines) <= max_n:
        return lines
    keep = lines[:max_n]
    last = keep[-1]
    while last and d.textlength(last + " …", font=fnt) > max_w:
        last = last.rsplit(" ", 1)[0] if " " in last else last[:-1]
    keep[-1] = (last + " …") if last else "…"
    return keep


def clip(d, text, fnt, max_w):
    """One line, shortened with an ellipsis until it fits."""
    if d.textlength(text, font=fnt) <= max_w:
        return text
    t = text
    while t and d.textlength(t + " …", font=fnt) > max_w:
        t = t.rsplit(" ", 1)[0] if " " in t else t[:-1]
    return (t + " …") if t else "…"


def pill_w(label):
    return int(sans_b(8).getlength(label)) + 12


def pill(d, x, y, label, kind):
    """Proof-tag pill on a card's top row. Returns its width."""
    fnt = sans_b(8)
    w = int(d.textlength(label, font=fnt)) + 12
    col = GREEN if kind == "CONFIRMED" else AMBER
    d.rounded_rectangle([x, y, x + w, y + 13], radius=6, fill=col)
    d.text((x + 6, y + 2), label, font=fnt, fill=(255, 255, 255, 255))
    return w


def layer(w, h):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


# ------------------------------------------------------------------ scenes
def scene_tariffs(w, h):
    """Hero 1: a tariff document listing the rates, a globe, a big
    red percent sign and a falling arrow."""
    im, d = layer(w, h)
    d.rectangle([0, 0, w, h], fill=(24, 32, 64, 255))
    # document sheet, left
    x0, y0, x1, y1 = 12, 10, 158, h - 10
    d.rectangle([x0, y0, x1, y1], fill=(245, 242, 232, 255))
    d.rectangle([x0, y0, x1, y0 + 15], fill=RED)
    d.text((x0 + 7, y0 + 2), "TARIFFS", font=sans_b(10),
           fill=(255, 255, 255, 255))
    d.text((x0 + 8, 28), "14 partners", font=sans_b(10),
           fill=(26, 26, 26, 255))
    rates = [("China", "20%"), ("India", "25%"), ("Vietnam", "35%"),
             ("EU · Japan", "15%")]
    ry = 44
    for name, pct in rates:
        d.text((x0 + 8, ry), name, font=sans(8), fill=(60, 58, 54, 255))
        pw = d.textlength(pct, font=sans_b(8))
        d.text((x1 - 8 - pw, ry), pct, font=sans_b(8),
               fill=(176, 42, 32, 255))
        ry += 11
    # globe, centre-right
    gx, gy, gr = 208, 44, 30
    d.ellipse([gx - gr, gy - gr, gx + gr, gy + gr],
              fill=(40, 90, 140, 255), outline=(150, 200, 240, 255), width=2)
    d.ellipse([gx - 10, gy - gr, gx + 10, gy + gr],
              outline=(150, 200, 240, 255), width=1)
    d.line([(gx - gr, gy), (gx + gr, gy)], fill=(150, 200, 240, 255), width=1)
    d.arc([gx - gr, gy - 16, gx + gr, gy + 16], start=200, end=340,
          fill=(150, 200, 240, 255), width=1)
    d.arc([gx - gr, gy - 16, gx + gr, gy + 16], start=20, end=160,
          fill=(150, 200, 240, 255), width=1)
    # big percent sign, far right, ending above the bottom edge
    d.text((256, 18), "%", font=sans_b(46), fill=(255, 90, 60, 255))
    # falling arrow under the globe
    d.line([(gx, gy + gr + 3), (gx, h - 18)], fill=(255, 90, 60, 255), width=4)
    d.polygon([(gx - 8, h - 26), (gx + 8, h - 26), (gx, h - 12)],
              fill=(255, 90, 60, 255))
    return im


def scene_gulf(w, h):
    """Hero 2: a supertanker on a dark sea, a mine blast bursting
    from its deck, a missile streaking across the sky."""
    im, d = layer(w, h)
    d.rectangle([0, 0, w, h], fill=(14, 22, 40, 255))
    # sky stars
    for sx, sy in ((30, 8), (70, 14), (250, 6), (290, 16), (180, 10)):
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=(200, 210, 230, 255))
    # missile streak, top right, ending inside the box
    d.line([(232, 10), (290, 28)], fill=(255, 200, 90, 255), width=3)
    d.ellipse([288, 26, 296, 34], fill=(255, 240, 160, 255))
    # sea
    d.rectangle([0, 60, w, h], fill=(24, 68, 104, 255))
    for wx in range(8, w - 8, 26):
        d.line([(wx, 72), (min(wx + 14, w - 2), 72)], fill=(90, 150, 190, 255), width=2)
        d.line([(wx + 6, 86), (min(wx + 20, w - 2), 86)], fill=(70, 130, 170, 255), width=2)
    # tanker hull
    hx0, hy0, hx1, hy1 = 26, 50, w - 26, 72
    d.polygon([(hx0, hy0), (hx1, hy0), (hx1 - 14, hy1), (hx0 + 10, hy1)],
              fill=(40, 40, 46, 255))
    d.rectangle([hx0, hy0, hx1, hy0 + 4], fill=(120, 30, 24, 255))
    # deck tanks
    for i, col in enumerate(((200, 90, 40), (40, 110, 160), (180, 170, 60))):
        cx0 = 48 + i * 62
        d.rectangle([cx0, hy0 - 15, cx0 + 54, hy0 - 2], fill=col + (255,))
    # bridge tower, right end
    d.rectangle([hx1 - 50, hy0 - 28, hx1 - 20, hy0 - 2],
                fill=(220, 225, 230, 255))
    d.rectangle([hx1 - 46, hy0 - 24, hx1 - 24, hy0 - 16],
                fill=(30, 60, 100, 255))
    # fire on the mid-deck: tall thin tongues of different heights,
    # so it reads as flame, never as a round sun; tips stay in the box
    bx, by = w // 2 - 18, 50
    d.ellipse([bx - 16, by - 12, bx + 16, by + 2], fill=(255, 140, 30, 255))
    d.ellipse([bx - 9, by - 10, bx + 9, by + 2], fill=(255, 190, 60, 255))
    d.polygon([(bx - 14, by - 8), (bx - 8, by - 34), (bx - 1, by - 8)],
              fill=(255, 170, 50, 255))
    d.polygon([(bx - 4, by - 8), (bx + 1, by - 44), (bx + 7, by - 8)],
              fill=(255, 220, 100, 255))
    d.polygon([(bx + 5, by - 8), (bx + 11, by - 28), (bx + 15, by - 8)],
              fill=(255, 170, 50, 255))
    # second, smaller flame on the left tank
    sx, sy = bx - 52, 50
    d.polygon([(sx - 8, sy - 6), (sx - 3, sy - 24), (sx + 3, sy - 6)],
              fill=(255, 190, 60, 255))
    d.polygon([(sx - 2, sy - 6), (sx + 2, sy - 18), (sx + 6, sy - 6)],
              fill=(255, 240, 150, 255))
    # naval mine under the water, left foreground
    mx, my = 48, 88
    d.ellipse([mx - 7, my - 7, mx + 7, my + 7], fill=(20, 20, 24, 255))
    for ang in range(0, 360, 45):
        x2 = mx + int(11 * math.cos(math.radians(ang)))
        y2 = my + int(11 * math.sin(math.radians(ang)))
        d.line([(mx, my), (x2, y2)], fill=(20, 20, 24, 255), width=2)
    return im


def scene_cairo(w, h):
    """Hero 3: a night ring road, an overturned fuel tanker in
    flames, smoke rising, cars stopped behind it."""
    im, d = layer(w, h)
    d.rectangle([0, 0, w, h], fill=(18, 16, 28, 255))
    # street lights
    for lx in (40, 130, 230, 290):
        d.line([(lx, 8), (lx, 34)], fill=(90, 90, 100, 255), width=2)
        d.ellipse([lx - 4, 4, lx + 4, 12], fill=(255, 220, 130, 255))
    # road
    d.rectangle([0, 56, w, h], fill=(38, 38, 44, 255))
    for dx in range(6, w - 6, 34):
        d.line([(dx, 82), (dx + 18, 82)], fill=(220, 200, 90, 255), width=2)
    # overturned tanker: cylinder on its side, tilted
    cx, cy = w // 2 - 10, 62
    d.rounded_rectangle([cx - 62, cy - 12, cx + 62, cy + 12], radius=12,
                        fill=(200, 200, 205, 255))
    d.rectangle([cx - 62, cy - 12, cx - 50, cy + 12], fill=(150, 150, 155, 255))
    d.rectangle([cx + 40, cy - 12, cx + 62, cy + 12], fill=(176, 42, 32, 255))
    d.text((cx - 12, cy - 7), "FUEL", font=sans_b(11), fill=(40, 40, 44, 255))
    # wheels up in the air, overlapping the tanker's top edge
    for wx in (cx - 40, cx + 10):
        d.ellipse([wx - 6, cy - 17, wx + 6, cy - 5], fill=(20, 20, 22, 255))
    # flames above the tanker: tall thin tongues, never a round ball
    bx, by = cx + 6, 50
    d.ellipse([bx - 15, by - 10, bx + 15, by + 2], fill=(255, 140, 30, 255))
    d.ellipse([bx - 8, by - 8, bx + 8, by + 2], fill=(255, 190, 60, 255))
    d.polygon([(bx - 13, by - 6), (bx - 7, by - 30), (bx - 1, by - 6)],
              fill=(255, 170, 50, 255))
    d.polygon([(bx - 3, by - 6), (bx + 2, by - 40), (bx + 8, by - 6)],
              fill=(255, 220, 100, 255))
    d.polygon([(bx + 6, by - 6), (bx + 12, by - 24), (bx + 16, by - 6)],
              fill=(255, 170, 50, 255))
    # smoke: one connected plume rising and drifting right, in the box
    for (sx, sy, r) in ((cx + 48, 34, 10), (cx + 62, 24, 12),
                        (cx + 78, 16, 10), (cx + 92, 12, 7)):
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(105, 100, 96, 255))
    # stopped cars behind, left
    for carx in (16, 62):
        d.rectangle([carx, cy + 2, carx + 34, cy + 12], fill=(70, 90, 130, 255))
        d.rectangle([carx + 6, cy - 4, carx + 26, cy + 2],
                    fill=(90, 110, 150, 255))
    return im


def mini(kind, w, h):
    """Small drawn scene for a medium card: coloured band + one icon,
    everything inside the band."""
    im, d = layer(w, h)
    bands = {
        "kyiv": (30, 30, 44), "gaza": (24, 28, 52), "fcc": (16, 24, 54),
        "ebola": (90, 20, 24), "bangkok": (60, 40, 30), "bogor": (28, 24, 20),
        "migration": (20, 60, 90), "eu": (20, 40, 110), "court": (70, 60, 50),
        "kim": (50, 24, 24), "macys": (120, 40, 90), "norse": (40, 80, 130),
    }
    d.rectangle([0, 0, w, h], fill=bands[kind] + (255,))
    cx, cy = w // 2, h // 2
    if kind == "kyiv":
        # tower block + missile streak + blast star
        d.rectangle([cx - 44, cy - 6, cx - 20, cy + 12], fill=(12, 14, 26, 255))
        d.rectangle([cx - 14, cy - 12, cx + 8, cy + 12], fill=(16, 18, 32, 255))
        for wy in (-8, -2, 4):
            d.rectangle([cx - 10, cy + wy, cx - 4, cy + wy + 3],
                        fill=(255, 210, 90, 255))
        d.line([(cx + 16, cy - 12), (cx + 38, cy + 2)],
               fill=(255, 200, 90, 255), width=2)
        d.ellipse([cx + 36, cy, cx + 42, cy + 6], fill=(255, 240, 160, 255))
        d.ellipse([cx + 18, cy - 12, cx + 26, cy - 4], fill=(255, 190, 60, 255))
    elif kind == "gaza":
        for bx0, bw, bh in ((cx - 40, 22, 12), (cx - 16, 26, 16),
                            (cx + 12, 24, 10)):
            d.rectangle([bx0, cy + 12 - bh, bx0 + bw, cy + 12],
                        fill=(12, 14, 30, 255))
        d.ellipse([cx + 22, cy - 12, cx + 30, cy - 4], fill=(255, 190, 60, 255))
        d.ellipse([cx + 24, cy - 10, cx + 28, cy - 6], fill=(255, 240, 160, 255))
    elif kind == "fcc":
        # satellite: body + two panels, stars around
        for sx, sy in ((cx - 52, cy - 9), (cx - 34, cy + 7), (cx + 44, cy - 10),
                       (cx + 52, cy + 5), (cx + 6, cy - 12)):
            d.ellipse([sx, sy, sx + 2, sy + 2], fill=(255, 255, 220, 255))
        d.rectangle([cx - 34, cy - 5, cx - 10, cy + 5], fill=(40, 90, 180, 255))
        d.rectangle([cx + 10, cy - 5, cx + 34, cy + 5], fill=(40, 90, 180, 255))
        d.rectangle([cx - 10, cy - 7, cx + 10, cy + 7], fill=(220, 225, 235, 255))
        d.polygon([(cx - 2, cy - 13), (cx + 2, cy - 13), (cx, cy - 7)],
                  fill=(255, 80, 60, 255))
    elif kind == "ebola":
        # spiky virus blob + white cross, sized to the 28px band
        d.ellipse([cx - 9, cy - 8, cx + 9, cy + 8], fill=(200, 40, 40, 255))
        for ang in range(0, 360, 30):
            x2 = cx + int(12 * math.cos(math.radians(ang)))
            y2 = cy + int(12 * math.sin(math.radians(ang)))
            d.line([(cx, cy), (x2, y2)], fill=(220, 60, 60, 255), width=2)
        d.rectangle([cx + 22, cy - 8, cx + 28, cy + 8], fill=(255, 255, 255, 255))
        d.rectangle([cx + 18, cy - 4, cx + 32, cy + 4], fill=(255, 255, 255, 255))
    elif kind == "bangkok":
        # refinery: two tanks, a tower, flame anchored on its top
        d.rectangle([cx - 40, cy - 2, cx - 8, cy + 10], fill=(200, 200, 200, 255))
        d.rectangle([cx - 4, cy - 6, cx + 12, cy + 10], fill=(220, 220, 220, 255))
        d.rectangle([cx + 18, cy - 8, cx + 24, cy + 10], fill=(230, 230, 230, 255))
        d.polygon([(cx + 17, cy - 8), (cx + 21, cy - 13), (cx + 25, cy - 8)],
                  fill=(255, 170, 40, 255))
        d.ellipse([cx + 15, cy - 12, cx + 27, cy - 4], fill=(255, 200, 80, 255))
    elif kind == "bogor":
        # mine shaft mouth, a helmet dome at its edge, lamp beam down
        d.ellipse([cx - 30, cy - 8, cx + 2, cy + 12], fill=(8, 8, 10, 255))
        d.ellipse([cx - 26, cy - 4, cx - 2, cy + 8], fill=(18, 18, 22, 255))
        # helmet: yellow half-dome sitting on the shaft's rim
        d.pieslice([cx - 14, cy - 12, cx + 10, cy + 6], start=180, end=360,
                   fill=(230, 190, 40, 255))
        d.rectangle([cx - 16, cy + 4, cx + 12, cy + 7], fill=(200, 160, 30, 255))
        # lamp dot + beam cone into the dark shaft
        d.ellipse([cx - 4, cy - 8, cx + 2, cy - 2], fill=(255, 240, 160, 255))
        d.polygon([(cx - 3, cy - 2), (cx + 1, cy - 2), (cx + 8, cy + 10),
                   (cx - 10, cy + 10)], fill=(255, 220, 100, 255))
    elif kind == "migration":
        # falling bars + down arrow
        for i, bh in enumerate((14, 11, 8, 5)):
            bx0 = cx - 38 + i * 16
            d.rectangle([bx0, cy + 12 - bh, bx0 + 10, cy + 12],
                        fill=(150, 200, 240, 255))
        d.line([(cx + 16, cy - 10), (cx + 40, cy + 10)],
               fill=(255, 220, 90, 255), width=3)
        d.polygon([(cx + 40, cy + 10), (cx + 32, cy + 8), (cx + 38, cy + 2)],
                  fill=(255, 220, 90, 255))
    elif kind == "eu":
        # circle of stars on blue
        for i in range(12):
            ang = math.radians(i * 30 - 90)
            sx = cx + int(16 * math.cos(ang))
            sy = cy + int(11 * math.sin(ang))
            d.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=(255, 220, 60, 255))
        d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(255, 255, 255, 255))
    elif kind == "court":
        d.rectangle([cx - 30, cy - 12, cx + 30, cy - 8], fill=(240, 235, 220, 255))
        d.rectangle([cx - 30, cy + 8, cx + 30, cy + 12], fill=(240, 235, 220, 255))
        for px in (-24, -3, 18):
            d.rectangle([cx + px, cy - 8, cx + px + 6, cy + 8],
                        fill=(240, 235, 220, 255))
    elif kind == "kim":
        # missile standing on a launcher, flame below — all in 28px
        d.rectangle([cx - 3, cy - 8, cx + 3, cy + 4], fill=(230, 230, 235, 255))
        d.polygon([(cx - 3, cy - 8), (cx, cy - 13), (cx + 3, cy - 8)],
                  fill=(255, 80, 60, 255))
        d.rectangle([cx - 12, cy + 4, cx + 12, cy + 8], fill=(120, 120, 125, 255))
        d.polygon([(cx - 4, cy + 8), (cx, cy + 13), (cx + 4, cy + 8)],
                  fill=(255, 170, 40, 255))
        for sx, sy in ((cx - 30, cy - 8), (cx + 28, cy - 10), (cx + 34, cy + 6)):
            d.ellipse([sx, sy, sx + 2, sy + 2], fill=(255, 255, 220, 255))
    elif kind == "macys":
        # giant parade balloon + strings + basket
        d.ellipse([cx - 16, cy - 13, cx + 16, cy + 5], fill=(255, 120, 140, 255))
        d.ellipse([cx - 8, cy - 9, cx + 2, cy - 1], fill=(255, 180, 190, 255))
        d.line([(cx - 10, cy + 5), (cx - 14, cy + 10)], fill=(240, 240, 240, 255), width=1)
        d.line([(cx + 10, cy + 5), (cx + 14, cy + 10)], fill=(240, 240, 240, 255), width=1)
        d.rectangle([cx - 14, cy + 10, cx + 14, cy + 13], fill=(180, 140, 80, 255))
    elif kind == "norse":
        # plane on the ground, crossed out
        d.polygon([(cx - 34, cy - 2), (cx + 28, cy - 6), (cx + 34, cy - 2),
                   (cx + 28, cy + 2)], fill=(240, 240, 240, 255))
        d.polygon([(cx - 6, cy - 4), (cx + 6, cy - 14), (cx + 10, cy - 4)],
                  fill=(220, 220, 220, 255))
        d.polygon([(cx - 6, cy), (cx + 4, cy + 8), (cx + 8, cy)],
                  fill=(220, 220, 220, 255))
        d.line([(cx - 40, cy + 10), (cx + 40, cy - 10)],
               fill=(255, 60, 40, 255), width=3)
    return im


# ------------------------------------------------------------------ data
HEROES = [
    dict(kicker="TRADE · TARIFFS", scene=scene_tariffs, tag="REPORTED",
         head="US proposes new tariffs on 14 trading partners",
         deck="China 20%, India 25%, Vietnam 35%; EU, Japan and others "
             "15%. Hearing 25 January.",
         src="Reuters / BBC"),
    dict(kicker="MIDDLE EAST · GULF", scene=scene_gulf, tag="REPORTED",
         head="Iran claims supertanker mined; Houthis fire at Riyadh",
         deck="Tehran says a tanker with 2m barrels hit a mine off "
             "Oman. Missiles fired towards Riyadh.",
         src="Reuters / CBS"),
    dict(kicker="DISASTER · EGYPT", scene=scene_cairo, tag="CONFIRMED",
         head="Fuel tanker fire kills 31 on Cairo ring road",
         deck="A tanker overturned and caught fire in Giza; 31 people "
             "died, 21 were hurt and 27 vehicles burned.",
         src="BBC"),
]

MEDIUMS = [
    dict(kicker="WAR · UKRAINE", kind="kyiv", tag="REPORTED",
         head="Russia hits Kyiv with ballistic missiles",
         deck="A shopping centre was hit and seven people were wounded; "
             "grain ships were struck near Odesa.",
         src="Reuters"),
    dict(kicker="WAR · GAZA", kind="gaza", tag="REPORTED",
         head="Israeli strikes kill nine in Gaza",
         deck="Nine Palestinians were killed overnight, including a "
             "Hamas deputy minister, medics said.",
         src="Reuters"),
    dict(kicker="SPACE · USA", kind="fcc", tag="CONFIRMED",
         head="FCC approves SpaceX plan for a million satellites",
         deck="The Starmind constellation would put up to one million "
             "satellites in orbit for data centres.",
         src="BBC"),
    dict(kicker="HEALTH · DR CONGO", kind="ebola", tag="CONFIRMED",
         head="DR Congo Ebola cases pass 12,000",
         deck="12,021 cases, 5,904 deaths — the fastest-growing Ebola "
             "outbreak in history.",
         src="AP / Reuters"),
    dict(kicker="DISASTER · THAILAND", kind="bangkok", tag="CONFIRMED",
         head="Fire at Bangkok oil refinery injures seven",
         deck="An explosion and fire hit a Bangchak refinery in eastern "
             "Bangkok; four of the injured are serious.",
         src="Reuters"),
    dict(kicker="DISASTER · INDONESIA", kind="bogor", tag="CONFIRMED",
         head="Bogor mine flood: 13 dead, 13 missing",
         deck="Rain flooded an illegal gold mine on Monday; 13 bodies "
             "were found and 13 miners are still trapped.",
         src="Reuters"),
    dict(kicker="MIGRATION · UK", kind="migration", tag="CONFIRMED",
         head="UK net migration falls to 77,000",
         deck="The lowest since 1997 outside the pandemic; asylum claims "
             "also fell, figures showed.",
         src="BBC"),
    dict(kicker="POLITICS · EU", kind="eu", tag="CONFIRMED",
         head="EU leaders meet over €2 trillion budget",
         deck="Leaders gathered in Brussels over the bloc's long-term "
             "budget and more funding for Ukraine.",
         src="Reuters"),
    dict(kicker="JUSTICE · SOUTH AFRICA", kind="court", tag="CONFIRMED",
         head="Court throws out Ramaphosa impeachment report",
         deck="A court threw out the report behind the push to impeach "
             "President Cyril Ramaphosa.",
         src="Reuters"),
    dict(kicker="SECURITY · N. KOREA", kind="kim", tag="REPORTED",
         head="Kim vows to build more nuclear weapons",
         deck="Kim Jong Un visited nuclear facilities and called for more "
             "weapons after ignoring Trump's overture.",
         src="NPR / BBC"),
    dict(kicker="CULTURE · USA", kind="macys", tag="CONFIRMED",
         head="Macy's 100th parade postponed to Saturday",
         deck="The Thanksgiving parade moved for the first time ever as "
             "a storm bears down on New York.",
         src="AP"),
    dict(kicker="ECONOMY · NORWAY", kind="norse", tag="CONFIRMED",
         head="Norse Atlantic suspends all flights",
         deck="The budget airline stopped flying and warned it may file "
             "for bankruptcy as shares collapsed.",
         src="BBC / CNBC"),
]

ALSO_ON = [
    "Champions League: Liverpool 3-0 Brugge; Lille stun Bayern — round-ups",
    "US tells citizens to leave Iran as war fears grow — OneTurn",
    "China investigates Shanghai party chief Chen Jining — Reuters",
    "Spain votes Sunday with right favoured — OneTurn",
    "UK sends convicted refugees to Eswatini — BBC",
    "Hong Kong marks year since fire killed 168 — OneTurn",
    "Nepal begins declaring missing flood victims dead — OneTurn",
    "Judges suggest dropping most serious Netanyahu charge — OneTurn",
    "Nearly 2,000 migrants reach Canary Islands in a day — OneTurn",
    "Drone attacks kill at least 15 in Sudan's Blue Nile — OneTurn",
    "Bank of Korea raises rate to 3.25% — OneTurn",
    "Iraq court backs federal control of Kurdistan oil — OneTurn",
    "UK energy bills to rise 26% in January — OneTurn",
    "Poundland collapses into administration — OneTurn",
    "Greek workers strike over living costs — OneTurn",
    "OPEC blames EU for COP31 collapse — Reuters",
    "UN warns aid cuts may raise HIV infections — OneTurn",
    "Australia projected to miss 2035 emissions target — OneTurn",
    "Rare lakes found beneath the Red Sea — OneTurn",
    "Euclid telescope finds its first comet — OneTurn",
    "Physicists trap and cool a positron — OneTurn",
    "Brazil–Argentina rift deepens; Lula invite in doubt — EIN",
    "Canadian astronaut welcomes baby girl from space — OneTurn",
    "Veruschka, pioneering supermodel, dies at 87 — OneTurn",
    "King Crimson co-founder Michael Giles dies at 84 — OneTurn",
    "Duran Duran guitarist Andy Taylor dies — OneTurn",
    "Jannik Sinner out of Australian Open after knee surgery — OneTurn",
]

TIMELINE = [
    ("00:27", "Bogor: 13 bodies recovered from flooded mine"),
    ("01:27", "FCC approves SpaceX's million-satellite plan"),
    ("03:38", "Norse Atlantic suspends all flights"),
    ("05:03", "UK net migration falls to 77,000"),
    ("05:43", "AP: Macy's 100th parade postponed to Saturday"),
    ("13:47", "Ebola cases pass 12,000 in DR Congo"),
]

# lon/lat polygons, drawn by hand (simplified world outline)
CONTINENTS = [
    # North America
    [(-168, 66), (-150, 70), (-130, 71), (-110, 68), (-95, 69), (-85, 66),
     (-80, 73), (-70, 70), (-60, 60), (-55, 52), (-60, 46), (-68, 44),
     (-70, 40), (-75, 35), (-80, 26), (-81, 31), (-84, 30), (-90, 21),
     (-94, 17), (-97, 16), (-105, 20), (-110, 23), (-115, 29), (-120, 34),
     (-124, 40), (-124, 48), (-130, 55), (-140, 60), (-152, 58), (-162, 55),
     (-168, 66)],
    # Greenland
    [(-58, 64), (-48, 60), (-40, 60), (-32, 68), (-40, 76), (-55, 76),
     (-60, 73), (-58, 64)],
    # South America
    [(-80, 9), (-77, 8), (-72, 11), (-64, 10), (-60, 8), (-52, 4),
     (-50, 0), (-44, -3), (-35, -8), (-38, -15), (-40, -22), (-48, -27),
     (-52, -33), (-58, -35), (-62, -39), (-65, -41), (-68, -47),
     (-69, -52), (-73, -53), (-73, -45), (-73, -37), (-71, -30),
     (-70, -20), (-75, -15), (-80, -6), (-81, 0), (-80, 9)],
    # Africa
    [(-17, 15), (-16, 20), (-10, 30), (-5, 35), (0, 36), (10, 37),
     (11, 34), (20, 32), (30, 31), (32, 31), (35, 28), (38, 22),
     (43, 12), (48, 11), (51, 11), (46, 5), (41, -2), (40, -10),
     (36, -18), (32, -26), (28, -33), (20, -35), (16, -28), (12, -18),
     (13, -12), (9, -1), (9, 4), (4, 6), (-8, 5), (-13, 8), (-17, 15)],
    # Eurasia — clockwise from Gibraltar, up the Atlantic coast,
    # round Scandinavia and the Arctic, down the Pacific coast,
    # round India and Arabia, back along the Mediterranean
    [(-9, 36), (-9, 38), (-9, 43), (-2, 44), (-1, 47), (-4, 48),
     (0, 50), (2, 51), (4, 52), (7, 54), (8, 57), (10, 57), (10, 55),
     (12, 56), (14, 57), (18, 59), (21, 60), (24, 60), (22, 63),
     (21, 66), (25, 71), (30, 70), (33, 68), (35, 66), (40, 65),
     (44, 68), (50, 69), (55, 68), (60, 69), (68, 70), (75, 72),
     (80, 73), (85, 74), (90, 75), (95, 76), (100, 77), (105, 77),
     (110, 74), (115, 73), (120, 73), (125, 72), (130, 72), (135, 71),
     (140, 72), (145, 71), (150, 70), (155, 70), (160, 70), (165, 69),
     (170, 67), (178, 66), (178, 65), (170, 60), (162, 56), (156, 52),
     (150, 59), (142, 54), (141, 45), (135, 43),
     (130, 42), (127, 40), (126, 38), (122, 31), (120, 28), (115, 23),
     (110, 20), (108, 18), (105, 10), (103, 8), (100, 7), (98, 10),
     (95, 16), (92, 21), (89, 22), (86, 20), (83, 18), (80, 13),
     (77, 8), (74, 13), (72, 20), (68, 23), (66, 25), (61, 25),
     (57, 26), (56, 27), (54, 28), (52, 29), (50, 30), (48, 30),
     (47, 29), (49, 28), (50, 27), (51, 26), (51, 25), (52, 24),
     (54, 24), (56, 24), (58, 23), (59, 22), (58, 20), (56, 17),
     (54, 15), (51, 14), (48, 14), (45, 13), (43, 12),
     (40, 15), (38, 21), (36, 28), (34, 29), (32, 31),
     (27, 36), (23, 36), (20, 39), (15, 44), (8, 44), (3, 43),
     (0, 38), (-2, 37), (-6, 36), (-9, 36)],
    # Australia
    [(114, -22), (114, -30), (115, -35), (120, -34), (124, -33),
     (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
     (145, -38), (150, -37), (153, -30), (153, -27), (150, -23),
     (146, -19), (142, -11), (139, -15), (136, -12), (132, -11),
     (128, -14), (124, -15), (120, -20), (114, -22)],
    # United Kingdom (drawn slightly enlarged so the island reads —
    # London must sit on land, not on sea)
    [(-8, 50), (-4, 49), (-1, 50.5), (1, 50.5), (1.5, 52.5), (0, 54),
     (-1, 56), (-2, 59), (-5, 59), (-7, 57), (-7, 53), (-8, 50)],
    # Japan (drawn enlarged so the island chain reads at this scale)
    [(130, 28), (131, 31), (133, 33), (135, 34), (137, 35), (139, 36),
     (140, 38), (141, 40), (141, 46), (147, 46), (146, 42), (145, 38),
     (144, 34), (142, 30), (138, 28), (132, 28), (130, 28)],
    # Korea peninsula (drawn slightly enlarged so Pyongyang sits on land)
    [(125.5, 34.5), (126, 37), (126.5, 39.5), (128, 40), (129.5, 39),
     (129.5, 37), (129, 35), (127.5, 34.5), (125.5, 34.5)],
    # Caribbean islands (drawn slightly enlarged so they read at this
    # scale — so no dot floats on sea)
    [(-87, 24), (-82, 24), (-77, 21), (-73, 20), (-77, 19), (-82, 22),
     (-87, 24)],  # Cuba
    [(-75, 20), (-72, 20), (-69, 19), (-67, 18), (-71, 17), (-75, 19)],  # Hispaniola
    [(-79, 19), (-76, 18), (-77, 17), (-79, 18)],  # Jamaica
    [(-68, 19), (-65, 19), (-66, 17), (-68, 18)],  # Puerto Rico
    # Madagascar
    [(44, -16), (47, -15), (50, -16), (49, -20), (47, -24), (44, -25),
     (43, -20), (44, -16)],
    # New Guinea
    [(131, -1), (136, -2), (141, -3), (146, -6), (150, -9), (146, -8),
     (141, -8), (136, -6), (131, -3), (131, -1)],
    # Borneo
    [(109, 1), (113, 4), (117, 6), (119, 1), (117, -3), (113, -3),
     (110, -2), (109, 1)],
    # Sumatra
    [(95, 5), (98, 3), (101, 0), (104, -3), (106, -6), (103, -5),
     (100, -1), (97, 3), (95, 5)],
    # Java
    [(105, -6), (110, -7), (114, -8), (114, -9), (108, -8), (105, -7), (105, -6)],
]

# (number, label, lon, lat) — every dot sits on a drawn polygon.
# Dots that sit close together on this projection (Washington/New
# York, Cairo/Gaza, London/Brussels) are nudged a few degrees apart
# so their 12px circles never overlap; each stays on drawn land.
MAP_DOTS = [
    (1, "Washington", -78.5, 38.5),
    (2, "Hormuz", 57.0, 27.0),
    (3, "Cairo", 29.5, 29.5),
    (4, "Kyiv", 30.5, 50.5),
    (5, "Gaza", 36.0, 32.5),
    (6, "New York", -72.0, 41.0),
    (7, "Bangkok", 100.5, 13.75),
    (8, "Bogor", 106.8, -6.6),
    (9, "Bunia", 30.2, 1.6),
    (10, "London", -1.5, 52.0),
    (11, "Brussels", 5.5, 50.5),
    (12, "Pyongyang", 127.0, 39.0),
]


# ------------------------------------------------------------------ layout
def masthead(d):
    d.rectangle([0, 0, W, 78], fill=(26, 26, 26, 255))
    d.text((14, 8), "THE WORLD IN ONE DAY", font=serif_b(34),
           fill=(247, 243, 234, 255))
    d.text((14, 50), "THURSDAY, 26 NOVEMBER 2026",
           font=sans_b(15), fill=GOLD)
    right = "42 STORIES  ·  7 REGIONS  ·  13 FIELDS"
    rw = d.textlength(right, font=sans_b(13))
    d.text((W - 14 - rw, 52), right, font=sans_b(13),
           fill=(247, 243, 234, 255))
    d.text((W - 14 - rw, 14), "ONE DAY · ONE PAGE",
           font=sans_b(11), fill=(180, 175, 165, 255))


def timeline(d):
    y0, y1 = 82, 120
    d.rectangle([12, y0, W - 12, y1], fill=NAVY)
    d.text((22, y0 + 3), "THE DAY IN TIME — UTC", font=sans_b(10),
           fill=GOLD)
    xs = [22, 352, 682]
    for i, (t, txt) in enumerate(TIMELINE):
        x = xs[i % 3]
        yy = y0 + 15 + (i // 3) * 12
        d.text((x, yy), t, font=sans_b(9), fill=GOLD)
        tw = d.textlength(t, font=sans_b(9))
        d.text((x + tw + 6, yy),
               clip(d, txt, sans(9), 322 - tw - 6),
               font=sans(9), fill=(235, 240, 245, 255))
    d.line([(12, y1), (W - 12, y1)], fill=RULE, width=1)


def hero_card(img, d, x, y, w, h, hero):
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=EDGE, width=1)
    pad = 8
    # top row: kicker left, proof tag right
    d.text((x + pad, y + 5), hero["kicker"], font=sans_b(9), fill=RED)
    pill(d, x + w - pad - pill_w(hero["tag"]), y + 4,
         hero["tag"], hero["tag"])
    # scene
    sy, sh = y + 22, 100
    img.paste(hero["scene"](w - 2 * pad, sh), (x + pad, sy))
    # headline, 2 lines fixed size
    hy = sy + sh + 6
    for i, ln in enumerate(fit(d, hero["head"], sans_b(15), w - 2 * pad, 2)):
        d.text((x + pad, hy + i * 18), ln, font=sans_b(15), fill=INK)
    # deck, 2 lines fixed size
    dy = hy + 38
    for i, ln in enumerate(fit(d, hero["deck"], sans(12), w - 2 * pad, 2)):
        d.text((x + pad, dy + i * 15), ln, font=sans(12), fill=(50, 48, 44, 255))
    # source
    d.text((x + pad, y + h - 14), "Source: " + hero["src"],
           font=sans(9), fill=MUTED)


def medium_card(img, d, x, y, w, h, m):
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=EDGE, width=1)
    pad = 6
    # top row: kicker left, proof tag right
    d.text((x + pad, y + 4),
           clip(d, m["kicker"], sans_b(8), w - 2 * pad - 66),
           font=sans_b(8), fill=NAVY)
    pill(d, x + w - pad - pill_w(m["tag"]), y + 3, m["tag"], m["tag"])
    # scene band
    sy, sh = y + 17, 28
    img.paste(mini(m["kind"], w - 2 * pad, sh), (x + pad, sy))
    # headline, 2 lines fixed size
    hy = sy + sh + 4
    for i, ln in enumerate(fit(d, m["head"], sans_b(11), w - 2 * pad, 2)):
        d.text((x + pad, hy + i * 12), ln, font=sans_b(11), fill=INK)
    # deck, 2 lines fixed size
    dy = hy + 25
    for i, ln in enumerate(fit(d, m["deck"], sans(9), w - 2 * pad, 2)):
        d.text((x + pad, dy + i * 10), ln, font=sans(9), fill=(50, 48, 44, 255))
    # source
    d.text((x + pad, y + h - 10), "Source: " + m["src"],
           font=sans(8), fill=MUTED)


def world_map(img, d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 240, 246, 255),
                outline=EDGE, width=1)
    d.text((x + 8, y + 4), "WHERE IT HAPPENED — 12 STORIES ON THE MAP",
           font=sans_b(10), fill=NAVY)
    # map area stops short of the legend strip on the right
    mx0, my0, mx1, my1 = x + 8, y + 20, x + w - 198, y + h - 4

    def proj(lon, lat):
        px = mx0 + (lon + 170) / 360.0 * (mx1 - mx0)
        py = my0 + (78 - lat) / 156.0 * (my1 - my0)
        return px, py

    for poly in CONTINENTS:
        d.polygon([proj(lon, lat) for lon, lat in poly],
                  fill=(168, 196, 168, 255), outline=(110, 140, 110, 255))
    for num, label, lon, lat in MAP_DOTS:
        px, py = proj(lon, lat)
        d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=RED,
                  outline=(255, 255, 255, 255), width=2)
        tw = d.textlength(str(num), font=sans_b(7))
        d.text((px - tw / 2, py - 5), str(num), font=sans_b(7),
               fill=(255, 255, 255, 255))
    # legend, right side of the map box
    lx = x + w - 178
    d.text((lx, y + 20), "ON THE MAP", font=sans_b(9), fill=NAVY)
    for i, (num, label, lon, lat) in enumerate(MAP_DOTS):
        lx2 = lx + (i % 2) * 88
        ly2 = y + 34 + (i // 2) * 14
        d.ellipse([lx2, ly2, lx2 + 11, ly2 + 11], fill=RED)
        tw = d.textlength(str(num), font=sans_b(7))
        d.text((lx2 + 5.5 - tw / 2, ly2 + 1), str(num), font=sans_b(7),
               fill=(255, 255, 255, 255))
        d.text((lx2 + 14, ly2 + 1), clip(d, label, sans(8), 72),
               font=sans(8), fill=INK)


def also_on(d, x, y, w, h):
    d.text((x, y), "ALSO ON THURSDAY 26 NOVEMBER — 27 MORE STORIES",
           font=sans_b(11), fill=NAVY)
    col_w = (w - 14) // 2
    fnt = sans(9)
    for i, item in enumerate(ALSO_ON):
        ix = x + (i // 14) * (col_w + 14)
        iy = y + 14 + (i % 14) * 8.0
        num = "%d. " % (i + 16)
        nw = d.textlength(num, font=sans_b(9))
        d.text((ix, iy), num, font=sans_b(9), fill=RED)
        d.text((ix + nw, iy), clip(d, item, fnt, col_w - nw),
               font=fnt, fill=INK)


def bottom_boxes(d, y, h):
    # DATE CHECK, left half
    x0, w0 = 12, 496
    d.rectangle([x0, y, x0 + w0, y + h], fill=(255, 250, 230, 255),
                outline=EDGE, width=1)
    d.text((x0 + 8, y + 4), "DATE CHECK — LEFT OUT ON PURPOSE",
           font=sans_b(10), fill=RED)
    left_out = [
        "Hormuz tankers burn — Wed 25 Nov",
        "Tariffs first announced — Wed 25 Nov",
        "Huawei convicted — Tue 24 Nov",
        "Shenzhou-24 docks — Wed 25 Nov",
        "Australia–Solomons treaty — Wed 25 Nov",
        "Lukoil deal (Boehly) — Wed 25 Nov",
    ]
    not_yet = [
        "Spain votes Sun 29 Nov",
        "Macy's parade now Sat 28 Nov",
        "Black Friday starts Fri 27 Nov",
    ]
    fnt = sans(9)
    ly = y + 17
    for t in left_out:
        d.text((x0 + 8, ly), "✕ " + clip(d, t, fnt, 236), font=fnt, fill=INK)
        ly += 8.0
    d.text((x0 + 256, y + 17), "NOT YET:", font=sans_b(9), fill=NAVY)
    ny = y + 28
    for t in not_yet:
        d.text((x0 + 256, ny), "• " + clip(d, t, fnt, 228), font=fnt, fill=INK)
        ny += 9
    # MARKETS, right half
    x1, w1 = 516, 496
    d.rectangle([x1, y, x1 + w1, y + h], fill=(235, 240, 245, 255),
                outline=EDGE, width=1)
    d.text((x1 + 8, y + 4), "MARKETS — THU 26 NOV (US CLOSED: THANKSGIVING)",
           font=sans_b(10), fill=NAVY)
    mlines = [
        "Euro Stoxx 50 +1.89% · FTSE 100 +1.41% · Sensex +2.3%",
        "Bovespa +1.58% · Brent $90.75 (+0.12%)",
        "US CLOSED — Thanksgiving; S&P 500 Wed close 7,183 (−0.25%)",
    ]
    my = y + 16
    for t in mlines:
        d.text((x1 + 8, my), t, font=sans(10), fill=INK)
        my += 10
    d.text((x1 + 8, y + h - 9), "Sources: Reuters / OneTurn — Thu 26 Nov 2026",
           font=sans(8), fill=MUTED)


def main():
    img = Image.new("RGBA", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    masthead(d)
    timeline(d)
    # heroes: y 124–348
    for x, hero in zip([12, 348, 684], HEROES):
        hero_card(img, d, x, 124, 328, 224, hero)
    # mediums: 4 cols x 3 rows, y 352–674
    for r in range(3):
        for c in range(4):
            medium_card(img, d, [12, 264, 516, 768][c],
                        [352, 460, 568][r], 244, 106, MEDIUMS[r * 4 + c])
    # map: y 678–800
    world_map(img, d, 12, 678, 1000, 122)
    # also on: y 804–937
    also_on(d, 12, 804, 1000, 133)
    # bottom: y 942–1012
    bottom_boxes(d, 942, 70)
    # footer
    foot = ("Sources: BBC · Reuters · AP · NPR · CNBC · EIN · OneTurn — "
            "every event happened or was first reported Thu 26 Nov 2026.")
    fw = d.textlength(foot, font=sans(8))
    d.text(((W - fw) / 2, 1014), foot, font=sans(8), fill=MUTED)
    img.convert("RGB").save(OUT, "PNG", optimize=True)
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
