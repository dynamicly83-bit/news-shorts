#!/usr/bin/env python3
"""직업별 딜사이클 롱폼과 쇼츠. 사용: python3 render.py long <out.mp4> | python3 render.py short <번호 1~9> <out.mp4> | thumbs
화면 = 직업 게임 영상(배경) + 상태 그림(PNG)을 시간에 맞춰 바꿔 끼움. 조각은 /tmp/rt/seg 에 저장해 이어서 만든다."""
import hashlib, json, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
J = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, J + "/../game-wowf-eluvitor-long"); import render as r
from render import font, serif, sh, dur
C = r.C; IC = "/tmp/rt/ic/ri_"; T = "/tmp/rt/seg"; os.makedirs(T, exist_ok=True); FPS = 30
GOLD, WHT, RED, GRN, BLU = (255, 214, 70), (255, 255, 255), (255, 92, 80), (120, 230, 120), (110, 190, 255); ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", "30"]
K = {"sunder": ("방어구 가르기", "ability_warrior_sunder"), "ww": ("소용돌이", "ability_whirlwind"), "bt": ("피의 갈증", "spell_nature_bloodlust"), "hs": ("영웅의 일격", "ability_rogue_ambush"), "op": ("제압", "ability_meleedamage"), "spear": ("찌르기 일격", "inv_spear_01"), "bat": ("전투 태세", "ability_warrior_offensivestance"), "ber": ("광폭 태세", "ability_racial_avatar"), "brage": ("피의 분노", "ability_racial_bloodrage"), "cleave": ("회전베기", "ability_warrior_cleave"), "ragep": ("강력한 분노의 물약", "inv_potion_41"),
 "judge": ("심판", "spell_holy_righteousfury"), "holy": ("신성한 일격", "classicon_paladin"), "cons": ("신성화", "spell_holy_innerfire"), "how": ("천벌의 망치", "ability_thunderclap"), "manap": ("일급 마나 물약", "inv_potion_76"), "soc": ("지휘의 문장", "ability_warrior_innerrage"), "sor": ("정의의 문장", "ability_thunderbolt"), "jow": ("지혜의 심판", "spell_holy_righteousnessaura"), "uw": ("분노 봉인 해제", "spell_holy_blessedresillience"), "rune": ("암흑의 룬", "spell_shadow_sealofkings"),
 "snipe": ("저격", "hunter_pvp_snipershot"), "serp": ("독사 쐐기", "ability_hunter_quickshot"), "rapid": ("속사", "ability_hunter_runningshot"), "aim": ("조준 사격", "inv_spear_07"), "arc": ("신비한 사격", "ability_impalingbolt"), "frenzy": ("일급 광기의 물약", "inv_potione_6"), "multi": ("일제 사격", "ability_upgrademoonglaive"), "trap": ("폭발의 덫", "spell_fire_selfdestruct"), "volley": ("연발 사격", "ability_marksmanship"),
 "garr": ("목조르기", "ability_rogue_garrote"), "hemo": ("과다출혈", "spell_shadow_lifedrain"), "mark": ("죽음의 징표", "ability_creature_cursed_02"), "shank": ("찌르기", "ability_theblackarrow"), "rupt": ("파열", "ability_rogue_rupture"), "tea": ("엉겅퀴 차", "inv_drink_milk_05"), "sapper": ("고블린 공병 폭탄", "spell_fire_selfdestruct"),
 "mb": ("정신 분열", "spell_shadow_unholyfrenzy"), "swp": ("어둠의 권능: 고통", "spell_shadow_shadowwordpain"), "dp": ("파멸의 역병", "spell_shadow_devouringplague"), "swd": ("어둠의 권능: 죽음", "spell_shadow_demonicfortitude"), "mf": ("정신의 채찍", "spell_shadow_siphonmana"), "ifocus": ("내면의 집중력", "spell_frost_windwalkon"), "spellp": ("일급 주문 작렬 물약", "inv_potione_4"),
 "fs": ("화염 충격", "spell_fire_flameshock"), "ss": ("폭풍의 일격", "ability_shaman_stormstrike"), "nova": ("불꽃 회오리", "spell_fire_sealoffire"), "es": ("대지 충격", "spell_nature_earthshock"), "lb": ("번개 화살", "spell_nature_lightning"), "far": ("선견자의 분노", "spell_nature_bloodlust"), "magma": ("용암 토템", "spell_fire_selfdestruct"),
 "wrath": ("비전 격노", "ability_mage_netherwindpresence"), "ab": ("비전 작렬", "spell_arcane_blast"), "barr": ("화살 탄막", "ability_mage_missilebarrage"), "am": ("신비한 화살", "spell_nature_starfall"), "fb": ("화염 작렬", "spell_fire_fireball"), "pyro": ("불덩이 작렬", "spell_fire_fireball02"), "ap": ("신비의 마법 강화", "spell_nature_lightning"), "ruby": ("마나 루비", "inv_misc_gem_ruby_01"), "ae": ("신비한 폭발", "spell_nature_wispsplode"),
 "amp": ("저주 증폭", "spell_shadow_contagion"), "boa": ("고통의 파멸", "spell_shadow_curseofsargeras"), "corr": ("부패", "spell_shadow_abominationexplosion"), "sl": ("생명력 착취", "spell_shadow_requiem"), "wrack": ("괴멸", "ability_deathknight_hemorrhagicfever"), "sb": ("어둠의 화살", "spell_shadow_shadowbolt"), "tap": ("생명력 전환", "spell_shadow_burningspirit"), "hell": ("지옥의 불길", "spell_fire_incinerate"),
 "rake": ("갈퀴 발톱", "ability_druid_disembowel"), "shred": ("칼날 발톱", "spell_shadow_vampiricaura"), "rip": ("도려내기", "ability_ghoulfrenzy"), "bite": ("흉포한 이빨", "ability_druid_ferociousbite"), "shift": ("힘의 전환", "spell_druid_displacement"), "cleanse": ("정화", "spell_holy_renew"), "decurse": ("하급 저주 해제", "spell_nature_removecurse")}
TT = {"uw": ["징벌 특성 · 40레벨부터", "근접 공격이 활성화된 문장을", "15초 동안 최대 3중첩 저장합니다.", "다른 문장으로 공격하면 모두 소모되고,", "중첩마다 한 번씩 발동할 기회를 얻습니다."], "ragep": ["사용 효과: 20초 동안 분노가 45~75만큼,", "힘이 60만큼 증가합니다.", "(2분 재사용 대기시간)"], "cons": ["마나 565 · 즉시", "8초 재사용 대기시간", "서 있는 땅을 신성화하여 들어서는 적에게", "8초에 걸쳐 신성 피해를 입힙니다."], "manap": ["사용 효과: 1350~2250의 마나가", "회복됩니다. (2분 재사용 대기시간)"], "rune": ["사용 효과: 생명력 600~1000을 소모하여", "900~1500의 마나를 회복합니다.", "(2분 재사용 대기시간)"],
 "mark": ["마무리 일격 · 10초 재사용 대기시간", "공격으로 입히는 피해의 일부를 저장합니다.", "목조르기와 파열은 2배만큼 저장됩니다.", "6초 후 저장된 피해를 입힙니다."], "tea": ["직업: 도적, 드루이드", "사용 효과: 즉시 100의 기력을 회복합니다.", "(5분 재사용 대기시간)"], "ruby": ["창조 아이템", "사용 효과: 마나가 1000~1200만큼", "회복됩니다. (2분 재사용 대기시간)"],
 "wrack": ["집중 (6초) · 마나 200", "정신을 집중하는 동안 자신의 생명력 착취,", "부패, 고통의 파멸이 피해를 입히는 속도가", "100%만큼 증가합니다."], "shred": ["기력 60 · 표범 변신 필요", "대상을 갈가리 찢어 피해를 입힙니다.", "적의 배후에서 공격해야 합니다."], "shift": ["8초 재사용 대기시간 · 표범 변신 필요", "마나를 40의 기력으로", "즉시 전환합니다."]}
