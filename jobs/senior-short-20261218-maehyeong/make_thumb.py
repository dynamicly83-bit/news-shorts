#!/usr/bin/env python3
"""쇼츠 썸네일 1080x1920. 사용: python3 make_thumb.py <그림> <출력.jpg>"""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W, H = 1080, 1920
F = "/usr/share/fonts/opentype/noto/NotoSansCJK-{}.ttc"
def font(w, s): return ImageFont.truetype(F.format(w), s, index=1)
src, out = sys.argv[1], sys.argv[2]
im = Image.open(src).convert("RGB")
r = max(W / im.width, H / im.height); im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
im = im.crop(((im.width - W) // 2, (im.height - H) // 2, (im.width - W) // 2 + W, (im.height - H) // 2 + H))
im = ImageEnhance.Contrast(im).enhance(1.1).convert("RGBA")
g = Image.new("L", (1, H))
for y in range(H):
    g.putpixel((0, y), int(225 * max(0, 1 - y / 900) ** 1.3) if y < 900 else int(200 * max(0, (y - 1350) / 570) ** 1.2) if y > 1350 else 0)
dark = Image.new("RGBA", (W, H), (0, 0, 0, 255)); dark.putalpha(g.resize((W, H))); im.alpha_composite(dark)
def t(xy, s, f, fill):
    sh = Image.new("RGBA", (W, H)); ImageDraw.Draw(sh).text((xy[0], xy[1] + 6), s, font=f, fill=(0, 0, 0, 230), anchor="mm")
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9))); ImageDraw.Draw(im).text(xy, s, font=f, fill=fill, anchor="mm", stroke_width=3, stroke_fill=(0, 0, 0))
t((500, 330), "사위에게", font("Black", 120), (255, 255, 255))
t((500, 480), "7억 6천", font("Black", 190), (255, 214, 70))
t((500, 640), "몰래 건넨 엄마", font("Black", 112), (255, 255, 255))
d = ImageDraw.Draw(im); f = font("Black", 84); s = "그 돈의 정체는?"; tw = d.textlength(s, font=f)
d.rounded_rectangle((500 - tw / 2 - 34, 1500, 500 + tw / 2 + 34, 1620), 24, fill=(225, 45, 40))
d.text((500, 1560), s, font=f, fill=(255, 255, 255), anchor="mm")
im.convert("RGB").save(out, quality=92)
