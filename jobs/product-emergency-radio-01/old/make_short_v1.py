#!/usr/bin/env python3
"""키플릭 비상용 라디오 쇼츠 (1080x1920, 약 35초).
사용: python3 make_short.py <클립폴더> <사진폴더> <출력폴더>
사진폴더: sos.*, charge.*, product.* (흰 배경 제품 컷). 없으면 해당 장면은 건너뛰지 않고 실패한다."""
import glob, json, math, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
CLIP, PHOTO, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)
W, H, FPS = 1080, 1920, 30
F = "/usr/share/fonts/opentype/noto/NotoSansCJK-{}.ttc"
def font(w, s): return ImageFont.truetype(F.format(w), s, index=1)
YEL, RED, WHITE, GREY, GREEN = (255, 214, 70), (240, 60, 50), (255, 255, 255), (190, 196, 210), (110, 230, 120)
VOICE = [os.path.join(HERE, "voice", f"voice_{i:02d}.wav") for i in range(1, 10)]

def run(c):
    r = subprocess.run([str(x) for x in c], capture_output=True, text=True)
    if r.returncode: print(r.stderr[-2000:]); raise SystemExit(1)
    return r.stdout
def dur(p): return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).strip())
def T(d, xy, s, f, fill=WHITE, anchor="mm", sw=6): d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=(0, 0, 0))
def blank(): return Image.new("RGBA", (W, H), (0, 0, 0, 0))
def photo(name):
    fs = [p for p in glob.glob(os.path.join(PHOTO, name + ".*")) if p.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))]
    if not fs: raise SystemExit(f"사진 없음: {name}")
    return fs[0]

def caption(lines, y=1240, size=74, col=YEL, small=None):
    im = blank(); d = ImageDraw.Draw(im)
    for i, ln in enumerate(lines):
        T(d, (480, y + i * (size + 24)), ln, font("Black", size), fill=col if i == 0 else WHITE)
    if small: T(d, (480, 1440), small, font("Regular", 30), fill=GREY, sw=3)
    return im

def save(im, p): im.save(p); return p

# 화면 만들기: base(영상/사진 → 9:16 mp4, 길이 D) + 겹칠 PNG [(경로, 시작, 끝)]
def base_video(src, ss, D, out, crop45=True, dark=0.0):
    vf = (f"crop=ih*0.8:ih,scale={W}:1350,setsar=1" if crop45 else f"scale={W}:-2,setsar=1")
    bgf = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=30:3,eq=brightness=-0.15"
    eq = f",eq=brightness={-dark:.2f}" if dark else ""
    run(["ffmpeg", "-y", "-v", "error", "-ss", ss, "-t", f"{D:.3f}", "-i", src, "-filter_complex",
         f"[0:v]split[a][b];[a]{bgf}[bg];[b]{vf}{eq}[fg];[bg][fg]overlay=0:(H-h)/2-120,fps={FPS},format=yuv420p[v]",
         "-map", "[v]", "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", out])

def base_still(src, D, out, z0=1.0, z1=1.12, fit="cover", bg=(0, 0, 0)):
    n = int(D * FPS) + 1
    im = Image.open(src).convert("RGB")
    if fit == "cover":
        s = max(W * 1.2 / im.width, H * 1.2 / im.height); im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
        p = f"{OUT}/_st.png"; im.save(p)
        vf = f"zoompan=z='{z0}+({z1}-{z0})*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS}"
    else:   # contain on solid bg (제품 컷)
        can = Image.new("RGB", (W * 2, H * 2), bg); s = min(W * 2 * 0.9 / im.width, H * 2 * 0.55 / im.height)
        im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
        can.paste(im, ((W * 2 - im.width) // 2, int(H * 2 * 0.36 - im.height / 2))); p = f"{OUT}/_st.png"; can.save(p)
        vf = f"zoompan=z='{z0}+({z1}-{z0})*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS}"
    run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", p, "-vf", vf + ",setsar=1,format=yuv420p", "-frames:v", str(n),
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", out])

def compose(base, overlays, voice, D, out):
    ins = ["-i", base]; fc = []; last = "0:v"
    for k, (png, a, b) in enumerate(overlays):
        ins += ["-i", png]; fc.append(f"[{last}][{k+1}:v]overlay=0:0:enable='between(t,{a:.2f},{b:.2f})'[o{k}]"); last = f"o{k}"
    ai = len(overlays) + 1; ins += ["-i", voice]
    fc.append(f"[{ai}:a]aresample=48000,apad=whole_dur={D:.3f}[a]")
    run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(fc), "-map", f"[{last}]" if overlays else "0:v", "-map", "[a]",
         "-t", f"{D:.3f}", "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", out])

# 아이콘(직접 그림)
def icon_phone(d, cx, cy, s):
    d.rounded_rectangle((cx - s * .32, cy - s * .5, cx + s * .32, cy + s * .5), radius=s * .08, outline=WHITE, width=int(s * .07))
    d.ellipse((cx - s * .05, cy + s * .36, cx + s * .05, cy + s * .46), fill=WHITE)
