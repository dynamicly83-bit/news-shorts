#!/usr/bin/env python3
"""엘루비토르 얻는 법 롱폼. 사용: python3 render.py <out.mp4>  (조각은 /tmp/ev/seg 에 저장해 이어서 만든다)"""
import json, os, re, subprocess, sys, hashlib
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
J = os.path.dirname(os.path.abspath(__file__)); C = "/mnt/user-data/uploads/뉴스쇼츠/클립/"; MUS = os.path.join(J, "../../music/long_note_four.mp3")
T = "/tmp/ev/seg"; os.makedirs(T, exist_ok=True); W, H, FPS = 1920, 1080, 30
F = "/usr/share/fonts/opentype/noto/NotoSansCJK-{}.ttc"; SF = "/usr/share/fonts/opentype/noto/NotoSerifCJK-{}.ttc"
def font(w, s): return ImageFont.truetype(F.format(w), s, index=1)
def serif(w, s): return ImageFont.truetype(SF.format(w), s, index=1)
Q = {1: (255, 255, 255), 2: (30, 255, 0), 3: (0, 140, 255), 4: (183, 82, 255)}; GOLD = (255, 209, 0); GRN = (30, 255, 0); WHT = (255, 255, 255)
SRC = {"KL": ("bwoCIWEWch8.mp4", .19, .02, .59), "HS": ("r7gFQUQHVC8.mp4", .10, .05, .74), "DC": ("TI6SB3UCEFI.mp4", .15, .06, .66), "ON": ("OqyNpTiYqSw.mp4", .33, .06, .48), "KC": ("bwoCIWEWch8.mp4", .19, .12, .49), "KN": ("bwoCIWEWch8.mp4", .19, .02, .49), "KF": ("bwoCIWEWch8.mp4", .10, .06, .80)}
def ic(n): return "ev_ic_" + n + ".jpg"
# ---------- 한국어 툴팁 (와우헤드 포에버 한국어 툴팁 원문 그대로) ----------
TIPS = {
 "tor": ("엘루비토르", 4, ic("trade_archaeology_engravedscimitarpommel"), [("[Eluvi'tor]", Q[4]), ("아이템 레벨 52", GOLD), ("획득 시 귀속", WHT), ("고유 아이템", WHT), ("주장비|검", WHT), ("공격력 32 - 68|속도 1.50", WHT), ("(초당 공격력 33.17)", WHT), ("정신력 +8", WHT), ("내구도 105 / 105", WHT), ("요구 레벨 55", WHT), ("사용 효과: 셴도레이의 의지를 불러일으켜 20초 동안 정신력이 25만큼 증가하고 전투 중에도 평소의 100%의 속도로 생명력이 회복됩니다. (3 분 재사용 대기시간)", GRN), ('"[The Dawn Waker]"', GOLD)]),
 "ana": ("엘루비아나", 2, ic("inv_sword_1h_skybornec60_b_01"), [("[Eluvi'ana]", Q[2]), ("아이템 레벨 15", GOLD), ("획득 시 귀속", WHT), ("고유 아이템", WHT), ("한손 장비|검", WHT), ("공격력 13 - 26|속도 2.50", WHT), ("(초당 공격력 7.80)", WHT), ("민첩성 +0", WHT), ("내구도 50 / 50", WHT), ('"[The Night Dancer.]"', GOLD)]),
 "ser": ("쿠엘세라", 4, ic("inv_sword_01"), [("[Quel'Serrar]", Q[4]), ("아이템 레벨 70", GOLD), ("획득 시 귀속", WHT), ("고유 아이템", WHT), ("주장비|검", WHT), ("공격력 82 - 124|속도 2.00", WHT), ("(초당 공격력 51.50)", WHT), ("체력 +13", WHT), ("직업: 전사, 성기사", WHT), ("요구 레벨 60", WHT), ("발동 효과: 10초 동안 착용자의 방어 숙련도를 13만큼, 방어도를 300만큼, 전투력을 30만큼, 용족에 대한 전투력을 추가로 36만큼 증가시킵니다.", GRN)]),
 "book": ("노스트로의 용사냥 개론", 4, ic("inv_misc_book_11"), [("노스트로의 용사냥 개론", Q[4]), ("아이템 레벨 60", GOLD), ("고유 아이템", WHT), ("퀘스트 시작 아이템", WHT), ("직업: 전사, 성기사", WHT), ("요구 레벨 60", WHT), ('"몇몇 장은 비어 있습니다."', GOLD)]),
 "torch": ("밤의 감시자의 횃불", 2, ic("inv_torch_lit"), [("밤의 감시자의 횃불", Q[2]), ("아이템 레벨 1", GOLD), ("획득 시 귀속", WHT), ("고유 아이템", WHT), ("사용 효과: 밤의 감시자의 횃불을 밝힙니다. (30 초 재사용 대기시간)", GRN)]),
 "ring": ("고대의 가보", 1, ic("inv_jewelry_ring_118"), [("고대의 가보", Q[1]), ("아이템 레벨 1", GOLD), ("획득 시 귀속", WHT), ("손가락", WHT), ('"복잡한 칼도레이 문양이 새겨진 흐릿한 표면에 깊은 흠집과 긁힌 자국이 남아 있습니다."', GOLD)]),
 "hilt": ("고대의 칼자루", 2, ic("trade_archaeology_engravedscimitarpommel"), [("고대의 칼자루", Q[2]), ("아이템 레벨 1", GOLD), ("퀘스트 아이템", WHT), ('"부서지기 전에는 분명 걸작이었을 무기입니다."', GOLD)]),
 "wisp": ("셴도레이 위습", 1, ic("inv_misc_orb_01"), [("셴도레이 위습", Q[1]), ("전투 애완동물", (157, 157, 157))]),
}
def big(n, w, rot=0, glow=None):
    """실제 게임 모델 이미지(와우헤드)를 크게. glow: 뒤에 깔 빛 색"""
    a = Image.open(C + f"ev_big_{n}.png").convert("RGBA"); a = a.resize((w, int(a.height * w / a.width)), Image.LANCZOS)
    if rot: a = a.rotate(rot, Image.BICUBIC, expand=True)
    if not glow: return a
    m = 90; o = Image.new("RGBA", (a.width + 2 * m, a.height + 2 * m), (0, 0, 0, 0)); al = Image.new("L", o.size, 0); al.paste(a.getchannel("A"), (m, m)); al = al.filter(ImageFilter.GaussianBlur(34)).point(lambda v: min(255, int(v * 1.5)))
    o.paste(Image.new("RGBA", o.size, glow + (255,)), (0, 0), al); o.alpha_composite(a, (m, m)); return o
