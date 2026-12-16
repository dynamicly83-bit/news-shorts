#!/usr/bin/env python3
"""말하는 순서대로 하나씩 드러나는 단계별 그래프 (내레이션보다 먼저 답이 보이지 않게)"""
import sys, os
sys.argv = [sys.argv[0], "__none__"]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_charts import *  # noqa: F401,F403 (그리기 도구만 가져옴, 생성은 안 함)

def ps(name, im): im.save(os.path.join(OUT, name + ".png"))

# 전체 인기 순위: 1, 3, 5, 8, 9줄
for k in (1, 3, 5, 8):
    im, d = base("직업 인기 순위", "10레벨 이상 전체 캐릭터 기준", SRC_R)
    hbars(d, [(c, v, CC[c], " 1위" if c == "사냥꾼" else "") for c, v in POP[:k]], 120, 190, 1100, 54, 18, 16, 1.0)
    ps(f"pop_all_{k}", im)

# 60레벨 순위
for k in (1, 3, 4, 5, 7):
    im, d = base("60레벨 직업 비율", "주술사·사제는 공개 수치 없음", SRC_L)
    hbars(d, [(c, v, CC[c], t) for c, v, t in P60[:k]], 120, 210, 1050, 60, 22, 16, 1.0)
    ps(f"pop60_{k}", im)

