"""썸네일: 공식 발리라 그림을 전체에 깔고 글씨만 (법사편과 같은 방식)"""
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
import os
J = os.path.dirname(os.path.abspath(__file__)); Z = 2; C = "/mnt/user-data/uploads/뉴스쇼츠/클립/"
F = lambda z: ImageFont.truetype(f"{J}/../../assets/fonts/Pretendard-ExtraBold.otf", int(z * Z)); WHITE, GOLD = (255, 255, 255), (255, 216, 77)
def make(out, src, box, W, H, L, x, an="lm", br=1.2):
    W *= Z; H *= Z; o = Image.open(C + src).convert("RGB").crop(box).resize((W, H), Image.LANCZOS); o = ImageEnhance.Brightness(ImageEnhance.Color(o).enhance(1.15)).enhance(br)
    for r, al, off in ((22, 205, 0), (5, 160, 3)):
        s = Image.new("L", (W, H), 0); d = ImageDraw.Draw(s); [d.text((x * Z, (y + off) * Z), t, font=F(z), fill=al, anchor=an, stroke_width=2 * Z) for t, z, y, c in L]; o.paste(Image.new("RGB", (W, H), (8, 20, 14)), (0, 0), s.filter(ImageFilter.GaussianBlur(r * Z)))
    d = ImageDraw.Draw(o); [d.text((x * Z, y * Z), t, font=F(z), fill=c, anchor=an) for t, z, y, c in L]; o.resize((W // Z, H // Z), Image.LANCZOS).save(out, quality=95)
if __name__ == "__main__":
    make(J + "/thumb.jpg", "roart_gladiator_jpg.jpg", (0, 20, 1024, 596), 1280, 720, (("잠행 도적", 84, 336, WHITE), ("딜 안 나온다면", 116, 462, GOLD), ("이렇게 하세요", 104, 604, WHITE)), 46, br=1.05)
    make(J + "/thumb_short.jpg", "roart_deathmantle_jpg.jpg", (215, 0, 1023, 1437), 1080, 1920, (("잠행 도적", 120, 1130, WHITE), ("딜 안 나온다면", 158, 1290, GOLD), ("이 순서대로", 158, 1465, WHITE)), 540, "mm", 1.1)
