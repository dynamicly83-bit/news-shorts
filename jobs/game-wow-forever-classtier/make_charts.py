#!/usr/bin/env python3
"""직업 티어 롱폼 그래프: charts/<키>.png 또는 charts/<키>.mp4 (막대가 자라는 1.2초 애니메이션, 마지막 화면 유지)"""
import os, subprocess, math, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "charts")
os.makedirs(OUT, exist_ok=True)
W, H = 1920, 1080
FNT = "/usr/share/fonts/opentype/noto/NotoSansCJK-{}.ttc"
def F(w, s): return ImageFont.truetype(FNT.format(w), s, index=1)
BG1, BG2 = (11, 20, 38), (22, 30, 58)
GOLD = (255, 205, 70); RED = (255, 90, 80); MUTE = (150, 165, 190); WHITE = (240, 244, 250)
CC = {"전사": (198, 155, 109), "도적": (255, 244, 104), "사냥꾼": (170, 211, 114), "마법사": (63, 199, 235),
      "흑마법사": (135, 136, 238), "성기사": (244, 140, 186), "주술사": (40, 130, 235), "드루이드": (255, 124, 10), "사제": (235, 235, 235)}
SRC_R = "자료: Raider.IO 커뮤니티 집계 · 2026년 11월"
SRC_L = "자료: Warcraft Logs 커뮤니티 집계 · 2026년 11월 28일"
SRC_T = "자료: Warcraft Logs 상위 100명 기록(12월 9~14일) 커뮤니티 분석"
SRC_U = "자료: 블리자드 포럼 한 유저의 분석(Warcraft Logs, 12월 10일)"
ONLY = set(sys.argv[1:])

def ease(p): return 1 - (1 - p) ** 3

def base(title, sub=None, src=None):
    im = Image.new("RGB", (W, H), BG1); d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H; d.line([(0, y), (W, y)], fill=tuple(int(BG1[i] + (BG2[i] - BG1[i]) * t) for i in range(3)))
    for x in range(0, W, 96): d.line([(x, 0), (x, H)], fill=(255, 255, 255, 0) if False else (30, 40, 70))
    for y in range(0, H, 96): d.line([(0, y), (W, y)], fill=(30, 40, 70))
    d.text((110, 92), title, font=F("Black", 62), fill=WHITE, anchor="ls")
    if sub: d.text((112, 140), sub, font=F("Bold", 30), fill=MUTE, anchor="ls")
    if src: d.text((W - 60, 870), src, font=F("Regular", 24), fill=(150, 160, 185), anchor="rs")
    return im, d

def save(name, frames):
    if len(frames) == 1:
        frames[0].save(os.path.join(OUT, name + ".png")); return
    tmp = os.path.join(OUT, "_f"); os.makedirs(tmp, exist_ok=True)
    for i, f in enumerate(frames): f.save(os.path.join(tmp, f"{i:03d}.jpg"), quality=92)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", "30", "-i", os.path.join(tmp, "%03d.jpg"),
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", os.path.join(OUT, name + ".mp4")], check=True)
    for f in os.listdir(tmp): os.remove(os.path.join(tmp, f))

def anim(name, draw, n=36):
    if ONLY and name not in ONLY: return
    save(name, [draw(ease(i / (n - 1))) for i in range(n)] + [draw(1.0)] * 12)

def still(name, draw):
    if ONLY and name not in ONLY: return
    save(name, [draw(1.0)])

def hbars(d, rows, x0, y0, bw, bh, gap, vmax, p, label_w=300, fmt="{:.1f}%", hi=None, fs=40):
    """rows: [(라벨, 값, 색, 꼬리표)]"""
    for i, (lab, v, col, tag) in enumerate(rows):
        y = y0 + i * (bh + gap)
        dim = hi is not None and lab not in hi
        c = tuple(int(x * 0.35 + 20) for x in col) if dim else col
        d.text((x0 + label_w - 20, y + bh / 2), lab, font=F("Bold", fs), fill=MUTE if dim else WHITE, anchor="rm")
        L = max(4, bw * v / vmax * p)
        d.rounded_rectangle((x0 + label_w, y, x0 + label_w + L, y + bh), radius=8, fill=c)
        txt = fmt.format(v * p if isinstance(v, float) else int(v * p)) + (tag or "")
        d.text((x0 + label_w + L + 18, y + bh / 2), txt, font=F("Black", fs), fill=MUTE if dim else WHITE, anchor="lm")

