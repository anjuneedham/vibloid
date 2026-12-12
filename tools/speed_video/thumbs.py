"""Thumbnails (1280x720) in the Blueprint Velocity style. Usage: python3 thumbs.py OUTDIR"""
import sys, os
from PIL import Image, ImageDraw, ImageFilter
from render import make_bg, draw_shape, counter, F, LINE, ORANGE, BLUE2, W, H

def base():
    return make_bg()

def save(img, path):
    img.resize((1280, 720), Image.LANCZOS).save(path, quality=95)

def glow(img, fn):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0)); fn(ImageDraw.Draw(layer))
    g = layer.filter(ImageFilter.GaussianBlur(18))
    img.paste(g, (0, 0), g); img.paste(layer, (0, 0), layer)

out = sys.argv[1]; os.makedirs(out, exist_ok=True)

# A: 143 DAYS + jet
im = base(); d = ImageDraw.Draw(im)
draw_shape(d, "jet", (1000, 250, 1840, 830), 1.0, LINE, 10, dims=False)
counter(d, 520, 430, "143", 1.0, size=260)
glow(im, lambda g: g.text((520, 760), "DAYS", font=F(150), fill=ORANGE + (255,), anchor="mm"))
save(im, f"{out}/thumb_A_143days.jpg")

# B: NOT SMARTER. FASTER.
im = base(); d = ImageDraw.Draw(im)
d.ellipse([1180, 220, 1700, 740], outline=LINE, width=14)
d.rectangle([1410, 170, 1470, 220], fill=LINE)
d.line([(1440, 480), (1440, 300)], fill=ORANGE, width=18); d.line([(1440, 480), (1580, 560)], fill=ORANGE, width=18)
d.text((120, 300), "NOT", font=F(190), fill=LINE, anchor="lm")
d.text((120, 500), "SMARTER.", font=F(190), fill=LINE, anchor="lm")
glow(im, lambda g: g.text((120, 720), "FASTER.", font=F(210), fill=ORANGE + (255,), anchor="lm"))
d = ImageDraw.Draw(im); d.line([(110, 505), (1120, 505)], fill=ORANGE, width=18)
save(im, f"{out}/thumb_B_not_smarter.jpg")

# C: 10 DAYS + screen
im = base(); d = ImageDraw.Draw(im)
draw_shape(d, "screen", (980, 200, 1820, 900), 1.0, LINE, 10, dims=False)
d.text((1160, 380), "ship();", font=F(90, True), fill=ORANGE)
d.text((1160, 500), "learn();", font=F(90, True), fill=LINE)
counter(d, 500, 420, "10", 1.0, size=300)
glow(im, lambda g: g.text((500, 790), "DAYS", font=F(170), fill=ORANGE + (255,), anchor="mm"))
save(im, f"{out}/thumb_C_10days.jpg")
