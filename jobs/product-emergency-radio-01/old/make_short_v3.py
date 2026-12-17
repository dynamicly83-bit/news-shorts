#!/usr/bin/env python3
"""키플릭 비상용 라디오 쇼츠 v3 (1080x1920): 전쟁·재난 실제 영상 → 각국 정부 권고 → 제품.
사용: python3 make_short.py <클립폴더> <출력폴더>"""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
CLIP, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
W, H, FPS = 1080, 1920, 30
F = "/usr/share/fonts/opentype/noto/NotoSansCJK-{}.ttc"
def font(w, s): return ImageFont.truetype(F.format(w), s, index=1)
YEL, RED, WHITE, GREY, GREEN = (255, 214, 70), (240, 60, 50), (255, 255, 255), (200, 205, 215), (110, 230, 120)
VOICE = [os.path.join(HERE, "voice", f"voice_{i:02d}.wav") for i in range(1, 13)]
PROD = os.path.join(CLIP, "IQz1sUPV9IA_00001_00424.mp4")
FLOOD = os.path.join(CLIP, "harvey_guard_rescue.webm")
OUTAGE = os.path.join(CLIP, "outage_sandy_portrait.webm")
C_PROD = "영상: Peter von Panda (사용 허락)"
C_FLOOD = "실제 영상: 2017 허리케인 하비 홍수 (미 텍사스 주방위군, 퍼블릭 도메인)"
KYIV = os.path.join(CLIP, "kyiv_attack_2025a.webm"); QUAKE = os.path.join(CLIP, "iskenderun_quake.webm")
CRANK = os.path.join(CLIP, "MZOD-pjWXjE_00001_00227.mp4")
C_KYIV = "실제 영상: 우크라이나 국가비상사태청, 키이우 2025.7 (CC BY 4.0)"
C_QUAKE = "실제 영상: VOA, 튀르키예 지진 2023 (퍼블릭 도메인)"
C_CRANK = "영상: Survival Kit (사용 허락)"
C_OUT = "위성 영상: NASA·NOAA, 허리케인 샌디 정전 (2012)"

def run(c):
    r = subprocess.run([str(x) for x in c], capture_output=True, text=True)
    if r.returncode: print(r.stderr[-2000:]); raise SystemExit(1)
    return r.stdout
def dur(p): return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).strip())
def T(d, xy, s, f, fill=WHITE, anchor="mm", sw=6): d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=(0, 0, 0))
def blank(): return Image.new("RGBA", (W, H), (0, 0, 0, 0))
def save(im, p): im.save(p); return p

def text_png(name, lines, y=1250, size=90, cols=None, credit=None, top=None, top_col=YEL):
    im = blank(); d = ImageDraw.Draw(im)
    if top: T(d, (480, 330), top, font("Black", 64), fill=top_col)
    for i, ln in enumerate(lines):
        T(d, (480, y + i * (size + 22)), ln, font("Black", size), fill=(cols or [YEL, WHITE, WHITE])[i])
    if credit: T(d, (480, 1452), credit, font("Regular", 26), fill=GREY, sw=3)
    return save(im, f"{OUT}/{name}.png")

def base(src, ss, D, out, mode="crop45", dark=0.0, loop=False):
    if mode == "full":   # 이미 세로 영상
        vf = f"[0:v]crop=iw:ih*0.84:0:ih*0.07,scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},eq=brightness={-dark:.2f},fps={FPS},setsar=1,format=yuv420p[v]"
    else:
        cr = mode[5:] if mode.startswith("crop:") else "ih*0.8:ih"
        fg = f"crop={cr},scale={W}:1350,eq=brightness={-dark:.2f},setsar=1"
        bg = (f"crop={cr}," if mode.startswith("crop:") else "") + f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=30:3,eq=brightness=-0.2"
        vf = f"[0:v]split[a][b];[a]{bg}[bg];[b]{fg}[fg];[bg][fg]overlay=0:(H-h)/2-140,fps={FPS},format=yuv420p[v]"
    pre = ["-stream_loop", "-1"] if loop else []
    run(["ffmpeg", "-y", "-v", "error", *pre, "-ss", str(ss), "-t", f"{D:.3f}", "-i", src, "-filter_complex", vf, "-map", "[v]", "-an",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", out])

def compose(b, ovs, voice, D, out):
    ins = ["-i", b]; fc = []; last = "0:v"
    for k, (png, a, e) in enumerate(ovs):
        ins += ["-i", png]; fc.append(f"[{last}][{k+1}:v]overlay=0:0:enable='between(t,{a:.2f},{e:.2f})'[o{k}]"); last = f"o{k}"
    ai = len(ovs) + 1; ins += ["-i", voice]; fc.append(f"[{ai}:a]aresample=48000,apad=whole_dur={D:.3f}[a]")
    run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(fc), "-map", f"[{last}]", "-map", "[a]", "-t", f"{D:.3f}",
         "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
         "-ar", "48000", "-ac", "2", out])