# ---------- 오프닝 ----------
for k, (q, t1, t2) in enumerate([("질문 1", "가장 많이 키우는 직업,", "레이드에서는 몇 등?"),
                                 ("질문 2", "100명 중 4명만 고르던 특성,", "레이드에서 무슨 일이?"),
                                 ("질문 3", "60레벨 인구 최하위 직업,", "레이드 기록에서는 어디에?")]):
    def dq(p, q=q, t1=t1, t2=t2):
        im, d = base("", None)
        d.rounded_rectangle((760, 250, 1160, 340), radius=45, fill=GOLD)
        d.text((960, 295), q, font=F("Black", 52), fill=(20, 20, 30), anchor="mm")
        d.text((960, 470), t1, font=F("Bold", 70), fill=WHITE, anchor="mm")
        d.text((960, 590), t2, font=F("Black", 96), fill=GOLD, anchor="mm")
        d.text((960, 760), "?", font=F("Black", 120), fill=(60, 75, 110), anchor="mm")
        return im
    still(f"q{k + 1}", dq)

def dcount(p):
    im, d = base("")
    n = int(7_000_000 * p)
    d.text((960, 470), f"{n:,}" + ("+" if p > 0.99 else ""), font=F("Black", 190), fill=GOLD, anchor="mm")
    d.text((960, 650), "10레벨 이상 캐릭터 수", font=F("Bold", 56), fill=WHITE, anchor="mm")
    d.text((W - 60, 870), SRC_R, font=F("Regular", 24), fill=(150, 160, 185), anchor="rs")
    return im
anim("count7m", dcount, 45)

POP = [("사냥꾼", 15.1), ("성기사", 13.5), ("드루이드", 12.1), ("전사", 11.3), ("마법사", 10.8), ("주술사", 9.8), ("흑마법사", 9.6), ("사제", 9.5), ("도적", 8.4)]
for nm, hi in [("pop_all", None), ("pop_all_rogue", {"도적"}), ("pop_all_hunter", {"사냥꾼"})]:
    def dp(p, hi=hi):
        im, d = base("직업 인기 순위", "10레벨 이상 전체 캐릭터 기준", SRC_R)
        hbars(d, [(c, v, CC[c], " 꼴찌" if c == "도적" else (" 1위" if c == "사냥꾼" else "")) for c, v in POP], 120, 190, 1100, 54, 18, 16, p, hi=hi)
        return im
    (anim if nm == "pop_all" else still)(nm, dp)

