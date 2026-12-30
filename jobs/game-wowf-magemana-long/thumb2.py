"""썸네일: 공식 메디브 그림을 화면 전체에 깔고 글씨만 얹는다"""
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps
import os, sys
J = os.path.dirname(os.path.abspath(__file__)); Z = 2; W, H = 1280 * Z, 720 * Z
F = lambda w, z: ImageFont.truetype(f"{J}/../../assets/fonts/Pretendard-{w}.otf", int(z * Z))
def make(out, cy, L, x=50):   # L = (글, 크기, y, 색)
    a = ImageOps.mirror(Image.open("/mnt/user-data/uploads/뉴스쇼츠/클립/art_medivh.jpg").convert("RGB")); a = a.resize((W, int(a.height * W / a.width)), Image.LANCZOS)
    o = ImageEnhance.Brightness(ImageEnhance.Color(a.crop((0, int(cy * Z), W, int(cy * Z) + H))).enhance(1.1)).enhance(1.12)
    T = [(x, y, t, F("ExtraBold", z), c) for t, z, y, c in L]
    for r, al, off in ((22, 200, 0), (5, 150, 3)):
        s = Image.new("L", (W, H), 0); d = ImageDraw.Draw(s); [d.text((X * Z, (Y + off) * Z), t, font=f, fill=al, anchor="lm", stroke_width=2 * Z) for X, Y, t, f, _ in T]; o.paste(Image.new("RGB", (W, H), (12, 8, 34)), (0, 0), s.filter(ImageFilter.GaussianBlur(r * Z)))
    d = ImageDraw.Draw(o); [d.text((X * Z, Y * Z), t, font=f, fill=c, anchor="lm") for X, Y, t, f, c in T]
    o.resize((1280, 720), Image.LANCZOS).save(out, quality=96)
WHITE, GOLD = (255, 255, 255), (255, 216, 77)
if __name__ == "__main__": make(J + "/thumb.jpg", 10, (("비전 법사", 84, 326, WHITE), ("딜 안 나온다면", 130, 460, GOLD), ("이렇게 하세요", 112, 610, WHITE)))