def icons(k):
    im = blank(); d = ImageDraw.Draw(im); s = 190
    for j in range(3):
        cx, cy = 200 + j * 280, 560
        if j == 0:
            d.rounded_rectangle((cx - s*.32, cy - s*.5, cx + s*.32, cy + s*.5), radius=16, outline=WHITE, width=13)
        elif j == 1:
            for r in (0.5, 0.33, 0.16): d.arc((cx - s*r, cy - s*r + s*.2, cx + s*r, cy + s*r + s*.2), 225, 315, fill=WHITE, width=15)
            d.ellipse((cx - 11, cy + 27, cx + 11, cy + 49), fill=WHITE)
        else:
            d.rounded_rectangle((cx - s*.5, cy - s*.32, cx + s*.5, cy + s*.32), radius=12, outline=WHITE, width=13)
            d.rectangle((cx - s*.5, cy - s*.16, cx + s*.5, cy - s*.04), fill=WHITE)
        if j < k:
            d.line((cx - 100, cy - 100, cx + 100, cy + 100), fill=RED, width=26); d.line((cx - 100, cy + 100, cx + 100, cy - 100), fill=RED, width=26)
    return save(im, f"{OUT}/ic{k}.png")


def card(name, rows, sub=None, credit=None):
    im = blank(); d = ImageDraw.Draw(im)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).rounded_rectangle((90, 420, 870, 1060), radius=36, fill=(10, 12, 20, 225), outline=(255, 214, 70, 200), width=5)
    im.alpha_composite(lay); d = ImageDraw.Draw(im)
    for k, (t, sz, col) in enumerate(rows):
        T(d, (480, 520 + sum(r[1] + 40 for r in rows[:k]) + sz // 2), t, font("Black", sz), fill=col, sw=0)
    if sub: T(d, (480, 1000), sub, font("Bold", 34), fill=GREY, sw=0)
    if credit: T(d, (480, 1452), credit, font("Regular", 26), fill=GREY, sw=3)
    return save(im, f"{OUT}/{name}.png")

def checklist(name):
    im = blank(); d = ImageDraw.Draw(im)
    d.rounded_rectangle((110, 330, 850, 1120), radius=30, fill=(245, 240, 225, 255))
    T(d, (480, 400), "비상 준비물", font("Black", 62), fill=(30, 30, 30), sw=0)
    items = ["식량 (3일치)", "물 (1인 하루 3L)", "손전등", "상비약", "보조배터리", "라디오"]
    for j, it in enumerate(items):
        y = 510 + j * 100; d.rectangle((170, y - 26, 222, y + 26), outline=(40, 40, 40), width=5)
        d.line((180, y, 194, y + 16, 216, y - 18), fill=(30, 150, 60), width=8)
        T(d, (260, y), it, font("Bold", 52), fill=(30, 30, 30), anchor="lm", sw=0)
    y = 1010; d.ellipse((230, y - 62, 520, y + 62), outline=RED, width=10)
    T(d, (480, 1240), "뉴질랜드 정부", font("Black", 60), fill=WHITE)
    T(d, (480, 1335), "\"라디오를 잊지 마세요\"", font("Black", 78), fill=YEL)
    T(d, (480, 1452), "출처: 뉴질랜드 국가재난관리청 권고 보도 (2026.12) · 목록은 예시", font("Regular", 26), fill=GREY, sw=3)
    return save(im, f"{OUT}/{name}.png")

V = [dur(v) for v in VOICE]
def D(i): return V[i] + (0.25 if i < 11 else 1.2)
S = [
 (KYIV, 0.0, "crop45", 0, False, lambda i: [(text_png("t1", ["전쟁"], y=1250, size=130, cols=[RED], credit=C_KYIV), 0, D(i))]),
 (QUAKE, 13.0, "crop45", 0, False, lambda i: [(text_png("t2", ["지진"], y=1250, size=130, cols=[RED], credit=C_QUAKE), 0, D(i))]),
 (FLOOD, 9.0, "crop45", 0, False, lambda i: [(text_png("t3", ["태풍·홍수"], y=1250, size=120, cols=[RED], credit=C_FLOOD), 0, D(i))]),
 (OUTAGE, 0, "full", 0.1, True, lambda i: [(icons(k), k * D(i) / 4, D(i) if k == 3 else (k + 1) * D(i) / 4) for k in range(4)]
     + [(text_png("t4", ["전기가 끊기면", "일상이 멈춥니다"], y=1180, size=90, cols=[WHITE, RED], credit=C_OUT), 0, D(i))]),
 (os.path.join(CLIP, "kyiv_attack_2025b.webm"), 30.0, "crop45", 0.45, False, lambda i: [(card("c5", [("영국 정부", 64, GREY), ("\"3일을 버텨라\"", 92, YEL), ("2026년 10월", 54, WHITE)], sub="'Be Ready' 캠페인 · 3일치 비상용품", credit="출처: 영국 내각부 발표·언론 보도 · " + C_KYIV), 0, D(i))]),
 (QUAKE, 60.0, "crop45", 0.45, False, lambda i: [(card("c6", [("일본 정부", 64, GREY), ("\"최소 3일 비축\"", 92, YEL), ("2026년 11월", 54, WHITE)], sub="방재청 출범 · 가능하면 1주일치", credit="출처: 일본 방재 담당 장관 발언·언론 보도 · " + C_QUAKE), 0, D(i))]),
 (None, 0, "", 0, False, lambda i: [(checklist("c7"), 0, D(i))]),
 (PROD, 87.0, "crop45", 0, False, lambda i: [(text_png("t8", ["건전지 없이", "켜지는 라디오"], y=1200, size=104, credit=C_PROD), 0, D(i))]),
 (CRANK, 135.0, "crop:440:550:290:0", 0, False, lambda i: [(text_png("t9", ["손잡이로 자가발전"], size=92, credit=C_CRANK), 0, D(i))]),
 (PROD, 68.5, "crop45", 0, False, lambda i: [(text_png("t10", ["태양광 충전"], size=104, credit=C_PROD), 0, D(i))]),
 ("MONTAGE", 0, "", 0, False, lambda i: [(text_png("t11a", ["LED 손전등"], size=96, credit=C_PROD), 0, D(i) / 3),
     (text_png("t11b", ["AM·FM 재난 방송"], size=90, credit=C_PROD), D(i) / 3, 2 * D(i) / 3),
     (text_png("t11c", ["휴대폰 비상 충전"], size=90, credit="2000mAh · 완전 충전용 아님 · " + C_PROD), 2 * D(i) / 3, D(i))]),
 (PROD, 34.0, "crop45", 0, False, lambda i: [(end_png(), 0.2, D(i))]),
]
def end_png():
    im = blank(); d = ImageDraw.Draw(im)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).rectangle((0, 1080, W, 1500), fill=(10, 10, 14, 215)); im.alpha_composite(lay)
    d = ImageDraw.Draw(im)
    T(d, (480, 1150), "키플릭 비상용 라디오", font("Black", 84), sw=0)
    T(d, (480, 1250), "손발전 · 태양광 · 손전등 · SOS · 휴대폰 충전", font("Bold", 36), fill=YEL, sw=0)
    T(d, (480, 1345), "비상가방에 하나", font("Black", 64), fill=RED, sw=0)
    T(d, (480, 1440), "정부 인증·지정 제품 아님 · " + C_PROD, font("Regular", 24), fill=GREY, sw=0)
    return save(im, f"{OUT}/t10.png")

segs = []
for i, (src, ss, mode, dk, loop, ov) in enumerate(S):
    b = f"{OUT}/b{i+1}.mp4"
    if src is None:
        Image.new("RGB", (W, H), (16, 20, 30)).save(f"{OUT}/_bg.png")
        run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", f"{OUT}/_bg.png", "-t", f"{D(i):.3f}", "-vf", f"fps={FPS},format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", b])
    elif src == "MONTAGE":
        parts = []
        for k, ss2 in enumerate((85.5, 120.0, 214.0)):
            p = f"{OUT}/m{k}.mp4"; base(PROD, ss2, D(i) / 3 + 0.05, p); parts.append(p)
        open(f"{OUT}/m.txt", "w").write("".join(f"file '{x}'\n" for x in parts))
        run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", f"{OUT}/m.txt", "-c", "copy", b])
    else:
        base(src, ss, D(i), b, mode, dk, loop)
    s = f"{OUT}/s{i+1:02d}.mp4"; compose(b, ov(i), VOICE[i], D(i), s); segs.append(s)
open(f"{OUT}/list.txt", "w").write("".join(f"file '{x}'\n" for x in segs))
run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", f"{OUT}/list.txt", "-c", "copy", f"{OUT}/nomusic.mp4"])
print("done", dur(f"{OUT}/nomusic.mp4"))
