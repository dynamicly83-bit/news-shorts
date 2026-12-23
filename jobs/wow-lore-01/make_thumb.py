#!/usr/bin/env python3
"""와우 스토리 총정리 롱폼 썸네일 1280x720 (세련된 영화 포스터 풍)
왼쪽 본섭(리치 왕) / 오른쪽 포에버, 가운데 금빛 선, 명조 제목. 갈라진 지점은 숨김.
사용: python3 make_thumb.py <클립폴더> <출력폴더>"""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
C, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
W, H = 1280, 720
GOLD1, GOLD2 = (255, 230, 160), (196, 140, 50)
def sans(w, s): return ImageFont.truetype(f"/usr/share/fonts/opentype/noto/NotoSansCJK-{w}.ttc", s, index=1)
def serif(w, s): return ImageFont.truetype(f"/usr/share/fonts/opentype/noto/NotoSerifCJK-{w}.ttc", s, index=1)
def lat(s):
    p = subprocess.run(["fc-match", "-f", "%{file}", "Cardo"], capture_output=True, text=True).stdout
    return ImageFont.truetype(p, s) if p else serif("Bold", s)

def grab(src, ss, crop, cx):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(ss), "-i", os.path.join(C, src), "-frames:v", "1", "/tmp/th.png"], check=True)
    im = Image.open("/tmp/th.png").convert("RGB"); w, h = im.size
    if crop: im = im.crop((0, int(h * crop[0]), w, int(h * (crop[0] + crop[1])))); w, h = im.size
    tw = h * 760 / 720; x = max(0, min(w - tw, w * cx - tw / 2))
    return im.crop((int(x), 0, int(x + tw), h)).resize((760, 720))

def grade(im, tint, sat=0.85, bri=0.92):
    im = ImageEnhance.Color(im).enhance(sat); im = ImageEnhance.Brightness(im).enhance(bri)
    return Image.blend(im, Image.new("RGB", im.size, tint), 0.12)

def spaced(d, xy, s, f, fill, sp=0):
    """자간을 띄운 글자 (가운데 정렬)"""
    widths = [d.textlength(ch, font=f) for ch in s]; total = sum(widths) + sp * (len(s) - 1)
    x = xy[0] - total / 2
    for ch, w in zip(s, widths):
        d.text((x, xy[1]), ch, font=f, fill=fill, anchor="lm"); x += w + sp

def gold_text(base, xy, s, f, sp=0):
    """금빛 그라데이션 글자 + 부드러운 그림자"""
    mask = Image.new("L", base.size, 0); spaced(ImageDraw.Draw(mask), xy, s, f, 255, sp)
    sh = Image.new("RGBA", base.size, (0, 0, 0, 0)); sh.putalpha(mask.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.85)))
    base.alpha_composite(sh, (0, 6))
    bb = mask.getbbox(); grad = Image.new("RGBA", base.size); gd = ImageDraw.Draw(grad)
    for y in range(bb[1], bb[3] + 1):
        t = (y - bb[1]) / max(1, bb[3] - bb[1]); c = tuple(int(GOLD1[i] + (GOLD2[i] - GOLD1[i]) * t) for i in range(3))
        gd.line([(bb[0], y), (bb[2], y)], fill=c + (255,))
    grad.putalpha(mask); base.alpha_composite(grad)

def white_text(base, xy, s, f, sp=0, fill=(255, 255, 255), blur=8, sh=0.8):
    mask = Image.new("L", base.size, 0); spaced(ImageDraw.Draw(mask), xy, s, f, 255, sp)
    s_ = Image.new("RGBA", base.size, (0, 0, 0, 0)); s_.putalpha(mask.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * sh)))
    base.alpha_composite(s_, (0, 4)); t = Image.new("RGBA", base.size, fill + (255,)); t.putalpha(mask); base.alpha_composite(t)

