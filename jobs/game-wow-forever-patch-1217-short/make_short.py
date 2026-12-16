#!/usr/bin/env python3
"""12/17 힐러 개편 쇼츠 (1080x1920). voice/voice_NN.wav 와 장면 1:1. 0.5초 썸네일 인트로 포함."""
import json, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "..", "game-wow-forever-patch-1217", "img")
OUT = sys.argv[1]; HYJAL = sys.argv[2]   # 하이잘 영상(썸네일 배경용)
os.makedirs(OUT, exist_ok=True)
W, H, FPS = 1080, 1920, 30
F = "/usr/share/fonts/opentype/noto/NotoSansCJK-{}.ttc"
def font(w, s): return ImageFont.truetype(F.format(w), s, index=1)
GREEN, RED, GREY, YEL = (110, 230, 120), (255, 90, 80), (175, 182, 198), (255, 214, 70)
COL = {"pal": (232, 182, 70), "pri": (225, 230, 240), "sha": (70, 150, 240), "war": (198, 140, 90), "gold": (120, 200, 90), "base": (120, 205, 255)}
ILL = {k: Image.open(os.path.join(IMG, f"class_{n}.png")).convert("RGBA") for k, n in
       (("pal", "paladin"), ("pri", "priest"), ("sha", "shaman"), ("war", "warrior"))}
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

def scene(n, k, head, before=None, after=None, sub=None, big=None, bigcol=GREEN, multi=None):
    c = COL[k]; im = bg(c)
    if multi: [ill(im, kk, 480, 190 + i * 330 if len(multi) == 3 else 140 + i * 265, 980) for i, kk in enumerate(multi)]
    elif k in ILL: ill(im, k, 540, 480, 990)
    d = ImageDraw.Draw(im)
    T(d, (480, 300), head, font("Black", 66))
    if before is not None:
        T(d, (480, 1050), f"{before}  →", font("Bold", 72), fill=GREY)
        T(d, (480, 1150), after, font("Black", 120), fill=GREEN)
    if big: T(d, (480, 1100), big, font("Black", 130), fill=bigcol)
    if sub: T(d, (480, 400), sub, font("Bold", 46), fill=c, sw=3)
    T(d, (480, 1455), "이미지: Blizzard Entertainment", font("Regular", 28), fill=GREY, sw=2)
    im.convert("RGB").save(f"{OUT}/sc{n}.png")

S = [
 dict(k="base", head="치유량 ×2?", multi=["pal", "pri", "sha"], big="이번 주 변경", bigcol=YEL),
 dict(k="pal", head="신성 충격", sub="신성 성기사 · 기본 치유량", big="+100%"),
 dict(k="pal", head="빛의 섬광 보너스", sub="신성 성기사 · 빛의 서약", before="175", after="350"),
 dict(k="pri", head="회개 +100%", sub="수양 사제 · 보호막 마나 할인", before="15%", after="60%"),
 dict(k="sha", head="성난 해일 재사용", sub="복원 주술사", before="12초", after="8초"),
 dict(k="sha", head="연쇄 치유 보너스", sub="복원 주술사 · 성난 해일", before="25%", after="50%"),
 dict(k="war", head="필사의 일격", sub="무기 전사 · 무기 피해", before="100%", after="150%"),
 dict(k="gold", head="진짜 큰 변화는?", sub="공격대 영약 약초", big="-33%", bigcol=RED),
 dict(k="base", head="여러분 직업은?", multi=["pal", "pri", "sha", "war"], big="웃었나요?", bigcol=YEL),
 dict(k="base", head="팔로우!", multi=["pal", "pri", "sha", "war"], big="게임 소식", bigcol=YEL),
]
assert len(S) == len(LINES)
for i, s in enumerate(S): scene(i + 1, **s)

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

# 썸네일 (게임 화면 전체 + 글자): 영상 앞 0.5초에도 넣음
run(["ffmpeg", "-y", "-v", "error", "-ss", "250", "-i", HYJAL, "-frames:v", "1", f"{OUT}/raw.png"])
r = Image.open(f"{OUT}/raw.png"); w0, h0 = r.size
r = r.crop((int(w0 * 0.02), int(h0 * 0.03), int(w0 * 0.74), int(h0 * 0.75)))
s = H / r.height; r = r.resize((int(r.width * s), H)); x = (r.width - W) // 2; th = r.crop((x, 0, x + W, H)).convert("RGBA")
dk = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(dk)
for y in range(H): dd.line([(0, y), (W, y)], fill=(0, 0, 0, int(60 + 120 * abs(y - 1000) / 1000)))
th.alpha_composite(dk); ill(th, "pal", 700, 760, 1250)
d = ImageDraw.Draw(th)
d.rounded_rectangle((70, 300, 430, 380), radius=40, fill=(30, 120, 220)); T(d, (250, 340), "와우 포에버", font("Black", 44), sw=0)
T(d, (470, 520), "이 기술", font("Black", 150), sw=8); T(d, (470, 700), "치유량 2배?!", font("Black", 130), fill=YEL, sw=8)
d.rounded_rectangle((90, 1290, 860, 1400), radius=55, fill=(0, 0, 0, 180), outline=YEL, width=6)
T(d, (475, 1345), "12월 17일 변경사항", font("Black", 62), sw=0)
T(d, (475, 1470), "힐러 3직업 대개편", font("Black", 70), fill=RED, sw=6)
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
