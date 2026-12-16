#!/usr/bin/env python3
"""12/17 변경사항 롱폼 화면(1920x1080 PNG) + 쇼츠용 세로 화면(1080x1920)."""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/p1217"
os.makedirs(OUT, exist_ok=True)
F = "/usr/share/fonts/opentype/noto/NotoSansCJK-{}.ttc"
def font(w, s): return ImageFont.truetype(F.format(w), s, index=1)

COL = {"pal": (232, 182, 70), "pri": (225, 230, 240), "sha": (70, 150, 240), "war": (198, 140, 90),
       "gold": (120, 200, 90), "raid": (150, 120, 230), "misc": (120, 205, 255), "ptr": (255, 170, 60), "base": (120, 205, 255)}
ILL = {k: Image.open(os.path.join(HERE, "img", f"class_{n}.png")).convert("RGBA")
       for k, n in (("pal", "paladin"), ("pri", "priest"), ("sha", "shaman"), ("war", "warrior"))}
NAME = {"pal": "신성 성기사", "pri": "수양 사제", "sha": "복원 주술사", "war": "전사"}
GREEN, RED, WHITE, GREY = (110, 230, 120), (255, 95, 85), (255, 255, 255), (170, 178, 195)

def bg(c, W=1920, H=1080):
    im = Image.new("RGB", (W, H), (10, 12, 20))
    g = Image.new("RGB", (W, H), tuple(int(v * 0.35) for v in c))
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).ellipse((-W * 0.2, -H * 0.4, W * 0.75, H * 1.3), fill=255)
    im.paste(g, (0, 0), m.filter(ImageFilter.GaussianBlur(220)))
    return im.convert("RGBA")

def text(d, xy, s, f, fill=WHITE, anchor="la"):
    d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=2, stroke_fill=(0, 0, 0, 160))

def put_ill(im, k, x0=40, h=920, y_bottom=1060):
    il = ILL[k]; s = h / il.height; il = il.resize((int(il.width * s), h), Image.LANCZOS)
    glow = Image.new("RGBA", im.size, (0, 0, 0, 0)); a = il.split()[3].point(lambda v: int(v * 0.55))
    sh = Image.new("RGBA", il.size, COL[k] + (0,)); sh.putalpha(a)
    glow.paste(sh, (x0, y_bottom - h), sh); im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(40)))
    im.alpha_composite(il, (x0, y_bottom - h))

def panel(im, box, c):
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle(box, radius=36, fill=(10, 14, 26, 205), outline=c + (150,), width=3)
    im.alpha_composite(lay)

def save(im, name): im.convert("RGB").save(os.path.join(OUT, name + ".png"))

# ── 직업 장면: 왼쪽 일러스트, 오른쪽 패널 ──
def cls(name, k, label, kind, **kw):
    c = COL[k]; im = bg(c); put_ill(im, k)
    X0, X1, Y0, Y1 = 880, 1860, 150, 860
    panel(im, (X0, Y0, X1, Y1), c); d = ImageDraw.Draw(im)
    text(d, (X0 + 60, Y0 + 50), NAME[k], font("Bold", 34), fill=c)
    text(d, (X0 + 60, Y0 + 100), label, font("Black", 56))
    cy = Y0 + 240
    if kind == "ba":   # before → after
        b, a, unit = kw["b"], kw["a"], kw.get("unit", "")
        bs, as_ = kw.get("bs", f"{b}{unit}"), kw.get("as", f"{a}{unit}")
        up = kw.get("up", True)
        fb, fa = font("Bold", 110), font("Black", 150)
        text(d, (X0 + 60, cy + 120), bs, fb, fill=GREY, anchor="lm")
        bw = d.textlength(bs, font=fb)
        text(d, (X0 + 60 + bw + 40, cy + 120), "→", font("Bold", 100), fill=GREY, anchor="lm")
        text(d, (X0 + 60 + bw + 160, cy + 120), as_, fa, fill=GREEN if up else RED, anchor="lm")
        # 막대
        mx = max(b, a); L = X1 - X0 - 200; by = cy + 250
        for i, (v, col) in enumerate(((b, (110, 118, 135)), (a, GREEN if up else RED))):
            y = by + i * 70
            d.rounded_rectangle((X0 + 60, y, X0 + 60 + max(20, L * v / mx), y + 46), radius=23, fill=col)
            text(d, (X0 + 70 + max(20, L * v / mx) + 16, y + 23), ("이전" if i == 0 else "이후"), font("Bold", 28), fill=GREY, anchor="lm")
        if kw.get("note"): text(d, (X0 + 60, Y1 - 56), kw["note"], font("Regular", 32), fill=GREY)
    elif kind == "big":   # 큰 문구 하나
        text(d, (X0 + 60, cy + 110), kw["big"], font("Black", kw.get("size", 130)), fill=kw.get("col", GREEN), anchor="lm")
        for i, s in enumerate(kw.get("subs", [])):
            text(d, (X0 + 60, cy + 280 + i * 70), s, font("Bold", 42))
    elif kind == "list":
        for i, (s, col) in enumerate(kw["rows"]):
            y = cy + 20 + i * 110
            d.ellipse((X0 + 60, y + 14, X0 + 92, y + 46), fill=col)
            text(d, (X0 + 120, y + 30), s, font("Bold", 50), anchor="lm")
    save(im, name)

