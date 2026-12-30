"""썸네일: 공식 메디브 그림 한 장 + 글씨 두 줄"""
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps
import os
J = os.path.dirname(os.path.abspath(__file__)); Z = 2; W, H = 1280 * Z, 720 * Z
F = lambda w, z: ImageFont.truetype(f"{J}/../../assets/fonts/Pretendard-{w}.otf", int(z * Z))
def make(out, lines, z, flip=False, cy=.0, dx=430, sc=1.0, sub="비전 법사", fade=.62):
    a = Image.open("/mnt/user-data/uploads/뉴스쇼츠/클립/art_medivh.jpg").convert("RGB")
    if flip: a = ImageOps.mirror(a)
    w = int((1280 - dx) * Z * sc); a = a.resize((w, int(a.height * w / a.width)), Image.LANCZOS); y = int(cy * a.height); a = a.crop((0, y, w, y + H))
    a = ImageEnhance.Brightness(ImageEnhance.Color(a).enhance(1.12)).enhance(1.14)
    g = np.linspace(0, 1, W)[None, :, None]; v = np.linspace(0, 1, H)[:, None, None]
    base = np.array([74, 44, 158.]) * (1 - g) + np.array([132, 92, 214.]) * g; base = np.repeat(base, H, 0) * (1.06 - .22 * v)
    o = Image.fromarray(base.clip(0, 255).astype(np.uint8)); m = np.clip(np.linspace(0, 1, w) / fade, 0, 1); m = m * m * (3 - 2 * m); o.paste(a, (W - w, 0), Image.fromarray((np.repeat(m[None], a.height, 0) * 255).astype(np.uint8)))
    f = F("ExtraBold", z); lh = z * 1.2 * Z; y0 = H / 2 - lh * (len(lines) - 1) / 2 + 28 * Z
    sh = Image.new("L", (W, H), 0); d = ImageDraw.Draw(sh); [d.text((72 * Z, y0 + i * lh), l, font=f, fill=170, anchor="lm") for i, l in enumerate(lines)]
    o.paste(Image.new("RGB", (W, H), (30, 10, 80)), (0, 0), sh.filter(ImageFilter.GaussianBlur(16 * Z)))
    d = ImageDraw.Draw(o); [d.text((72 * Z, y0 + i * lh), l, font=f, fill=(255, 255, 255), anchor="lm") for i, l in enumerate(lines)]
    d.text((78 * Z, y0 - lh * .5 - 44 * Z), sub, font=F("Bold", 52), fill=(222, 206, 255), anchor="lm")
    o.resize((1280, 720), Image.LANCZOS).save(out, quality=96)
if __name__ == "__main__": make(J + "/thumb.jpg", ("마나 부족 없이", "끝까지 딜"), 136, flip=True, dx=345)