def icon_wifi(d, cx, cy, s):
    for r in (0.5, 0.33, 0.16):
        d.arc((cx - s * r, cy - s * r + s * .2, cx + s * r, cy + s * r + s * .2), 225, 315, fill=WHITE, width=int(s * .08))
    d.ellipse((cx - s * .06, cy + s * .14, cx + s * .06, cy + s * .26), fill=WHITE)
def icon_card(d, cx, cy, s):
    d.rounded_rectangle((cx - s * .5, cy - s * .32, cx + s * .5, cy + s * .32), radius=s * .06, outline=WHITE, width=int(s * .07))
    d.rectangle((cx - s * .5, cy - s * .16, cx + s * .5, cy - s * .04), fill=WHITE)
def red_x(d, cx, cy, s):
    w = int(s * .12)
    d.line((cx - s * .45, cy - s * .45, cx + s * .45, cy + s * .45), fill=RED, width=w)
    d.line((cx - s * .45, cy + s * .45, cx + s * .45, cy - s * .45), fill=RED, width=w)

V = [dur(v) for v in VOICE]; segs = []
def D(i): return V[i] + (0.35 if i < 8 else 0.9)

# 1. 태풍 위성 사진 + 나라 이름 타자
i = 0; b = f"{OUT}/b1.mp4"; base_still(os.path.join(CLIP, "typhoon_lingling.jpg"), D(i), b, 1.0, 1.25)
ov = []; rows = [("영국", "2026.10"), ("일본", "2026.11 (요청 방침)"), ("뉴질랜드", "2026.12")]
for k in range(3):
    im = blank(); d = ImageDraw.Draw(im)
    for j in range(k + 1):
        n, dt = rows[j]; y = 470 + j * 130
        T(d, (120, y), n, font("Black", 84), anchor="lm"); T(d, (470, y), dt, font("Bold", 50), fill=GREY, anchor="lm", sw=4)
    T(d, (480, 1440), "출처: 각국 정부 발표·언론 보도 · 위성 사진: NASA", font("Regular", 28), fill=GREY, sw=3)
    ov.append((save(im, f"{OUT}/o1_{k}.png"), 0.25 + k * 0.9, D(i) if k == 2 else 0.25 + (k + 1) * 0.9))
c = caption(["\"3일치 식량을", "준비하라\""], y=1000, size=96)
ov.append((save(c, f"{OUT}/o1_c.png"), V[i] * 0.55, D(i)))
s = f"{OUT}/s1.mp4"; compose(b, ov, VOICE[i], D(i), s); segs.append(s)

# 2. 정전(위성 야경) + 아이콘 X
i = 1; b = f"{OUT}/b2.mp4"
run(["ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-i", os.path.join(CLIP, "outage_sandy_portrait.webm"), "-t", f"{D(i):.3f}", "-vf",
     f"crop=iw:ih*0.84:0:ih*0.07,scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fade=t=out:st={D(i)*0.55:.2f}:d={D(i)*0.45:.2f}:color=0x000000@0.6,fps={FPS},setsar=1,format=yuv420p",
     "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", b])
ov = []
for k in range(4):
    im = blank(); d = ImageDraw.Draw(im)
    for j, f_ in enumerate((icon_phone, icon_wifi, icon_card)):
        cx = 200 + j * 280; f_(d, cx, 640, 190)
        if j < k: red_x(d, cx, 640, 220)
    ov.append((save(im, f"{OUT}/o2_{k}.png"), k * D(i) / 4.2, D(i) if k == 3 else (k + 1) * D(i) / 4.2))
im = caption(["전기가 끊기면", "일상이 멈춥니다"], y=1150, size=86); ov.append((save(im, f"{OUT}/o2_c.png"), 0.2, D(i)))
im = blank(); T(ImageDraw.Draw(im), (480, 1440), "위성 사진: NASA·NOAA (허리케인 샌디 정전, 2012)", font("Regular", 28), fill=GREY, sw=3)
ov.append((save(im, f"{OUT}/o2_s.png"), 0, D(i)))
s = f"{OUT}/s2.mp4"; compose(b, ov, VOICE[i], D(i), s); segs.append(s)

# 3. 체크리스트 → 라디오에 빨간 동그라미
i = 2; b = f"{OUT}/b3.mp4"; bg = Image.new("RGB", (W, H), (16, 20, 30)); bg.save(f"{OUT}/_bg3.png")
run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", f"{OUT}/_bg3.png", "-t", f"{D(i):.3f}", "-vf", f"fps={FPS},format=yuv420p",
     "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", b])
