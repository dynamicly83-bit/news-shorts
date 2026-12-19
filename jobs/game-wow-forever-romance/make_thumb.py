#!/usr/bin/env python3
"""롱폼 썸네일 1280x720: 공식 영상 노을 화면 전체 + 글자 (결론 '낭만'은 숨김). 사용: python3 make_thumb.py <클립> <초> <출력>"""
import subprocess, sys
from PIL import Image, ImageDraw, ImageFont
CLIP, SS, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
F = "/usr/share/fonts/opentype/noto/NotoSansCJK-{}.ttc"
def font(w, s): return ImageFont.truetype(F.format(w), s, index=1)
def T(d, xy, s, f, fill="white", anchor="lm", sw=6): d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=(0, 0, 0))
subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", SS, "-i", CLIP, "-frames:v", "1", "/tmp/th_raw.png"], check=True)
r = Image.open("/tmp/th_raw.png").convert("RGB").resize((1280, 720)).convert("RGBA")
dk = Image.new("RGBA", r.size, (0, 0, 0, 0)); dd = ImageDraw.Draw(dk)
for x in range(1280): dd.line([(x, 0), (x, 720)], fill=(0, 0, 0, int(max(0, 170 - 190 * x / 1280))))
r.alpha_composite(dk); d = ImageDraw.Draw(r)
d.rounded_rectangle((50, 50, 330, 112), radius=31, fill=(30, 120, 220)); T(d, (190, 81), "와우 포에버", font("Black", 36), anchor="mm", sw=0)
T(d, (50, 225), "다들 떠난다는데", font("Black", 96))
T(d, (50, 345), "정말 망했을까?", font("Black", 96))
d.rounded_rectangle((50, 430, 600, 520), radius=45, fill=(0, 0, 0, 170), outline=(255, 214, 70), width=6)
T(d, (325, 475), "출시 한 달 반의 진실", font("Black", 50), anchor="mm", sw=0)
T(d, (50, 600), "우리가 잃어버린 한 가지", font("Black", 62), fill=(255, 90, 80))
r.convert("RGB").save(OUT, quality=92); print(OUT)
