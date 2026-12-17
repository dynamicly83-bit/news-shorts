#!/usr/bin/env python3
"""12/17 힐러 개편 쇼츠 (1080x1920). voice/voice_NN.wav 와 장면 1:1. 0.5초 썸네일 인트로 포함."""
import json, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
IMGS = [os.path.join(HERE, "img"), os.path.join(HERE, "..", "game-wow-forever-patch-1217", "img")]
OUT = sys.argv[1]; HYJAL = sys.argv[2]   # 하이잘 영상(썸네일 배경용)
os.makedirs(OUT, exist_ok=True)
W, H, FPS = 1080, 1920, 30
F = "/usr/share/fonts/opentype/noto/NotoSansCJK-{}.ttc"
def font(w, s): return ImageFont.truetype(F.format(w), s, index=1)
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

CREDIT = "이미지: Blizzard Entertainment · 데이터: 레이더 아이오 · 워크래프트 로그(카미랩스)"
ALL = ["hun", "war", "pal", "rog", "pri", "mag", "wlk", "dru", "sha"]
def grid(im, keys, y0=430, h=250):
    for i, k in enumerate(keys):
        cx = 200 + (i % 3) * 280; ill(im, k, h, cx, y0 + (i // 3 + 1) * 260)
def finish(im, n, head, sub=None):
    d = ImageDraw.Draw(im); T(d, (480, 300), head, font("Black", 70))
    if sub: T(d, (480, 395), sub, font("Bold", 44), fill=YEL, sw=3)
    T(d, (480, 1455), CREDIT, font("Regular", 24), fill=GREY, sw=2)
    im.convert("RGB").save(f"{OUT}/sc{n}.png")
def silhouette(k):
    il = ILL[k].copy(); a = il.split()[3]; s = Image.new("RGBA", il.size, (8, 8, 14, 255)); s.putalpha(a); return s

im = bg(COL["base"]); grid(im, ALL); finish(im, 1, "인기 = 실력?")
im = bg(COL["hun"]); ill(im, "hun", 640, 480, 1000); d = ImageDraw.Draw(im)
T(d, (480, 1110), "15.1%", font("Black", 150), fill=GREEN); finish(im, 2, "인기 1위 사냥꾼", "전체 캐릭터 비율 · 레이더 아이오 11/24")
im = bg(COL["hun"]); ill(im, "hun", 600, 480, 980); d = ImageDraw.Draw(im)
T(d, (480, 1050), "15.1%  →", font("Bold", 72), fill=GREY); T(d, (480, 1160), "9.6%", font("Black", 130), fill=RED)
finish(im, 3, "60레벨만 보면", "워크래프트 로그 11/28")
im = bg(COL["hun"]); d = ImageDraw.Draw(im)
for r in range(20):
    col, x = (r // 10), 110 + (r // 10) * 420; y = 470 + (r % 10) * 72
    hit = r == 8
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
    dl.rounded_rectangle((x, y, x + 400, y + 60), radius=14, fill=(110, 230, 120, 230) if hit else (255, 255, 255, 30))
    im.alpha_composite(lay); d = ImageDraw.Draw(im)
    T(d, (x + 40, y + 30), f"{r+1}", font("Black", 34), fill=(0, 0, 0) if hit else GREY, sw=0)
    if hit: T(d, (x + 220, y + 30), "사격 사냥꾼", font("Black", 34), fill=(0, 0, 0), sw=0)
finish(im, 4, "레이드 데이터 티어", "20개 특성 중")
im = bg(COL["rog"]); s_ = silhouette("rog"); sc = 620 / s_.height; s_ = s_.resize((int(s_.width * sc), 620))
glow = Image.new("RGBA", im.size, (0, 0, 0, 0)); g = Image.new("RGBA", s_.size, COL["rog"] + (0,)); g.putalpha(s_.split()[3])
glow.alpha_composite(g, (480 - s_.width // 2, 360)); im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(30))); im.alpha_composite(s_, (480 - s_.width // 2, 360))
d = ImageDraw.Draw(im); T(d, (480, 680), "?", font("Black", 260), fill=YEL); T(d, (480, 1110), "4.4%", font("Black", 140), fill=YEL)
finish(im, 5, "그럼 1위는?", "100명 중 4명만 고르던 특성")
im = bg(COL["rog"]); ill(im, "rog", 620, 480, 1000); d = ImageDraw.Draw(im)
T(d, (480, 1120), "1위 · 100%", font("Black", 120), fill=YEL); finish(im, 6, "잠행 도적", "세 레이드 합산 데이터 티어")
im = bg(COL["base"]); d = ImageDraw.Draw(im)
for i, (k, nm, p) in enumerate((("dru", "야성 드루이드", "90%"), ("war", "분노 전사", "89%"), ("wlk", "고통 흑마법사", "89%"))):
    cx = 180 + i * 300; ill(im, k, 440, cx, 920); d = ImageDraw.Draw(im)
    T(d, (cx, 990), nm, font("Black", 38), sw=3); T(d, (cx, 1090), p, font("Black", 90), fill=GREEN)
finish(im, 7, "2위 · 3위", "1위 대비 점수")
im = bg(COL["war"]); ill(im, "war", 600, 480, 960); d = ImageDraw.Draw(im)
T(d, (480, 1040), "꼴찌 57%", font("Black", 110), fill=RED)
d.rounded_rectangle((170, 1110, 790, 1200), radius=45, fill=(20, 60, 25), outline=GREEN, width=5)
T(d, (480, 1155), "이번 주: 필사의 일격 150%", font("Black", 44), fill=GREEN, sw=0)
finish(im, 8, "무기 전사", "데이터: 12/9~14 · 상향: 12/15")
im = bg(COL["base"]); d = ImageDraw.Draw(im)
for i, (t, rows) in enumerate((("인기 순위", [("1", "사냥꾼"), ("9", "도적")]), ("데이터 티어", [("1", "잠행 도적"), ("9", "사격 사냥꾼")]))):
    x = 90 + i * 460; lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).rounded_rectangle((x, 470, x + 420, 1180), radius=30, fill=(10, 14, 26, 210), outline=(255, 255, 255, 80), width=3)
    im.alpha_composite(lay); d = ImageDraw.Draw(im); T(d, (x + 210, 540), t, font("Black", 50), fill=YEL, sw=0)
    for j, (r, nm) in enumerate(rows):
        T(d, (x + 210, 680 + j * 230), f"{r}위", font("Black", 80), sw=0); T(d, (x + 210, 780 + j * 230), nm, font("Bold", 44), sw=0)
finish(im, 9, "다른 표였다", "여러분 직업은 몇 위?")
im = bg(COL["base"]); grid(im, ALL); finish(im, 10, "팔로우!", "더 다양한 게임 소식")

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
run(["ffmpeg", "-y", "-v", "error", "-ss", "250", "-i", HYJAL, "-frames:v", "1", f"{OUT}/raw.png"])
r = Image.open(f"{OUT}/raw.png"); w0, h0 = r.size
r = r.crop((int(w0 * 0.02), int(h0 * 0.03), int(w0 * 0.74), int(h0 * 0.75)))
s = H / r.height; r = r.resize((int(r.width * s), H)); x = (r.width - W) // 2; th = r.crop((x, 0, x + W, H)).convert("RGBA")
dk = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(dk)
for y in range(H): dd.line([(0, y), (W, y)], fill=(0, 0, 0, int(60 + 120 * abs(y - 1000) / 1000)))
th.alpha_composite(dk)
s_ = silhouette("rog"); sc = 720 / s_.height; s_ = s_.resize((int(s_.width * sc), 720))
g = Image.new("RGBA", s_.size, (255, 230, 90, 0)); g.putalpha(s_.split()[3]); gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gl.alpha_composite(g, (480 - s_.width // 2 + 60, 560))
th.alpha_composite(gl.filter(ImageFilter.GaussianBlur(28))); th.alpha_composite(s_, (480 - s_.width // 2 + 60, 560))
d = ImageDraw.Draw(th)
d.rounded_rectangle((70, 300, 430, 380), radius=40, fill=(30, 120, 220)); T(d, (250, 340), "와우 포에버", font("Black", 44), sw=0)
T(d, (470, 510), "인기 1위가", font("Black", 130), sw=8); T(d, (470, 680), "9위?!", font("Black", 170), fill=YEL, sw=8)
d.rounded_rectangle((200, 1290, 760, 1400), radius=55, fill=(0, 0, 0, 180), outline=YEL, width=6)
T(d, (480, 1345), "데이터 티어", font("Black", 62), sw=0)
T(d, (480, 1470), "1위는 4%짜리", font("Black", 70), fill=RED, sw=6)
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