def dund(p):
    im, d = base("성기사 2명 중 1명은 언데드", "가장 많은 종족·직업 조합: 언데드 성기사", SRC_R)
    cx, cy, r = 960, 520, 260
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(60, 70, 100))
    d.pieslice((cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * 0.51 * p, fill=CC["성기사"])
    d.ellipse((cx - 150, cy - 150, cx + 150, cy + 150), fill=BG1)
    d.text((cx, cy - 10), f"{int(51 * p)}%", font=F("Black", 110), fill=WHITE, anchor="mm")
    d.text((cx, cy + 80), "언데드", font=F("Bold", 44), fill=CC["성기사"], anchor="mm")
    return im
anim("undead51", dund, 36)

def drare(p):
    im, d = base("1%도 안 되는 희귀 조합", "길에서 만나면 사진부터", "자료: Raider.IO 집계(ConquestCapped 정리)")
    for i, (a, c) in enumerate([("트롤 도적", "도적"), ("노움 전사", "전사")]):
        x = 560 + i * 800
        d.rounded_rectangle((x - 330, 300, x + 330, 720), radius=30, outline=CC[c], width=6, fill=(20, 28, 52))
        d.text((x, 440), a, font=F("Black", 84), fill=CC[c], anchor="mm")
        d.text((x, 590), "1% 미만", font=F("Black", 72), fill=WHITE, anchor="mm")
    return im
still("rare", drare)

def ddots(p):
    im, d = base("만렙은 몇 명?", "60레벨 약 19만 5천 개 ÷ 전체 700만 개 이상", "자료: Raider.IO 집계 · 계산은 추정")
    for i in range(100):
        x = 560 + (i % 20) * 42; y = 230 + (i // 20) * 90
        gold = i >= 97
        d.ellipse((x, y, x + 32, y + 32), fill=GOLD if gold and p > 0.5 else (70, 82, 115))
    d.text((960, 760), "100명 중 3명이 채 안 됨 (추정)", font=F("Black", 64), fill=GOLD, anchor="mm")
    return im
anim("dots60", ddots, 30)

P60 = [("성기사", 14.5, " (추정)"), ("전사", 13.3, ""), ("드루이드", 13.3, ""), ("도적", 9.8, ""), ("사냥꾼", 9.6, ""), ("마법사", 9.5, ""), ("흑마법사", 7.3, " 최저")]
def d60(p):
    im, d = base("60레벨 직업 비율", "주술사·사제는 공개 수치 없음", SRC_L)
    hbars(d, [(c, v, CC[c], t) for c, v, t in P60], 120, 210, 1050, 60, 22, 16, p)
    return im
anim("pop60", d60)

def dflip(p):
    im, d = base("시작한 사람 vs 끝까지 간 사람", "전체 캐릭터 비율 → 60레벨 비율", "자료: Raider.IO · Warcraft Logs (집계처가 달라 단순 비교 주의)")
    xa, xb = 620, 1300; ya = lambda v: 820 - (v - 6) * 58
    d.text((xa, 210), "전체", font=F("Black", 44), fill=MUTE, anchor="mm"); d.text((xb, 210), "60레벨", font=F("Black", 44), fill=MUTE, anchor="mm")
    for c, a, b in [("사냥꾼", 15.1, 9.6), ("성기사", 13.5, 14.5), ("도적", 8.4, 9.8), ("흑마법사", 9.6, 7.3)]:
        y1, y2 = ya(a), ya(b); xe = xa + (xb - xa) * p; ye = y1 + (y2 - y1) * p
        d.line((xa, y1, xe, ye), fill=CC[c], width=8)
        d.ellipse((xa - 14, y1 - 14, xa + 14, y1 + 14), fill=CC[c]); d.ellipse((xe - 14, ye - 14, xe + 14, ye + 14), fill=CC[c])
        d.text((xa - 30, y1), f"{c} {a}%", font=F("Bold", 34), fill=CC[c], anchor="rm")
        off = {"사냥꾼": 22, "도적": -22}.get(c, 0)
        if p > 0.95: d.text((xb + 30, y2 + off), f"{c} {b}%" + (" (추정)" if c == "성기사" else ""), font=F("Bold", 34), fill=CC[c], anchor="lm")
    return im
anim("flip", dflip, 40)

# ---------- 직업별 ----------
TIER = [("잠행 도적", 100, "도적"), ("고양 주술사", 90, "주술사"), ("분노 전사", 89, "전사"), ("고통 흑마법사", 89, "흑마법사"), ("암살 도적", 88, "도적"),
        ("징벌 성기사", 85, "성기사"), ("전투 도적", 84, "도적"), ("야성 드루이드", 82, "드루이드"), ("사격 사냥꾼", 82, "사냥꾼"), ("비전 마법사", 81, "마법사"),
        ("암흑 사제", 79, "사제"), ("정기 주술사", 77, "주술사"), ("조화 드루이드", 77, "드루이드"), ("야수 사냥꾼", 76, "사냥꾼"), ("생존 사냥꾼", 75, "사냥꾼"),
        ("악마 흑마법사", 75, "흑마법사"), ("화염 마법사", 72, "마법사"), ("냉기 마법사", 60, "마법사"), ("파괴 흑마법사", 58, "흑마법사"), ("무기 전사", 57, "전사")]
RANK = {n: i + 1 for i, (n, _, _) in enumerate(TIER)}; PCT = {n: v for n, v, _ in TIER}
def grade(v): return "S" if v >= 90 else "A" if v >= 78 else "B" if v >= 65 else "C"
GC = {"S": (255, 90, 80), "A": (255, 170, 60), "B": (90, 200, 120), "C": (110, 150, 220)}

CLS = {
 "성기사": ([("방어", 46.9), ("징벌", 33.0), ("신성", 20.1)], ["징벌 성기사"], "전체 캐릭터에선 징벌 63.9%"),
 "드루이드": ([("회복", 38.0), ("수호", 28.6), ("야성", 21.0), ("조화", 12.0)], ["야성 드루이드", "조화 드루이드"], "전체 캐릭터에선 야성 70.3%"),
 "전사": ([("방어", 61.6), ("분노", 34.1), ("무기", 4.2)], ["분노 전사", "무기 전사"], "전체 캐릭터에선 무기 25%"),
 "마법사": ([("냉기", 53.4), ("화염", 26.3), ("비전", 20.3)], ["비전 마법사", "화염 마법사", "냉기 마법사"], "많이 고를수록 성적은 낮다"),
 "주술사": ([("고양", 55.7), ("복원", 36.1), ("정기", 8.2)], ["고양 주술사", "정기 주술사"], "인기와 성적이 일치"),
 "사제": ([("신성", 51.0), ("암흑", 27.7), ("수양", 21.3)], ["암흑 사제"], "딜러 특성은 암흑 하나"),
 "사냥꾼": ([("사격", 62.6), ("야수", 23.8), ("생존", 13.6)], ["사격 사냥꾼", "야수 사냥꾼", "생존 사냥꾼"], "전체 캐릭터에선 야수 74%"),
 "흑마법사": ([("고통", 60.8), ("악마", 31.3), ("파괴", 7.9)], ["고통 흑마법사", "악마 흑마법사", "파괴 흑마법사"], "사실상 고통 한 길"),
 "도적": ([("전투", 80.5), ("암살", 15.1), ("잠행", 4.4)], ["잠행 도적", "암살 도적", "전투 도적"], "100명 중 4명이 고른 잠행"),
}
for c, (specs, raid, note) in CLS.items():
    def dc(p, c=c, specs=specs, raid=raid, note=note):
        im, d = base(c, note, "자료: 60레벨 특성 Warcraft Logs(11/28) · 레이드 성적 상위 100명 분석(12/9~14)")
        col = CC[c]
        d.rounded_rectangle((60, 170, 60 + 16, 240), radius=8, fill=col)
        d.text((110, 230), "60레벨 특성 비율", font=F("Black", 44), fill=col, anchor="ls")
        hbars(d, [(s, v, col, "") for s, v in specs], 70, 280, 520, 62, 26, 100, p, label_w=150, fs=40)
        d.line((1010, 200, 1010, 820), fill=(60, 72, 105), width=3)
        d.text((1070, 230), "레이드 딜 성적 (20개 특성 중)", font=F("Black", 44), fill=col, anchor="ls")
        for i, s in enumerate(raid):
            y = 300 + i * 150; v = PCT[s]; g = grade(v)
            d.rounded_rectangle((1070, y, 1850, y + 120), radius=20, fill=(22, 32, 60))
            d.rounded_rectangle((1090, y + 18, 1174, y + 102), radius=16, fill=GC[g])
            d.text((1132, y + 60), g, font=F("Black", 58), fill=(15, 15, 25), anchor="mm")
            d.text((1200, y + 60), s, font=F("Black", 44), fill=WHITE, anchor="lm")
            d.text((1830, y + 60), f"{RANK[s]}위 · {int(v * p)}%", font=F("Black", 44), fill=GOLD, anchor="rm")
        return im
    anim("cls_" + c, dc, 30)

TOP = [("잠행 도적", 412, "도적"), ("고양 주술사", 205, "주술사"), ("분노 전사", 121, "전사"), ("고통 흑마법사", 117, "흑마법사"), ("징벌 성기사", 110, "성기사"),
       ("암살 도적", 67, "도적"), ("사냥꾼 3특성 합계", 57, "사냥꾼"), ("비전 마법사", 55, "마법사"), ("암흑 사제", 37, "사제"), ("야성 드루이드", 33, "드루이드")]
for nm, hi in [("top1300", None), ("top1300_hunter", {"사냥꾼 3특성 합계"}), ("top1300_lock", {"고통 흑마법사"}), ("top1300_rogue", {"잠행 도적", "고양 주술사"})]:
    def dt(p, hi=hi):
        im, d = base("하이잘 상위 100위 1,300자리", "보스 13마리 × 상위 100명, 특성별 자리 수", SRC_U)
        hbars(d, [(a, v, CC[c], f"자리 ({v / 13:.1f}%)" if False else f"자리 · {v / 1300 * 100:.1f}%") for a, v, c in TOP], 80, 180, 980, 50, 16, 412, p, label_w=420, fmt="{}", hi=hi, fs=36)
        return im
    (anim if nm == "top1300" else still)(nm, dt)

def dhemo(p):
    im, d = base("12월 7일 직업 조정", "잠행 도적 핵심 기술 · 과다출혈", "자료: 공략 사이트 패치 정리(ConquestCapped)")
    d.rounded_rectangle((300, 250, 900, 620), radius=30, fill=(22, 32, 60), outline=CC["도적"], width=5)
    d.text((600, 330), "무기 피해", font=F("Bold", 48), fill=MUTE, anchor="mm")
    d.text((600, 470), f"{int(145 * p)}%", font=F("Black", 150), fill=CC["도적"], anchor="mm")
    d.rounded_rectangle((1020, 250, 1620, 620), radius=30, fill=(22, 32, 60), outline=RED, width=5)
    d.text((1320, 330), "단검을 들면", font=F("Bold", 48), fill=MUTE, anchor="mm")
    d.text((1320, 470), f"{int(210 * p)}%", font=F("Black", 150), fill=RED, anchor="mm")
    d.text((960, 740), "12월 7일 조정  →  이틀 뒤 12월 9일 하이잘 개방", font=F("Black", 50), fill=WHITE, anchor="mm")
    return im
anim("hemo", dhemo, 36)

def dlogs(p):
    im, d = base("하이잘에 쌓인 기록 60만 건 이상", "가장 많이 기록된 딜러 특성", "자료: Warcraft Logs (Icy Veins 12월 15일 정리)")
    for i, (s, c, t) in enumerate([("고통 흑마법사", "흑마법사", "1위"), ("분노 전사", "전사", "2위 · 차이 약 200건")]):
        y = 330 + i * 190
        d.text((520, y + 50), s, font=F("Black", 54), fill=WHITE, anchor="rm")
        L = 900 * p * (1 if i == 0 else 0.997)
        d.rounded_rectangle((560, y, 560 + L, y + 100), radius=12, fill=CC[c])
        d.text((560 + L + 20, y + 50), t, font=F("Black", 44), fill=GOLD if i == 0 else WHITE, anchor="lm")
    d.text((960, 800), "60레벨 인구 최저 직업의 특성이 기록 수 1위", font=F("Black", 50), fill=CC["흑마법사"], anchor="mm")
    return im
anim("logs", dlogs, 36)

def dmethod(p):
    im, d = base("데이터 티어 계산법", "오닉시아 · 하이잘 정상 · 배로우 딥스 / 12월 9~14일", SRC_T)
    steps = ["보스마다 특성별\n상위 100명 기록", "그 중간값을\n1위 특성과 비교", "모든 보스의\n비율을 평균"]
    for i, s in enumerate(steps):
        x = 360 + i * 600
        d.rounded_rectangle((x - 250, 300, x + 250, 680), radius=30, fill=(22, 32, 60), outline=GOLD, width=4)
        d.ellipse((x - 50, 250, x + 50, 350), fill=GOLD); d.text((x, 300), str(i + 1), font=F("Black", 60), fill=(20, 20, 30), anchor="mm")
        d.multiline_text((x, 500), s, font=F("Black", 50), fill=WHITE, anchor="mm", align="center", spacing=18)
        if i < 2: d.text((x + 300, 490), "→", font=F("Black", 80), fill=GOLD, anchor="mm")
    d.text((960, 790), "S 90% 이상 · A 78% 이상 · B 65% 이상 · C 50% 이상", font=F("Black", 44), fill=MUTE, anchor="mm")
    return im
still("method", dmethod)

def tierboard(stage):
    def dtb(p):
        im, d = base("데이터로 본 포에버 딜러 티어", "1위 특성 대비 비율 · 상위 100명 기준", SRC_T)
        rows = [("S", [t for t in TIER if t[1] >= 90]), ("A", [t for t in TIER if 78 <= t[1] < 90]),
                ("B", [t for t in TIER if 65 <= t[1] < 78]), ("C", [t for t in TIER if t[1] < 65])]
        y = 175
        for gi, (g, items) in enumerate(rows):
            nrow = math.ceil(len(items) / 5); hh = nrow * 92 + 20
            d.rounded_rectangle((70, y, 200, y + hh), radius=16, fill=GC[g])
            d.text((135, y + hh / 2), g, font=F("Black", 80), fill=(15, 15, 25), anchor="mm")
            d.rounded_rectangle((215, y, 1850, y + hh), radius=16, fill=(20, 28, 52))
            if gi < stage:
                for k, (n, v, c) in enumerate(items):
                    x = 235 + (k % 5) * 322; yy = y + 14 + (k // 5) * 92
                    d.rounded_rectangle((x, yy, x + 306, yy + 78), radius=14, fill=tuple(int(q * 0.25) for q in CC[c]), outline=CC[c], width=3)
                    d.text((x + 16, yy + 39), n, font=F("Black", 34), fill=CC[c], anchor="lm")
                    d.text((x + 292, yy + 39), f"{v}%", font=F("Bold", 30), fill=WHITE, anchor="rm")
            y += hh + 16
        return im
    return dtb
for s in range(1, 5): still(f"tier{s}", tierboard(s))

def dtank(p):
    im, d = base("탱커 · 힐러", "탱커는 탱킹 중 피해량, 힐러는 초당 치유량 (상위 100명 기준)", SRC_T)
    d.text((110, 250), "탱커 (탱킹 중 피해량)", font=F("Black", 44), fill=GOLD, anchor="ls")
    hbars(d, [("수호 드루이드", 468, CC["드루이드"], ""), ("방어 전사", 412, CC["전사"], ""), ("방어 성기사", 398, CC["성기사"], "")], 60, 280, 500, 52, 18, 470, p, label_w=330, fmt="약 {}", fs=36)
    d.text((1010, 250), "힐러 (초당 치유량)", font=F("Black", 44), fill=GOLD, anchor="ls")
    hbars(d, [("회복 드루이드", 920, CC["드루이드"], ""), ("신성 사제", 837, CC["사제"], ""), ("복원 주술사", 570, CC["주술사"], "")], 960, 280, 480, 52, 18, 920, p, label_w=300, fmt="약 {}", fs=36)
    d.text((960, 650), "둘 다 드루이드가 1위", font=F("Black", 60), fill=CC["드루이드"], anchor="mm")
    return im
anim("tankheal", dtank, 36)

def dcav(p):
    im, d = base("이 표를 볼 때 주의할 점")
    for i, t in enumerate(["특성별 상위 100명만 본 기록", "장비·버프는 보정하지 않음", "탱커는 생존력 아닌 피해량으로 비교", "치유량은 들어오는 피해에 따라 달라짐"]):
        y = 260 + i * 130
        d.ellipse((330, y - 20, 370, y + 20), fill=GOLD); d.text((410, y), t, font=F("Black", 56), fill=WHITE, anchor="lm")
    d.text((960, 800), "참고용 지도이지, 판결문은 아닙니다", font=F("Black", 50), fill=GOLD, anchor="mm")
    return im
still("caveat", dcav)

def dpred(p):
    im, d = base("출시 전 예측 vs 실제 기록", "9~11월 사전 티어 리스트의 최상위 / 실제 데이터 S 등급", "자료: 각 사이트 사전 티어 리스트 · 실제는 Warcraft Logs 분석")
    cards = [("사전 리스트 A", ["분노 전사", "전투 도적", "화염 마법사"]), ("사전 리스트 B", ["화염 마법사", "생존 사냥꾼", "악마 흑마법사"]),
             ("사전 리스트 C", ["비전 마법사", "고통 흑마법사"]), ("여러 리스트 종합", ["생존 사냥꾼"])]
    for i, (t, items) in enumerate(cards):
        x = 110 + i * 330
        d.rounded_rectangle((x, 200, x + 300, 640), radius=22, fill=(22, 32, 60))
        d.text((x + 150, 245), t, font=F("Black", 32), fill=MUTE, anchor="mm")
        for k, s in enumerate(items):
            c = s.split()[-1]
            d.text((x + 150, 330 + k * 80), s, font=F("Black", 36), fill=CC[c], anchor="mm")
    d.rounded_rectangle((1460, 200, 1840, 640), radius=22, fill=(60, 20, 26), outline=RED, width=5)
    d.text((1650, 245), "실제 S 등급", font=F("Black", 36), fill=RED, anchor="mm")
    d.text((1650, 360), "잠행 도적", font=F("Black", 46), fill=CC["도적"], anchor="mm")
    d.text((1650, 450), "고양 주술사", font=F("Black", 46), fill=CC["주술사"], anchor="mm")
    d.text((960, 760), "사냥꾼·시전자가 위에 있던 예측, 현실은 근접 딜러", font=F("Black", 46), fill=WHITE, anchor="mm")
    return im
still("predict", dpred)

def dsim(p):
    im, d = base("시뮬레이션 vs 실제 기록", "1위 특성 대비 비율", "자료: 60레벨 시뮬레이션(12/10) · Warcraft Logs 분석(12/9~14)")
    xa, xb = 640, 1280; yv = lambda v: 840 - (v - 55) * 11.5
    d.text((xa, 205), "시뮬레이션", font=F("Black", 44), fill=MUTE, anchor="mm"); d.text((xb, 205), "실제 기록", font=F("Black", 44), fill=MUTE, anchor="mm")
    for s, a, b, c in [("잠행 도적", 100, 100, "도적"), ("생존 사냥꾼", 97, 75, "사냥꾼"), ("조화 드루이드", 71, 77, "드루이드"), ("정기 주술사", 70, 77, "주술사")]:
        y1, y2 = yv(a), yv(b); xe = xa + (xb - xa) * p; ye = y1 + (y2 - y1) * p
        d.line((xa, y1, xe, ye), fill=CC[c], width=9)
        d.ellipse((xa - 15, y1 - 15, xa + 15, y1 + 15), fill=CC[c]); d.ellipse((xe - 15, ye - 15, xe + 15, ye + 15), fill=CC[c])
        d.text((xa - 34, y1 + {"정기 주술사": 22, "조화 드루이드": -14, "잠행 도적": -20, "생존 사냥꾼": 20}.get(s, 0)), f"{s} {a}%", font=F("Bold", 34), fill=CC[c], anchor="rm")
        lab = {"잠행 도적": "100%", "생존 사냥꾼": "75%  2위 → 15위", "조화 드루이드": "조화·정기 77%", "정기 주술사": ""}[s]
        if p > 0.95 and lab: d.text((xb + 34, y2 + {"생존 사냥꾼": 30, "조화 드루이드": -30}.get(s, 0)), lab, font=F("Bold", 34), fill=CC[c], anchor="lm")
    return im
anim("sim", dsim, 40)

def dscore(p):
    im, d = base("한 유저의 성적표", "순수 딜러는 하이브리드보다 약 5% 강해야 한다는 기준", SRC_U)
    rows = [("흑마법사", "+4%", "A"), ("사냥꾼", "-2%", "C-"), ("마법사", "-10%", "F"), ("도적", "+22%", "D")]
    for i, (c, v, g) in enumerate(rows):
        y = 230 + i * 120
        d.rounded_rectangle((420, y, 1500, y + 100), radius=18, fill=(22, 32, 60))
        d.text((480, y + 50), c, font=F("Black", 52), fill=CC[c], anchor="lm")
        d.text((1000, y + 50), f"최고 하이브리드 대비 {v}", font=F("Bold", 40), fill=WHITE, anchor="mm")
        d.text((1430, y + 50), g, font=F("Black", 64), fill=GOLD, anchor="mm")
    d.text((960, 770), "종합: D+  (5%는 대략적인 방향일 뿐이라는 반론도)", font=F("Black", 46), fill=WHITE, anchor="mm")
    return im
still("score", dscore)

def dsum(p):
    im, d = base("정리", "인기 순위와 실력 순위는 다른 표였다")
    rows = [("질문 1", "가장 많이 키운 사냥꾼", "최고 성적 9위", "사냥꾼"), ("질문 2", "100명 중 4명의 잠행 도적", "레이드 1위", "도적"),
            ("질문 3", "60레벨 인구 최저 흑마법사", "하이잘 기록 수 1위 (고통)", "흑마법사")]
    for i, (q, a, b, c) in enumerate(rows):
        y = 220 + i * 170
        d.rounded_rectangle((140, y, 1780, y + 140), radius=24, fill=(22, 32, 60))
        d.rounded_rectangle((170, y + 35, 330, y + 105), radius=35, fill=GOLD)
        d.text((250, y + 70), q, font=F("Black", 36), fill=(20, 20, 30), anchor="mm")
        d.text((370, y + 70), a, font=F("Black", 48), fill=CC[c], anchor="lm")
        d.text((1750, y + 70), b, font=F("Black", 48), fill=WHITE, anchor="rm")
    return im
still("summary", dsum)
print("done", len(os.listdir(OUT)))
