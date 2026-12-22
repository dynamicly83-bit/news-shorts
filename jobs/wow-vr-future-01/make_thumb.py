#!/usr/bin/env python3
"""와우 VR 롱폼 썸네일 1280x720: 공식 영상 풍경 + 글자 (결론은 숨김). 사용: python3 make_thumb.py <클립> <초> <출력>"""
import subprocess, sys
from PIL import Image, ImageDraw, ImageFont
CLIP, SS, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
F = "/usr/share/fonts/opentype/noto/NotoSansCJK-{}.ttc"
def font(w, s): return ImageFont.truetype(F.format(w), s, index=1)
def T(d, xy, s, f, fill="white", anchor="lm", sw=7): d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=(0, 0, 0))
subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", SS, "-i", CLIP, "-frames:v", "1", "/tmp/th_raw.png"], check=True)
im0 = Image.open("/tmp/th_raw.png").convert("RGB"); w0, h0 = im0.size; ih = h0*0.73; iw = ih*16/9; x0 = (w0-iw)*0.75; im0 = im0.crop((int(x0), int(h0*0.135), int(x0+iw), int(h0*0.135+ih)))
r = im0.resize((1280, 720)).convert("RGBA")
dk = Image.new("RGBA", r.size, (0, 0, 0, 0)); dd = ImageDraw.Draw(dk)
for x in range(1280): dd.line([(x, 0), (x, 720)], fill=(0, 0, 0, int(max(0, 190 - 200 * x / 1280))))
r.alpha_composite(dk); d = ImageDraw.Draw(r)
d.rounded_rectangle((50, 50, 330, 112), radius=31, fill=(30, 120, 220)); T(d, (190, 81), "와우 포에버", font("Black", 36), anchor="mm", sw=0)
d.rounded_rectangle((960, 50, 1230, 112), radius=31, fill=(220, 50, 45)); T(d, (1095, 81), "2026 실제", font("Black", 36), anchor="mm", sw=0)
T(d, (50, 250), "키보드 없이", font("Black", 100))
T(d, (50, 380), "레이드를?!", font("Black", 120), fill=(255, 214, 70))
d.rounded_rectangle((50, 480, 760, 580), radius=50, fill=(0, 0, 0, 180), outline=(120, 200, 255), width=6)
T(d, (405, 530), "와우 다음 20년은 이거?", font("Black", 54), anchor="mm", sw=0)
T(d, (50, 650), "레디 플레이어 원, 현실이 되나", font("Black", 46), fill=(220, 230, 255), sw=5)
r.convert("RGB").save(OUT, quality=92); print(OUT)
