#!/usr/bin/env python3
"""와우 스토리 총정리 롱폼 썸네일 1280x720 2종: 왼쪽 본섭 / 오른쪽 포에버 + 갈라지는 금 (갈라진 지점은 숨김)
사용: python3 make_thumb.py <클립폴더> <출력폴더>"""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
C, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
F = "/usr/share/fonts/opentype/noto/NotoSansCJK-{}.ttc"
def font(w, s): return ImageFont.truetype(F.format(w), s, index=1)
def T(d, xy, s, f, fill="white", anchor="mm", sw=8): d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=(0, 0, 0))
def grab(src, ss, crop, cx):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(ss), "-i", os.path.join(C, src), "-frames:v", "1", "/tmp/th.png"], check=True)
    im = Image.open("/tmp/th.png").convert("RGB"); w, h = im.size
    if crop: im = im.crop((0, int(h * crop[0]), w, int(h * (crop[0] + crop[1])))); w, h = im.size
    tw = h * 640 / 720; x = max(0, min(w - tw, w * cx - tw / 2))
    return im.crop((int(x), 0, int(x + tw), h)).resize((640, 720))
L = grab("BCr7y4SLhck_00000_00322.mp4", 20, (0.1222, 0.7556), 0.5)          # 얼어붙은 왕좌의 리치 왕 (본섭)
R = grab("xXaXYxcbA6A_00001_00352.mp4", 85, (0.135, 0.73), 0.55)            # 포에버 시네마틱 풍경
def make(v, path):
    im = Image.new("RGBA", (1280, 720)); im.paste(L, (0, 0)); im.paste(R, (640, 0))
    # 갈라진 금: 지그재그 흰 빛
    pts = [(640, 0), (612, 90), (662, 180), (618, 290), (668, 400), (624, 520), (660, 620), (636, 720)]
    glow = Image.new("RGBA", im.size); gd = ImageDraw.Draw(glow); gd.line(pts, fill=(255, 220, 120, 255), width=26); im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(im); d.line(pts, fill=(255, 250, 230), width=7)
    dk = Image.new("RGBA", im.size); dd = ImageDraw.Draw(dk)
    for y in range(720): dd.line([(0, y), (1280, y)], fill=(0, 0, 0, int(max(0, 170 * (y - 330) / 390))))
    im.alpha_composite(dk); d = ImageDraw.Draw(im)
    d.rounded_rectangle((40, 40, 300, 100), 30, fill=(40, 110, 210)); T(d, (170, 70), "본섭", font("Black", 36), sw=0)
    d.rounded_rectangle((980, 40, 1240, 100), 30, fill=(40, 160, 90)); T(d, (1110, 70), "포에버", font("Black", 36), sw=0)
    if v == 1:
        T(d, (640, 470), "와우는 여기서", font("Black", 92))
        T(d, (640, 590), "갈라졌다", font("Black", 130), fill=(255, 214, 70))
        d.rounded_rectangle((470, 140, 810, 215), 37, fill=(220, 50, 45)); T(d, (640, 177), "30년 스토리 총정리", font("Black", 38), sw=0)
    else:
        T(d, (640, 470), "30년 와우 역사", font("Black", 88))
        T(d, (640, 595), "두 개가 된 순간", font("Black", 112), fill=(255, 214, 70))
        d.ellipse((585, 150, 695, 260), fill=(220, 50, 45), outline="white", width=5); T(d, (640, 203), "?", font("Black", 80), sw=0)
    im.convert("RGB").save(path, quality=92); print(path)
make(1, os.path.join(OUT, "썸네일_1.jpg")); make(2, os.path.join(OUT, "썸네일_2.jpg"))