def card(name, k, title, rows, sub=None, big=None, bigcol=GREEN):
    c = COL[k]; im = bg(c); d = ImageDraw.Draw(im)
    panel(im, (160, 150, 1760, 860), c); d = ImageDraw.Draw(im)
    text(d, (960, 240), title, font("Black", 66), anchor="mm")
    if sub: text(d, (960, 320), sub, font("Bold", 36), fill=c, anchor="mm")
    y = 420 if sub else 380
    if big:
        text(d, (960, y + 130), big, font("Black", 170), fill=bigcol, anchor="mm"); y += 300
    for s in rows:
        if isinstance(s, tuple):
            l, r = s
            text(d, (300, y), l, font("Bold", 46), anchor="lm"); text(d, (1620, y), r, font("Black", 52), fill=GREEN, anchor="rm")
        else:
            text(d, (960, y), s, font("Bold", 46), anchor="mm")
        y += 92
    save(im, name)

# 훅·목차
im = bg(COL["base"]); d = ImageDraw.Draw(im)
text(d, (960, 150), "치유량  ×2", font("Black", 120), fill=GREEN, anchor="mm")
for i, k in enumerate(("pal", "pri", "sha")):
    il = ILL[k]; s_ = 700 / il.height; il = il.resize((int(il.width * s_), 700), Image.LANCZOS)
    im.alpha_composite(il, (20 + i * 620 + (600 - il.width) // 2, 300))
save(im, "hook_x2")

card("toc", "base", "12월 17일 와우 포에버 변경사항", [], sub="블리자드 공식 핫픽스 기준")
im = Image.open(os.path.join(OUT, "toc.png")).convert("RGBA")
lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
items = ["신성 성기사", "수양 사제", "복원 주술사", "전사", "공격대", "약초와 골드", "기타 변경", "다음 패치"]
for i in range(8):
    x = 330 if i < 4 else 1010; y = 440 + (i % 4) * 100
    dl.rounded_rectangle((x, y - 36, x + 580, y + 36), radius=36, fill=(255, 255, 255, 28), outline=(255, 255, 255, 60), width=2)
im.alpha_composite(lay); d = ImageDraw.Draw(im)
for i, s_ in enumerate(items):
    x = 330 if i < 4 else 1010; y = 440 + (i % 4) * 100
    text(d, (x + 40, y), f"{i + 1}", font("Black", 40), fill=COL["base"], anchor="lm")
    text(d, (x + 100, y), s_, font("Bold", 42), anchor="lm")
save(im, "toc")

card("dev_heal", "base", "블리자드 개발자 노트 요약", [
    "파티·공격대에서 뒤처진 힐러 세 직업 끌어올리기", "PvP에서 힘이 부족했던 전사 보강"],
    sub="12월 11일 미리 공개 → 12월 15일(미국 시간) 적용")

# 성기사
cls("pal_1", "pal", "신성 충격 기본 치유량", "ba", b=100, a=200, unit="%", bs="1배", **{"as": "2배"}, note="주문력 적용 전 기본값 +100%")
cls("pal_2", "pal", "빛의 서약 → 신성 충격 보너스", "ba", b=345, a=600, note="최고 레벨 기준")
cls("pal_3", "pal", "빛의 서약 → 빛의 섬광 보너스", "ba", b=175, a=350, note="최고 레벨 기준, 정확히 2배")
cls("pal_4", "pal", "마나 소모", "list", rows=[("빛의 서약: 마나 소모 없음", GREEN), ("빛의 경계: 마나 -20%", GREEN)])
cls("pal_5", "pal", "계시: 돌려받는 마나", "ba", b=50, a=70, unit="%", note="기본 마나 소모 대비 환급 비율")
cls("pal_6", "pal", "빛 주입", "big", big="-1초", subs=["충전 횟수 없음", "15초 동안 성스러운 빛 시전 계속 1초 단축"])
cls("pal_7", "pal", "정리", "list", rows=[("치유량 ↑", GREEN), ("마나 소모 ↓", GREEN), ("시전 시간 ↓", GREEN)])
# 사제
cls("pri_1", "pri", "회개 기본 치유량", "ba", b=100, a=200, unit="%", bs="1배", **{"as": "2배"}, note="기본값 +100%")
cls("pri_2", "pri", "영혼의 수호: 보호막 마나 할인", "ba", b=15, a=60, unit="%", note="신의 권능: 보호막 마나 4배 절약")
cls("pri_3", "pri", "마력 주입", "big", big="나에게도", size=120, subs=["대상과 함께 사제 자신에게도 항상 적용"])
cls("pri_4", "pri", "신의 권능: 보호막", "big", big="+ 마력 주입", size=110, subs=["보호막도 마력 주입 효과를 받음"])
# 주술사
cls("sha_1", "sha", "성난 해일 재사용 대기시간", "ba", b=12, a=8, unit="초", up=True, note="짧아질수록 좋음")
cls("sha_2", "sha", "성난 해일 주문력 계수(틱당)", "ba", b=10, a=20, unit="%", note="걸자마자 첫 틱 바로 적용")
cls("sha_3", "sha", "성난 해일 → 연쇄 치유 보너스", "ba", b=25, a=50, unit="%")
cls("sha_4", "sha", "정화", "big", big="-0.5초", subs=["치유의 물결·연쇄 치유 시전 최대 0.5초 단축", "(특성 1~5점: 0.1~0.5초)"])
cls("sha_5", "sha", "마나", "list", rows=[("해일의 집중: 치유 마나 최대 -10% (이전 -5%)", GREEN), ("마나 해일 토템: 마나 +25%", GREEN)])
# 전사
cls("war_1", "war", "PvP 보강", "big", big="PvP", size=170, col=(255, 200, 90), subs=["무기 · 분노 · 방어 모두 조정"])
cls("war_2", "war", "필사의 일격 무기 피해", "ba", b=100, a=150, unit="%", note="무기 전사")
cls("war_3", "war", "찌르기 일격", "list", rows=[("분노 15 소모 → 분노 15 생성", GREEN), ("재사용 대기시간 20초 → 15초", GREEN)])
cls("war_4", "war", "찌르기 일격 추가 피해", "big", big="흡수막 관통", size=110, subs=["얼음 보호막 · 마나 보호막 · 신의 권능: 보호막", "같은 피해 흡수 효과가 걸린 대상에게도"])
cls("war_5", "war", "분노 전사: 격노", "list", rows=[("치명타 피격 시 100% 발동", GREEN), ("물리 피해 최대 +25% (12초)", GREEN), ("일반 피격 시 30% 확률, 최대 +10%", GREY)])
cls("war_6", "war", "방어 전사: 강건한 의지", "list", rows=[("5포인트 → 3포인트 특성", GREEN), ("공포·기절 시간 최대 -15%", GREEN)])
# 공격대
card("raid_1", "raid", "보스가 아닌 적 체력", [("하이잘 정상", "-15%"), ("지하 심굴", "-15%")], sub="12월 15일 (미국 시간)")
card("raid_2", "raid", "보스별 조정 (일부)", [("부패의 고대정령: 지속 피해", "-33%"), ("귀신 들린 카스리스: 조각난 영혼 체력", "-20%"), ("보스가 아닌 적 전체", "-15%")])
card("raid_3", "raid", "공격대 보상 장비", ["지하 심굴 · 하이잘 정상 · 오닉시아 둥지", "대부분의 장비 소폭 상향"], sub="12월 14일 (미국 시간)", big="↑", bigcol=GREEN)
# 골드
card("gold_0", "gold", "진짜 큰 변화는", [], big="약초", bigcol=GREEN)
card("gold_1", "gold", "능력치 영약 지속시간", [], sub="12월 11일 (미국 시간)", big="30분 → 1시간")
card("gold_2", "gold", "영약 한 번에 두 배 오래", ["→ 공격대원이 사는 영약 수 ↓"], big="×2")
card("gold_3", "gold", "영약에 들어가는 약초", [("거인의 영약: 그롬의 피", "30 → 20"), ("꿈풀 영약 2종: 꿈풀", "30 → 20"), ("최상급 마나 물약: 꿈풀", "3 → 2")], sub="12월 11일 (미국 시간)")
card("gold_4", "gold", "영약 하나당 약초", [], big="-33%", bigcol=RED)
card("gold_5", "gold", "한국 PvP 호드 경매장 최저가", [("꿈풀", "59실버"), ("그롬의 피", "58실버")], sub="2026-12-17 01:13 (한국 시간) 기준 · 매 시간 바뀜")
im = bg(COL["gold"]); d = ImageDraw.Draw(im); panel(im, (160, 150, 1760, 860), COL["gold"]); d = ImageDraw.Draw(im)
text(d, (960, 240), "꿈풀 경매장 최저가", font("Black", 66), anchor="mm")
text(d, (960, 320), "같은 시각 · PvP 호드", font("Bold", 36), fill=COL["gold"], anchor="mm")
for i, (lab, v) in enumerate((("한국", 59), ("북미", 84))):
    y = 470 + i * 170; L = 1000 * v / 84
    text(d, (300, y + 40), lab, font("Black", 56), anchor="lm")
    d.rounded_rectangle((470, y, 470 + L, y + 80), radius=40, fill=GREEN if i == 0 else (110, 118, 135))
    text(d, (470 + L + 30, y + 40), f"{v}실버", font("Black", 56), anchor="lm")
text(d, (960, 820), "한국이 약 30% 쌈", font("Bold", 44), fill=GREEN, anchor="mm")
save(im, "gold_6")
card("gold_7", "gold", "약초값은 어디로?", [("수요 ↓", "영약 재료 1/3 감소 · 지속 2배"), ("수요 ↑", "레이드 개방, 영약 찾는 사람 증가")])
card("gold_8", "gold", "다음 영상에서", ["한국 경매장 시세 변화로 확인"], big="?", bigcol=(255, 200, 90))
# 기타
card("misc_1", "misc", "구체자의 정원", ["보스 4마리 처치 시", "빛바랜 언더마인 주화 드롭"])
card("misc_2", "misc", "은빛 소나무 숲 · 베렌의 동굴", ["몹 재생성 속도 느려짐"])
card("misc_3", "misc", "하이잘 정상 '야생의 왕' 퀘스트", ["완료 보상 추가", "이미 완료했다면: 무법항 분실물 상인에게서 받기"])
card("misc_4", "misc", "하이잘 산 비행 지점", ["다툼을 줄이려고 경비병 추가 배치"], sub="12월 14일 (미국 시간)")
card("ptr", "ptr", "다음 패치", ["내용은 아직 미공개"], big="1.60.2 PTR", bigcol=(255, 200, 90))
# 엔딩
for nm, q in (("end_q", "여러분 직업은 웃었나요, 울었나요?"), ("end_sub", "구독하고 더 다양한 게임 소식")):
    im = bg(COL["base"]); d = ImageDraw.Draw(im)
    for i, k in enumerate(("pal", "pri", "sha", "war")):
        il = ILL[k]; s = 600 / il.height; il = il.resize((int(il.width * s), 600), Image.LANCZOS)
        im.alpha_composite(il, (60 + i * 460 + (440 - il.width) // 2, 280))
    text(d, (960, 190), q, font("Black", 72), anchor="mm")
    save(im, nm)
print("ok", len(os.listdir(OUT)))
