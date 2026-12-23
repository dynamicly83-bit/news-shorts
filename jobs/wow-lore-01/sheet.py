#!/usr/bin/env python3
"""장면 고르기용 모음 이미지: python3 sheet.py <영상> <출력.jpg> [간격초]"""
import subprocess, sys, os, tempfile
from PIL import Image, ImageDraw, ImageFont
src, out = sys.argv[1], sys.argv[2]; step = float(sys.argv[3]) if len(sys.argv) > 3 else 5
d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src], capture_output=True, text=True).stdout)
tmp = tempfile.mkdtemp()
subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-vf", f"fps=1/{step},scale=192:108", f"{tmp}/%04d.jpg"])
fs = sorted(os.listdir(tmp)); C = 10; R = (len(fs) + C - 1) // C
im = Image.new("RGB", (C * 192, R * 108), "black"); d2 = ImageDraw.Draw(im)
f = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 16, index=1)
for i, n in enumerate(fs):
    x, y = i % C * 192, i // C * 108; im.paste(Image.open(f"{tmp}/{n}"), (x, y))
    t = i * step; d2.text((x + 4, y + 2), f"{int(t//60)}:{t%60:04.1f}", font=f, fill="yellow", stroke_width=2, stroke_fill="black")
im.save(out, quality=80); print(out, len(fs), round(d, 1))
