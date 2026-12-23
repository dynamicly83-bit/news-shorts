#!/usr/bin/env python3
"""긴 영상용 빠른 모음 이미지(시점마다 빠른 탐색): python3 sheet_fast.py <영상> <출력> <간격초> [시작] [끝]"""
import subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont
src, out, step = sys.argv[1], sys.argv[2], float(sys.argv[3])
d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src], capture_output=True, text=True).stdout)
a = float(sys.argv[4]) if len(sys.argv) > 4 else 0; b = float(sys.argv[5]) if len(sys.argv) > 5 else d
ts = [a + i * step for i in range(int((b - a) // step) + 1)]
C = 10; R = (len(ts) + C - 1) // C; im = Image.new("RGB", (C * 192, R * 108)); dr = ImageDraw.Draw(im)
f = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 16, index=1)
for i, t in enumerate(ts):
    p = subprocess.run(["ffmpeg", "-v", "error", "-skip_frame", "nokey", "-ss", f"{t:.1f}", "-i", src, "-frames:v", "1", "-vf", "scale=192:108", "-f", "image2pipe", "-vcodec", "mjpeg", "-"], capture_output=True).stdout
    if p:
        from io import BytesIO; im.paste(Image.open(BytesIO(p)), (i % C * 192, i // C * 108))
    x, y = i % C * 192, i // C * 108; dr.text((x + 4, y + 2), f"{int(t//60)}:{int(t%60):02d}", font=f, fill="yellow", stroke_width=2, stroke_fill="black")
im.save(out, quality=78); print(out, len(ts))