CL = [("분노 전사", "warrior", (199, 156, 110), "태세 전환"), ("징벌 성기사", "paladin", (245, 140, 186), "문장 교체"), ("사격 사냥꾼", "hunter", (171, 212, 115), "번갈아 쏘기"), ("잠행 도적", "rogue", (255, 245, 105), "징표에 몰아넣기"), ("암흑 사제", "priest", (235, 235, 245), "정신 분열과 죽음"), ("고양 주술사", "shaman", (70, 140, 245), "뜨면 바로 번개"), ("비전 마법사", "mage", (105, 204, 240), "마나 채우기"), ("고통 흑마법사", "warlock", (160, 140, 215), "도트 셋, 그다음 괴멸"), ("야성 드루이드", "druid", (255, 140, 40), "등 뒤에서 기력 비우기")]
# 배경 영상: (파일, 자르기 x, y, 너비, 시작초 목록)
BG = {"warrior": ("PgEMvsMALhQ_00546_00848.mp4", .3, .1, .4, [107, 25, 28, 97, 110, 115, 156, 168, 174]), "paladin": ("fJfvHMGBJCk.mp4", .37, .04, .5, [108, 452, 90, 565, 113, 348, 390, 450, 570]), "hunter": ("PUEee3ZdRTg.mp4", .2, .1, .6, [106, 92, 421, 206, 249, 247, 291, 391, 408]), "rogue": ("XOYsCgfII24.mp4", .25, .02, .58, [92, 100, 112, 172, 178, 226, 236, 256, 354]), "priest": ("eBxsm8YHbeU_03000_03800.mp4", .22, .04, .55, [84, 92, 12, 28, 250, 272, 292, 100, 132]), "shaman": ("SvKYRHoXqYo.mp4", .22, .05, .58, [355, 362, 420, 684, 692, 814, 945, 1140, 1535]), "mage": ("23DdPYi_Ydk.mp4", .14, .04, .62, [1, 4, 7, 10, 13, 16, 20, 25, 30]), "warlock": ("bbR_pWQLxXI.mp4", .22, .05, .6, [40, 56, 96, 104, 132, 256, 276, 383, 420]), "druid": ("_d7s_71t1_4.mp4", .22, .16, .58, [40, 690, 770, 925, 296, 733, 773, 336, 694]), "raid": ("OqyNpTiYqSw.mp4", .33, .06, .48, [455, 360, 420, 364, 496, 375, 458, 368, 502, 440])}
V = {"warrior": [("C",), ("S", ["sunder", "ww", "bt"]), ("S", ["ww", "bt", "+", "hs"], "쿨마다", "쿨마다", "남는 분노"), ("K", "태세 전환"), ("S", ["ber", "bat", "op", "ber"]), ("R", "op", (9, 10), (2, 10)), ("X", ("S", ["brage", "ragep"]), ("T", "ragep")), ("G", ["hs", "cleave"]), ("E", "분노는 비우고", "태세는 바꾸고")],
 "paladin": [("X", ("C",), ("S", ["judge", "soc"], "먼저 넣고", "바로 켜기")), ("O", ["judge", "holy", "cons"]), ("K", "문장 교체"), ("T", "uw"), ("U",), ("X", ("S", ["sor", "soc"], "1번만 때리고", "바로 복귀"), ("B",), .47), ("X", ("T", "cons"), ("J",), .33), ("X", ("M", "상위 20명 중 15명", "spellp"), ("X", ("M", "적의 생명력이 낮아지면", "how"), ("G", ["cons"]), .55), .54), ("E", "문장을 바꿔야", "딜이 터진다")],
 "hunter": [("C", "snipe"), ("S", ["snipe", "serp", "rapid"]), ("A", ["aim", "arc"]), ("S", ["snipe", "serp"], "돌아오면 먼저", "꺼지기 전에"), ("K", "조준 사격"), ("M", "자리부터 미리 잡기", "aim"), ("R", "frenzy", (8, 10), (1, 10)), ("G", ["trap", "multi", "volley"]), ("E", "조준, 신비한 사격", "번갈아 쏠 것")],
 "rogue": [("C", "garr"), ("S", ["hemo", "mark", "shank"]), ("T", "mark"), ("S", ["garr", "rupt", "mark"], "두 배 저장", "두 배 저장", "그다음"), ("K", "기력"), ("M", "기력이 없으면 저장할 피해도 없다", "mark"), ("X", ("T", "tea"), ("R", "tea", (10, 10), (3, 10))), ("G", ["sapper"]), ("E", "징표에", "전부 쏟아부을 것")],
 "priest": [("C", "mb"), ("S", ["swp", "dp", "swd"]), ("M", "나머지 시간은", "mf"), ("S", ["mb", "mf"], "항상 먼저", "그다음"), ("K", "어둠의 권능: 죽음"), ("N", "swd", "3.2", "0.5"), ("S", ["spellp", "ifocus"], "초반에 한 번", "마나 절약"), ("G", ["swp"]), ("E", "정신 분열과 죽음을", "놀리지 말 것")],
 "shaman": [("S", ["magma", "fs"], "토템 먼저", "시작"), ("S", ["ss", "nova", "es"]), ("S", ["fs", "es"], "꺼지기 전에", "나머지 충격"), ("K", "번개 화살"), ("M", "소용돌이 준비가 뜨면", "lb"), ("N", "lb", "4.7", "2.6"), ("S", ["far", "+", "frenzy"], "폭딜 구간", "같이"), ("G", ["magma", "nova"]), ("E", "번개가 뜨면", "바로 쏠 것")],
 "mage": [("S", ["wrath", "ab"]), ("S", ["ab", "barr", "am"], "쌓다가", "뜨면", "쏟아 내기"), ("S", ["fb", "pyro"], "사이사이", "열기가 쌓이면"), ("M", "중첩이 오르면", "ap"), ("K", "마나"), ("M", "마나가 마르면 전부 멈춘다", "ab"), ("X", ("T", "ruby"), ("R", "ruby", (7, 10), (1, 10))), ("G", ["ae"]), ("E", "마나를 채워야", "딜이 나온다")],
 "warlock": [("C", "boa"), ("S", ["amp", "boa", "corr", "sl"]), ("M", "셋 다 걸렸으면", "wrack"), ("T", "wrack"), ("S", ["sb", "wrack"], "뜨면 쏘고", "다시 괴멸"), ("K", "마나 채우는 시간"), ("X", ("N", "tap", "0.4", "1.6"), ("T", "rune")), ("G", ["hell"]), ("E", "도트 셋 걸고", "괴멸할 것")],
 "druid": [("M", "적의 등 뒤부터 잡기", "shred"), ("T", "shred"), ("S", ["rake", "shred", "rip"]), ("M", "출혈 두 개가 돌고 있으면", "bite"), ("K", "기력 회복"), ("T", "shift"), ("X", ("T", "tea"), ("R", "tea", (10, 10), (0, 8))), ("G", ["sapper"]), ("E", "등 뒤에서 기력을", "비우고 또 채울 것")]}
