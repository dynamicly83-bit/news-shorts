#!/usr/bin/env python3
"""12/17 힐러 개편 쇼츠 (1080x1920). voice/voice_NN.wav 와 장면 1:1. 0.5초 썸네일 인트로 포함."""
import json, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
IMGS = [os.path.join(HERE, "..", "game-wow-forever-classtier-short", "img"), os.path.join(HERE, "..", "game-wow-forever-patch-1217", "img")]
OUT = sys.argv[1]; HYJAL = sys.argv[2]   # 하이잘 영상(썸네일 배경용)
os.makedirs(OUT, exist_ok=True)
W, H, FPS = 1080, 1920, 30
F = "/usr/share/fonts/opentype/noto/NotoSansCJK-{}.ttc"
def font(w, s): return ImageFont.truetype(F.format(w), s, index=1)
WHITE = (255, 255, 255)
GREEN, RED, GREY, YEL = (110, 230, 120), (255, 90, 80), (175, 182, 198), (255, 214, 70)
COL = {"rog": (255, 230, 90), "hun": (150, 210, 100), "dru": (255, 140, 40), "wlk": (150, 120, 230), "mag": (90, 190, 240), "pal": (232, 182, 70), "pri": (225, 230, 240), "sha": (70, 150, 240), "war": (198, 140, 90), "gold": (120, 200, 90), "base": (120, 205, 255)}
def _ld(n):
    for d in IMGS:
        p = os.path.join(d, f"class_{n}.png")
        if os.path.exists(p): return Image.open(p).convert("RGBA")
ILL = {k: _ld(n) for k, n in (("pal", "paladin"), ("pri", "priest"), ("sha", "shaman"), ("war", "warrior"),
       ("rog", "rogue"), ("hun", "hunter"), ("dru", "druid"), ("wlk", "warlock"), ("mag", "mage"))}
LINES = json.load(open(os.path.join(HERE, "voice.json")))["lines"]

def run(c):
    r = subprocess.run(c, capture_output=True, text=True)
    if r.returncode: print(r.stderr[-1500:]); raise SystemExit(1)
    return r.stdout
def dur(p): return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).strip())
def T(d, xy, s, f, fill="white", anchor="mm", sw=4):
    d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=(0, 0, 0))

def bg(c):
    im = Image.new("RGB", (W, H), (10, 12, 20))
    g = Image.new("RGB", (W, H), tuple(int(v * 0.4) for v in c))
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).ellipse((-300, 100, 1200, 1500), fill=255)
    im.paste(g, (0, 0), m.filter(ImageFilter.GaussianBlur(200))); return im.convert("RGBA")

def ill(im, k, h, cx, bottom):
    il = ILL[k]; s = h / il.height; il = il.resize((int(il.width * s), h), Image.LANCZOS)
    im.alpha_composite(il, (int(cx - il.width / 2), bottom - h))

CREDIT = "영상: Itsfred_ttv (CC BY) · 이미지: Blizzard Entertainment"
def frame(t):
    p = f"{OUT}/fr_{t}.png"
    run(["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", HYJAL, "-frames:v", "1", p])
    r = Image.open(p); w0, h0 = r.size; r = r.crop((int(w0 * .10), 0, int(w0 * .76), int(h0 * .66)))
    s = H / r.height; r = r.resize((int(r.width * s), H)); x = (r.width - W) // 2
    im = r.crop((x, 0, x + W, H)).convert("RGBA")
    dk = Image.new("RGBA", (W, H), (0, 0, 0, 110)); im.alpha_composite(dk); return im
def finish(im, n, head, sub=None):
    d = ImageDraw.Draw(im); T(d, (480, 300), head, font("Black", 74))
    if sub: T(d, (480, 400), sub, font("Bold", 46), fill=YEL, sw=3)
    T(d, (480, 1455), CREDIT, font("Regular", 24), fill=GREY, sw=2)
    im.convert("RGB").save(f"{OUT}/sc{n}.png")
def bignum(im, s, col=GREEN, y=1080, size=170):
    T(ImageDraw.Draw(im), (480, y), s, font("Black", size), fill=col, sw=8)

im = frame(800); bignum(im, "줄파락", YEL, 900, 190); finish(im, 1, "요즘 제일 핫한", "와우 포에버 골드벌이")
im = frame(415); bignum(im, "10분", WHITE, 950); finish(im, 2, "보스 5마리만", "벽 넘기 지름길")
im = bg(COL["pal"]); ill(im, "pal", 560, 300, 1000); ill(im, "hun", 560, 680, 1000); bignum(im, "50~80", GREEN, 1110, 150); finish(im, 3, "분해 없이", "해외 유튜버 실측 · 시간당 골드")
im = bg(COL["war"]); ill(im, "war", 560, 300, 1000); ill(im, "rog", 560, 680, 1000); bignum(im, "85~100", GREEN, 1110, 150); finish(im, 4, "분해해서 팔면", "12월 초 기록")
im = bg((60, 120, 255)); bignum(im, "-55%", RED, 800, 230); T(ImageDraw.Draw(im), (480, 1060), "2골드+ → 97실버 (북미)", font("Black", 56), fill=WHITE, sw=4); finish(im, 5, "반전", "큰 찬란한 조각 값")
im = bg((60, 120, 255)); bignum(im, "81실버", YEL, 820, 200); T(ImageDraw.Draw(im), (480, 1050), "한국 호드 · 12/18 08시", font("Bold", 48), fill=GREY, sw=3); finish(im, 6, "오늘 한국 경매장", "큰 찬란한 조각")
im = bg(COL["base"]); d = ImageDraw.Draw(im)
for j, (lab, a, b, col) in enumerate((("줄파락", 50, 85, YEL), ("토륨 채광", 79, 79, (200, 170, 120)), ("곰팡이 계곡 채광", 66, 86, (200, 170, 120)), ("줄마샤르", 50, 94, (170, 130, 220)), ("약초 (추정)", 53, 56, (120, 200, 120)))):
    y = 560 + j * 120; x0 = 120; L = 760
    T(d, (x0, y - 30), lab, font("Black" if j == 0 else "Bold", 40), fill=YEL if j == 0 else WHITE, anchor="lm", sw=3)
    d.rounded_rectangle((x0 + L * a / 100, y, x0 + L * b / 100 + 6, y + 40), radius=20, fill=col)
    T(d, (x0 + L * b / 100 + 24, y + 20), f"{a}~{b}" if a != b else f"{b}", font("Black", 34), anchor="lm", sw=3)
