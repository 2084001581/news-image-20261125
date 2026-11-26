#!/usr/bin/env python3
"""Compose the 25 November 2026 newspaper front page (1024x1024) from
generated photos + crisp PIL-rendered text. All facts verified against
Reuters / Daily Mirror / Daily Summary of World for 25 Nov 2026."""
import os
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(BASE, "assets")

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

W, H = 1024, 1024
PAPER = (248, 244, 233)
INK = (18, 18, 18)
RED = (164, 30, 34)
GREY = (90, 86, 76)

def font(path, size):
    return ImageFont.truetype(path, size)

def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def draw_wrapped(draw, x, y, text, fnt, max_w, fill=INK, leading=None):
    lines = wrap(draw, text, fnt, max_w)
    lh = leading or int(fnt.size * 1.28)
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += lh
    return y

def crop_to(img, tw, th, y0_frac=0.5):
    sw, sh = img.size
    ta, sa = tw / th, sw / sh
    if sa > ta:
        nw = int(sh * ta)
        x0 = (sw - nw) // 2
        img = img.crop((x0, 0, x0 + nw, sh))
    else:
        nh = int(sw / ta)
        y0 = int((sh - nh) * y0_frac)
        img = img.crop((0, y0, sw, y0 + nh))
    return img.resize((tw, th), Image.LANCZOS)

page = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(page)
M = 30
CW = W - 2 * M  # 964

# ---------- Masthead ----------
y = 18
mast = font(SERIF_B, 60)
t = "THE WORLD TODAY"
tw = d.textlength(t, font=mast)
d.text(((W - tw) / 2, y), t, font=mast, fill=INK)
y += 72
d.line([(M, y), (W - M, y)], fill=INK, width=3)
y += 6
bar_h = 38
d.rectangle([M, y, W - M, y + bar_h], fill=INK)
date_f = font(SANS_B, 24)
dt = "WEDNESDAY  \u2022  25 NOVEMBER 2026"
tw = d.textlength(dt, font=date_f)
d.text(((W - tw) / 2, y + 7), dt, font=date_f, fill=(255, 255, 255))
y += bar_h + 8
d.line([(M, y), (W - M, y)], fill=INK, width=2)
y += 8

# ---------- Hero photo + headline ----------
hero = Image.open(os.path.join(A, "media-generation-hero-port-tariffs-0-21e6e091-ebe6-4f3e-a761-348ca0ce7499.png"))
hero = crop_to(hero, CW, 175)
page.paste(hero, (M, y))
y += 175 + 6
cap_f = font(SERIF, 16)
d.text((M, y), "Containers at a port. Washington's plan would hit 14 trading partners.",
       font=cap_f, fill=GREY)
y += 20
hl_text = "US PROPOSES SWEEPING NEW TARIFFS"
hl_size = 46
while True:
    hl_f = font(SERIF_B, hl_size)
    if d.textlength(hl_text, font=hl_f) <= CW or hl_size <= 30:
        break
    hl_size -= 1
d.text((M, y), hl_text, font=hl_f, fill=INK)
y += 50
deck_f = font(SERIF, 21)
y = draw_wrapped(d, M, y,
                 "Duties of up to 20% planned for China, the EU and 12 other partners "
                 "after an inquiry into excess factory capacity.",
                 deck_f, CW, leading=26)
y += 8
d.line([(M, y), (W - M, y)], fill=INK, width=2)
y += 10

# ---------- Row 2: two stories with photos ----------
col_w = (CW - 24) // 2  # 470
row2_top = y

def story_with_photo(x, img_name, kicker, headline, body, img_h=125, y0_frac=0.5):
    im = Image.open(os.path.join(A, img_name))
    im = crop_to(im, col_w, img_h, y0_frac)
    page.paste(im, (x, row2_top))
    yy = row2_top + img_h + 8
    kf = font(SANS_B, 18)
    d.text((x, yy), kicker, font=kf, fill=RED)
    yy += 24
    hf = font(SERIF_B, 24)
    yy = draw_wrapped(d, x, yy, headline, hf, col_w, leading=29)
    bf = font(SERIF, 18)
    yy = draw_wrapped(d, x, yy + 4, body, bf, col_w, leading=23)
    return yy

left_end = story_with_photo(
    M, "media-generation-thumb-rocket-0-03a768c4-23a4-4515-ae92-4a5f23a1336c.png",
    "SPACE",
    "Pakistan's first astronaut reaches China's space station",
    "Shenzhou-24 docks at Tiangong with Muhammad Zeeshan Ali aboard \u2014 "
    "the first foreign visitor to the station.", y0_frac=0.08)
right_end = story_with_photo(
    M + col_w + 24, "media-generation-thumb-courthouse-0-c508512a-5a51-4429-b71d-38d1ea7f55ec.png",
    "TECH ON TRIAL",
    "Huawei convicted in US trial",
    "Jury finds the Chinese giant guilty on 10 of 12 counts, "
    "including stealing trade secrets.")
y = max(left_end, right_end) + 8
d.line([(M, y), (W - M, y)], fill=INK, width=2)
y += 10

# ---------- Row 3: three text columns ----------
col3_w = (CW - 2 * 20) // 3  # 308
row3_top = y

def text_col(x, kicker, headline, body):
    yy = row3_top
    kf = font(SANS_B, 16)
    d.text((x, yy), kicker, font=kf, fill=RED)
    yy += 22
    hf = font(SERIF_B, 21)
    yy = draw_wrapped(d, x, yy, headline, hf, col3_w, leading=26)
    bf = font(SERIF, 16)
    yy = draw_wrapped(d, x, yy + 4, body, bf, col3_w, leading=21)
    return yy

x1, x2, x3 = M, M + col3_w + 20, M + 2 * (col3_w + 20)
end1 = text_col(x1, "ISRAEL",
                "Judges urge end to key Netanyahu case",
                "Court says prosecutors should drop the most serious bribery charge.")
end2 = text_col(x2, "EUROPE",
                "Poland plans no-fly zone at Ukraine border",
                "Follows incursions Warsaw blames on Russia; jets could be shot down.")
end3 = text_col(x3, "EGYPT",
                "At least 30 killed in Cairo tanker fire",
                "Fuel vehicle overturns and burns on Cairo ring road; 27 vehicles destroyed.")
y = max(end1, end2, end3) + 10
d.line([(M, y), (W - M, y)], fill=INK, width=2)
y += 10

# ---------- Footer: also-today strip ----------
strip_h = 54
d.rectangle([M, y, W - M, y + strip_h], fill=INK)
sf = font(SANS_B, 18)
d.text((M + 12, y + 5), "ALSO TODAY:", font=sf, fill=(255, 214, 90))
sf2 = font(SANS, 18)
d.text((M + 12, y + 28),
       "Bangladesh raises garment pay 36%  \u2022  Solomon Islands signs Australia pact  \u2022  Sudan strikes kill 19",
       font=sf2, fill=(255, 255, 255))
y += strip_h + 8
ff = font(SERIF, 16)
ft = "All stories happened or were first reported on Wednesday, 25 November 2026."
tw = d.textlength(ft, font=ff)
d.text(((W - tw) / 2, y), ft, font=ff, fill=GREY)
y += 22
print("bottom y:", y, "limit:", H)
assert y <= H, "layout overflow"

out = os.path.join(BASE, "entry.png")
page.save(out, "PNG", optimize=True)
print("saved", out, os.path.getsize(out), "bytes")