IN = [("H", "딜이 안 나온다면", "장비 탓은 잠깐"), ("Z", ["sunder", "judge", "aim", "mark", "mb", "ss", "ab", "wrack", "shred"], "상위 유저의 실제 순서"), ("H", "기준은 보스 하나", "적이 여럿일 때는 한 줄씩"), ("Y", 0), ("H", "갈리는 한 가지", "상위와 하위의 차이"), ("H", "공통 비결은", "?  /  90")]
OUT = [("H", "9개 직업 공통 비결", "?"), ("Q", 69, 90, "상위 유저"), ("Q", 5, 88, "하위 유저"), ("S", ["ragep", "frenzy", "spellp"], "", "", ""), ("H", "폭딜 기술과 함께 한 번", "쿨이 돌면 또 한 번"), ("S", ["cleanse", "decurse"], "맡은 일이", "먼저입니다"), ("Y", 1), ("H", "패치 뒤에도", "새 기록으로 다시")]
# ---------- 그리기: 상태 목록 [(시작 비율, 그림)] ----------
class Lay:
    def __init__(s, w, h): s.w, s.h = w, h; s.v = h > w; s.cx = w // 2 - (30 if s.v else 0); s.cy = 835 if s.v else 470
def cv(L): return Image.new("RGBA", (L.w, L.h), (0, 0, 0, 0))
def tx(d, x, y, s, f, c=WHT, sw=6, a="mm"): d.text((x, y), s, font=f, fill=c, anchor=a, stroke_width=sw, stroke_fill=(0, 0, 0))
def fit(d, s, fam, size, mw):
    f = fam("Black", size)
    while d.textlength(s, font=f) > mw and size > 24: size -= 2; f = fam("Black", size)
    return f
