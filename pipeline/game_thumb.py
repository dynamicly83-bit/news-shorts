#!/usr/bin/env python3
"""게임 공략 쇼츠 썸네일 (대표 지정 스타일, 2026-12-15).

검은 위쪽 + 작은 태그 알약 + 큰 흰 제목 + 노란 테두리 알약 + 빨간 부제
+ 아래쪽 게임 화면(위로 갈수록 검게 사라짐).

사용: python3 game_thumb.py spec.json out.jpg
spec = {
  "frame": "클립.mp4", "ss": 17.0, "cx": 0.5,      # cx: 가로 중심(0~1)
  "tag": "WOW FOREVER · 레이드 공략",
  "title": "하이잘 3넴",
  "badge": "1분 공략",
  "sub": "보스 셋, 등장 순서가 전부",
  "bright": 1.15
}
"""
import json, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

W, H = 1080, 1920
BLACK = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
YELLOW = (255, 214, 64)
RED = (235, 70, 60)


def font(path, size):
    return ImageFont.truetype(path, size, index=1)  # KR


def grab(video, ss):
    tmp = tempfile.mktemp(suffix=".png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-i", video,
                    "-frames:v", "1", tmp], check=True)
    return Image.open(tmp).convert("RGB")


def fit_width(d, text, path, size, maxw):
    while size > 40:
        f = font(path, size)
        if d.textlength(text, font=f) <= maxw:
            return f
        size -= 6
    return font(path, size)


def main(spec_path, out):
    s = json.load(open(spec_path))
    im = Image.new("RGB", (W, H), (8, 8, 10))
    # 게임 화면: 아래 58%
    fr = grab(s["frame"], s.get("ss", 0))
    if s.get("src_crop"):  # 원본에서 UI·얼굴캠을 빼고 쓸 영역 (0~1 비율)
        a, b, c, e = s["src_crop"]
        fr = fr.crop((int(a * fr.width), int(b * fr.height), int(c * fr.width), int(e * fr.height)))
    gh = int(H * s.get("game_h", 0.52))
    sc = gh / fr.height
    fr = fr.resize((int(fr.width * sc), gh), Image.LANCZOS)
    cx = int(fr.width * s.get("cx", 0.5))
    x0 = max(0, min(fr.width - W, cx - W // 2))
    fr = fr.crop((x0, 0, x0 + W, gh))
    fr = ImageEnhance.Brightness(fr).enhance(s.get("bright", 1.1))
    fr = ImageEnhance.Contrast(fr).enhance(1.08)
    im.paste(fr, (0, H - gh))
    # 위로 갈수록 검게
    fade = Image.new("L", (1, gh))
    for y in range(gh):
        t = y / (gh * 0.45)
        fade.putpixel((0, y), int(255 * max(0, 1 - t) ** 1.4))
    fade = fade.resize((W, gh))
    im.paste(Image.new("RGB", (W, gh), (8, 8, 10)), (0, H - gh), fade)

    d = ImageDraw.Draw(im)
    # 태그 알약
    ft = font(BOLD, 40)
    tw = d.textlength(s["tag"], font=ft)
    y = 300
    d.rounded_rectangle((W / 2 - tw / 2 - 34, y, W / 2 + tw / 2 + 34, y + 72), 36,
                        fill=(20, 20, 24), outline=(90, 90, 96), width=3)
    d.ellipse((W / 2 - tw / 2 - 18, y + 30, W / 2 - tw / 2 - 6, y + 42), fill=YELLOW)
    d.text((W / 2 + 6, y + 34), s["tag"], font=ft, fill=(235, 235, 235), anchor="mm")
    # 큰 제목
    fT = fit_width(d, s["title"], BLACK, 230, W - 120)
    d.text((W / 2, 560), s["title"], font=fT, fill="white", anchor="mm",
           stroke_width=4, stroke_fill=(0, 0, 0))
    # 노란 테두리 알약
    fB = font(BLACK, 120)
    bw = d.textlength(s["badge"], font=fB)
    by = 700
    d.rounded_rectangle((W / 2 - bw / 2 - 50, by, W / 2 + bw / 2 + 50, by + 170), 50,
                        fill=(20, 16, 6), outline=YELLOW, width=8)
    d.text((W / 2, by + 82), s["badge"], font=fB, fill=YELLOW, anchor="mm")
    # 빨간 부제
    fS = fit_width(d, s["sub"], BOLD, 64, W - 140)
    d.text((W / 2, 960), s["sub"], font=fS, fill=RED, anchor="mm",
           stroke_width=3, stroke_fill=(0, 0, 0))
    im.save(out, quality=92)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
