#!/usr/bin/env python3
"""Generate original 64x64 GBA-era sprite assets for Supremon's first nine species.

This script intentionally writes into a separate pret/pokefirered checkout. It
uses Pillow only for raster drawing; the build system converts PNG/PAL sources
to FireRed's expected 4bpp graphics and palette formats.
"""
from __future__ import annotations

import argparse
from pathlib import Path

try:
    from PIL import Image, ImageDraw
except ImportError as exc:
    raise SystemExit("Pillow is required. Install it with: python3 -m pip install Pillow") from exc

KEY = (255, 0, 255)
PAL_G = [
    (205, 205, 172), (34, 49, 31), (57, 80, 38), (77, 111, 45),
    (103, 143, 55), (143, 176, 67), (185, 204, 87), (226, 228, 133),
    (245, 236, 177), (100, 66, 39), (151, 103, 54), (200, 151, 87),
    (66, 119, 121), (112, 183, 174), (237, 247, 208), KEY,
]
PAL_R = [
    (205, 205, 172), (42, 30, 32), (76, 48, 43), (111, 64, 39),
    (151, 79, 40), (190, 96, 42), (226, 120, 43), (250, 161, 53),
    (255, 213, 91), (255, 240, 162), (122, 44, 44), (180, 59, 49),
    (226, 91, 67), (246, 155, 117), (190, 175, 165), KEY,
]
PAL_B = [
    (205, 205, 172), (23, 34, 53), (34, 54, 82), (42, 82, 127),
    (48, 117, 169), (57, 153, 194), (89, 190, 209), (141, 220, 221),
    (205, 239, 231), (241, 234, 193), (94, 69, 56), (145, 104, 77),
    (192, 146, 101), (47, 140, 151), (104, 205, 194), KEY,
]

PAL_P = [
    (205, 205, 172), (32, 36, 42), (54, 60, 64), (77, 84, 89),
    (102, 113, 119), (131, 140, 143), (165, 169, 163), (205, 207, 196),
    (230, 222, 186), (113, 79, 48), (159, 110, 62), (201, 151, 87),
    (150, 111, 154), (197, 166, 203), (245, 234, 200), KEY,
]
PAL_Y = [
    (205, 205, 172), (28, 34, 45), (54, 63, 73), (84, 92, 99),
    (125, 144, 157), (170, 189, 192), (219, 217, 188), (238, 225, 177),
    (247, 240, 209), (110, 73, 48), (158, 99, 57), (197, 143, 71),
    (74, 124, 166), (115, 181, 211), (226, 243, 239), KEY,
]
PAL_I = [
    (205, 205, 172), (34, 37, 30), (57, 66, 32), (79, 96, 37),
    (109, 133, 43), (145, 169, 52), (187, 196, 77), (228, 221, 101),
    (245, 234, 159), (128, 63, 42), (177, 91, 49), (218, 131, 67),
    (117, 72, 151), (165, 115, 201), (233, 204, 244), KEY,
]

# Geometry functions use palette entries 1-14 only. The magenta key is reserved
# for transparent pixels in the FireRed 4bpp conversion pipeline.
def canvas():
    im = Image.new("RGB", (64, 64), KEY)
    return im, ImageDraw.Draw(im)

def poly(d, pts, fill, outline=None, width=1):
    d.polygon(pts, fill=fill)
    if outline is not None:
        d.line(pts + [pts[0]], fill=outline, width=width, joint="curve")

def ell(d, box, fill, outline, width=2):
    d.ellipse(box, fill=fill, outline=outline, width=width)

def ln(d, pts, fill, width=2):
    d.line(pts, fill=fill, width=width, joint="curve")

def eye(d, x, y, pal):
    ell(d, (x, y, x + 4, y + 5), pal[1], pal[1], 1)
    d.point((x + 2, y + 1), fill=pal[14])

