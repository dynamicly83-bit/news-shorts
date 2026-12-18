#!/usr/bin/env python3
"""줄파락 골드 롱폼 화면 (1920x1080 PNG). 사용: python3 make_scenes.py <출력폴더>"""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
F = "/usr/share/fonts/opentype/noto/NotoSansCJK-{}.ttc"
def font(w, s): return ImageFont.truetype(F.format(w), s, index=1)
W, H = 1920, 1080
GOLD, GREEN, RED, WHITE, GREY, BLUE = (255, 200, 70), (110, 225, 120), (255, 95, 85), (255, 255, 255), (165, 172, 188), (110, 180, 255)
IMGD = [os.path.join(HERE, "..", d, "img") for d in ("game-wow-forever-patch-1217", "game-wow-forever-classtier-short")]
def ill(n):
    for d in IMGD:
        p = os.path.join(d, f"class_{n}.png")
        if os.path.exists(p): return Image.open(p).convert("RGBA")
ILL = {k: ill(n) for k, n in (("pal", "paladin"), ("hun", "hunter"), ("war", "warrior"), ("rog", "rogue"))}

def bg(c=(200, 150, 60)):
    im = Image.new("RGB", (W, H), (12, 12, 18))
    g = Image.new("RGB", (W, H), tuple(int(v * 0.32) for v in c))
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).ellipse((-400, -500, 1500, 1500), fill=255)
    im.paste(g, (0, 0), m.filter(ImageFilter.GaussianBlur(240))); return im.convert("RGBA")
def T(d, xy, s, f, fill=WHITE, anchor="mm", sw=2): d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=(0, 0, 0))
def save(im, n): im.convert("RGB").save(os.path.join(OUT, n + ".png"))
def put(im, k, h, cx, bottom):
    il = ILL[k]; s = h / il.height; il = il.resize((int(il.width * s), h), Image.LANCZOS); im.alpha_composite(il, (int(cx - il.width / 2), bottom - h))
def panel(im, box, c=GOLD):
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).rounded_rectangle(box, radius=34, fill=(10, 12, 22, 215), outline=c + (140,), width=3); im.alpha_composite(lay)
def src(d, s): T(d, (1840, 900), s, font("Regular", 28), fill=GREY, anchor="rm", sw=0)

def card(n, title, lines=(), big=None, bigcol=GOLD, sub=None, c=GOLD, source=None):
    im = bg(c); panel(im, (200, 150, 1720, 880), c); d = ImageDraw.Draw(im)
    T(d, (960, 240), title, font("Black", 70))
    if sub: T(d, (960, 320), sub, font("Bold", 38), fill=c)
    y = 400
    if big: T(d, (960, 520), big, font("Black", 170), fill=bigcol); y = 700
    for l in lines:
        if isinstance(l, tuple): T(d, (380, y), l[0], font("Bold", 48), anchor="lm"); T(d, (1540, y), l[1], font("Black", 56), fill=l[2] if len(l) > 2 else GREEN, anchor="rm")
        else: T(d, (960, y), l, font("Bold", 48))
        y += 92
    if source: src(d, source)
    save(im, n)

def person(n, k, head, num, unit="골드/시간", sub=None, source=None, numcol=GREEN):
    im = bg(); put(im, k, 900, 470, 1080); panel(im, (900, 200, 1840, 860)); d = ImageDraw.Draw(im)
    T(d, (1370, 300), head, font("Black", 56))
    if sub: T(d, (1370, 380), sub, font("Bold", 38), fill=GOLD)
    T(d, (1370, 580), num, font("Black", 150), fill=numcol); T(d, (1370, 720), unit, font("Bold", 44), fill=GREY)
    if source: src(d, source)
    save(im, n)

