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
]
PALS = {"G": PAL_G, "R": PAL_R, "B": PAL_B}

def to_jasc(pal):
    lines = ["JASC-PAL", "0100", "16"]
    for color in pal:
        lines.append(f"{color[0]} {color[1]} {color[2]}")
    return "\n".join(lines) + "\n"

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

def generate(target_root: Path):
    target_root = target_root.resolve()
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
        front.resize((32, 32), Image.Resampling.NEAREST).save(dest / "icon.png", optimize=True)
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
        for image_path, expected in ((dest / "front.png", (64,64)), (dest / "back.png", (64,64)), (dest / "icon.png", (32,32)), (dest / "footprint.png", (16,16))):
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