def fern(stage, back, pal):
    im, d = canvas()
    o, shadow = pal[1], pal[2]
    green, leaf, light = pal[4], pal[6], pal[8]
    bark, bark_hi = pal[10], pal[11]
    # Curled root tail and four short legs establish a low, quadruped silhouette.
    ln(d, [(18, 39), (10, 37), (7, 31), (11, 27), (15, 30)], bark, 4)
    ell(d, (5, 25, 15, 32), leaf, o, 2)
    ell(d, (17, 34, 45, 49), green, o, 2)
    ell(d, (20, 39, 42, 47), leaf, shadow, 1)
    for x in (21, 36):
        poly(d, [(x, 44), (x + 6, 44), (x + 5, 58), (x + 1, 58)], bark, o, 2)
        ln(d, [(x + 1, 56), (x + 5, 56)], bark_hi, 1)
    ell(d, (29, 19, 47, 35), green, o, 2)
    poly(d, [(29, 23), (25, 14), (32, 18), (35, 24)], leaf, o, 2)
    poly(d, [(39, 22), (42, 12), (45, 21), (43, 26)], leaf, o, 2)
    ell(d, (34, 26, 47, 33), leaf, shadow, 1)
    # Seedling crest and two leaf blades distinguish the line at thumbnail size.
    poly(d, [(32, 20), (31, 10), (37, 15), (39, 5), (43, 15), (42, 22)], leaf, o, 2)
    poly(d, [(33, 17), (31, 11), (36, 15)], light, None)
    poly(d, [(39, 14), (40, 8), (42, 15)], light, None)
    if stage >= 1:
        poly(d, [(19, 29), (14, 21), (22, 24), (25, 31)], leaf, o, 2)
        poly(d, [(22, 36), (15, 31), (22, 30)], light, o, 1)
        for x in (25, 32, 39):
            poly(d, [(x, 35), (x + 2, 29), (x + 5, 36)], leaf, o, 1)
        ln(d, [(20, 47), (15, 52), (11, 50)], bark, 3)
    if stage >= 2:
        # Antler-like boughs and a radiating Light crest.
        poly(d, [(31, 23), (26, 15), (23, 8), (28, 12), (31, 4), (34, 14), (38, 8), (37, 18), (42, 15), (40, 24)], bark, o, 2)
        poly(d, [(27, 14), (24, 7), (29, 12)], leaf, None)
        poly(d, [(32, 13), (31, 6), (34, 14)], light, None)
        poly(d, [(38, 15), (40, 10), (38, 17)], leaf, None)
        ell(d, (28, 31, 37, 39), light, o, 2)
        ell(d, (30, 33, 35, 37), pal[14], leaf, 1)
        poly(d, [(14, 32), (8, 24), (16, 27)], leaf, o, 2)
        poly(d, [(42, 36), (52, 30), (49, 39)], leaf, o, 2)
    # Rear view keeps the same silhouette but swaps facial features for back markings.
    if back:
        ell(d, (29, 21, 46, 34), leaf, o, 2)
        ln(d, [(33, 25), (38, 29), (43, 25)], green, 2)
        ell(d, (25, 36, 36, 42), bark_hi, shadow, 1)
        if stage >= 2:
            ln(d, [(32, 29), (32, 35)], pal[14], 2)
    else:
        eye(d, 40 if stage == 0 else 39, 27, pal)
        d.point((45, 32), fill=o)
        ln(d, [(38, 34), (42, 34)], bark, 1)
    return im

