# 엘니뇨 썸네일 — 과학 콘텐츠 공통 스타일(science_thumb_style). 인자: 바다(NASA) 그림, 제주 사진, 출력 롱폼, 출력 쇼츠
import sys
from PIL import Image, ImageDraw, ImageEnhance
src = open("pipeline/science_thumb_style.py", encoding="utf-8").read().split("# 롱폼")[0]
ns = {}; exec(src, ns)
f, shadow_text, pill, chip, CY = ns["f"], ns["shadow_text"], ns["pill"], ns["chip"], ns["CY"]
sea, jeju, out_l, out_s = sys.argv[1:5]
S = Image.open(sea).convert("RGB"); S = S.crop((0, int(S.height * 0.08), S.width, S.height))
J = Image.open(jeju).convert("RGB")
J = Image.blend(J, Image.new("RGB", J.size, (255, 130, 40)), 0.18); J = ImageEnhance.Color(J).enhance(1.25)

def mask_lr(w, h, x0, x1):
    m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m)
    for x in range(w):
        d.line([(x, 0), (x, h)], fill=int(255 * min(1, max(0, (x - x0) / (x1 - x0)))))
    return m

def cover(im, W, H, cx=0.5):
    r = max(W / im.width, H / im.height); im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1))
    x = int((im.width - W) * cx); return im.crop((x, (im.height - H) // 2, x + W, (im.height - H) // 2 + H))

# 롱폼
W, H = 1280, 720
im = cover(S, W, H); im = ImageEnhance.Contrast(im).enhance(1.1)
jj = cover(J, int(W * 0.55), H, 0.62)
im.paste(jj, (W - jj.width, 0), mask_lr(jj.width, H, 0, 260))
im = im.convert("RGBA")
ns["grad"](im, 300, 760, maxa=225)
pill(im, 56, 52, "SCIENCE · 과학 호기심", 26)
shadow_text(im, (54, 132), "12월인데 25도,", f("Bold", 78), (255, 255, 255, 255))
shadow_text(im, (48, 232), "범인은", f("Black", 176), (255, 255, 255, 255))
d = ImageDraw.Draw(im); w = d.textlength("범인은", font=f("Black", 176))
shadow_text(im, (56 + w, 232), "?", f("Black", 176), CY + (255,))
chip(im, 56, 500, "적도 바다", "+3.11", "℃", 92)
im.convert("RGB").save(out_l, quality=93)

# 쇼츠 (내용은 y 420~1060 안)
W, H = 1080, 1920
base = Image.new("RGB", (W, H), (8, 10, 18))
sea_s = cover(S, W, 900, 0.35); base.paste(sea_s, (0, H - 900))
jj = cover(J, W, 1150, 0.6)
mk = Image.new("L", jj.size, 0); dm = ImageDraw.Draw(mk)
for y in range(jj.height):
    dm.line([(0, y), (jj.width, y)], fill=int(255 * min(1, max(0, 1 - (y - jj.height * 0.6) / (jj.height * 0.35)))))
base.paste(jj, (0, 0), mk)
im = base.convert("RGBA")
ov = Image.new("RGBA", (W, H)); do = ImageDraw.Draw(ov)
for y in range(0, 1150):
    do.line([(0, y), (W, y)], fill=(6, 8, 16, int(200 * max(0, 1 - abs(y - 720) / 520))))
im = Image.alpha_composite(im, ov)
pill(im, 300, 430, "SCIENCE · 과학 호기심", 30)
shadow_text(im, (540, 520), "12월인데 25도,", f("Bold", 96), (255, 255, 255, 255), anchor="ma")
d = ImageDraw.Draw(im); fb = f("Black", 230); w = d.textlength("범인은?", font=fb)
shadow_text(im, (540 - w / 2, 650), "범인은", fb, (255, 255, 255, 255))
w2 = d.textlength("범인은", font=fb); shadow_text(im, (540 - w / 2 + w2, 650), "?", fb, CY + (255,))
chip(im, 190, 990, "적도 바다", "+3.11", "℃", 92)
im.convert("RGB").save(out_s, quality=93)
