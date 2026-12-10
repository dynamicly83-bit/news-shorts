# 태풍에 핵폭탄 썸네일 (롱폼 1280x720, 쇼츠 1080x1920). 인자: 태풍 사진, 버섯구름 사진, 출력 폴더
import sys
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
src = open("pipeline/science_thumb_style.py", encoding="utf-8").read().split("# 롱폼")[0]
ns = {}; exec(src, ns)
f, shadow_text, pill, chip, AM, CY = ns["f"], ns["shadow_text"], ns["pill"], ns["chip"], ns["AM"], ns["CY"]
storm, nuke, out_l, out_s = sys.argv[1:5]
S = Image.open(storm).convert("RGB"); N = Image.open(nuke).convert("RGB")

def mask_lr(w, h, x0, x1):
    m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m)
    for x in range(w):
        d.line([(x, 0), (x, h)], fill=int(255 * min(1, max(0, (x - x0) / (x1 - x0)))))
    return m

# 롱폼
W, H = 1280, 720
im = S.resize((W, H)); im = ImageEnhance.Contrast(im).enhance(1.12)
nk = N.crop((int(N.width * 0.5), 0, N.width, N.height)).resize((int(W * 0.55), H))
nk = ImageEnhance.Color(nk).enhance(1.2)
im.paste(nk, (W - nk.width, 0), mask_lr(nk.width, H, 0, 260))
im = im.convert("RGBA")
ns["grad"](im, 300, 760, maxa=225)
pill(im, 56, 52, "SCIENCE · 과학 호기심", 26)
shadow_text(im, (54, 132), "태풍에 핵폭탄을", f("Bold", 78), (255, 255, 255, 255))
shadow_text(im, (48, 232), "쏘면", f("Black", 176), (255, 255, 255, 255))
d = ImageDraw.Draw(im); w = d.textlength("쏘면", font=f("Black", 176))
shadow_text(im, (56 + w, 232), "?", f("Black", 176), CY + (255,))
chip(im, 56, 500, "20분마다", "10", "메가톤", 92)
im.convert("RGB").save(out_l, quality=93)

# 쇼츠 (내용은 y 420~1060 안)
W, H = 1080, 1920
base = Image.new("RGB", (W, H), (8, 10, 18))
st = S.crop((int(S.width * 0.12), 0, int(S.width * 0.68), S.height)).resize((W, int(W * S.height / (S.width * 0.56))))
base.paste(st, (0, H - st.height))
nk = N.crop((int(N.width * 0.52), int(N.height * 0.0), int(N.width * 0.98), int(N.height * 0.95))).resize((W, int(W * N.height * 0.95 / (N.width * 0.46))))
mk = Image.new("L", nk.size, 0); dm = ImageDraw.Draw(mk)
for y in range(nk.height):
    dm.line([(0, y), (nk.width, y)], fill=int(255 * min(1, max(0, 1 - (y - nk.height * 0.55) / (nk.height * 0.4)))))
base.paste(nk, (0, 0), mk)
im = base.convert("RGBA")
ov = Image.new("RGBA", (W, H)); do = ImageDraw.Draw(ov)
for y in range(0, 1150):
    do.line([(0, y), (W, y)], fill=(6, 8, 16, int(200 * max(0, 1 - abs(y - 720) / 520))))
im = Image.alpha_composite(im, ov)
pill(im, 300, 430, "SCIENCE · 과학 호기심", 30)
shadow_text(im, (540, 520), "태풍에 핵폭탄을", f("Bold", 96), (255, 255, 255, 255), anchor="ma")
d = ImageDraw.Draw(im); fb = f("Black", 230); w = d.textlength("쏘면?", font=fb)
shadow_text(im, (540 - w / 2, 650), "쏘면", fb, (255, 255, 255, 255))
w2 = d.textlength("쏘면", font=fb); shadow_text(im, (540 - w / 2 + w2, 650), "?", fb, CY + (255,))
chip(im, 190, 990, "20분마다", "10", "메가톤", 92)
im.convert("RGB").save(out_s, quality=93)