items = ["식량 (3일치)", "물 (1인 하루 3L)", "손전등", "상비약", "보조배터리", "라디오"]
ov = []; step = (D(i) * 0.6) / len(items)
for k in range(len(items) + 1):
    im = blank(); d = ImageDraw.Draw(im)
    d.rounded_rectangle((110, 330, 850, 1120), radius=30, fill=(245, 240, 225, 255))
    T(d, (480, 400), "비상 준비물", font("Black", 62), fill=(30, 30, 30), sw=0)
    for j in range(min(k + 1, len(items))):
        y = 510 + j * 100; d.rectangle((170, y - 26, 222, y + 26), outline=(40, 40, 40), width=5)
        d.line((180, y, 194, y + 16, 216, y - 18), fill=(30, 150, 60), width=8)
        T(d, (260, y), items[j], font("Bold", 52), fill=(30, 30, 30), anchor="lm", sw=0)
    if k == len(items):
        y = 510 + 5 * 100; d.ellipse((230, y - 62, 520, y + 62), outline=RED, width=10)
    ov.append((save(im, f"{OUT}/o3_{k}.png"), k * step, D(i) if k == len(items) else (k + 1) * step))
im = caption(["준비물에 빠지지 않는 것"], y=1230, size=62, small="영국·뉴질랜드·스웨덴·한국 행안부 비상 준비물 목록")
ov.append((save(im, f"{OUT}/o3_c.png"), 0, D(i)))
s = f"{OUT}/s3.mp4"; compose(b, ov, VOICE[i], D(i), s); segs.append(s)

# 4~6. 제품 영상 구간 (IQz1sUPV9IA: 상표 없는 구간만)
SRC = os.path.join(CLIP, "IQz1sUPV9IA_00001_00424.mp4")
for i, ss, txt in ((3, "199", "손으로 돌려 충전"), (4, "68.5", "태양광 충전"), (5, "86.5", "LED 손전등")):
    b = f"{OUT}/b{i+1}.mp4"; base_video(SRC, ss, D(i), b)
    im = caption([txt], y=1300, size=96, small="영상: Peter von Panda (사용 허락)")
    s = f"{OUT}/s{i+1}.mp4"; compose(b, [(save(im, f"{OUT}/o{i+1}_c.png"), 0, D(i))], VOICE[i], D(i), s); segs.append(s)

# 7. SOS 사진 + 붉은 파동
i = 6; b = f"{OUT}/b7.mp4"; base_still(photo("sos"), D(i), b, 1.0, 1.1)
ov = []
for k in range(6):
    im = blank(); d = ImageDraw.Draw(im); r = 80 + k * 70
    for rr in (r, r + 50):
        d.ellipse((540 - rr, 800 - rr, 540 + rr, 800 + rr), outline=(255, 50, 40, max(40, 220 - k * 30)), width=10)
    ov.append((save(im, f"{OUT}/o7_{k}.png"), k * D(i) / 6, (k + 1) * D(i) / 6))
ov.append((save(caption(["SOS 경보"], y=1300, size=110, col=RED), f"{OUT}/o7_c.png"), 0, D(i)))
s = f"{OUT}/s7.mp4"; compose(b, ov, VOICE[i], D(i), s); segs.append(s)

# 8. 휴대폰 충전 사진 + 배터리 차오름
i = 7; b = f"{OUT}/b8.mp4"; base_still(photo("charge"), D(i), b, 1.0, 1.08)
ov = []
for k in range(5):
    im = blank(); d = ImageDraw.Draw(im); x0, y0 = 760, 300
    d.rounded_rectangle((x0, y0, x0 + 120, y0 + 220), radius=16, outline=WHITE, width=8, fill=(0, 0, 0, 120))
    d.rectangle((x0 + 40, y0 - 18, x0 + 80, y0), fill=WHITE)
    for j in range(k):
        yy = y0 + 220 - 14 - (j + 1) * 48; d.rectangle((x0 + 16, yy, x0 + 104, yy + 38), fill=GREEN)
    ov.append((save(im, f"{OUT}/o8_{k}.png"), k * D(i) / 5, D(i) if k == 4 else (k + 1) * D(i) / 5))
ov.append((save(caption(["비상 충전 2000mAh"], y=1260, size=84, small="비상용 보조 전원 · 휴대폰 완전 충전용 아님"), f"{OUT}/o8_c.png"), 0, D(i)))
s = f"{OUT}/s8.mp4"; compose(b, ov, VOICE[i], D(i), s); segs.append(s)

# 9. 흰 배경 제품 컷 + 제품명
i = 8; b = f"{OUT}/b9.mp4"; base_still(photo("product"), D(i), b, 0.92, 1.0, fit="contain", bg=(255, 255, 255))
im = blank(); d = ImageDraw.Draw(im)
T(d, (480, 1170), "키플릭 비상용 라디오", font("Black", 86), fill=(25, 25, 25), sw=0)
T(d, (480, 1270), "비상가방에 하나", font("Bold", 56), fill=RED, sw=0)
T(d, (480, 1420), "정부 인증·지정 제품 아님", font("Regular", 30), fill=(120, 120, 120), sw=0)
s = f"{OUT}/s9.mp4"; compose(b, [(save(im, f"{OUT}/o9_c.png"), 0.3, D(i))], VOICE[i], D(i), s); segs.append(s)

open(f"{OUT}/list.txt", "w").write("".join(f"file '{x}'\n" for x in segs))
run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", f"{OUT}/list.txt", "-c", "copy", f"{OUT}/nomusic.mp4"])
print("done", dur(f"{OUT}/nomusic.mp4"))
