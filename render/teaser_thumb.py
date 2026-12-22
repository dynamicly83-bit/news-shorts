#!/usr/bin/env python3
"""시니어 예고 쇼츠 썸네일(1080x1920)
사용: python3 render/teaser_thumb.py <작업폴더> <short.json> <출력.jpg>
short.json 의 "thumb": {"image": "s1_l8", "cx": 0.5, "tag": "윗 꼬리표", "lines": ["첫 줄", "강조 줄"]}
없으면 hook 과 end.image 를 쓴다. 결론(정체·결말)은 넣지 않는다.
"""
import json, os, sys, glob
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
W, H = 1080, 1920
F = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
font = lambda s: ImageFont.truetype(F, s, index=1)
Y, WH, R, K = (255, 226, 40), (255, 255, 255), (230, 45, 45), (0, 0, 0)

def img_path(job, key):
    for ext in ("jpg", "png"):
        p = os.path.join(job, "images", f"{key}.{ext}")
        if os.path.exists(p): return p
    raise SystemExit("그림 없음: " + key)

def fit_line(d, text, size, maxw=980):
    while d.textlength(text, font=font(size)) > maxw: size -= 4
    return size

def main():
    job, spec, dst = sys.argv[1:4]
    s = json.load(open(spec))
    t = s.get("thumb", {})
    key = t.get("image") or s["end"]["image"]
    lines = t.get("lines") or s["hook"]
    im = Image.open(img_path(job, key)).convert("RGB")
    r = H / im.height; im = im.resize((int(im.width * r) + 1, H))
    cx = t.get("cx", 0.5); x = int((im.width - W) * cx); im = im.crop((x, 0, x + W, H))
    im = ImageEnhance.Brightness(im).enhance(1.05).convert("RGBA")
    ov = Image.new("RGBA", (W, H)); od = ImageDraw.Draw(ov)
    for y in range(H):   # 위·아래 어둡게
        a = 0
        if y < 760: a = int(215 * (1 - y / 760) ** 0.8)
        if y > 1250: a = max(a, int(200 * ((y - 1250) / 670)))
        od.line([(0, y), (W, y)], fill=(0, 0, 0, a))
    im = Image.alpha_composite(im, ov); d = ImageDraw.Draw(im)
    y = 250
    if t.get("tag"):
        f = font(78); w = d.textlength(t["tag"], font=f)   # 시니어용: 꼬리표 크게
        d.rounded_rectangle(((W - w) / 2 - 40, y, (W + w) / 2 + 40, y + 124), 22, fill=R, outline=WH, width=6)
        d.text((W / 2, y + 60), t["tag"], font=f, fill=WH, anchor="mm"); y += 170
    sz = fit_line(d, lines[0], 96)
    d.text((W / 2, y + sz / 2), lines[0], font=font(sz), fill=WH, anchor="mm", stroke_width=9, stroke_fill=K); y += sz + 50
    sz = fit_line(d, lines[1], 132)
    w = d.textlength(lines[1], font=font(sz))
    d.rectangle(((W - w) / 2 - 22, y, (W + w) / 2 + 22, y + sz * 1.22), fill=Y)
    d.text((W / 2, y + sz * 0.6), lines[1], font=font(sz), fill=K, anchor="mm")
    im.convert("RGB").save(dst, quality=92)
    print("썸네일", dst)

if __name__ == "__main__":
    main()