# 만렙 점: 답 없이
im, d = base("만렙은 몇 명?", "60레벨 약 19만 5천 개 / 전체 700만 개 이상", "자료: Raider.IO 집계")
for i in range(100):
    x = 560 + (i % 20) * 42; y = 230 + (i // 20) * 90
    d.ellipse((x, y, x + 32, y + 32), fill=(70, 82, 115))
ps("dots60_0", im)

# 직업별: 왼쪽(특성 비율)만
for c, (specs, raid, note) in CLS.items():
    im, d = base(c, note, "자료: 60레벨 특성 Warcraft Logs(11/28)")
    col = CC[c]
    d.rounded_rectangle((60, 170, 76, 240), radius=8, fill=col)
    d.text((110, 230), "60레벨 특성 비율", font=F("Black", 44), fill=col, anchor="ls")
    hbars(d, [(s, v, col, "") for s, v in specs], 70, 280, 520, 62, 26, 100, 1.0, label_w=150, fs=40)
    d.line((1010, 200, 1010, 820), fill=(60, 72, 105), width=3)
    d.text((1070, 230), "레이드 딜 성적 (20개 특성 중)", font=F("Black", 44), fill=(90, 100, 130), anchor="ls")
    for i, s in enumerate(raid):
        y = 300 + i * 150
        d.rounded_rectangle((1070, y, 1850, y + 120), radius=20, fill=(22, 32, 60))
        d.text((1460, y + 60), "?", font=F("Black", 60), fill=(80, 92, 125), anchor="mm")
    ps(f"cls_{c}_L", im)

# 하이잘 기록 수: 숫자만 → 막대
im, d = base("하이잘에 쌓인 기록 60만 건 이상", "가장 많이 기록된 딜러 특성은?", "자료: Warcraft Logs (Icy Veins 12월 15일 정리)")
d.text((960, 520), "600,000+", font=F("Black", 200), fill=GOLD, anchor="mm")
ps("logs_0", im)

# 과다출혈: 단계
for k in (0, 1, 2):
    im, d = base("12월 7일 직업 조정", "잠행 도적 핵심 기술 · 과다출혈", "자료: 공략 사이트 패치 정리(ConquestCapped)")
    if k >= 1:
        d.rounded_rectangle((300, 250, 900, 620), radius=30, fill=(22, 32, 60), outline=CC["도적"], width=5)
        d.text((600, 330), "무기 피해", font=F("Bold", 48), fill=MUTE, anchor="mm")
        d.text((600, 470), "145%", font=F("Black", 150), fill=CC["도적"], anchor="mm")
    if k >= 2:
        d.rounded_rectangle((1020, 250, 1620, 620), radius=30, fill=(22, 32, 60), outline=RED, width=5)
        d.text((1320, 330), "단검을 들면", font=F("Bold", 48), fill=MUTE, anchor="mm")
        d.text((1320, 470), "210%", font=F("Black", 150), fill=RED, anchor="mm")
    if k == 0:
        d.text((960, 480), "12월 7일", font=F("Black", 180), fill=WHITE, anchor="mm")
    ps(f"hemo_{k}", im)

# 계산법 단계
for k in (0, 1, 2):
    im, d = base("데이터 티어 계산법", "오닉시아 · 하이잘 정상 · 배로우 딥스 / 12월 9~14일", SRC_T)
    steps = ["보스마다 특성별\n상위 100명 기록", "그 중간값을\n1위 특성과 비교", "모든 보스의\n비율을 평균"]
    for i, s in enumerate(steps[:k + 1]):
        x = 360 + i * 600
        d.rounded_rectangle((x - 250, 300, x + 250, 680), radius=30, fill=(22, 32, 60), outline=GOLD, width=4)
        d.ellipse((x - 50, 250, x + 50, 350), fill=GOLD); d.text((x, 300), str(i + 1), font=F("Black", 60), fill=(20, 20, 30), anchor="mm")
        d.multiline_text((x, 500), s, font=F("Black", 50), fill=WHITE, anchor="mm", align="center", spacing=18)
        if i < k: d.text((x + 300, 490), "→", font=F("Black", 80), fill=GOLD, anchor="mm")
    ps(f"method_{k}", im)

# 탱커만
im, d = base("탱커 · 힐러", "탱커는 탱킹 중 피해량, 힐러는 초당 치유량 (상위 100명 기준)", SRC_T)
d.text((110, 250), "탱커 (탱킹 중 피해량)", font=F("Black", 44), fill=GOLD, anchor="ls")
hbars(d, [("수호 드루이드", 468, CC["드루이드"], ""), ("방어 전사", 412, CC["전사"], ""), ("방어 성기사", 398, CC["성기사"], "")], 60, 280, 500, 52, 18, 470, 1.0, label_w=330, fmt="약 {}", fs=36)
d.text((1010, 250), "힐러 (초당 치유량)", font=F("Black", 44), fill=(90, 100, 130), anchor="ls")
ps("tank_only", im)

# 사전 예측: 카드 단계 (실제 S 상자는 마지막에)
cards = [("사전 리스트 A", ["분노 전사", "전투 도적", "화염 마법사"]), ("사전 리스트 B", ["화염 마법사", "생존 사냥꾼", "악마 흑마법사"]),
         ("사전 리스트 C", ["비전 마법사", "고통 흑마법사"]), ("여러 리스트 종합", ["생존 사냥꾼"])]
for k in (0, 1, 2, 3, 4):
    im, d = base("출시 전 예측", "9~11월 사전 티어 리스트의 최상위", "자료: 각 사이트 사전 티어 리스트")
    for i, (t, items) in enumerate(cards[:k]):
        x = 110 + i * 330
        d.rounded_rectangle((x, 200, x + 300, 640), radius=22, fill=(22, 32, 60))
        d.text((x + 150, 245), t, font=F("Black", 32), fill=MUTE, anchor="mm")
        for j, s in enumerate(items):
            d.text((x + 150, 330 + j * 80), s, font=F("Black", 36), fill=CC[s.split()[-1]], anchor="mm")
    ps(f"predict_{k}", im)

# 시뮬레이션: 단계
def simstage(show_real, extra):
    im, d = base("시뮬레이션 vs 실제 기록", "1위 특성 대비 비율", "자료: 60레벨 시뮬레이션(12/10) · Warcraft Logs 분석(12/9~14)")
    xa, xb = 640, 1280; yv = lambda v: 840 - (v - 55) * 11.5
    d.text((xa, 205), "시뮬레이션", font=F("Black", 44), fill=MUTE, anchor="mm")
    if show_real: d.text((xb, 205), "실제 기록", font=F("Black", 44), fill=MUTE, anchor="mm")
    rows = [("잠행 도적", 100, 100, "도적"), ("생존 사냥꾼", 97, 75, "사냥꾼")] + ([("조화 드루이드", 71, 77, "드루이드"), ("정기 주술사", 70, 77, "주술사")] if extra else [])
    for s, a, b, c in rows[: (1 if show_real is None else len(rows))]:
        y1, y2 = yv(a), yv(b)
        d.ellipse((xa - 15, y1 - 15, xa + 15, y1 + 15), fill=CC[c])
        d.text((xa - 34, y1 + {"정기 주술사": 22, "조화 드루이드": -14, "잠행 도적": -20, "생존 사냥꾼": 20}.get(s, 0)), f"{s} {a}%", font=F("Bold", 34), fill=CC[c], anchor="rm")
        if show_real:
            d.line((xa, y1, xb, y2), fill=CC[c], width=9); d.ellipse((xb - 15, y2 - 15, xb + 15, y2 + 15), fill=CC[c])
            lab = {"잠행 도적": "100%", "생존 사냥꾼": "75%  2위 → 15위", "조화 드루이드": "조화·정기 77%", "정기 주술사": ""}[s]
            if lab: d.text((xb + 34, y2 + {"생존 사냥꾼": 30, "조화 드루이드": -30}.get(s, 0)), lab, font=F("Bold", 34), fill=CC[c], anchor="lm")
    return im
ps("sim_1", simstage(None, False)); ps("sim_2", simstage(False, False)); ps("sim_3", simstage(True, False)); ps("sim_4", simstage(True, True))

# 성적표 단계
rows = [("흑마법사", "+4%", "A"), ("사냥꾼", "-2%", "C-"), ("마법사", "-10%", "F"), ("도적", "+22%", "D")]
for k in (0, 1, 2, 3, 4, 5):
    im, d = base("한 유저의 성적표", "순수 딜러는 하이브리드보다 약 5% 강해야 한다는 기준", SRC_U)
    for i, (c, v, g) in enumerate(rows[:k]):
        y = 230 + i * 120
        d.rounded_rectangle((420, y, 1500, y + 100), radius=18, fill=(22, 32, 60))
        d.text((480, y + 50), c, font=F("Black", 52), fill=CC[c], anchor="lm")
        d.text((1000, y + 50), f"최고 하이브리드 대비 {v}", font=F("Bold", 40), fill=WHITE, anchor="mm")
        d.text((1430, y + 50), g, font=F("Black", 64), fill=GOLD, anchor="mm")
    if k == 5: d.text((960, 770), "종합: D+  (5%는 대략적인 방향일 뿐이라는 반론도)", font=F("Black", 46), fill=WHITE, anchor="mm")
    ps(f"score_{k}", im)

# 정리 단계
srows = [("질문 1", "가장 많이 키운 사냥꾼", "최고 성적 9위", "사냥꾼"), ("질문 2", "100명 중 4명의 잠행 도적", "레이드 1위", "도적"),
         ("질문 3", "60레벨 인구 최저 흑마법사", "하이잘 기록 수 1위 (고통)", "흑마법사")]
for k in (1, 2):
    im, d = base("정리", "인기 순위와 실력 순위는 다른 표였다")
    for i, (q, a, b, c) in enumerate(srows[:k]):
        y = 220 + i * 170
        d.rounded_rectangle((140, y, 1780, y + 140), radius=24, fill=(22, 32, 60))
        d.rounded_rectangle((170, y + 35, 330, y + 105), radius=35, fill=GOLD)
        d.text((250, y + 70), q, font=F("Black", 36), fill=(20, 20, 30), anchor="mm")
        d.text((370, y + 70), a, font=F("Black", 48), fill=CC[c], anchor="lm")
        d.text((1750, y + 70), b, font=F("Black", 48), fill=WHITE, anchor="rm")
    ps(f"summary_{k}", im)
print("stages done")
