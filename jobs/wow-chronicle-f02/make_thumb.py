#!/usr/bin/env python3
"""연대기 2편 썸네일 1280x720: 왼쪽 대족장 스랄 / 오른쪽 초승달 목걸이. 목걸이 주인(타레사)은 숨김.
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

def grab(src, ss, crop, cx, vf=None):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(ss), "-i", os.path.join(C, src), "-frames:v", "1", *(["-vf", vf] if vf else []), "/tmp/th.png"], check=True)
    im = Image.open("/tmp/th.png").convert("RGB"); w, h = im.size
    if crop: im = im.crop((int(w * crop[0]), int(h * crop[1]), int(w * (crop[0] + crop[2])), int(h * (crop[1] + crop[3])))); w, h = im.size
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

def portrait(path, cy=0.35):
    r = Image.open(path).convert("RGB"); sc = 760 / r.width; r = r.resize((760, int(r.height * sc)))
    y = max(0, min(r.height - 720, int(r.height * cy - 360)))
    return r.crop((0, y, 760, y + 720))
L = grade(portrait(os.path.join(C, "t2_thrall_forever.jpg"), 0.30), (120, 70, 40), sat=0.95, bri=0.95)
_p = Image.open("/tmp/chronf2/pend02.png").convert("RGB"); R = _p.crop((960 - 520, 330, 960 + 520, 330 + 720 * 1040 // 760)).resize((760, 720))
R = grade(R, (60, 70, 110), sat=1.0, bri=1.1)

def make(path):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    m = Image.new("L", (760, 720), 255); md = ImageDraw.Draw(m)
    for x in range(140): md.line([(x, 0), (x, 720)], fill=int(255 * x / 140))
    im.paste(L, (-120, 0)); im.paste(R, (520, 0), m)
    lay = Image.new("RGBA", (W, H)); ld = ImageDraw.Draw(lay)
    for y in range(H):
        a = int(235 * (y - 240) / 480) if y > 240 else 0; ld.line([(0, y), (W, y)], fill=(6, 8, 14, min(235, a)))
    for y in range(150): ld.line([(0, y), (W, y)], fill=(6, 8, 14, int(160 * (1 - y / 150))))
    im.alpha_composite(lay)
    vg = Image.new("L", (W, H), 0); ImageDraw.Draw(vg).ellipse((-220, -160, W + 220, H + 160), fill=255)
    vg = vg.filter(ImageFilter.GaussianBlur(120)); dark = Image.new("RGBA", (W, H), (0, 0, 0, 255)); dark.putalpha(vg.point(lambda p: int((255 - p) * 0.75)))
    im.alpha_composite(dark); d = ImageDraw.Draw(im)
    spaced(d, (640, 44), "WOW  CHRONICLE  02", lat(26), GOLD1, 6)
    d.line([(360, 44), (450, 44)], fill=GOLD2, width=1); d.line([(830, 44), (920, 44)], fill=GOLD2, width=1)
    gl = Image.new("RGBA", (W, H)); ImageDraw.Draw(gl).rounded_rectangle((420, 80, 860, 144), 32, fill=(70, 12, 12, 200)); im.alpha_composite(gl)
    d = ImageDraw.Draw(im); d.rounded_rectangle((420, 80, 860, 144), 32, outline=(235, 90, 70), width=2)
    white_text(im, (640, 111), "노예에서 대족장으로", sans("Bold", 36), sp=6, blur=4, sh=0.5)
    white_text(im, (640, 420), "호드의 대족장은 왜", serif("Black", 84), sp=6)
    gold_text(im, (640, 545), "인간의 목걸이를 찾았나", serif("Black", 92), sp=4)
    d = ImageDraw.Draw(im); d.line([(440, 628), (840, 628)], fill=GOLD2, width=1)
    white_text(im, (640, 666), "스랄 · 타렌 밀농장", sans("Medium", 30), sp=3, fill=(230, 232, 240), blur=4)
    im.convert("RGB").save(path, quality=93); print(path)

make(os.path.join(OUT, "thumb.jpg"))