def cent(im, a, cx, cy): im.alpha_composite(a, (max(0, int(cx - a.width / 2)), max(0, int(cy - a.height / 2))))
def wrap(d, s, f, w):
    out, cur = [], ""
    for wd in s.split(" "):
        t = (cur + " " + wd).strip()
        if d.textlength(t, font=f) > w and cur: out.append(cur); cur = wd
        else: cur = t
    return out + [cur]
def tooltip(key, hi=(), upto=99, fs=36, w=880):
    """hi: 강조할 줄 번호(나머지는 어둡게)"""
    nm, q, icon, L = TIPS[key]; d0 = ImageDraw.Draw(Image.new("RGB", (9, 9))); rows = []
    for i, (s, c) in enumerate(L[:upto]):
        f = font("Bold", fs + 14 if i == 0 else fs)
        for k in ([s] if "|" in s else wrap(d0, s, f, w - 70)): rows.append((k, c, f, i))
    h = 50 + sum(int(r[2].size * 1.42) for r in rows)
    if key != "wisp": iw = 150
    else: iw = 0
    im = Image.new("RGBA", (w + iw + 20, max(h, 170)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if iw:
        if key in ("tor", "ana"):
            d.rectangle((6, 6, 138, 138), fill=(16, 12, 34)); g = big(key, 400, 40 if key == "tor" else -40); g = g.crop(g.getbbox()); g.thumbnail((122, 122), Image.LANCZOS); im.alpha_composite(g, (72 - g.width // 2, 72 - g.height // 2))
        else: im.paste(Image.open(C + icon).convert("RGB").resize((132, 132), Image.LANCZOS), (6, 6))
        d.rounded_rectangle((3, 3, 141, 141), 8, outline=Q[q], width=4)
    x0 = iw + 10; d.rounded_rectangle((x0, 3, x0 + w, h), 12, fill=(7, 11, 33, 238), outline=(170, 170, 185), width=3); y = 22
    for s, c, f, i in rows:
        a = 255 if not hi or i in hi or i == 0 else 85
        if hi and i in hi: d.rectangle((x0 + 12, y - 2, x0 + w - 12, y + int(f.size * 1.36)), fill=(70, 60, 10, 235))
        if "|" in s:
            l, r = s.split("|"); d.text((x0 + 34, y), l, font=f, fill=c + (a,)); d.text((x0 + w - 34, y), r, font=f, fill=c + (a,), anchor="ra")
        else: d.text((x0 + 34, y), s, font=f, fill=c + (a,))
        y += int(f.size * 1.42)
    return im
def head(im, s, y, f=None, fill=WHT):
    d = ImageDraw.Draw(im); d.text((W / 2, y), s, font=f or serif("Black", 86), fill=fill, anchor="mm", stroke_width=3, stroke_fill=(0, 0, 0))
def ov(): return Image.new("RGBA", (W, H), (0, 0, 0, 0))
def pill(im, s, sub=None):
    d = ImageDraw.Draw(im); f = font("Black", 50); w = d.textlength(s, font=f); g = font("Bold", 32); w2 = d.textlength(sub, font=g) if sub else 0
    d.rounded_rectangle((60, 54, 60 + max(w, w2) + 70, 54 + (138 if sub else 88)), 16, fill=(10, 12, 24, 215)); d.rectangle((60, 66, 68, 54 + (126 if sub else 76)), fill=GOLD)
    d.text((94, 58), s, font=f, fill=WHT)
    if sub: d.text((94, 134), sub, font=g, fill=GOLD)
def chapter(im, s):
    d = ImageDraw.Draw(im); f = font("Bold", 34); w = d.textlength(s, font=f); d.rounded_rectangle((W - w - 110, 54, W - 60, 114), 14, fill=(10, 12, 24, 190)); d.text((W - w - 85, 60), s, font=f, fill=GOLD)
def grid(items, title, cols=None):
    """items: (아이콘, 이름, 설명)"""
    im = ov(); head(im, title, 170); d = ImageDraw.Draw(im); n = len(items); cw = min(430, 1640 // n); x = (W - cw * n) / 2
    for a, b, c in items:
        cx = x + cw / 2; d.rounded_rectangle((x + 14, 290, x + cw - 14, 760), 26, fill=(8, 12, 30, 225), outline=(200, 165, 90), width=3)
        if a: im.paste(Image.open(C + a).convert("RGB").resize((190, 190), Image.LANCZOS), (int(cx - 95), 330)); d.rectangle((cx - 97, 328, cx + 97, 522), outline=(220, 190, 110), width=4)
        fs = 42
        while d.textlength(b, font=font("Black", fs)) > cw - 50: fs -= 2
        d.text((cx, 590), b, font=font("Black", fs), fill=WHT, anchor="mm")
        for k, s in enumerate(c.split("/")): d.text((cx, 655 + k * 46), s, font=font("Bold", 34), fill=GOLD, anchor="mm")
        x += cw
    return im
def rows(title, L):
    im = ov(); head(im, title, 150); d = ImageDraw.Draw(im); y = 250; h = min(140, 580 // len(L))
    for i, (a, b) in enumerate(L):
        d.rounded_rectangle((300, y, 1620, y + h - 18), 22, fill=(8, 12, 30, 225), outline=(200, 165, 90), width=2)
        d.text((350, y + (h - 18) / 2), a, font=font("Black", 48), fill=GOLD, anchor="lm"); d.text((620, y + (h - 18) / 2), b, font=font("Bold", 44), fill=WHT, anchor="lm"); y += h
    return im
def duo():
    im = ov(); head(im, "물구슬, 진영별로 길이 다릅니다", 160); d = ImageDraw.Draw(im)
    for x, c, t, s in ((190, (40, 90, 200), "얼라이언스", ["어둠의 해안", "남작 마리노스 → 오누"]), (990, (180, 35, 35), "호드", ["검은심연의 나락 · 잿빛 골짜기", "군주 아쿠아니스 → 제네우 생크리"])):
        d.rounded_rectangle((x, 290, x + 740, 750), 30, fill=c + (205,), outline=(230, 200, 130), width=4); d.text((x + 370, 400), t, font=serif("Black", 92), fill=WHT, anchor="mm")
        for k, z in enumerate(s): d.text((x + 370, 540 + k * 85), z, font=font("Bold", 42), fill=(255, 236, 170), anchor="mm")
    return im
def diagram(step):
    im = ov(); d = ImageDraw.Draw(im); head(im, "숨결이 닿는 동안 정신 집중" if step else "싸우기 전, 용 앞 바닥에 칼자루 놓기", 130, serif("Black", 74))
    d.rounded_rectangle((230, 220, 1690, 800), 30, fill=(8, 12, 30, 215), outline=(90, 170, 230), width=3)
    if step: d.polygon([(960, 390), (770, 660), (1150, 660)], fill=(120, 210, 255, 120))
    d.ellipse((860, 250, 1060, 410), fill=(25, 60, 100), outline=(130, 210, 255), width=5); d.text((960, 330), "알타이루스", font=font("Black", 36), fill=WHT, anchor="mm")
    im.paste(Image.open(C + ic("trade_archaeology_engravedscimitarpommel")).convert("RGB").resize((120, 120), Image.LANCZOS), (900, 560)); d.rectangle((898, 558, 1022, 682), outline=GOLD, width=4); d.text((960, 722), "고대의 칼자루", font=font("Black", 38), fill=GOLD, anchor="mm")
    for x, i, a in ((440, "inv_sword_1h_skybornec60_b_01", "엘루비아나"), (1480, "inv_sword_01", "쿠엘세라")):
        im.paste(Image.open(C + ic(i)).convert("RGB").resize((120, 120), Image.LANCZOS), (x - 60, 560)); d.rectangle((x - 62, 558, x + 62, 682), outline=WHT, width=3); d.text((x, 722), a, font=font("Black", 38), fill=WHT, anchor="mm")
        if step: s = 1 if x < 900 else -1; d.line((x + s * 80, 620, 960 - s * 80, 620), fill=(190, 120, 255), width=9)
    if step: d.text((640, 570), "약 10초", font=font("Black", 40), fill=(220, 180, 255), anchor="mm"); d.text((1280, 570), "약 10초", font=font("Black", 40), fill=(220, 180, 255), anchor="mm")
    return im
def mapimg(z, pins, cx, cy, zoom):
    """실제 게임 지도 확대 + 좌표 핀. pins:(x,y,이름)"""
    m = Image.open(C + f"ev_map_{z}.jpg").convert("RGB"); mw, mh = m.size; vw = mw / zoom; vh = vw * 9 / 16
    x0 = min(max(cx / 100 * mw - vw / 2, 0), mw - vw); y0 = min(max(cy / 100 * mh - vh * .45, 0), mh - vh)
    im = m.crop((x0, y0, x0 + vw, y0 + vh)).resize((W, H), Image.BICUBIC).filter(ImageFilter.UnsharpMask(3, 60)); d = ImageDraw.Draw(im)
    for x, y, n in pins:
        px, py = (x / 100 * mw - x0) / vw * W, (y / 100 * mh - y0) / vh * H
        d.ellipse((px - 46, py - 46, px + 46, py + 46), outline=(255, 40, 30), width=9); d.ellipse((px - 9, py - 9, px + 9, py + 9), fill=(255, 40, 30))
        if n:
            f = font("Black", 42); t = n; w = d.textlength(t, font=f); right = px + 70 + w + 30 < W - 30; bx = px + 64 if right else px - 64 - w - 36
            d.rounded_rectangle((bx, py - 36, bx + w + 36, py + 34), 14, fill=(12, 10, 8)); d.text((bx + 18, py - 32), t, font=f, fill=(255, 226, 120))
    return im
# ---------- 장면 정의: 문장마다 [(종류, ...., 가중치)] ----------
V = lambda s, ss, w=1, o=None, br=1.0: ("V", s, ss, w, o, br)              # 영상
B = lambda s, ss, o, w=1: ("B", s, ss, w, o, 1.0)                         # 흐린 영상 위 카드
M = lambda z, pins, cx, cy, zm, w=1, o=None: ("M", z, w, pins, cx, cy, zm, o)
def P(s, sub=None):
    im = ov(); pill(im, s, sub); return im
def TP(k, hi=(), upto=99, title=None):
    im = ov()
    if k == "wisp":
        d = ImageDraw.Draw(im); cent(im, big("wisp", 700), 960, 330); d.text((960, 660), "셴도레이 위습", font=serif("Black", 110), fill=(200, 243, 255), anchor="mm", stroke_width=4, stroke_fill=(0, 20, 40)); d.text((960, 775), "전투 애완동물 · 함께 받는 보상", font=font("Bold", 44), fill=GOLD, anchor="mm", stroke_width=2, stroke_fill=(0, 0, 0)); return im
    t = tooltip(k, hi, upto); m = min(1, 760 / t.height); t = t.resize((int(t.width * m), int(t.height * m)), Image.LANCZOS)
    y = int((850 - t.height) / 2) + (50 if title else 20)
    if k in ("tor", "ana"):
        im.alpha_composite(t, (W - t.width - 90, max(y, 40))); cent(im, big(k, 800, 24 if k == "tor" else -24, (120, 50, 210) if k == "tor" else (20, 120, 50)), 470, 440); return im
    im.alpha_composite(t, (int((W - t.width) / 2) - 60, max(y, 40)))
    return im
def side(k, s=None, sub=None):
    im = ov(); t = tooltip(k, fs=30, w=600); im.alpha_composite(t, (W - t.width - 60, 150));
    if s: pill(im, s, sub)
    return im
def nm(k):
    n, q, i, _ = TIPS[k]; im = ov(); d = ImageDraw.Draw(im); cent(im, big("tor", 1180, 0, (130, 60, 225)), 960, 300)
    d.text((960, 590), n, font=serif("Black", 170), fill=(200, 120, 255), anchor="mm", stroke_width=5, stroke_fill=(20, 0, 40)); d.text((960, 730), "여명을 깨우는 자", font=serif("Bold", 62), fill=(255, 225, 150), anchor="mm", stroke_width=2, stroke_fill=(0, 0, 0)); return im
def fin(sw):
    im = ov()
    if sw: cent(im, big("tor", 1100, 0, (120, 50, 210)), 960, 600); cent(im, big("wisp", 480), 960, 270)
    else: cent(im, big("wisp", 760), 960, 430)
    return im
A5 = [(48.9, 72.7, "48.9, 72.7"), (47.6, 71.9, ""), (50.4, 44.3, "50.4, 44.3"), (66.3, 43.2, "66.3, 43.2"), (59.9, 82.2, "59.9, 82.2")]
MAT = [(ic("inv_misc_book_07"), "결속의 성서", "1개"), (ic("inv_misc_gem_02"), "온전한 검은 다이아몬드", "1개"), (ic("inv_enchant_shardbrilliantlarge"), "눈부신 큰 결정", "2개"), (ic("inv_misc_gem_topaz_01"), "신비한 수정", "1개")]
L = {
 1: [B("KL", 1466, lambda: nm("tor"))], 2: [V("KL", 1472)],
 3: [B("KL", 1482, lambda: TP("tor", (4, 5, 6, 7, 9)))], 4: [B("KL", 1486, lambda: TP("tor", (10,)))],
 5: [B("KL", 1197.5, lambda: TP("wisp"))],
 6: [M(16593, [], 52, 45, 1.25), M(357, [], 55, 55, 1.2), M(616, [], 60, 50, 1.2)],
 7: [B("KL", 119, lambda: grid([(ic("inv_sword_09"), "「악마의 이름」", "연계 퀘스트"), (ic("inv_misc_book_07"), "재료 네 가지", "경매장 구매 가능"), (ic("inv_sword_01"), "쿠엘세라", "가진 사람 한 명")], "출발 전에 미리 준비할 것"))],
 8: [V("KL", 909, 1, lambda: P("호드 영웅의 넋", "슬픔의 늪 · 저주받은 땅 경계"), 1.5)],
 9: [B("KL", 936, lambda: rows("「악마의 이름」까지 끝내기", [("얼라이언스", "「사소한 말다툼」부터"), ("호드", "「명예 실추」부터"), ("끝낼 곳", "「악마의 이름」 · 헤타에라의 머리 3개")]), 1.1), V("KN", 1025, 1, lambda: P("제왕 아크코로크", "아즈샤라"))],
 10: [V("KC", 1082, 1, lambda: P("아즈샤라 바닷속"))], 11: [B("KL", 1330, lambda: grid(MAT, "재료 네 가지"))], 12: [B("ON", 356, lambda: TP("ser"))],
 13: [V("DC", 228, 1, lambda: P("어둠의순찰대 경비병", "그늘숲"), 1.15), V("DC", 262, .9, lambda: side("torch"))],
 14: [V("KL", 232, 1, lambda: P("제프라스 섬행 비행선")), V("HS", 91, .8)],
 15: [V("HS", 110, .8, lambda: P("큰 나무 건물 꼭대기 층", "제프라스 섬 41.7, 23.4")), V("HS", 133, 1, lambda: side("ring"))],
 16: [V("HS", 197, 1, lambda: P("섬 북쪽 폐허", "58.1, 24.1"), 1.3), V("HS", 245, 1, lambda: side("hilt"), 1.3)],
 17: [V("HS", 214, 1, lambda: P("알타이루스"), 1.6)],
 18: [M(16593, [(65.9, 74.3, "엘라네 님버스워커 65.9, 74.3")], 62, 66, 2.0, .8), M(16593, A5, 56, 58, 1.3, 1, lambda: P("작은 고대 검이 발견된 자리"))],
 19: [B("HS", 440, lambda: TP("ana"))], 20: [B("KL", 434, duo)],
 21: [M(148, [(58.9, 22.6, "심연의 돌 58.9, 22.6")], 56, 22, 2.2, 1.3, lambda: P("얼라이언스", "마시스트라 폐허")), M(148, [(43.6, 76.4, "오누 43.6, 76.4")], 45, 74, 2.2, .7, lambda: P("얼라이언스", "고대정령의 숲"))],
 22: [M(331, [(11.6, 34.2, "제네우 생크리 11.6, 34.2")], 18, 32, 2.0, 1, lambda: P("호드", "조람가르 전초기지"))],
 23: [B("KL", 430, lambda: grid([(ic("spell_shadow_teleport"), "① 구슬 반납", "퀘스트 완료"), (ic("inv_misc_note_05"), "② 다시 말 걸기", "같은 NPC에게"), (ic("spell_shadow_teleport"), "③ 구슬 돌려받기", "꼭 챙기기")], "구슬은 돌려받아야 합니다"))],
 24: [M(331, [(15.7, 19.3, "조람 해안 15.7, 19.3")], 20, 24, 2.0, .7), V("KL", 566, 1, lambda: P("명가 영혼", "고대의 가보 착용"))],
 25: [M(148, [(56.4, 26.5, "알살락스의 탑 56.4, 26.5")], 55, 28, 2.2, .7), V("KL", 584, 1, lambda: P("애스리쿠스 나라신"))],
 26: [V("KL", 593, 1)], 27: [V("KL", 634, 1, lambda: P("모든트 이븐셰이드", "셴드랄라스 35.1, 46.5"), 1.3)],
 28: [M(357, [(58.5, 71.6, "금고 58.5, 71.6")], 58, 68, 2.0, .7, lambda: P("엘룬의 별", "페랄라스")), V("KL", 663, 1, lambda: P("엘룬의 별"))],
 29: [B("KL", 686, lambda: rows("고대 스위치 네 곳", [("스위치 1", "58.5, 71.0  (2층)"), ("스위치 2", "57.3, 71.7"), ("스위치 3", "59.7, 72.0"), ("스위치 4", "61.1, 73.6")])), V("KL", 730, .8)],
 30: [M(16, [(66.0, 54.1, "심연의 상자 66.0, 54.1")], 62, 54, 1.9, .8, lambda: P("심연의 티끌", "아즈샤라")), V("KC", 1088, 1, lambda: P("여는 데 오래 걸립니다"))],
 31: [M(618, [(53.6, 43.2, "켈테릴 호수 53.6, 43.2")], 54, 44, 1.9, .7, lambda: P("고뇌의 눈물 20개", "여명의 설원")), V("KL", 1138, 1)],
 32: [M(616, [(72.7, 37.2, "응결의 제단 72.7, 37.2")], 68, 42, 1.7, .8, lambda: P("하이잘 산")), V("KL", 1198, 1)],
 33: [V("KL", 1212, 1, lambda: P("모든트 이븐셰이드"))],
 34: [V("KL", 1258, 1, lambda: P("혈투의 전장")), B("KL", 1270, lambda: grid([(ic("inv_misc_key_10"), "초승달 열쇠", "푸실린 처치"), (ic("inv_misc_book_01"), "「엘프의 전설」", "퀘스트 완료")], "도서관에 들어가려면"), 1.1)],
 35: [V("KL", 1332, 1, lambda: P("현자 리드로스", "북쪽 도서관")), B("KL", 1348, lambda: grid([(ic("inv_misc_gem_02"), "결속의 비전", "사용"), (ic("trade_archaeology_engravedscimitarpommel"), "고대의 칼자루", "결속 완료")], "칼자루에 결속의 비전 사용"), .8)],
 36: [V("KL", 1286, 1, lambda: P("왕자 토르텔드린", "혈투의 전장")), B("KL", 1296, lambda: grid([(ic("inv_misc_note_05"), "쪽지 한 장", "공기에서 태어난/불꽃으로 벼려라")], "수수께끼"), .8)],
 37: [V("KL", 1476, 1, lambda: P("알타이루스", "북풍의 소환사"))], 38: [B("ON", 452, lambda: TP("ser", (8,)))], 39: [B("KL", 1360, lambda: TP("book"))],
 40: [V("ON", 498, 1, lambda: P("오닉시아의 숨결에 달구기")), V("ON", 546, .9, lambda: P("20분 안에 시체에 꽂기"))],
 41: [M(16593, [(58.1, 24.1, "알타이루스 58.1, 24.1")], 56, 34, 1.8)],
 42: [B("KL", 1412, lambda: grid([(ic("trade_archaeology_engravedscimitarpommel"), "결속된 칼자루", "바닥에 놓기"), (ic("inv_sword_1h_skybornec60_b_01"), "엘루비아나", "한 사람"), (ic("inv_sword_01"), "쿠엘세라", "다른 한 사람")], "필요한 건 세 가지"))],
 43: [B("KL", 1376, lambda: diagram(0))], 44: [V("KL", 1464, 1, lambda: P("냉기 숨결은 딱 한 번"))], 45: [B("KL", 1478, lambda: diagram(1))],
 46: [B("KL", 1488, lambda: TP("tor"))], 47: [B("KL", 1197.5, lambda: TP("wisp"))], 48: [B("KL", 1502, lambda: TP("tor", (10,)))],
 49: [B("KL", 1200, lambda: TP("wisp"), .8), M(331, [(12.4, 31.8, "조람 해안")], 30, 38, 1.4, 1, lambda: P("위습이 빛나는 곳", "잿빛 골짜기")), M(618, [(53.6, 43.2, "켈테릴 호수")], 52, 45, 1.4, 1, lambda: P("위습이 빛나는 곳", "여명의 설원"))],
 50: [B("HS", 199, lambda: fin(1))], 51: [B("HS", 204, lambda: fin(0))],
}
CH = {7: "미리 준비할 것", 13: "1단계 · 제프라스 섬", 20: "2단계 · 물구슬과 고서", 27: "3단계 · 정화 재료", 33: "4단계 · 혈투의 전장", 38: "쿠엘세라 구하는 법", 41: "마지막 · 용의 숨결", 48: "마무리"}
LEAD = {1: .8, 7: .5, 13: .5, 20: .5, 27: .5, 33: .5, 38: .5, 41: .5, 48: .5}; PAD = {1: .9, 6: .6, 19: .6, 45: .5, 46: .8, 49: .7, 50: .9, 51: 3.2}
def sh(a): r = subprocess.run(a, capture_output=True, text=True); assert r.returncode == 0, r.stderr[-900:]
ENC = ["-c:v", "libx264", "-preset", "ultrafast", "-crf", "15", "-pix_fmt", "yuv420p", "-r", str(FPS)]
def still(img, d, out, z=.05, o=None):
    a = np.array(img.convert("RGB")); B = np.array(o.convert("RGBA")) if o else None
    if o: ys, xs = np.where(B[..., 3] > 0); bx = [(0, ys.max() + 1, 0, W)] if len(ys) else []; al = (B[:, :, 3:].astype(np.float32) / 255) if len(ys) else None
    n = round(d * FPS); p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", *ENC, out], stdin=subprocess.PIPE)
    for i in range(n):
        k = 1 + z * i / max(n - 1, 1); m = np.float32([[k, 0, W / 2 * (1 - k)], [0, k, H * .45 * (1 - k)]]); f = cv2.warpAffine(a, m, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        if o and bx: y1 = bx[0][1]; f[:y1] = (f[:y1] * (1 - al[:y1]) + B[:y1, :, :3] * al[:y1]).astype(np.uint8)
        p.stdin.write(f.tobytes())
    p.stdin.close(); assert p.wait() == 0
def size(f):
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height", "-of", "csv=p=0", f], capture_output=True, text=True).stdout.strip().split(","); return int(o[0]), int(o[1])
def piece(sc, n, d, out):
    chap = [v for k, v in CH.items() if k <= n]; o = None; kind = sc[0]
    fn = sc[7] if kind == "M" else sc[4]; o = fn() if fn else ov()
    if chap and n < 50 and n not in (19, 46, 48): chapter(o, chap[-1])
    if kind == "M":
        still(mapimg(sc[1], *sc[3:7]), d, out, .035, o); return
    png = out[:-4] + ".png"; o.save(png); f, x, y, w = SRC[sc[1]]; iw, ih = size(C + f); cw = int(iw * w) // 2 * 2; ch = int(cw * 9 / 16) // 2 * 2; br = sc[5]
    vf = f"crop={cw}:{ch}:{int(iw * x)}:{int(ih * y)},scale={W}:{H}:flags=lanczos,fps={FPS},"
    vf += "gblur=sigma=16,eq=brightness=-0.13:saturation=0.85" if kind == "B" else f"unsharp=5:5:0.7,eq=gamma={br}"
    ln = max(d - .35, .1); fo = f"[1:v]format=rgba,fade=t=in:st=0.05:d=0.3:alpha=1[o];" if fn else "[1:v]format=rgba[o];"
    sh(["ffmpeg", "-v", "error", "-y", "-ss", str(sc[2]), "-t", f"{d + .2:.3f}", "-i", C + f, "-loop", "1", "-framerate", str(FPS), "-t", f"{d + .2:.3f}", "-i", png, "-filter_complex", f"[0:v]{vf},setsar=1,tpad=stop_mode=clone:stop_duration=2[v];{fo}[v][o]overlay=0:0:format=auto[z]", "-map", "[z]", "-an", "-frames:v", str(round(d * FPS)), *ENC, out])
def dur(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
def chunks(s):
    """자막을 읽기 좋은 길이로 나눈다"""
    ps = re.findall(r"[^,.]+(?:[.,](?=\s|$)|[^\s,.]*[.,]\d+[^,.]*)*[,.]?", s); ps = re.split(r"(?<=[.,])\s+", s); out = []
    for p in ps:
        if out and len(out[-1]) + len(p) < 27: out[-1] += " " + p
        else: out.append(p)
    fin = []
    for p in out:
        if len(p) > 34:
            w = p.split(" "); a = ""; k = 0
            while k < len(w) and len(a) + len(w[k]) < len(p) / 2 + 2: a += w[k] + " "; k += 1
            if a.count("{") != a.count("}"):
                while k < len(w) and a.count("{") != a.count("}"): a += w[k] + " "; k += 1
            fin += [a.strip() + "\\N" + " ".join(w[k:])] if k < len(w) else [p]
        else: fin.append(p)
    return fin
def tc(t): h = int(t // 3600); return f"{h}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
def main(out, only=None):
    lines = json.load(open(J + "/lines.json")); t = 0; segs = []; au = []; ev = []; tl = []
    for l in lines:
        n = l["n"]; v = f"{J}/voice/voice_{n:02d}.wav"; vd = dur(v); le = LEAD.get(n, .15); d = round((le + vd + PAD.get(n, .35)) * FPS) / FPS; sc = L[n]; tw = sum(s[2] if s[0] == "M" else s[3] for s in sc); left = round(d * FPS)
        for i, s in enumerate(sc):
            k = left if i == len(sc) - 1 else round(d * FPS * (s[2] if s[0] == "M" else s[3]) / tw); left -= k; p = f"{T}/{n:02d}_{i}.mp4"
            assert k / FPS >= 1.2, (n, i, k)
            key = hashlib.md5(("v2" * (s[0] == "M") + ("d" + str(n) if n in (43, 45) else "") + repr([x if not callable(x) else x.__code__.co_code.hex() + repr(x.__code__.co_consts) for x in s]) + str(k) + str(SRC.get(s[1]))).encode()).hexdigest()
            if not (os.path.exists(p + ".k") and open(p + ".k").read() == key and os.path.exists(p)): piece(s, n, k / FPS, p); open(p + ".k", "w").write(key); print(n, i, flush=True)
            segs.append(p)
        au.append((v, t + le)); cs = chunks(l["text"]); ln = [len(re.sub(r"[\s{}\\N]", "", c)) + 3 for c in cs]; u = t + le
        for c, k in zip(cs, ln):
            e = u + (vd + .15) * k / sum(ln); ev.append((u, e, re.sub(r"\{([^{}]*)\}", r"{\\c&H4FE1FF&}\1{\\c&HFFFFFF&}", c))); u = e
        tl.append({"n": n, "t": t, "d": d}); t += d
    json.dump(tl, open(J + "/timeline.json", "w"))
    ass = "[Script Info]\nScriptType: v4.00+\nPlayResX: 1920\nPlayResY: 1080\nWrapStyle: 2\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\nStyle: D,Noto Sans CJK KR Black,66,&HFFFFFF,&HFFFFFF,&H000000,&H80000000,0,0,0,0,100,100,0,0,1,5,2,2,60,60,54,1\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n"
    ass += "".join(f"Dialogue: 0,{tc(a)},{tc(b)},D,,0,0,0,,{c}\n" for a, b, c in ev); open("/tmp/ev/sub.ass", "w").write(ass)
    open("/tmp/ev/list.txt", "w").write("".join(f"file '{p}'\n" for p in segs))
    mix = np.zeros(int((t + .1) * 48000), np.float32)
    for v, s in au:
        a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", v, "-f", "f32le", "-ac", "1", "-ar", "48000", "-"], capture_output=True).stdout, np.float32); i = int(s * 48000); mix[i:i + len(a)] += a
    mix.tofile("/tmp/ev/voice.f32")
    sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "/tmp/ev/list.txt", "-f", "f32le", "-ar", "48000", "-ac", "1", "-i", "/tmp/ev/voice.f32", "-i", MUS, "-filter_complex",
        f"[0:v]ass=/tmp/ev/sub.ass,fade=t=in:d=0.6,fade=t=out:st={t - 1.2:.2f}:d=1.2[v];[1:a]loudnorm=I=-15:TP=-1.5:LRA=9,aresample=48000[a];[2:a]loudnorm=I=-31:TP=-6,aresample=48000,afade=t=in:d=1.5,afade=t=out:st={t - 3:.2f}:d=3[m];[a][m]amix=inputs=2:duration=first:normalize=0[x]",
        "-map", "[v]", "-map", "[x]", "-t", f"{t:.3f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out]); print("완성", out, round(t / 60, 2), "분")
if __name__ == "__main__": main(sys.argv[1])