def icon(im, k, x, y, s, on=True, c=GOLD):
    i = Image.open(IC + (K[k][1] if k in K else k) + ".jpg").convert("RGB").crop((3, 3, 53, 53)).resize((s, s), Image.LANCZOS).filter(ImageFilter.UnsharpMask(4, 90)); d = ImageDraw.Draw(im); b = 7
    if not on: i = Image.fromarray((np.array(i) * .38).astype(np.uint8))
    d.rounded_rectangle((x - s // 2 - b, y - s // 2 - b, x + s // 2 + b, y + s // 2 + b), 14, fill=(c if on else (90, 90, 95)) + (255,)); im.paste(i, (x - s // 2, y - s // 2))
def panel(im, x0, y0, x1, y1, a=196, o=None): a = int(a * .74); t = cv_like(im); ImageDraw.Draw(t).rounded_rectangle((x0, y0, x1, y1), 26, fill=(8, 10, 20, a), outline=(o + (255,)) if o else None, width=5); im.alpha_composite(t)
def cv_like(im): return Image.new("RGBA", im.size, (0, 0, 0, 0))
def seq(L, ks, subs, hi=None, upto=99):
    im = cv(L); d = ImageDraw.Draw(im); real = [k for k in ks if k != "+"]; n = len(real)
    if L.v:
        s = 150 if n < 4 else 128; gap = s + 58; y0 = L.cy - (n - 1) * gap // 2; panel(im, 70, y0 - s // 2 - 45, L.w - 130, y0 + (n - 1) * gap + s // 2 + 45)
        for i, k in enumerate(real):
            y = y0 + i * gap; on = (i <= upto) and (hi is None or hi == i); d = ImageDraw.Draw(im)
            icon(im, k, 200, y, s, on); sub = subs[i] if i < len(subs) else ""; nm = K[k][0]; f = fit(d, nm, font, 66, 560); tx(d, 310, y - (24 if sub else 0), nm, f, WHT if on else (150, 150, 155), 5, "lm")
            if sub: tx(d, 312, y + 44, sub, font("Black", 40), GOLD if on else (130, 125, 100), 4, "lm")
            if i < n - 1: tx(d, 200, y + gap // 2, "+" if "+" in ks and ks[ks.index(k) + 1] == "+" else "▼", font("Black", 34), GOLD, 3)
    else:
        s = 210 if n < 4 else 180; gap = 430 if n < 4 else 372; x0 = L.cx - (n - 1) * gap // 2; panel(im, x0 - 215, L.cy - 215, x0 + (n - 1) * gap + 215, L.cy + 250)
        for i, k in enumerate(real):
            x = x0 + i * gap; on = (i <= upto) and (hi is None or hi == i); d = ImageDraw.Draw(im); icon(im, k, x, L.cy - 40, s, on); nm = K[k][0]; f = fit(d, nm, font, 54, gap - 40); tx(d, x, L.cy + 125, nm, f, WHT if on else (150, 150, 155), 5); sub = subs[i] if i < len(subs) else ""
            if sub: tx(d, x, L.cy + 195, sub, font("Black", 42), GOLD if on else (130, 125, 100), 4)
            if i < n - 1: tx(d, x + gap // 2, L.cy - 40, "+" if "+" in ks and ks[ks.index(k) + 1] == "+" else "▶", font("Black", 62), GOLD, 4)
    return im
def tip(L, k):
    im = cv(L); w = 940 if L.v else 1240; x0 = L.cx - w // 2; ls = TT[k]; lh = 64; h = 170 + lh * len(ls) + 40; y0 = L.cy - h // 2; panel(im, x0, y0, x0 + w, y0 + h, 238, (120, 130, 165)); d = ImageDraw.Draw(im); icon(im, k, x0 + 100, y0 + 92, 116); d = ImageDraw.Draw(im); tx(d, x0 + 190, y0 + 92, K[k][0], fit(d, K[k][0], font, 66, w - 240), WHT, 4, "lm")
    for i, l in enumerate(ls):
        c = GOLD if re.search("3중첩|한 번씩|재사용|2배|100%|배후|40의|즉시 100|1000~|1350|900~|60만큼", l) else (225, 228, 235); tx(d, x0 + 44, y0 + 200 + i * lh, l, fit(d, l, font, 46, w - 80), c, 3, "lm")
    return im
def ratio(L, k, a, b, n=99):
    im = cv(L); w = 940 if L.v else 1300; x0 = L.cx - w // 2; y0 = L.cy - 260; panel(im, x0, y0, x0 + w, y0 + 540); d = ImageDraw.Draw(im); icon(im, k, x0 + 100, y0 + 90, 110); d = ImageDraw.Draw(im); tx(d, x0 + 180, y0 + 90, K[k][0] + " 쓴 사람", fit(d, K[k][0] + " 쓴 사람", font, 60, w - 220), GOLD, 5, "lm")
    for j, (q, nm, c) in enumerate(((a, "상위", GRN), (b, "하위", RED))):
        y = y0 + 240 + j * 190
        if j * 2 > n: continue
        tx(d, x0 + 40, y, nm, font("Black", 60), c, 5, "lm"); sx = x0 + 190; st = (w - 190 - (320 if not L.v else 230)) / 10
        for i in range(q[1]): x = sx + i * st + st / 2; f = c if i < q[0] else (70, 72, 80); d.ellipse((x - 16, y - 50, x + 16, y - 18), fill=f); d.rounded_rectangle((x - 24, y - 12, x + 24, y + 48), 14, fill=f)
        tx(d, x0 + w - 30, y, f"{q[1]}명 중 {q[0]}명" if not L.v else f"{q[0]}/{q[1]}", font("Black", 46 if not L.v else 64), WHT, 5, "rm")
    return im
def nums(L, k, a, b, n=99):
    im = cv(L); w = 940 if L.v else 1200; x0 = L.cx - w // 2; y0 = L.cy - 260; panel(im, x0, y0, x0 + w, y0 + 520); d = ImageDraw.Draw(im); icon(im, k, x0 + 100, y0 + 90, 110); d = ImageDraw.Draw(im); tx(d, x0 + 180, y0 + 90, K[k][0] + " · 1분에", fit(d, K[k][0] + " · 1분에", font, 60, w - 220), GOLD, 5, "lm"); m = max(float(a), float(b))
    for j, (q, nm, c) in enumerate(((a, "상위", GRN), (b, "하위", RED))):
        y = y0 + 240 + j * 170; tx(d, x0 + 40, y, nm, font("Black", 60), c, 5, "lm"); bw = (w - 440) * float(q) / m; d.rounded_rectangle((x0 + 190, y - 46, x0 + 190 + max(24, bw), y + 46), 12, fill=c); tx(d, x0 + w - 30, y, q + "번", font("Black", 70), WHT, 6, "rm")
    return im
def key(L, s, c, n=99):
    im = cv(L); w = 920 if L.v else 1300; x0 = L.cx - w // 2; panel(im, x0, L.cy - 230, x0 + w, L.cy + 210, 225, c); d = ImageDraw.Draw(im); g = font("Black", 60); lw = d.textlength("갈리는 한 가지", font=g); d.rounded_rectangle((L.cx - lw / 2 - 44, L.cy - 282, L.cx + lw / 2 + 44, L.cy - 178), 50, fill=RED); d.text((L.cx, L.cy - 230), "갈리는 한 가지", font=g, fill=WHT, anchor="mm")
    if n > 0: tx(d, L.cx, L.cy + 10, s, fit(d, s, serif, 170, w - 90), GOLD, 8)
    return im
def head(L, a, b, n=99, c=GOLD):
    im = cv(L); d = ImageDraw.Draw(im); mw = 940 if L.v else 1600; tx(d, L.cx, L.cy - 90, a, fit(d, a, serif, 130, mw), WHT, 9)
    if n > 0: tx(d, L.cx, L.cy + 90, b, fit(d, b, serif, 150, mw), c, 9)
    return im
def msg(L, s, k, n=99):
    im = cv(L); d = ImageDraw.Draw(im); w = 940 if L.v else 1400; panel(im, L.cx - w // 2, L.cy - 280, L.cx + w // 2, L.cy + 270); d = ImageDraw.Draw(im); tx(d, L.cx, L.cy - 190, s, fit(d, s, font, 72, w - 70), GOLD, 6)
    if n > 0: icon(im, k, L.cx, L.cy + 10, 230); tx(ImageDraw.Draw(im), L.cx, L.cy + 195, K[k][0], font("Black", 68), WHT, 6)
    return im
def endc(L, a, b, cl, n=99):
    im = cv(L); w = 920 if L.v else 1300; panel(im, L.cx - w // 2, L.cy - 240, L.cx + w // 2, L.cy + 250, 232, cl[2]); d = ImageDraw.Draw(im); icon(im, "classicon_" + cl[1], L.cx, L.cy - 230, 130, True, cl[2]); d = ImageDraw.Draw(im); tx(d, L.cx, L.cy - 40, a, fit(d, a, serif, 110, w - 80), WHT, 7)
    if n > 0: tx(d, L.cx, L.cy + 115, b, fit(d, b, serif, 124, w - 80), GOLD, 8)
    return im
def title(L, cl, k=None):
    im = cv(L); d = ImageDraw.Draw(im); icon(im, "classicon_" + cl[1], L.cx, L.cy - 190, 250, True, cl[2]); d = ImageDraw.Draw(im); tx(d, L.cx, L.cy + 55, cl[0], serif("Black", 170 if not L.v else 150), cl[2], 9); tx(d, L.cx, L.cy + 200, "이대로만 누르세요", font("Black", 72), WHT, 6); return im
def aoe(L, ks, upto):
    im = seq(L, ks, [], None, upto); d = ImageDraw.Draw(im); y = (L.cy - ((len(ks) - 1) * 208 // 2) - 75 - 45) if L.v else L.cy - 215; g = font("Black", 56); s = "적이 여럿일 때"; w = d.textlength(s, font=g); d.rounded_rectangle((L.cx - w / 2 - 44, y - 50, L.cx + w / 2 + 44, y + 50), 48, fill=BLU); d.text((L.cx, y), s, font=g, fill=(8, 14, 30), anchor="mm"); return im
def grid(L, mode, upto=99):
    im = cv(L); panel(im, 180, 60, 1740, 880, 205); d = ImageDraw.Draw(im)
    for i, cl in enumerate(CL):
        x = 180 + 520 * (i % 3) + 260; y = 60 + 273 * (i // 3) + 137
        if i > upto: continue
        icon(im, "classicon_" + cl[1], x, y - 40, 120, True, cl[2]); d = ImageDraw.Draw(im); tx(d, x, y + 58, cl[0] if not mode else cl[3], fit(d, cl[3] if mode else cl[0], font, 46, 500), cl[2] if not mode else GOLD, 5)
    return im
def bigq(L, a, b, s, n):
    im = cv(L); d = ImageDraw.Draw(im); c = GRN if a > 20 else RED; tx(d, L.cx, L.cy - 250, s, font("Black", 90), c, 7)
    if n > 0: tx(d, L.cx, L.cy - 20, f"{b}명 중 {a}명", font("Black", 230), WHT, 10); tx(d, L.cx, L.cy + 190, "전투 중 폭딜 물약을 마신 사람", font("Black", 66), GOLD, 6)
    return im
def seal(L, u):   # 지휘의 문장 3중첩 → 정의의 문장 교체 → 한꺼번에 발동. u = 0~2 중첩, 3 교체, 4 발동
    im = cv(L); v = L.v; x0, x1 = (70, L.w - 130) if v else (L.cx - 760, L.cx + 760); y0, y1 = (L.cy - 325, L.cy + 380) if v else (L.cy - 330, L.cy + 290); panel(im, x0, y0, x1, y1); cx = (x0 + x1) // 2; d = ImageDraw.Draw(im); g = font("Black", 44); s = "느린 양손 무기 기준"; w = d.textlength(s, font=g); d.rounded_rectangle((cx - w / 2 - 36, y0 - 40, cx + w / 2 + 36, y0 + 40), 38, fill=BLU); d.text((cx, y0), s, font=g, fill=(8, 14, 30), anchor="mm"); q = 230 if v else 380; yi = y0 + (185 if v else 180); sz = 190 if v else 210
    for i, (k, on, nm) in enumerate((("soc", u < 3, "3번 때리기"), ("sor", u > 2, "바꿔서 1번"))):
        x = cx + (2 * i - 1) * q; icon(im, k, x, yi, sz, on); d = ImageDraw.Draw(im); tx(d, x, yi + sz // 2 + 55, K[k][0], font("Black", 58), WHT if on else (150, 150, 155), 5); tx(d, x, yi + sz // 2 + 118, nm, font("Black", 46), GOLD if on else (130, 125, 100), 4)
    tx(d, cx, yi, "▶", font("Black", 74), GOLD if u > 2 else (110, 110, 115), 4); yb = y1 - (130 if v else 95)
    if u < 4:
        for i in range(3):
            x = cx + (i - 1) * 190; on = i <= u; d.rounded_rectangle((x - 78, yb - 52, x + 78, yb + 52), 22, fill=GOLD if on else (62, 64, 74), outline=(0, 0, 0), width=5); d.text((x, yb), str(i + 1), font=font("Black", 72), fill=(30, 20, 5) if on else (120, 122, 130), anchor="mm")
    else: s = "3번 한꺼번에 터질 기회!"; f = fit(d, s, font, 84, x1 - x0 - 110); w = d.textlength(s, font=f); d.rounded_rectangle((cx - w / 2 - 40, yb - 68, cx + w / 2 + 40, yb + 68), 30, fill=RED, outline=GOLD, width=6); d.text((cx, yb), s, font=f, fill=WHT, anchor="mm")
    return im
def pops(L):   # 실제 기록에서 가장 크게 터진 순간
    im = cv(L); w = 900 if L.v else 1300; x0 = L.cx - w // 2; y0, y1 = L.cy - 325, L.cy + 330; panel(im, x0, y0, x0 + w, y1); d = ImageDraw.Draw(im); tx(d, L.cx, y0 + 70, "실제 기록, 한 번에 터진 순간", fit(d, "실제 기록, 한 번에 터진 순간", font, 62, w - 80), WHT, 5)
    for i, q in enumerate(("1,980", "1,981", "2,010")): tx(d, L.cx + (i - 1) * (w // 3 - 10), y0 + 235 + (0 if i != 1 else -22), q, font("Black", 122 if not L.v else 84), (255, 232, 60), 10)
    tx(d, L.cx, y0 + 370, "지휘의 문장 3번", font("Black", 50), GOLD, 5); s = "평타까지 7,330!"; f = fit(d, s, font, 118, w - 110); q = d.textlength(s, font=f); d.rounded_rectangle((L.cx - q / 2 - 44, y1 - 210, L.cx + q / 2 + 44, y1 - 40), 32, fill=RED, outline=GOLD, width=6); d.text((L.cx, y1 - 125), s, font=f, fill=WHT, anchor="mm"); return im
def bars(L, n=99):
    im = cv(L); w = 940 if L.v else 1300; x0 = L.cx - w // 2; y0 = L.cy - 290; panel(im, x0, y0, x0 + w, y0 + 610); d = ImageDraw.Draw(im); tx(d, L.cx, y0 + 75, "한 방 피해, 상위 20명 평균", fit(d, "한 방 피해, 상위 20명 평균", font, 62, w - 80), GOLD, 5)
    for j, (nm, q, c) in enumerate((("평소", 1242, (150, 160, 180)), ("문장 교체", 3157, GRN))):
        y = y0 + 175 + j * 200
        if j > n: continue
        tx(d, x0 + 40, y, nm, font("Black", 54), c, 5, "lm"); d.rounded_rectangle((x0 + 40, y + 42, x0 + 40 + (w - 320) * q / 3157, y + 116), 14, fill=c); tx(d, x0 + w - 36, y + 78, f"{q:,}", font("Black", 78), WHT, 6, "rm")
    if n > 1: tx(d, L.cx, y0 + 548, "약 2.5배", font("Black", 66), GOLD, 6)
    return im
def manab(L, f):   # 지혜의 심판 + 남은 마나 막대
    im = cv(L); w = 940 if L.v else 1300; x0 = L.cx - w // 2; y0 = L.cy - 270; panel(im, x0, y0, x0 + w, y0 + 560); d = ImageDraw.Draw(im); icon(im, "jow", x0 + 110, y0 + 110, 130); d = ImageDraw.Draw(im); tx(d, x0 + 205, y0 + 82, "지혜의 심판", font("Black", 66), WHT, 5, "lm"); s = "이 적을 공격하면 일정 확률로 마나 59 회복"; tx(d, x0 + 207, y0 + 152, s, fit(d, s, font, 42, w - 250), GOLD, 4, "lm")
    q = "상위 20명 평균, 전투 " + ("시작" if f == 1 else "끝" if f < .7 else "중"); tx(d, x0 + 40, y0 + 270, q, fit(d, q, font, 54, w - 80), WHT, 5, "lm"); a, b, y = x0 + 40, x0 + w - 40, y0 + 330; d.rounded_rectangle((a, y, b, y + 110), 20, fill=(30, 36, 60), outline=(0, 0, 0), width=5); d.rounded_rectangle((a + 6, y + 6, a + 6 + (b - a - 12) * f, y + 104), 16, fill=(50, 120, 255)); tx(d, (a + b) // 2, y + 55, f"마나 {round(f * 100)}%", font("Black", 72), WHT, 6)
    if f < .7: tx(d, L.cx, y0 + 505, "평균 68%가 남았다", font("Black", 58), GOLD, 5)
    return im
def states(L, v, cl):
    t = v[0]
    if t == "B": return [(0, bars(L, 0)), (.3, bars(L, 1)), (.55, bars(L))]
    if t == "J": return [(p, manab(L, f)) for p, f in ((0, 1), (.18, .9), (.3, .8), (.42, .68))]
    if t == "U": return [(p, seal(L, i)) for i, p in enumerate((0, .11, .21, .34, .6))] + [(.75, pops(L))]
    if t == "X": a, b = states(L, v[1], cl), states(L, v[2], cl); m = v[3] if len(v) > 3 else .42; return [(p * m, i) for p, i in a] + [(m + p * (1 - m), i) for p, i in b]
    if t == "S": n = len([k for k in v[1] if k != "+"]); return [(i * .72 / n, seq(L, v[1], v[2:], None, i)) for i in range(n)]
    if t == "O": return [(i / 7, seq(L, v[1], v[2:], i % 3 if i < 6 else None)) for i in range(7)]
    if t == "A": return [(i / 6, seq(L, v[1], v[2:], i % 2)) for i in range(6)]
    if t == "T": return [(0, tip(L, v[1]))]
    if t == "R": return [(0, ratio(L, v[1], v[2], v[3], 0)), (.5, ratio(L, v[1], v[2], v[3]))]
    if t == "N": return [(0, nums(L, v[1], v[2], v[3]))]
    if t == "K": return [(0, key(L, v[1], cl[2], 0)), (.42, key(L, v[1], cl[2]))]
    if t == "H": return [(0, head(L, v[1], v[2], 0)), (.45, head(L, v[1], v[2]))]
    if t == "M": return [(0, msg(L, v[1], v[2], 0)), (.35, msg(L, v[1], v[2]))]
    if t == "E": return [(0, endc(L, v[1], v[2], cl, 0)), (.42, endc(L, v[1], v[2], cl))]
    if t == "C": return [(0, title(L, cl))] if len(v) < 2 else [(0, title(L, cl)), (.6, msg(L, "첫 버튼", v[1]))]
    if t == "G": return [(i * .6 / len(v[1]), aoe(L, v[1], i)) for i in range(len(v[1]))]
    if t == "Y": return [(i * .085, grid(L, v[1], i)) for i in range(9)]
    if t == "Q": return [(0, bigq(L, v[1], v[2], v[3], 0)), (.4, bigq(L, v[1], v[2], v[3], 1))]
    if t == "Z":
        def g(u):
            im = cv(L); panel(im, 90, L.cy - 220, 1830, L.cy + 190); d = ImageDraw.Draw(im); tx(d, L.cx, L.cy - 140, v[2], font("Black", 72), GOLD, 6)
            for i, k in enumerate(v[1]): icon(im, k, 190 + i * 193, L.cy + 40, 140, i <= u)
            return im
        return [(i * .09, g(i)) for i in range(9)]
def chrome(L, cl, stage):
    im = cv(L); d = ImageDraw.Draw(im)
    if L.v:
        a = Image.new("L", (1, L.h), 0); [a.putpixel((0, y), int(max(0, 90 - y * .18))) for y in range(L.h)]; im.paste((5, 6, 14, 255), (0, 0), a.resize((L.w, L.h))); d = ImageDraw.Draw(im); icon(im, "classicon_" + cl[1], 540, 236, 118, True, cl[2]); d = ImageDraw.Draw(im); hf = fit(d, cl[0] + " 딜사이클", font, 84, 780); hw = d.textlength(cl[0] + " 딜사이클", font=hf) / 2 + 40; d.rounded_rectangle((540 - hw, 306, 540 + hw, 426), 30, fill=(8, 10, 20, 205), outline=cl[2] + (255,), width=5); tx(d, 540, 366, cl[0] + " 딜사이클", hf, WHT, 5); return im
    a = Image.new("L", (1, L.h), 0); [a.putpixel((0, y), int(max(0, (y - 860) * .4))) for y in range(L.h)]; im.paste((5, 6, 14, 255), (0, 0), a.resize((L.w, L.h)))
    if cl:
        d = ImageDraw.Draw(im); g = font("Black", 46); s = cl[0]; w = d.textlength(s, font=g); d.rounded_rectangle((40, 36, 150 + w, 128), 20, fill=(8, 10, 20, 220), outline=cl[2], width=4); icon(im, "classicon_" + cl[1], 90, 82, 60, True, cl[2]); ImageDraw.Draw(im).text((134, 82), s, font=g, fill=WHT, anchor="lm")
    return im
def lift(f, ss, n, crop):   # 장면마다 평균 밝기를 재서 화면이 답답하지 않게 끌어올린다
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0, ss):.2f}", "-t", f"{max(1, n / 30):.2f}", "-i", f, "-vf", f"fps=1,crop={crop},scale=48:48,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    m = np.frombuffer(b, np.uint8) / 255.; g = 1.0
    while g < 2.5 and (m ** (1 / g)).mean() < .43: g += .05
    return g
def piece(L, bg, ss, sts, ch, n, out, pre=0):
    f, x, y, w = BG[bg][:4]; iw, ih = r.size(C + f); fd = dur(C + f); ss = min(ss, fd - n / 30 - 1)
    if L.v: chh = int(ih * w * 16 / 9 * 9 / 16) // 2 * 2; chh = min(int(iw * w * 9 / 16), ih) // 2 * 2; cw = int(chh * 9 / 16) // 2 * 2; cx = int(iw * (x + w / 2) - cw / 2)
    else: cw = int(iw * w) // 2 * 2; chh = int(cw * 9 / 16) // 2 * 2; cx = int(iw * x)
    gm = lift(C + f, ss, n, f"{cw}:{chh}:{cx}:{min(int(ih * y), ih - chh)}"); ins = ["-ss", f"{max(0, ss):.2f}", "-t", f"{n / 30 + .3:.3f}", "-i", C + f]; ims = [ch] + [i for _, i in sts]; d = n / 30; fc = f"[0:v]crop={cw}:{chh}:{cx}:{min(int(ih * y), ih - chh)},fps=30,tpad=stop_mode=clone:stop_duration=3,scale={L.w // 2}:{L.h // 2}:flags=bicubic,gblur=sigma=0.8,eq=gamma={gm:.2f}:saturation={1.15 + (gm - 1) * .35:.2f},eq=contrast={1.05 + (gm - 1) * .22:.2f}:brightness={(gm - 1) * .025:.3f},scale={int(L.w * 1.08) // 2 * 2}:{int(L.h * 1.08) // 2 * 2}:flags=bilinear,crop={L.w}:{L.h}:'{L.w * .08:.0f}*min(t/7,1)':'{L.h * .04:.0f}',setsar=1[v0];"
    for i, im in enumerate(ims):
        p = f"{out[:-4]}_{i}.png"; im.save(p, compress_level=1); a = 0 if i == 0 else pre + sts[i - 1][0] * (d - pre); b = d + 1 if i in (0, len(ims) - 1) else pre + sts[i][0] * (d - pre) + .22; ins += ["-loop", "1", "-framerate", "30", "-t", f"{d + .3:.3f}", "-i", p]
        fc += f"[{i + 1}:v]format=rgba" + (f",fade=t=in:st={a:.2f}:d=0.2:alpha=1" if i > 0 and a > .01 else "") + f"[o{i}];[v{i}][o{i}]overlay=0:0:enable='between(t,{a:.2f},{b:.2f})'[v{i + 1}];"
    sh(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", fc[:-1], "-map", f"[v{len(ims)}]", "-an", "-frames:v", str(n), *ENC, out])
    for i in range(len(ims)): os.remove(f"{out[:-4]}_{i}.png")
NUM = [("상위 스무 명 중 열다섯 명", "상위 20명 중 15명"), ("평균 두 배 반", "평균 2.5배"), ("일 분에 네 번", "1분에 4번"), ("하위는 두 번", "하위는 2번"), ("세 번 때리고", "3번 때리고"), ("바꿔서 한 번", "바꿔서 1번"), ("최대 세 번까지", "최대 3번까지"), ("구십 명 중 예순아홉 명", "90명 중 69명"), ("여든여덟 명 중 다섯 명", "88명 중 5명"), ("상위 열 명 중 아홉 명", "상위 10명 중 9명"), ("하위는 두 명", "하위는 2명"), ("팔 초", "8초"), ("여덟 명", "8명"), ("하위는 한 명", "하위는 1명"), ("육 초", "6초"), ("기력 백을", "기력 100을"), ("열 명 전원", "10명 전원"), ("하위는 세 명", "하위는 3명"), ("분당 세 번", "분당 3번"), ("이 분 뒤", "2분 뒤"), ("일곱 명", "7명"), ("기력 사십", "기력 40"), ("이 세 개를", "이 3개를"), ("도트 세 개", "도트 3개")]
def cap(s):
    for a, b in NUM: s = s.replace(a, b)
    return s
def trim(f):
    os.makedirs("/tmp/rt/v", exist_ok=True); o = "/tmp/rt/v/" + ("s_" if "rotation-shorts" in f else "l_") + os.path.basename(f)
    if not os.path.exists(o) or os.path.getmtime(o) < os.path.getmtime(f):
        a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-f", "f32le", "-ac", "1", "-ar", "48000", "-"], capture_output=True).stdout, np.float32); h = 480; e = np.array([np.sqrt((a[i:i + h] ** 2).mean()) for i in range(0, len(a) - h, h)]); k = np.where(e > 10 ** (-46 / 20))[0]; i0 = max(0, (k[0] - 7) * h); i1 = min(len(a), (k[-1] + 16) * h); b = a[i0:i1].copy(); b[:240] *= np.linspace(0, 1, 240); b[-1440:] *= np.linspace(1, 0, 1440)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", "48000", "-ac", "1", "-i", "-", o], input=b.tobytes(), check=True)
    return o
def cached(L, bg, ss, v, cl, ch, n, name, pre=0):
    p = f"{T}/{name}.mp4"; h = hashlib.md5(repr((L.w, BG[bg][:4], ss, v, cl, n, pre, open(__file__).read().split("NUM = [")[0][2000:] if os.environ.get("STRICT") else VER)).encode()).hexdigest()
    if not (os.path.exists(p) and os.path.exists(p + ".k") and open(p + ".k").read() == h): piece(L, bg, ss, states(L, v, cl), ch, n, p, pre); open(p + ".k", "w").write(h); print(name, end=" ", flush=True)
    return p
VER = 4
def finish(L, segs, au, ev, t, out, style, mus_ss):
    ass = f"[Script Info]\nScriptType: v4.00+\nPlayResX: {L.w}\nPlayResY: {L.h}\nWrapStyle: 2\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\nStyle: D,Noto Sans CJK KR Black,{style},1\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n" + "".join(f"Dialogue: 0,{r.tc(a)},{r.tc(b)},D,,0,0,0,,{cap(c)}\n" for a, b, c in ev)
    q = out[:-4]; open(q + ".ass", "w").write(ass); open(q + ".txt", "w").write("".join(f"file '{p}'\n" for p in segs)); mix = np.zeros(int((t + .1) * 48000), np.float32)
    for v, s in au: a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", v, "-f", "f32le", "-ac", "1", "-ar", "48000", "-"], capture_output=True).stdout, np.float32); i = int(s * 48000); a = a[:len(mix) - i]; mix[i:i + len(a)] += a
    mix.tofile(q + ".f32")
    sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", q + ".txt", "-f", "f32le", "-ar", "48000", "-ac", "1", "-i", q + ".f32", "-ss", str(mus_ss), "-i", r.MUS, "-filter_complex", f"[0:v]ass={q}.ass[v];[1:a]loudnorm=I=-15:TP=-1.5,aresample=48000[a];[2:a]loudnorm=I=-29:TP=-6,aresample=48000,afade=t=in:d=0.6,afade=t=out:st={t - 2:.2f}:d=2[m];[a][m]amix=inputs=2:duration=first:normalize=0[x]", "-map", "[v]", "-map", "[x]", "-t", f"{t:.3f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out])
    for e in (".f32", ".ass", ".txt"): os.remove(q + e)
def subs(ev, text, u, vd, v):
    cs = r.chunks(text) if not v else vchunks(text); ln = [len(re.sub(r"[\s\\N]", "", c)) + 3 for c in cs]
    for c, k in zip(cs, ln): e = u + (vd + .12) * k / sum(ln); ev.append((u, e, c)); u = e
def vchunks(s, m=13):
    s = cap(s); out = []
    for p in re.split(r"(?<=[.,])\s+", s):
        w = p.split(); ls = [""]
        for x in w: 
            if len(ls[-1] + x) > m and ls[-1]: ls.append("")
            ls[-1] = (ls[-1] + " " + x).strip()
        if len(ls) > 1 and len(ls[-1]) < 4 and " " in ls[-2]: a, b = ls[-2].rsplit(" ", 1); ls[-2:] = [a, b + " " + ls[-1]]
        for i in range(0, len(ls), 2): out.append("\\N".join(ls[i:i + 2]))
    m2 = []
    for c in out:
        if m2 and len(m2[-1]) + len(c) < 15 and "\\N" not in m2[-1] + c: m2[-1] += " " + c
        else: m2.append(c)
    return m2
def longform(out):
    L = Lay(1920, 1080); lines = json.load(open(J + "/lines.json")); t = 0; segs, au, ev, tl = [], [], [], {}; secs = ["intro"] + ["전사", "성기사", "사냥꾼", "도적", "사제", "주술사", "마법사", "흑마법사", "드루이드"] + ["outro"]; cnt = {}
    for n, l in enumerate(lines, 1):
        s = secs.index(l["sec"]); i = cnt.get(s, 0); cnt[s] = i + 1; cl = CL[s - 1] if 0 < s < 10 else None; v = IN[i] if s == 0 else OUT[i] if s == 10 else V[cl[1]][i]; bg = cl[1] if cl else "raid"; ts = BG[bg][4]; ss = ts[(i + (5 if s == 10 else 0)) % len(ts)]
        vf = trim(f"{J}/voice/voice_{n:02d}.wav"); vd = dur(vf); le = .45 if i == 0 and n > 1 else .12; pad = 2.6 if n == len(lines) else .55 if cl and i == 8 else .3; k = round((le + vd + pad) * 30); segs.append(cached(L, bg, ss, v, cl, chrome(L, cl, 0), k, f"L{n:02d}")); au.append((vf, t + le)); subs(ev, l["text"], t + le, vd, False)
        if i == 0: tl[l["sec"]] = t
        t += k / 30
    json.dump(tl, open(J + "/timeline.json", "w"), ensure_ascii=False); finish(L, segs, au, ev, t, out, "62,&HFFFFFF,&HFFFFFF,&H000000,&H80000000,0,0,0,0,100,100,0,0,1,5,2,2,60,60,52", 0); print("\n완성", round(t / 60, 2), "분")
def short(c, out):
    L = Lay(1080, 1920); cl = CL[c - 1]; lines = json.load(open(J + "/lines.json")); secs = ["전사", "성기사", "사냥꾼", "도적", "사제", "주술사", "마법사", "흑마법사", "드루이드"]; S = [(n, l) for n, l in enumerate(lines, 1) if l["sec"] == secs[c - 1]]; t = 0; segs, au, ev = [], [], []; ts = BG[cl[1]][4]
    items = [(J + "/../game-wowf-rotation-shorts/voice/voice_02.wav", "하이잘 상위 딜러들의 딜사이클을, 모두 분석했습니다.", ("P",))] + [(f"{J}/voice/voice_{n:02d}.wav", l["text"], V[cl[1]][i]) for i, (n, l) in enumerate(S)] + [(J + "/../game-wowf-rotation-shorts/voice/voice_01.wav", "다른 직업 딜사이클은 본편에 모두 모아 두었습니다. 팔로우하고, 내 직업도 확인해 보세요.", ("W",))]
    if c == 2:   # 성기사 쇼츠는 1분 안에 들도록 '적이 여럿' 문장을 뺀다 (롱폼에는 있음)
        q = "/tmp/rt/v/cut23.wav"; sh(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", items[8][0], "-af", "atrim=0:8.0,afade=t=out:st=7.94:d=0.06", q]); items[8] = (q, items[8][1].split(" 적이 여럿")[0], ("X", ("M", "상위 20명 중 15명", "spellp"), ("M", "적의 생명력이 낮아지면", "how"), .68))
    for i, (vf, tx_, v) in enumerate(items):
        vf = trim(vf); vd = dur(vf); le = .12; pad = (.6 if c == 2 else 1.0) if v[0] == "W" else .2; k = round((le + vd + pad) * 30); kk = k; ch = chrome(L, cl, 0)
        i -= 1; v = v[2] if v[0] == "X" and v[1][0] == "C" else v
        if i < 0:   # 9편 공통 첫 문장: 제목 → 하이잘 상위 딜러 분석 카드
            p = f"{T}/S{c}_open.mp4"; piece(L, cl[1], TS[c - 1], [(0, thumb_text(cv(L), cl, False)), (.5, Image.alpha_composite(ch.convert("RGBA"), opencard(L, cl)))], cv(L), kk, p)
        elif i == 0:
            q = states(L, v, cl); q = q if v[0] != "C" else [(0, q[1][1])] if len(q) > 1 else [(0, head(L, cl[0] + "는" if cl[0][-1] in "사제드" else cl[0] + "은", "이렇게 시작"))]
            p = f"{T}/S{c}_0.mp4"; piece(L, cl[1], ts[0], q, ch, kk, p)
        elif v[0] == "W": p = f"{T}/S{c}_w.mp4"; piece(L, cl[1], ts[8 if c == 2 else 2], [(0, wall(L))], ch, kk, p)
        else: p = cached(L, cl[1], ts[i % len(ts)], v, cl, ch, kk, f"S{c}_{i}")
        segs.append(p); au.append((vf, t + le)); subs(ev, tx_, t + le, vd, True); t += k / 30
    finish(L, segs, au, ev, t, out, "70,&HFFFFFF,&HFFFFFF,&H000000,&H80000000,0,0,0,0,100,100,0,0,1,6,2,8,40,100,1290", 40 + c * 7); print(cl[0], round(t, 1), "초")
def opencard(L, cl):
    im = cv(L); panel(im, 70, 560, 950, 1130, 225, cl[2]); d = ImageDraw.Draw(im)
    for a, y, c in (("하이잘 상위 딜러", 690, WHT), ("딜사이클", 850, GOLD), ("전부 분석", 1010, GOLD)): tx(d, 510, y, a, fit(d, a, font, 128, 820), c, 10)
    return im
def wall(L):
    im = cv(L); panel(im, 80, 480, 940, 1160, 215); d = ImageDraw.Draw(im); tx(d, 510, 560, "9개 직업 전부", font("Black", 78), GOLD, 6)
    for i, q in enumerate(CL): icon(im, "classicon_" + q[1], 250 + (i % 3) * 260, 700 + (i // 3) * 165, 126, True, q[2])
    return im
def frame(bg, ss, w, h, br=.8):
    f, x, y, ww = BG[bg][:4]; p = "/tmp/rt/f.png"; sh(["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-i", C + f, "-frames:v", "1", p]); i = Image.open(p).convert("RGB"); i = i.crop((int(i.width * x), int(i.height * y), int(i.width * (x + ww)), min(i.height, int(i.height * y + i.width * ww * 9 / 16)))); s = max(w / i.width, h / i.height); i = i.resize((int(i.width * s) + 1, int(i.height * s) + 1), Image.LANCZOS); a = (i.width - w) // 2; b = (i.height - h) // 2; i = i.crop((a, b, a + w, b + h)); q = np.array(i) / 255.; gm = 1.0
    while gm < 2.5 and (q ** (1 / gm)).mean() < .43: gm += .05
    q = q ** (1 / gm); l = q.mean(axis=2, keepdims=True); q = l + (q - l) * (1.15 + (gm - 1) * .35); q = (q - .5) * (1.05 + (gm - 1) * .22) + .5 + (gm - 1) * .025; g = np.clip(q * 255, 0, 255).astype(np.uint8); return Image.fromarray(g).convert("RGBA")
TS = [156, 571, 206, 112, 88, 362, 16, 383, 770]
def pill(d, x, y, s, f, fill, c=WHT, px=44): w = d.textlength(s, font=f); h = f.size * .8; d.rounded_rectangle((x - w / 2 - px, y - h, x + w / 2 + px, y + h), int(h), fill=fill); d.text((x, y), s, font=f, fill=c, anchor="mm")
def thumb_s(c):
    cl = CL[c - 1]; return thumb_text(frame(cl[1], TS[c - 1], 1080, 1920, .72), cl).convert("RGB")
def thumb_text(im, cl, sub=True):
    d = ImageDraw.Draw(im); icon(im, "classicon_" + cl[1], 540, 470, 230, True, cl[2]); d = ImageDraw.Draw(im); a, b = cl[0].split(); tx(d, 540, 710, cl[0], fit(d, cl[0], font, 168, 960), WHT, 14); tx(d, 540, 910, "딜 안 나와요?", fit(d, "딜 안 나와요?", font, 160, 960), GOLD, 14); pill(d, 540, 1100, "이대로만 누르세요", font("Black", 84), GOLD, (20, 15, 5)); 
    if sub: pill(d, 540, 1272, "하이잘 상위 딜러 분석", font("Black", 72), (205, 35, 35))
    return im
def thumbs():
    im = frame("raid", 452, 1280, 720, .62); d = ImageDraw.Draw(im); pill(d, 640, 72, "와우 포에버 9개 직업", font("Black", 50), (25, 110, 215)); tx(d, 640, 228, "딜 안 나오면", font("Black", 142), WHT, 13); tx(d, 640, 396, "이대로만 누르세요", font("Black", 140), GOLD, 13)
    for i, q in enumerate(CL): icon(im, "classicon_" + q[1], 104 + i * 134, 566, 104, True, q[2])
    pill(ImageDraw.Draw(im), 640, 672, "상위 유저 실제 기록에서 뽑은 순서", font("Black", 40), (195, 35, 35)); im.convert("RGB").save(J + "/thumb.jpg", quality=93); S = J + "/../game-wowf-rotation-shorts"
    for c in range(1, 10): thumb_s(c).save(f"{S}/thumb_{c}.jpg", quality=92)
if __name__ == "__main__":
    m = sys.argv[1]
    if m == "long": longform(sys.argv[2])
    elif m == "short": short(int(sys.argv[2]), sys.argv[3])
    else: thumbs()