def bars(n, title, rows, mx, sub=None, hi=None, source=None):
    """rows: (라벨, 최소, 최대, 색) — 범위 막대"""
    im = bg(); d = ImageDraw.Draw(im); T(d, (960, 110), title, font("Black", 62))
    if sub: T(d, (960, 180), sub, font("Bold", 34), fill=GOLD)
    x0, x1 = 640, 1650; step = min(110, int(600 / max(1, len(rows)))); top = 260 + max(0, (560 - step * len(rows)) // 2)
    for i, (lab, a, b, col) in enumerate(rows):
        y = top + i * step; hl = hi is not None and i in hi
        T(d, (600, y + 28), lab, font("Black" if hl else "Bold", 40), fill=GOLD if hl else WHITE, anchor="rm")
        xa, xb = x0 + (x1 - x0) * a / mx, x0 + (x1 - x0) * b / mx
        d.rounded_rectangle((x0, y + 8, xb, y + 48), radius=20, fill=tuple(int(v * 0.45) for v in col))
        d.rounded_rectangle((xa, y + 8, xb, y + 48), radius=20, fill=col)
        T(d, (xb + 20, y + 28), f"{a}~{b}" if a != b else f"{b}", font("Black", 38), fill=WHITE, anchor="lm")
    if source: src(d, source)
    save(im, n)

# 0. 훅
for k, nums in enumerate(([50], [50, 85], [50, 85, 100])):
    im = bg(); d = ImageDraw.Draw(im); T(d, (960, 230), "시간당 골드?", font("Black", 72))
    for j, v in enumerate(nums): T(d, (520 + j * 440, 560), f"{v}", font("Black", 210 + j * 30), fill=[GREY, GOLD, GREEN][j])
    T(d, (960, 820), "요즘 핫한 줄파락", font("Bold", 52), fill=GOLD); save(im, f"h_{k}")
card("toc", "줄파락 골드벌이, 진짜일까?", ["① 왜 핫한가   ② 해외 유튜버 기록   ③ 같은 조건 비교", "④ 반전: 조각값   ⑤ 누구나 가능한 방법끼리 비교"], sub="해외 유튜버 실측 + 오늘 경매장 시세")
# 1. 왜 핫한가
card("r_time", "한 바퀴 약 10분", ["보스 5마리만 · 잡몹은 건너뛰기", "수익: 보스의 파란 장비 + 금화"], big="10:00", bigcol=WHITE)
im = bg(); d = ImageDraw.Draw(im); T(d, (960, 150), "대부분의 직업이 가능", font("Black", 70))
for i, k in enumerate(("pal", "hun", "war", "rog")): put(im, k, 620, 330 + i * 420, 980)
T(d, (960, 1030), "특별한 장비·비싼 소모품 없이", font("Bold", 40), fill=GOLD); save(im, "r_classes")
# 2. 기록
card("rec_intro", "해외 유튜버 실측 기록", ["시간당 골드 · 측정일 · 분해(마법부여) 여부"], big="📊" if False else "실측", bigcol=GOLD)
person("rec_canes", "pal", "보호 성기사", "56", sub="10분 12골드 → 1시간", source="CaptnCanes · 2026.12.12 · 분해 없음")
person("rec_nicko", "pal", "성기사", "52", sub="한 바퀴 10.5골드 × 5", source="_nicko · 2026.12.13 · 분해 없음")
person("rec_karnage", "pal", "보호 성기사 (최고)", "90", sub="무편집 한 시간", source="KarnageInAzeroth · 2026.12.15 · 분해 없음")
person("rec_shin1", "hun", "야수 사냥꾼", "70~80", sub="상점 판매만", source="Shinrays · 2026.12.12 · 분해 없음")
im = bg(); put(im, "war", 760, 330, 1000); put(im, "rog", 760, 800, 1000); panel(im, (1150, 220, 1840, 860)); d = ImageDraw.Draw(im)
T(d, (1495, 300), "분해해서 팔면", font("Black", 54)); T(d, (1495, 450), "전사 85", font("Black", 96), fill=GREEN); T(d, (1495, 600), "도적 약 100", font("Black", 88), fill=GREEN)
T(d, (1495, 730), "골드/시간", font("Bold", 40), fill=GREY); src(d, "ATD · 12.07 (8시간 평균) / Atixus · 12.03"); save(im, "rec_de")
bars("rec_sum", "정리: 줄파락 시간당 골드", [("분해 없음", 50, 80, BLUE), ("분해 (12월 초 시세)", 85, 100, GREEN)], 110, sub="해외 유튜버 실측 범위")
# 3. 같은 조건
card("same_split", "조건이 다릅니다", [("분해 O", "전사·도적·사냥꾼(일부)", GOLD), ("분해 X", "성기사·사냥꾼(일부)", BLUE)])
bars("same_shin", "같은 사냥꾼, 분해만 다르게", [("상점 판매만", 70, 80, BLUE), ("분해해서 판매", 95, 95, GREEN)], 110, sub="Shinrays · 12.12 / 12.16", hi=[1])
card("same_diff", "차이를 만든 건 직업이 아니라", [], big="분해 +15~25", bigcol=GOLD, sub="시간당 골드")
bars("same_class", "분해 없는 조건끼리", [("성기사", 52, 56, BLUE), ("사냥꾼", 70, 80, GREEN)], 100, sub="같은 조건에선 사냥꾼이 조금 앞섬")
# 4. 조각값
card("sh_conv", "분해하면 나오는 것", ["보스의 파란 장비  →  큰 찬란한 조각", "분해 수익 = 조각 값"], big="→ 조각", bigcol=BLUE)
def price(n, upto):
    pts = [("12월 초\n북미", 2.25, "2골드+"), ("12월 중순", 0.9, "1골드 아래"), ("오늘 북미", 0.97, "97실버"), ("오늘 한국 호드", 0.81, "81실버")][:upto]
    im = bg((80, 140, 255)); d = ImageDraw.Draw(im); T(d, (960, 110), "큰 찬란한 조각 값", font("Black", 64))
    x0, y0, y1 = 300, 880, 260; mx = 2.5
    d.line((x0, y0, 1700, y0), fill=GREY, width=3)
    prev = None
    for i, (lab, v, txt) in enumerate(pts):
        x = x0 + 150 + i * 360; y = y0 - (y0 - y1) * v / mx
        if prev and i < 3: d.line((prev[0], prev[1], x, y), fill=RED, width=8)
        d.ellipse((x - 16, y - 16, x + 16, y + 16), fill=RED if i else GOLD)
        T(d, (x, y - 60), txt, font("Black", 48), fill=GOLD if i == 0 else WHITE)
        T(d, (x, y0 + 50), lab.replace("\n", " "), font("Bold", 32), fill=GREY); prev = (x, y)
    T(d, (960, 175), "12월 초: 영상 댓글 시청자 증언 · 12월 중순: 유튜버 언급 · 오늘: 경매장 API 12.18 08:13", font("Regular", 28), fill=GREY, sw=0); save(im, n)
for k in range(1, 5): price(f"sh_p{k}", k)
card("sh_drop", "북미, 열흘 만에", [], big="-55%", bigcol=RED, sub="2골드 이상 → 97실버", source="줄파락의 인기가 줄파락의 수익을 깎는 중")
bars("sh_adj", "지금 조각값으로 다시 계산하면 (추정)", [("분해 (12월 초)", 85, 100, (120, 120, 130)), ("분해 (지금, 추정)", 65, 85, GREEN), ("분해 없음", 50, 80, BLUE)], 110, hi=[1])
# 5. 누구나 가능한 방법 비교 (차례로 쌓기)
R = [("토륨 채광 (동부 역병지대)", 79, 79, (200, 170, 120)), ("곰팡이 계곡 사냥+채광", 66, 86, (200, 170, 120)),
     ("줄마샤르 트롤", 50, 94, (170, 130, 220)), ("꿈풀·그롬의 피 (추정)", 53, 56, (120, 200, 120)),
     ("스콜폭 사냥", 43, 65, (170, 130, 220)), ("물 정령 사냥", 25, 60, (170, 130, 220))]
ZF = [("줄파락 분해 (지금, 추정)", 65, 85, GOLD), ("줄파락 분해 없음", 50, 80, GOLD)]
SRC5 = "vi.ki 12.10 · wowbis 11.28~12.13 · conquestcapped · 한국 시세 재계산 12.16 (추정)"
bars("cmp_0", "누구나 가능한 골드벌이", [], 100, sub="시간당 골드 · 직업 제한 없음", source=SRC5)
for k, upto in ((1, 1), (2, 2), (3, 3), (4, 4), (5, 6)):
    bars(f"cmp_{k}", "누구나 가능한 골드벌이", R[:upto], 100, sub="시간당 골드 · 직업 제한 없음", source=SRC5)
bars("cmp_6", "누구나 가능한 골드벌이", ZF + R, 100, sub="시간당 골드 · 직업 제한 없음", hi=[0, 1], source=SRC5)
# 6. 결론
bars("end_top", "최상위권", ZF[:1] + R[:2], 100, hi=[0, 1])
card("end_mine", "채광", ["광맥을 다른 사람과 나눠 캠", "사람이 몰리면 수익 절반"], big="경쟁 ↑", bigcol=RED)
card("end_zf", "줄파락", ["던전 안이라 경쟁자 없음", "대신 분해 수익은 조각 시세에 달림"], big="경쟁 0", bigcol=GREEN)
card("end_verdict", "결론", ["누구나 가능 · 최상위권 · 경쟁 없음"], big="소문은 진짜", bigcol=GOLD)
card("end_tip", "분해할까 말까?", ["조각값은 아직 떨어지는 중", "그날 경매장 시세를 보고 결정"], big="시세 확인", bigcol=BLUE)
card("end_q", "여러분만의 골드벌이 방법은?", ["댓글로 알려 주세요"], big="💬" if False else "?", bigcol=GOLD)
card("end_sub", "구독하고", ["더 다양한 게임 소식 만나 보세요"], big="와우 포에버", bigcol=GOLD)
print("ok", len(os.listdir(OUT)))
