"""Makes assets/img/og-share.jpg, the share image (1200x630), in the colour-band style.
Run from repo root. Fonts: Space Mono and Caveat from Google Fonts, in FONT_DIR."""
import math, os
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter

FONT_DIR = os.environ.get("FONT_DIR", "/home/user/fonts-dl")
S = 2                      # draw at 2x, then shrink for smooth edges
W, H = 1200 * S, 630 * S
INK = (17, 17, 17)
PAPER = (242, 242, 242)
ORANGE, YELLOW, BLUE, PINK = (239, 126, 78), (255, 243, 176), (199, 224, 238), (246, 211, 234)
LIME, LILAC, CREAM = (216, 245, 123), (163, 162, 247), (255, 253, 246)

def f(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size * S)

bold, reg = "SpaceMono-Bold.ttf", "SpaceMono-Regular.ttf"
hand = ImageFont.truetype(os.path.join(FONT_DIR, "Caveat[wght].ttf"), 34 * S)
try:
    hand.set_variation_by_axes([600])
except Exception:
    pass

img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)

# header: wordmark, role line and a pill with the address
d.text((56 * S, 30 * S), "WEB3THEO", font=f(bold, 50), fill=INK)
d.text((352 * S, 38 * S), "WRITER /", font=f(reg, 15), fill=INK)
d.text((352 * S, 58 * S), "DEVELOPER / AI MOTION", font=f(reg, 15), fill=INK)
pill = f(reg, 18)
tw = d.textlength("web3theo.site", font=pill)
x1 = 1144 * S
d.rounded_rectangle((x1 - tw - 44 * S, 34 * S, x1, 82 * S), radius=10 * S, outline=INK, width=2 * S)
d.text((x1 - tw - 22 * S, 45 * S), "web3theo.site", font=pill, fill=INK)
d.line((0, 112 * S, W, 112 * S), fill=INK, width=2 * S)

# colour bands, each with a rounded tab on the left like the landing page
bands = [(ORANGE, "01 WRITER"), (YELLOW, "02 DEVELOPER"), (BLUE, "03 AI MOTION VIDEO CREATOR"), (PINK, "")]
top, bh = 136 * S, 124 * S
lab = f(bold, 39)
for i, (col, text) in enumerate(bands):
    y = top + i * bh
    tab_w = (710 if i < 3 else 1200) * S
    d.rounded_rectangle((40 * S, y, 40 * S + tab_w, y + bh + 60 * S), radius=48 * S, fill=col)
    d.rectangle((0, y + 44 * S, W, y + bh + 60 * S), fill=col)
    if text:
        d.text((80 * S, y + 28 * S), text, font=lab, fill=INK)
d.text((80 * S, top + 3 * bh + 20 * S), "SOLANA  ·  WEB3  ·  25+ WINS", font=f(reg, 20), fill=INK)

# polaroid with the photo, tilted
ph = Image.open("assets/img/theophilus.jpg").convert("RGB")
ph = ImageOps.grayscale(ph).convert("RGB")
pw, phh = 300 * S, 340 * S
ph = ImageOps.fit(ph, (pw, phh), centering=(0.5, 0.3))
frame = Image.new("RGBA", (pw + 32 * S, phh + 96 * S), CREAM + (255,))
frame.paste(ph, (16 * S, 16 * S))
fd = ImageDraw.Draw(frame)
cap = "hi, I’m Theophilus"
cw = fd.textlength(cap, font=hand)
fd.text(((frame.width - cw) / 2, phh + 30 * S), cap, font=hand, fill=(52, 52, 170))
rot = frame.rotate(3, resample=Image.BICUBIC, expand=True)
shadow = Image.new("RGBA", rot.size, (0, 0, 0, 0))
shadow.paste((0, 0, 0, 70), mask=rot.split()[3])
shadow = shadow.filter(ImageFilter.GaussianBlur(14 * S))
px, py = 790 * S, 104 * S
img.paste(shadow, (px + 10 * S, py + 14 * S), shadow)
img.paste(rot, (px, py), rot)
d = ImageDraw.Draw(img)
# tape on the top corner
tape = Image.new("RGBA", (120 * S, 34 * S), (230, 220, 190, 210))
tape = tape.rotate(-28, resample=Image.BICUBIC, expand=True)
img.paste(tape, (px - 34 * S, py - 6 * S), tape)
d = ImageDraw.Draw(img)

def burst(cx, cy, r, points, fill, lines, size, color=INK):
    pts = []
    for k in range(points * 2):
        a = math.pi * k / points - math.pi / 2
        rr = r if k % 2 == 0 else r * 0.82
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=fill, outline=INK, width=3 * S)
    fonts = [f(bold, size), f(bold, int(size * 0.55))]
    hs = [fonts[0].size * 1.05, fonts[1].size * 1.1]
    total = sum(hs[: len(lines)])
    y = cy - total / 2
    for j, t in enumerate(lines):
        w = d.textlength(t, font=fonts[j])
        d.text((cx - w / 2, y), t, font=fonts[j], fill=color)
        y += hs[j]

burst(770 * S, 520 * S, 62 * S, 14, LIME, ["25+", "WINS"], 30)
burst(1120 * S, 150 * S, 60 * S, 14, INK, ["EARN PRO", "SUPERTEAM"], 15, color=(255, 255, 255))
burst(1150 * S, 360 * S, 56 * S, 14, LILAC, ["LP ARMY", "METEORA"], 15)

img = img.resize((1200, 630), Image.LANCZOS)
img.save("assets/img/og-share.jpg", quality=88, optimize=True)
print("saved", os.path.getsize("assets/img/og-share.jpg"))