L = grade(grab("BCr7y4SLhck_00000_00322.mp4", 20, (0.1222, 0.7556), 0.5), (40, 90, 160))   # 얼어붙은 왕좌의 리치 왕
R = grade(grab("xXaXYxcbA6A_00001_00352.mp4", 85, (0.135, 0.73), 0.6), (170, 120, 50))    # 포에버 풍경

def make(v, path):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    m = Image.new("L", (760, 720), 255); md = ImageDraw.Draw(m)
    for x in range(120): md.line([(x, 0), (x, 720)], fill=int(255 * x / 120))
    im.paste(L, (-120, 0)); im.paste(R, (520, 0), m)
    lay = Image.new("RGBA", (W, H)); ld = ImageDraw.Draw(lay)
    for y in range(H):
        a = int(235 * (y - 250) / 470) if y > 250 else 0; ld.line([(0, y), (W, y)], fill=(6, 8, 14, min(235, a)))
    for y in range(150): ld.line([(0, y), (W, y)], fill=(6, 8, 14, int(160 * (1 - y / 150))))
    im.alpha_composite(lay)
    vg = Image.new("L", (W, H), 0); ImageDraw.Draw(vg).ellipse((-220, -160, W + 220, H + 160), fill=255)
    vg = vg.filter(ImageFilter.GaussianBlur(120)); dark = Image.new("RGBA", (W, H), (0, 0, 0, 255)); dark.putalpha(vg.point(lambda p: int((255 - p) * 0.75)))
    im.alpha_composite(dark)
    g = Image.new("RGBA", (W, H)); gd = ImageDraw.Draw(g); gd.line([(640, 158), (640, 330)], fill=GOLD1 + (255,), width=10)
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(9)))
    d = ImageDraw.Draw(im); d.line([(640, 158), (640, 330)], fill=(255, 245, 220), width=2)
    d.polygon([(640, 322), (649, 334), (640, 346), (631, 334)], fill=GOLD1)
    spaced(d, (640, 40), "1994  —  2026", lat(26), GOLD1, 6)
    d.line([(450, 40), (545, 40)], fill=GOLD2, width=1); d.line([(735, 40), (830, 40)], fill=GOLD2, width=1)
    for (x0, x1, s, col) in ((392, 622, "본섭", (130, 190, 255)), (658, 888, "포에버", (140, 225, 160))):
        gl = Image.new("RGBA", (W, H)); ImageDraw.Draw(gl).rounded_rectangle((x0, 78, x1, 140), 31, fill=(10, 14, 24, 175)); im.alpha_composite(gl)
        d = ImageDraw.Draw(im); d.rounded_rectangle((x0, 78, x1, 140), 31, outline=col, width=2)
        d.ellipse((x0 + 28, 103, x0 + 40, 115), fill=col)
        white_text(im, ((x0 + x1) / 2 + 10, 108), s, sans("Bold", 34), sp=4, blur=4, sh=0.5)
    if v == 1:
        white_text(im, (640, 432), "와우 30년", serif("Black", 92), sp=8)
        gold_text(im, (640, 548), "스토리 총정리", serif("Black", 118), sp=4)
        line_y, sub = 628, "두 개의 아제로스는 어디서 갈라졌을까"
    else:
        gold_text(im, (640, 440), "와우 30년", serif("Black", 128), sp=6)
        white_text(im, (640, 560), "스토리 총정리", serif("Black", 84), sp=14)
        line_y, sub = 628, "그리고, 운명이 갈라진 순간"
    d = ImageDraw.Draw(im); d.line([(440, line_y), (840, line_y)], fill=GOLD2, width=1)
    white_text(im, (640, 666), sub, sans("Medium", 30), sp=3, fill=(230, 232, 240), blur=4)
    im.convert("RGB").save(path, quality=93); print(path)

make(1, os.path.join(OUT, "썸네일_1.jpg")); make(2, os.path.join(OUT, "썸네일_2.jpg"))
