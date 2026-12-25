"""글자가 또렷해야 하는 서류 화면을 직접 그림 → images/s{장면}_l{대사}.jpg (소품용 가상 서류)"""
import random, sys, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H = 1920, 1080
SER = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"; SAN = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
PEN = os.environ.get("PENFONT", "/tmp/f/pen.ttf")
S = lambda s: ImageFont.truetype(SER, s, index=1)
G = lambda s: ImageFont.truetype(SAN, s, index=1)
P = lambda s: ImageFont.truetype(PEN, s)
INK = (38, 34, 32); BLUE = (28, 44, 110); RED = (190, 30, 30)
os.makedirs("images", exist_ok=True)

def paper(w, h, tone=(236, 226, 203), seed=1):
    r = np.random.default_rng(seed)
    n = cv2.resize(r.normal(0, 1, (h // 40 + 1, w // 40 + 1)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * 5
    n += r.normal(0, 2.2, (h, w)).astype(np.float32)
    a = np.clip(np.array(tone, np.float32)[None, None] + n[..., None], 0, 255).astype(np.uint8)
    return Image.fromarray(a)

def bars(d, x, y, w, rows, seed=3, gap=46, col=(120, 112, 104)):
    """읽히지 않는 본문(흐린 줄)"""
    r = random.Random(seed)
    for i in range(rows):
        xx = x; end = x + w * (r.uniform(.45, .8) if i == rows - 1 else r.uniform(.93, 1))
        while xx < end:
            ww = r.randint(30, 110); d.rounded_rectangle((xx, y + i * gap, min(xx + ww, end), y + i * gap + 20), 6, fill=col); xx += ww + 16

def finish(pg, name, box, angle=-1.5, light=(0.5, 0.42), dark=0.35, blur_out=None):
    """종이를 책상 위에 놓고 비스듬한 조명·가장자리 어둡게. box = 화면에 꽉 채울 종이 영역"""
    if blur_out:
        b = pg.filter(ImageFilter.GaussianBlur(5)); m = Image.new("L", pg.size, 0)
        ImageDraw.Draw(m).rounded_rectangle(blur_out, 30, fill=255); m = m.filter(ImageFilter.GaussianBlur(28)); pg = Image.composite(pg, b, m)
    big = Image.new("RGB", (pg.width + 1200, pg.height + 900), (52, 34, 24)); big.paste(pg, (600, 450))
    big = big.rotate(angle, resample=Image.BICUBIC, center=(600 + (box[0] + box[2]) / 2, 450 + (box[1] + box[3]) / 2), fillcolor=(52, 34, 24))
    cx, cy = 600 + (box[0] + box[2]) / 2, 450 + (box[1] + box[3]) / 2; w = box[2] - box[0]; h = w * H / W
    im = big.crop((int(cx - w / 2), int(cy - h / 2), int(cx + w / 2), int(cy + h / 2))).resize((W, H), Image.LANCZOS)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); d = np.sqrt(((xx / W - light[0]) / .62) ** 2 + ((yy / H - light[1]) / .7) ** 2)
    k = np.clip(1.06 - dark * d ** 2, .16, 1.08)[..., None] * np.array([1.0, .965, .9], np.float32)
    a = np.clip(np.asarray(im, np.float32) * k, 0, 255).astype(np.uint8)
    Image.fromarray(a).save(f"images/{name}.jpg", quality=93); print(name)

def mark(d, x0, x1, y, seed=2):
    r = random.Random(seed); pts = [(x0 + (x1 - x0) * i / 14, y + r.uniform(-3, 3)) for i in range(15)]
    d.line(pts, fill=RED, width=8, joint="curve")

# ── 첫 번째 소장
def complaint(body, hi, name, box, seed, date="2006"):
    pg = paper(1500, 1900, (228, 214, 184), seed); d = ImageDraw.Draw(pg)
    d.text((750, 150), "소    장", font=S(96), fill=INK, anchor="mm")
    y = 290
    for a, b in (("원  고", "강 기 철"), ("피  고", "김 영 숙")):
        d.text((170, y), a, font=S(44), fill=INK); d.text((400, y), b, font=S(44), fill=INK); y += 80
    d.text((170, 480), "이혼 청구의 소", font=S(46), fill=INK); d.line((150, 560, 1350, 560), fill=INK, width=3)
    bars(d, 170, 620, 1160, 3, seed)
    y = 800
    for l in body:
        d.text((170, y), l, font=S(56), fill=INK)
        if hi in l:
            x0 = 170 + d.textlength(l[:l.index(hi)], font=S(56)); mark(d, x0, x0 + d.textlength(hi, font=S(56)), y + 82)
        y += 104
    bars(d, 170, y + 40, 1160, 8, seed + 1)
    finish(pg, name, box, -1.8 if seed % 2 else 1.4, blur_out=(130, 770, 1380, y + 10))
complaint(["아내의 병적인 의심과", "폭언으로 혼인이 깨졌다."], "병적인 의심", "s4_l5", (110, 560, 1390, 1280), 1)
complaint(["정미라는 2006년 3월 퇴사한", "직원일 뿐이고, 그 뒤로 만난 적도", "연락한 적도 없다."], "연락한 적도 없다.", "s4_l6", (90, 560, 1410, 1300), 2)
complaint(["혼인 파탄의 원인은", "아내의 의부증이다."], "의부증", "s4_l23", (90, 600, 1130, 1185), 3)

# ── 여섯 번째 판결
pg = paper(1500, 1900, (240, 236, 226), 7); d = ImageDraw.Draw(pg)
d.text((750, 150), "판    결", font=S(96), fill=INK, anchor="mm"); d.text((170, 290), "주    문", font=S(52), fill=INK)
bars(d, 170, 400, 1160, 3, 8); y = 620
for l in ("쌍방의 책임을 따지는 것이", "무의미할 정도로", "혼인관계가 파탄되었다."):
    d.text((170, y), l, font=S(62), fill=INK); y += 112
mark(d, 170, 170 + d.textlength("무의미할 정도로", font=S(62)), 620 + 112 + 90)
bars(d, 170, y + 50, 1160, 10, 9); finish(pg, "s7_l15", (90, 430, 1410, 1170), 1.2, blur_out=(130, 590, 1380, y))

# ── 가족관계 서류의 배우자 칸
pg = paper(1700, 1300, (238, 240, 232), 11); d = ImageDraw.Draw(pg)
d.text((850, 130), "가 족 관 계 증 명 서", font=S(74), fill=INK, anchor="mm")
X = [120, 460, 900, 1580]; Y = [250, 360, 500, 640, 780, 920]
for yy in Y: d.line((X[0], yy, X[-1], yy), fill=INK, width=3)
for xx in X: d.line((xx, Y[0], xx, Y[-1]), fill=INK, width=3)
def cell(c, r, t, f=S(50), col=INK): d.text(((X[c] + X[c + 1]) / 2, (Y[r] + Y[r + 1]) / 2), t, font=f, fill=col, anchor="mm")
for i, t in enumerate(("구분", "성명", "비고")): cell(i, 0, t, S(42))
cell(0, 1, "본인"); cell(1, 1, "강기철"); cell(0, 2, "배우자"); cell(1, 2, "정미라", S(66)); cell(0, 3, "자녀"); cell(1, 3, "강수진"); cell(0, 4, "자녀"); cell(1, 4, "강준호")
for r in range(1, 5): bars(d, 960, Y[r] + 60, 500, 1, 20 + r)
d.ellipse((X[1] + 20, Y[2] + 8, X[2] - 20, Y[3] - 8), outline=RED, width=7)
finish(pg, "s7_l28", (150, 340, 1330, 1000), -1.6, blur_out=(130, 490, 910, 650), dark=.45)

# ── 수술 동의서
def consent(name, box, show_rel, addr=False, ang=-1.4):
    pg = paper(1600, 1900, (238, 234, 222), 21); d = ImageDraw.Draw(pg)
    d.text((800, 140), "수  술  동  의  서", font=S(84), fill=INK, anchor="mm")
    bars(d, 160, 260, 1280, 12, 22)
    y0 = 880; rows = [("환자 성명", "강 기 철"), ("보호자 성명", "정 미 라"), ("환자와의 관계", "배우자"), ("보호자 주소", "행복빌라 가동 302호")]
    for i, (a, b) in enumerate(rows):
        y = y0 + i * 170; d.rectangle((140, y, 1460, y + 170), outline=INK, width=4); d.line((560, y, 560, y + 170), fill=INK, width=4)
        d.text((350, y + 85), a, font=S(48), fill=INK, anchor="mm")
        if i == 2 and not show_rel: continue
        d.text((640, y + 80), b, font=P(128 if i < 3 else 92), fill=BLUE, anchor="lm")
    if show_rel and not addr: d.ellipse((600, y0 + 345, 1010, y0 + 505), outline=RED, width=8)
    if addr: mark(d, 640, 640 + d.textlength(rows[3][1], font=P(92)), y0 + 655)
    bars(d, 160, 1620, 1280, 4, 23)
    zone = {False: (120, 1030, 1480, 1240)}.get(show_rel, (120, 1210, 1480, 1400) if not addr else (120, 1380, 1480, 1570))
    if show_rel and not addr: zone = (120, 1030, 1480, 1410)
    finish(pg, name, box, ang, blur_out=zone, dark=.42)
consent("s11_l14", (90, 780, 1510, 1500), False)
consent("s11_l16", (90, 830, 1510, 1490), False)
consent("s11_l17", (330, 1030, 1330, 1590), True, ang=-1.0)

# ── 주소 비교 (두 서류)
im = Image.new("RGB", (W, H), (40, 27, 20))
for i, (t, sub) in enumerate((("네 번째 소송에 낸 주소", "2015년"), ("수술 동의서 보호자 주소", "2017년"))):
    pg = paper(880, 760, (238, 232, 214), 31 + i); d = ImageDraw.Draw(pg)
    d.text((440, 90), t, font=S(50), fill=INK, anchor="mm"); d.text((440, 160), sub, font=S(40), fill=(110, 100, 92), anchor="mm"); d.line((60, 210, 820, 210), fill=INK, width=3)
    bars(d, 80, 260, 700, 3, 33 + i)
    if i == 0: d.text((440, 480), "행복빌라 가동 302호", font=S(60), fill=INK, anchor="mm")
    else: d.text((440, 480), "행복빌라 가동 302호", font=P(92), fill=BLUE, anchor="mm")
    mark(d, 110, 770, 540, 5 + i); bars(d, 80, 600, 700, 2, 40 + i)
    r = pg.convert("RGBA").rotate((-2, 2)[i], expand=True, resample=Image.BICUBIC); im.paste(r, (40 + i * 930, 30), r)
im.save("images/s11_l22.jpg", quality=93); print("s11_l22")

# ── 시효 계산
im = Image.new("RGB", (W, H), (24, 26, 34)); d = ImageDraw.Draw(im); y = 440
d.text((960, 130), "시효는 언제부터 셀까요?", font=G(76), fill=(255, 255, 255), anchor="mm")
d.line((260, y, 1660, y), fill=(120, 124, 140), width=8)
for x, t, s, c in ((330, "2006년", "의심을 시작한 해", (150, 154, 168)), (1180, "이혼한 날", "혼인이 끝난 날", (255, 214, 60))):
    d.ellipse((x - 24, y - 24, x + 24, y + 24), fill=c); d.text((x, y - 85), t, font=G(64), fill=c, anchor="mm"); d.text((x, y + 75), s, font=G(44), fill=(225, 225, 232), anchor="mm")
d.line((1204, y, 1640, y), fill=(255, 214, 60), width=16); d.polygon([(1680, y), (1630, y - 30), (1630, y + 30)], fill=(255, 214, 60)); d.text((1430, y - 60), "3년", font=G(58), fill=(255, 214, 60), anchor="mm")
d.text((960, 660), "여기서부터 셉니다", font=G(66), fill=(255, 214, 60), anchor="mm")
im.save("images/s12_l4.jpg", quality=93); print("s12_l4")

# ── 통장 이름
im = Image.new("RGB", (1700, 1100), (196, 160, 122)); d = ImageDraw.Draw(im)
d.rounded_rectangle((250, 190, 1450, 930), 36, fill=(62, 110, 96)); d.rounded_rectangle((262, 202, 1438, 918), 30, outline=(210, 226, 214), width=4)
d.text((850, 330), "저  금  통  장", font=S(74), fill=(232, 240, 232), anchor="mm")
d.rounded_rectangle((430, 470, 1270, 720), 16, fill=(246, 244, 234)); d.line((520, 672, 1180, 672), fill=(150, 146, 136), width=3)
d.text((850, 590), "김 영 숙", font=P(170), fill=BLUE, anchor="mm")
finish(im, "s13_l4", (190, 160, 1510, 900), -3, dark=.3)
