#!/usr/bin/env python3
"""롱폼 썸네일 1280x720: 게임 화면 전체 + 직업 일러스트 + 글자 (결론은 숨김)"""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); CLIP = sys.argv[1]; OUT = sys.argv[2]
F = "/usr/share/fonts/opentype/noto/NotoSansCJK-{}.ttc"
def font(w, s): return ImageFont.truetype(F.format(w), s, index=1)
def T(d, xy, s, f, fill="white", anchor="lm", sw=6): d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=(0, 0, 0))
subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", "250", "-i", CLIP, "-frames:v", "1", "/tmp/th_raw.png"], check=True)
r = Image.open("/tmp/th_raw.png"); w, h = r.size
r = r.crop((int(w * .02), int(h * .03), int(w * .74), int(h * .75))).resize((1280, 720)).convert("RGBA")
dk = Image.new("RGBA", r.size, (0, 0, 0, 0)); dd = ImageDraw.Draw(dk)
for x in range(1280): dd.line([(x, 0), (x, 720)], fill=(0, 0, 0, int(200 - 130 * x / 1280)))
r.alpha_composite(dk)
for i, (n, hh, x) in enumerate((("paladin", 560, 760), ("priest", 520, 960), ("shaman", 560, 1120))):
    il = Image.open(os.path.join(HERE, "img", f"class_{n}.png")).convert("RGBA"); s = hh / il.height
    il = il.resize((int(il.width * s), hh)); r.alpha_composite(il, (int(x - il.width / 2), 720 - hh + 20))
d = ImageDraw.Draw(r)
d.rounded_rectangle((50, 50, 330, 112), radius=31, fill=(30, 120, 220)); T(d, (190, 81), "와우 포에버", font("Black", 36), anchor="mm", sw=0)
T(d, (50, 230), "치유량 2배?!", font("Black", 120))
d.rounded_rectangle((50, 330, 640, 430), radius=50, fill=(0, 0, 0, 170), outline=(255, 214, 70), width=6)
T(d, (345, 380), "12월 17일 변경사항", font("Black", 56), anchor="mm", sw=0)
T(d, (50, 510), "진짜 큰 변화는 따로?", font("Black", 66), fill=(255, 90, 80))
r.convert("RGB").save(OUT, quality=92); print(OUT)