def fire(stage, back, pal):
    im, d = canvas()
    o, dark = pal[1], pal[2]
    charcoal, body = pal[3], pal[4]
    orange, flame, gold = pal[6], pal[8], pal[9]
    # The tail flame is the primary silhouette cue, not a painted-on orange blob.
    ln(d, [(19, 42), (12, 43), (8, 39), (6, 32)], o, 5)
    ln(d, [(19, 42), (12, 43), (8, 39), (6, 32)], body, 3)
    poly(d, [(4, 34), (2, 27), (7, 30), (9, 23), (12, 31), (9, 37)], flame, o, 2)
    poly(d, [(6, 33), (6, 29), (9, 33)], gold, None)
    ell(d, (15, 31, 42, 49), body, o, 2)
    ell(d, (19, 36, 38, 46), charcoal, dark, 1)
    for x in (20, 34):
        poly(d, [(x, 43), (x + 6, 43), (x + 5, 58), (x + 1, 58)], body, o, 2)
        ln(d, [(x + 1, 56), (x + 5, 56)], orange, 1)
    ell(d, (26, 16, 46, 34), orange, o, 2)
    poly(d, [(28, 20), (27, 12), (34, 18)], flame, o, 2)
    poly(d, [(40, 22), (44, 15), (45, 24)], flame, o, 2)
    # Charcoal dorsal plates; stage-specific count and height signal evolution.
    count = 3 + stage
    for i in range(count):
        x = 19 + i * (22 // max(1, count - 1))
        top = 28 - (i % 2) * 3 - stage
        poly(d, [(x, 34), (x + 3, top), (x + 6, 34)], orange if i % 2 else charcoal, o, 1)
    ell(d, (29, 36, 37, 42), gold, o, 1)
    if stage >= 1:
        poly(d, [(24, 31), (20, 24), (27, 27), (29, 33)], charcoal, o, 2)
        poly(d, [(36, 31), (40, 24), (42, 29), (40, 34)], charcoal, o, 2)
        ln(d, [(19, 47), (14, 51), (11, 48)], orange, 3)
    if stage >= 2:
        # Broad, flame-edged wings and horns make the final form read as a dragon.
        poly(d, [(28, 29), (19, 22), (13, 14), (24, 19), (30, 23)], charcoal, o, 2)
        poly(d, [(41, 29), (49, 22), (54, 14), (45, 18), (39, 23)], charcoal, o, 2)
        ln(d, [(20, 22), (24, 22), (26, 26)], orange, 2)
        ln(d, [(46, 22), (42, 22), (40, 26)], orange, 2)
        poly(d, [(29, 18), (26, 10), (32, 15)], flame, o, 1)
        poly(d, [(41, 18), (45, 9), (45, 19)], flame, o, 1)
    if back:
        ell(d, (26, 17, 46, 34), charcoal, o, 2)
        ln(d, [(31, 20), (36, 28), (42, 20)], orange, 2)
        ell(d, (29, 35, 37, 42), flame, o, 1)
    else:
        eye(d, 39, 25, pal)
        ln(d, [(41, 32), (45, 31)], dark, 1)
    return im

def water(stage, back, pal):
    im, d = canvas()
    o, dark = pal[1], pal[2]
    blue, mid, light = pal[4], pal[6], pal[8]
    shell, shell_hi = pal[10], pal[12]
    # Smooth river-mammal body with broad flippers and a finned water collar.
    ell(d, (15, 33, 47, 49), blue, o, 2)
    ell(d, (18, 37, 44, 47), mid, dark, 1)
    poly(d, [(18, 42), (9, 38), (13, 47), (21, 49)], blue, o, 2)
    poly(d, [(40, 42), (51, 37), (48, 47), (39, 49)], blue, o, 2)
    for x in (21, 36):
        poly(d, [(x, 44), (x + 7, 44), (x + 6, 58), (x + 1, 58)], blue, o, 2)
    ell(d, (25, 17, 46, 35), mid, o, 2)
    # Water collar and two fin-whiskers.
    poly(d, [(26, 22), (21, 16), (25, 8), (31, 16), (36, 8), (41, 16), (47, 13), (44, 24)], light, o, 2)
    poly(d, [(26, 27), (17, 22), (23, 32)], blue, o, 2)
    poly(d, [(42, 27), (51, 21), (46, 32)], blue, o, 2)
    ell(d, (29, 35, 40, 43), shell, o, 2)
    ln(d, [(31, 37), (35, 41), (39, 37)], shell_hi, 2)
    if stage >= 1:
        poly(d, [(17, 32), (9, 26), (18, 28)], light, o, 2)
        poly(d, [(40, 34), (49, 29), (46, 38)], light, o, 2)
        ln(d, [(17, 48), (10, 51), (7, 48)], shell_hi, 3)
        for x in (29, 35, 41):
            poly(d, [(x, 21), (x + 2, 14), (x + 5, 21)], light, o, 1)
    if stage >= 2:
        # A crest of fins and sound-wave ring make the final form distinct.
        poly(d, [(28, 20), (24, 10), (31, 16), (35, 4), (39, 16), (47, 7), (43, 20)], light, o, 2)
        ell(d, (20, 27, 50, 43), None, mid, 2)
        ell(d, (24, 30, 46, 40), None, light, 1)
        poly(d, [(15, 32), (6, 25), (10, 36)], light, o, 2)
        poly(d, [(47, 34), (57, 25), (54, 37)], light, o, 2)
    if back:
        ell(d, (25, 18, 46, 35), blue, o, 2)
        poly(d, [(28, 24), (35, 29), (42, 24)], shell_hi, o, 1)
        ell(d, (29, 35, 40, 43), shell, o, 2)
    else:
        eye(d, 40, 25, pal)
        d.point((46, 31), fill=o)
        ln(d, [(38, 33), (42, 33)], shell, 1)
    return im

def pebble(stage, back, pal):
    im, d = canvas()
    o, dark = pal[1], pal[2]
    stone, mid, light = pal[4], pal[6], pal[8]
    # Pebble beads and a heavy wedge-shaped tail make a rock mouse silhouette.
    ell(d, (7, 31, 18, 42), mid, o, 2)
    ell(d, (4, 25, 15, 32), stone, o, 2)
    ell(d, (1, 19, 11, 26), light, o, 2)
    ell(d, (15, 34, 43, 48), stone, o, 2)
    ell(d, (20, 37, 40, 46), mid, dark, 1)
    for x in (20, 34):
        poly(d, [(x, 43), (x + 6, 43), (x + 5, 57), (x + 1, 57)], mid, o, 2)
    ell(d, (30, 23, 47, 38), stone, o, 2)
    poly(d, [(34, 26), (32, 19), (38, 24)], light, o, 2)
    if stage >= 1:
        ell(d, (13, 29, 48, 49), mid, o, 2)
        poly(d, [(20, 33), (24, 23), (28, 34)], light, o, 2)
        poly(d, [(31, 32), (37, 21), (39, 34)], light, o, 2)
        poly(d, [(41, 33), (48, 27), (47, 37)], light, o, 2)
        ell(d, (6, 28, 21, 40), light, o, 2)
        ln(d, [(9, 36), (15, 33), (20, 37)], stone, 2)
    if back:
        ell(d, (28, 25, 47, 39), mid, o, 2)
        poly(d, [(30, 30), (35, 25), (38, 32)], light, dark, 1)
        ell(d, (23, 38, 32, 44), dark, mid, 1)
    else:
        eye(d, 40, 28, pal)
        poly(d, [(44, 33), (51, 35), (44, 37)], light, o, 1)
        ln(d, [(37, 36), (42, 36)], dark, 1)
    return im

def windbird(stage, back, pal):
    im, d = canvas()
    o, dark = pal[1], pal[2]
    wing, mid, cream = pal[4], pal[6], pal[8]
    brown, gold = pal[10], pal[11]
    # Each evolution grows a wider swept wing and a more dramatic feather crest.
    ell(d, (22, 31, 43, 47), mid, o, 2)
    ell(d, (30, 18, 46, 35), cream, o, 2)
    poly(d, [(32, 21), (29, 12), (35, 18)], brown, o, 1)
    poly(d, [(40, 20), (44, 12), (44, 22)], gold, o, 1)
    poly(d, [(23, 34), (9, 29), (15, 38)], wing, o, 2)
    poly(d, [(29, 39), (15, 47), (26, 46)], cream, o, 1)
    if stage >= 1:
        poly(d, [(28, 34), (14, 25), (8, 18), (22, 22), (33, 30)], wing, o, 2)
        poly(d, [(36, 34), (46, 26), (54, 19), (49, 31), (40, 39)], wing, o, 2)
        poly(d, [(11, 20), (18, 23), (24, 29)], cream, o, 1)
        poly(d, [(49, 22), (43, 28), (39, 32)], cream, o, 1)
        poly(d, [(21, 43), (12, 54), (27, 48)], brown, o, 2)
    if stage >= 2:
        poly(d, [(29, 30), (15, 20), (6, 8), (22, 14), (34, 24)], wing, o, 2)
        poly(d, [(38, 29), (49, 17), (59, 8), (53, 25), (42, 36)], wing, o, 2)
        poly(d, [(17, 16), (26, 22), (32, 29)], cream, o, 1)
        poly(d, [(52, 16), (44, 24), (40, 30)], cream, o, 1)
        poly(d, [(29, 21), (25, 9), (33, 16), (40, 5), (42, 20)], gold, o, 2)
        ln(d, [(15, 43), (8, 50), (5, 46)], brown, 3)
    if back:
        ell(d, (29, 19, 47, 35), wing, o, 2)
        ln(d, [(33, 23), (40, 30), (44, 23)], cream, 2)
        poly(d, [(30, 36), (23, 42), (34, 44)], brown, o, 1)
    else:
        eye(d, 40, 25, pal)
        poly(d, [(45, 29), (53, 32), (45, 34)], gold, o, 1)
    return im

def chirpbug(stage, back, pal):
    im, d = canvas()
    o, dark = pal[1], pal[2]
    green, leaf, light = pal[4], pal[6], pal[8]
    orange, purple = pal[10], pal[13]
    if stage == 1:
        # The cocoon is a tapered shell with sound-rings etched into its plates.
        poly(d, [(22, 53), (17, 42), (19, 25), (27, 14), (39, 16), (46, 29), (45, 43), (37, 54)], green, o, 2)
        for y in (26, 33, 40, 47):
            ln(d, [(20, y), (42, y)], leaf if y % 2 else light, 2)
        poly(d, [(28, 20), (31, 15), (34, 20)], purple, o, 1)
        ell(d, (28, 30, 37, 39), orange, o, 1)
    elif stage == 0:
        # Segmented larva with a bright antenna and a six-note body rhythm.
        for x, y in ((14, 41), (23, 39), (32, 36), (40, 32)):
            ell(d, (x, y, x + 12, y + 13), green if x % 2 else leaf, o, 2)
        ell(d, (36, 23, 49, 35), leaf, o, 2)
        poly(d, [(39, 24), (38, 15), (44, 21)], purple, o, 1)
        poly(d, [(44, 24), (49, 16), (48, 25)], orange, o, 1)
        for x in (18, 29, 39):
            poly(d, [(x, 46), (x + 4, 46), (x + 5, 52), (x + 1, 52)], dark, o, 1)
    else:
        # Final form has four patterned wings, antennae, and visible sound waves.
        ell(d, (29, 28, 38, 43), orange, o, 2)
        poly(d, [(31, 33), (19, 19), (7, 17), (12, 31), (25, 38)], green, o, 2)
        poly(d, [(35, 33), (47, 19), (59, 17), (54, 31), (41, 38)], green, o, 2)
        poly(d, [(29, 36), (16, 39), (10, 51), (27, 48)], leaf, o, 2)
        poly(d, [(37, 36), (50, 39), (56, 51), (39, 48)], leaf, o, 2)
        for x, y in ((16, 26), (49, 26), (19, 43), (46, 43)):
            ell(d, (x, y, x + 4, y + 4), purple, light, 1)
        ln(d, [(31, 28), (27, 20), (23, 17)], o, 2)
        ln(d, [(36, 28), (41, 20), (45, 17)], o, 2)
        ln(d, [(6, 9), (10, 7), (14, 9)], purple, 2)
        ln(d, [(51, 9), (55, 7), (59, 9)], purple, 2)
    if back:
        ell(d, (28, 29, 39, 43), purple, o, 1)
        if stage == 2:
            ln(d, [(13, 25), (20, 29), (25, 34)], light, 2)
            ln(d, [(52, 25), (45, 29), (40, 34)], light, 2)
    else:
        eye(d, 42, 27, pal)
    return im

SPECIES = [
    ("bulbasaur", "FERNKIT", "G", 0, fern),
    ("ivysaur", "THORNYR", "G", 1, fern),
    ("venusaur", "SYLVARCH", "G", 2, fern),
    ("charmander", "BRASALYN", "R", 0, fire),
    ("charmeleon", "CINDRAKE", "R", 1, fire),
    ("charizard", "PYRODRAKE", "R", 2, fire),
    ("squirtle", "TIDERIN", "B", 0, water),
    ("wartortle", "RILLUME", "B", 1, water),
    ("blastoise", "THALASSENT", "B", 2, water),
    ("rattata", "PEBBLIT", "P", 0, pebble),
    ("raticate", "GRITUSK", "P", 1, pebble),
    ("pidgey", "PINWING", "Y", 0, windbird),
    ("pidgeotto", "GUSTERN", "Y", 1, windbird),
    ("pidgeot", "GALEHART", "Y", 2, windbird),
    ("caterpie", "CHIRPUP", "I", 0, chirpbug),
    ("metapod", "CRESCOON", "I", 1, chirpbug),
    ("butterfree", "HARMONWING", "I", 2, chirpbug),
]
PALS = {"G": PAL_G, "R": PAL_R, "B": PAL_B, "P": PAL_P, "Y": PAL_Y, "I": PAL_I}

def to_jasc(pal):
    lines = ["JASC-PAL", "0100", "16"]
    for color in pal:
        lines.append(f"{color[0]} {color[1]} {color[2]}")
    return "\n".join(lines) + "\n"

def make_icon(front, stage):
    """Return FireRed's native 32x64 icon sheet (two stacked 32x32 frames)."""
    first = front.resize((32, 32), Image.Resampling.NEAREST)
    second = Image.new("RGB", (32, 32), KEY)
    # A one-pixel bob gives the native two-frame icon animation a small idle motion.
    second.paste(first.crop((0, 0, 32, 31)), (0, 1))
    sheet = Image.new("RGB", (32, 64), KEY)
    sheet.paste(first, (0, 0))
    sheet.paste(second, (0, 32))
    return sheet


def make_footprint(pal, stage):
    im = Image.new("RGB", (16, 16), KEY)
    d = ImageDraw.Draw(im)
    ink = pal[2]
    if stage == 0:
        d.ellipse((3, 5, 7, 9), fill=ink)
        d.ellipse((8, 5, 12, 9), fill=ink)
        d.ellipse((4, 9, 11, 14), fill=ink)
    elif stage == 1:
        d.ellipse((2, 5, 7, 10), fill=ink)
        d.ellipse((9, 4, 14, 9), fill=ink)
        d.polygon([(4, 8), (12, 8), (10, 15), (5, 14)], fill=ink)
    else:
        d.ellipse((2, 3, 6, 8), fill=ink)
        d.ellipse((7, 2, 11, 7), fill=ink)
        d.ellipse((11, 4, 15, 9), fill=ink)
        d.polygon([(3, 7), (13, 7), (12, 15), (5, 14)], fill=ink)
    return im

def draw_custom_type_icons(target_root: Path):
    """Paint the three new type badges into unused top-row slots of the existing menu-info sheet."""
    interface = target_root / "graphics" / "interface"
    image_path = interface / "menu_info.png"
    palette_path = interface / "pokemon_types.pal"
    if not image_path.is_file() or not palette_path.is_file():
        raise FileNotFoundError("Expected graphics/interface/menu_info.png and pokemon_types.pal in the decomp checkout.")

    pal_lines = palette_path.read_text(encoding="ascii").splitlines()
    if len(pal_lines) < 19 or pal_lines[0].strip() != "JASC-PAL":
        raise ValueError("pokemon_types.pal is not a supported 16-color JASC palette.")
    palette = [tuple(map(int, line.split())) for line in pal_lines[3:19]]
    if len(palette) != 16:
        raise ValueError("Expected 16 menu type colors in pokemon_types.pal.")

    # The native sheet stores small type badges as 32x12 regions in a 128px-wide tile sheet.
    # Offset 0x00 contains the caught icon, so use the unused slots at 0x04, 0x08 and 0x0C.
    with Image.open(image_path) as src:
        original_mode = src.mode
        image = src.convert("RGB")
        if image.width != 128 or image.height < 128:
            raise ValueError(f"Unexpected menu_info.png size {image.size}; expected 128x128 or taller.")
    d = ImageDraw.Draw(image)

    # Compact 3x5 pixel font. Each glyph is 3 pixels wide with a one-pixel gap.
    glyphs = {
        "A": ["010","101","111","101","101"],
        "C": ["011","100","100","100","011"],
        "D": ["110","101","101","101","110"],
        "G": ["011","100","101","101","011"],
        "H": ["101","101","111","101","101"],
        "I": ["111","010","010","010","111"],
        "L": ["100","100","100","100","111"],
        "M": ["101","111","111","101","101"],
        "N": ["101","111","111","111","101"],
        "O": ["010","101","101","101","010"],
        "S": ["011","100","010","001","110"],
        "T": ["111","010","010","010","010"],
        "U": ["101","101","101","101","111"],
    }
    def text_width(label):
        return len(label) * 4 - 1
    def draw_pixel_text(label, left, top, color):
        cursor = left
        for ch in label:
            pattern = glyphs[ch]
            for row, bits in enumerate(pattern):
                for col, bit in enumerate(bits):
                    if bit == "1":
                        d.point((cursor + col, top + row), fill=color)
            cursor += 4

    colors = {
        "dark": palette[14],
        "white": palette[15],
        "light": palette[3],
        "sound": palette[7],
        "cosmic": palette[8],
    }
    for offset, label, fill in (
        (0x04, "LIGHT", colors["light"]),
        (0x08, "SOUND", colors["sound"]),
        (0x0C, "COSMIC", colors["cosmic"]),
    ):
        x = (offset % 16) * 8
        y = (offset // 16) * 8
        d.rounded_rectangle((x, y + 1, x + 31, y + 10), radius=2, fill=fill, outline=colors["dark"])
        d.rounded_rectangle((x + 1, y + 2, x + 30, y + 9), radius=2, outline=colors["white"])
        left = x + max(2, (32 - text_width(label)) // 2)
        draw_pixel_text(label, left, y + 3, colors["white"])

    image.save(image_path, optimize=True)
    with Image.open(image_path) as check:
        if check.size != (128, 128):
            raise ValueError(f"Custom type icon sheet changed size unexpectedly: {check.size}")
    print("Rendered Light, Sound and Cosmic type badges into the unused FireRed menu-info icon slots.")


def generate(target_root: Path):
    target_root = target_root.resolve()
    draw_custom_type_icons(target_root)
    graphics = target_root / "graphics" / "pokemon"
    for folder, name, pal_key, stage, drawer in SPECIES:
        dest = graphics / folder
        if not dest.is_dir():
            raise FileNotFoundError(f"Expected FireRed asset directory: {dest}")
        pal = PALS[pal_key]
        front = drawer(stage, False, pal)
        back = drawer(stage, True, pal)
        front.save(dest / "front.png", optimize=True)
        back.save(dest / "back.png", optimize=True)
        make_icon(front, stage).save(dest / "icon.png", optimize=True)
        make_footprint(pal, stage).save(dest / "footprint.png", optimize=True)
        (dest / "normal.pal").write_text(to_jasc(pal), encoding="ascii")
        shiny = list(pal[:-1])
        # Shiny palette: each hue family gets a coherent alternate shade.
        if pal_key == "G":
            shiny = [shiny[0]] + [(min(255, r + 20), min(255, g + 8), min(255, b + 32)) for r,g,b in shiny[1:]]
        elif pal_key == "R":
            shiny = [shiny[0]] + [(min(255, r + 10), min(255, g + 22), min(255, b + 35)) for r,g,b in shiny[1:]]
        else:
            shiny = [shiny[0]] + [(min(255, r + 22), min(255, g + 12), min(255, b + 4)) for r,g,b in shiny[1:]]
        (dest / "shiny.pal").write_text(to_jasc(shiny + [KEY]), encoding="ascii")
        for image_path, expected in ((dest / "front.png", (64,64)), (dest / "back.png", (64,64)), (dest / "icon.png", (32,64)), (dest / "footprint.png", (16,16))):
            with Image.open(image_path) as check:
                if check.size != expected:
                    raise ValueError(f"{image_path} has unexpected dimensions {check.size}, expected {expected}")
    print(f"Generated front/back/icon/footprint art and normal/shiny palettes for {len(SPECIES)} Supremon species.")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("decomp_checkout", type=Path)
    args = parser.parse_args()
    generate(args.decomp_checkout)

if __name__ == "__main__":
    main()
