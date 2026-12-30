"""썸네일: 공식 메디브 그림을 화면 전체에 깔고 글씨만 얹는다"""
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps
import os, sys
J = os.path.dirname(os.path.abspath(__file__)); Z = 2; W, H = 1280 * Z, 720 * Z
F = lambda w, z: ImageFont.truetype(f"{J}/../../assets/fonts/Pretendard-{w}.otf", int(z * Z))
def make(out, cy, z, y0, x=56):
    a = ImageOps.mirror(Image.open("/mnt/user-data/uploads/뉴스쇼츠/클립/art_medivh.jpg").convert("RGB")); a = a.resize((W, int(a.height * W / a.width)), Image.LANCZOS)
    o = ImageEnhance.Brightness(ImageEnhance.Color(a.crop((0, int(cy * Z), W, int(cy * Z) + H))).enhance(1.1)).enhance(1.12)
    T = [(x, y0, "마나 부족 없이", F("ExtraBold", z)), (x, y0 + z * 1.18, "끝까지 딜", F("ExtraBold", z))]
    for r, al, off in ((22, 200, 0), (5, 150, 3)):
        s = Image.new("L", (W, H), 0); d = ImageDraw.Draw(s); [d.text((X * Z, (Y + off) * Z), t, font=f, fill=al, anchor="lm", stroke_width=2 * Z) for X, Y, t, f in T]; o.paste(Image.new("RGB", (W, H), (12, 8, 34)), (0, 0), s.filter(ImageFilter.GaussianBlur(r * Z)))
    d = ImageDraw.Draw(o); [d.text((X * Z, Y * Z), t, font=f, fill=(255, 255, 255), anchor="lm") for X, Y, t, f in T]
    o.resize((1280, 720), Image.LANCZOS).save(out, quality=96)
if __name__ == "__main__": make(J + "/thumb.jpg", 10, 126, 478, 52)