finish(im, 7, "누구나 가능한 방법 중", "최상위권 · 시간당 골드")
im = frame(500); bignum(im, "경쟁자 0", GREEN, 950, 150); finish(im, 8, "던전 안이라", "광맥 쟁탈전 없음")
im = bg(COL["base"]); [ill(im, k, 480, 150 + i * 220, 1100) for i, k in enumerate(("pal", "hun", "war", "rog"))]; bignum(im, "?", YEL, 520, 200); finish(im, 9, "여러분만의", "골드벌이 방법은?")
im = bg(COL["base"]); [ill(im, k, 480, 150 + i * 220, 1100) for i, k in enumerate(("pal", "hun", "war", "rog"))]; finish(im, 10, "팔로우!", "더 다양한 게임 소식")

def cap_chunks(t, mx=15):
    parts = [p.strip() for p in re.split(r"(?<=[,.?!])\s+", t) if p.strip()]; out = []
    for p in parts:
        while len(p) > mx * 2:
            cut = p.rfind(" ", 0, mx * 2); cut = cut if cut > 4 else mx * 2
            out.append(p[:cut].strip()); p = p[cut:].strip()
        out.append(p)
    return out

def cap_png(t, path):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = font("Black", 60)
    words = t.split(" "); lines = [""]
    for w in words:
        if d.textlength((lines[-1] + " " + w).strip(), font=f) > 820: lines.append(w)
        else: lines[-1] = (lines[-1] + " " + w).strip()
    for j, ln in enumerate(lines[:2]):
        T(d, (480, 1330 - 46 * (len(lines[:2]) - 1) + j * 92), ln, f, fill=YEL if j == 0 else "white", sw=6)
    im.save(path)

# 썸네일
th = frame(800); d = ImageDraw.Draw(th)
d.rounded_rectangle((70, 300, 430, 380), radius=40, fill=(30, 120, 220)); T(d, (250, 340), "와우 포에버", font("Black", 44), sw=0)
T(d, (470, 560), "줄파락", font("Black", 190), fill=YEL, sw=10); T(d, (470, 760), "진짜 100골드?", font("Black", 110), sw=8)
d.rounded_rectangle((180, 1290, 780, 1400), radius=55, fill=(0, 0, 0, 180), outline=YEL, width=6)
T(d, (480, 1345), "해외 실측 검증", font("Black", 62), sw=0)
T(d, (480, 1470), "반전 있음", font("Black", 70), fill=RED, sw=6)
th.convert("RGB").save(f"{OUT}/thumb.jpg", quality=92)

segs = []
intro = f"{OUT}/s00.mp4"
run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-t", "0.5", "-i", f"{OUT}/thumb.jpg", "-f", "lavfi", "-t", "0.5", "-i", "anullsrc=r=48000:cl=stereo",
     "-vf", f"scale={W}:{H},fps={FPS},setsar=1", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", intro])
segs.append(intro)
for i, line in enumerate(LINES):
    n = i + 1; vo = os.path.join(HERE, "voice", f"voice_{n:02d}.wav"); vd = dur(vo); D = vd + 0.25
    cs = cap_chunks(line); w = [len(c) for c in cs]; tot = sum(w); t0 = 0.05; ins = []; fc = [f"[0:v]scale={W}:{H},zoompan=z='min(zoom+0.0007,1.08)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={int(D*FPS)+2}:s={W}x{H}:fps={FPS},setsar=1[v0]"]
    last = "v0"; acc = 0
    for k, c in enumerate(cs):
        p = f"{OUT}/c{n}_{k}.png"; cap_png(c, p); ins += ["-i", p]
        a = t0 + vd * acc / tot; acc += w[k]; b = D if k == len(cs) - 1 else t0 + vd * acc / tot
        fc.append(f"[{last}][{k+1}:v]overlay=0:0:enable='between(t,{a:.2f},{b:.2f})'[w{k}]"); last = f"w{k}"
    ai = len(cs) + 1; fc.append(f"[{ai}:a]aresample=48000,apad=whole_dur={D:.3f}[a]")
    seg = f"{OUT}/s{n:02d}.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-t", f"{D:.3f}", "-i", f"{OUT}/sc{n}.png", *ins, "-i", vo, "-filter_complex", ";".join(fc),
         "-map", f"[{last}]", "-map", "[a]", "-t", f"{D:.3f}", "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
         "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", seg])
    segs.append(seg)
open(f"{OUT}/list.txt", "w").write("".join(f"file '{s}'\n" for s in segs))
run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", f"{OUT}/list.txt", "-c", "copy", f"{OUT}/short_novoice_music.mp4"])
print("done", dur(f"{OUT}/short_novoice_music.mp4"))
