#!/usr/bin/env python3
"""낭만 롱폼: 게임 화면 위에 글자 연출(쾅쾅쾅 제목, 인용, 숫자)을 얹은 영상 조각 만들기.
사용: python3 make_fx.py <클립폴더> <출력폴더>
각 조각: 배경 영상(공식/CC 화면) + 시간에 맞춰 '쾅' 등장하는 투명 PNG. 길이는 해당 문장 목소리 길이 + 0.45초."""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__)); CLIPS, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
W, H, FPS = 1920, 1080, 30
F = "/usr/share/fonts/opentype/noto/NotoSansCJK-{}.ttc"
def font(w, s): return ImageFont.truetype(F.format(w), s, index=1)
GOLD, RED, WHITE, GREY, BLUE = (255, 200, 70), (255, 80, 70), (255, 255, 255), (200, 205, 215), (120, 190, 255)
def run(c):
    r = subprocess.run([str(x) for x in c], capture_output=True, text=True)
    if r.returncode: print(r.stderr[-1500:]); raise SystemExit(1)
    return r.stdout
def dur(p): return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).strip())
def V(n): return os.path.join(HERE, "voice", f"voice_{n:02d}.wav")

def blank(): return Image.new("RGBA", (W, H), (0, 0, 0, 0))
def stext(im, xy, s, f, fill=WHITE, anchor="mm", blur=10, a=230):
    sh = blank(); ImageDraw.Draw(sh).text((xy[0], xy[1] + 5), s, font=f, fill=(0, 0, 0, a), anchor=anchor)
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur))); ImageDraw.Draw(im).text(xy, s, font=f, fill=fill, anchor=anchor)

def slam(name, head, sub=None, meta=None, y=430, col="white", size=86, tilt=0):
    col = {"gold": GOLD, "red": RED, "white": WHITE}.get(col, WHITE)
    """유튜브 제목 같은 '위기론 문구' 카드"""
    im = blank(); d = ImageDraw.Draw(im); f = font("Black", size)
    while d.textlength(head, font=f) > 1640: f = font("Black", f.size - 4)
    tw = d.textlength(head, font=f)
    lay = blank(); ImageDraw.Draw(lay).rounded_rectangle((W / 2 - tw / 2 - 50, y - f.size * 0.85, W / 2 + tw / 2 + 50, y + f.size * 0.85 + (70 if meta else 0)), 30, fill=(12, 10, 14, 205), outline=(255, 70, 60, 200), width=4)
    im.alpha_composite(lay); stext(im, (W / 2, y), head, f, fill=col)
    if sub: stext(im, (W / 2, y - f.size - 40), sub, font("Bold", 34), fill=GREY)
    if meta: stext(im, (W / 2, y + f.size * 0.85 + 20), meta, font("Bold", 38), fill=GOLD)
    if tilt: im = im.rotate(tilt, resample=Image.BICUBIC, center=(W / 2, y))
    p = os.path.join(OUT, name + ".png"); im.save(p); return p

def quote(name, lines, by=None, y=470, col=WHITE):
    im = blank(); lay = blank(); ImageDraw.Draw(lay).rectangle((0, y - 190, W, y + 190 + (60 if by else 0)), fill=(0, 0, 0, 140))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(30)))
    C = {"white": WHITE, "gold": GOLD, "red": RED, "blue": BLUE}
    for k, (s, c) in enumerate(lines): stext(im, (W / 2, y - 70 + k * 130), s, font("Black", 92), fill=C.get(c, WHITE))
    if by: stext(im, (W / 2, y + 200), by, font("Medium", 32), fill=GREY)
    p = os.path.join(OUT, name + ".png"); im.save(p); return p

def big(name, num, unit, y=440, col="gold"):
    col = {"gold": GOLD, "red": RED, "white": WHITE, "blue": BLUE}.get(col, GOLD)
    im = blank(); lay = blank(); ImageDraw.Draw(lay).ellipse((W / 2 - 600, y - 260, W / 2 + 600, y + 260), fill=(0, 0, 0, 150))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(60)))
    stext(im, (W / 2, y - 20), num, font("Black", 210), fill=col, blur=16); stext(im, (W / 2, y + 150), unit, font("Bold", 50))
    p = os.path.join(OUT, name + ".png"); im.save(p); return p

def split(name, left, right):
    im = blank(); d = ImageDraw.Draw(im)
    for x0, s, c in ((0, left, BLUE), (W // 2, right, RED)):
        lay = blank(); ImageDraw.Draw(lay).rectangle((x0, 300, x0 + W // 2, 640), fill=c + (70,)); im.alpha_composite(lay)
        stext(im, (x0 + W // 4, 470), s, font("Black", 96))
    stext(im, (W / 2, 470), "VS", font("Black", 120), fill=GOLD)
    p = os.path.join(OUT, name + ".png"); im.save(p); return p

def checklist(name, items):
    im = blank(); lay = blank(); ImageDraw.Draw(lay).rounded_rectangle((560, 170, 1360, 210 + 120 * len(items)), 30, fill=(10, 12, 20, 210)); im.alpha_composite(lay)
    for k, s in enumerate(items):
        y = 250 + k * 120; d = ImageDraw.Draw(im)
        d.rounded_rectangle((620, y - 30, 680, y + 30), 10, outline=GOLD, width=5)
        stext(im, (720, y), s, font("Bold", 56), anchor="lm")
    p = os.path.join(OUT, name + ".png"); im.save(p); return p

def clip(src, ss, D, out, crop=None, dark=0.0, blur=0, slow=1.0):
    vf = ""
    if crop: x, y, w, h = crop; vf += f"crop=iw*{w}:ih*{h}:iw*{x}:ih*{y},"
    vf += f"setpts=PTS/{slow},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1"
    if blur: vf += f",gblur=sigma={blur}"
    if dark: vf += f",eq=brightness=-{dark}:saturation=0.8"
    run(["ffmpeg", "-y", "-v", "error", "-ss", str(ss), "-t", f"{D * slow + 0.3:.3f}", "-i", os.path.join(CLIPS, src), "-vf", vf + ",tpad=stop_mode=clone:stop_duration=10",
         "-t", f"{D:.3f}", "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out])

def fx(n, bgs, ovs, extra=0.45):
    """bgs: [(파일, 시작초, crop, dark, blur)] 균등 분할 · ovs: [(png, 등장초, 끝초|None, 'pop'|'fade')] → fx_NN.mp4"""
    D = dur(V(n)) + extra; parts = []; cd = D / len(bgs)
    for j, b in enumerate(bgs):
        p = os.path.join(OUT, f"bg{n:02d}_{j}.mp4"); clip(b[0], b[1], cd + 0.04, p, *b[2:]); parts.append(p)
    lst = os.path.join(OUT, f"bg{n:02d}.txt"); open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    bgv = os.path.join(OUT, f"bg{n:02d}.mp4"); run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", bgv])
    ins = ["-i", bgv]; fc = []; last = "0:v"
    for k, (png, a, e, mode) in enumerate(ovs):
        e = D if e is None else e
        ins += ["-loop", "1", "-t", f"{D:.3f}", "-i", png]
        if mode == "pop":   # 1.35배에서 0.18초 만에 제자리로 '쾅'
            fc.append(f"[{k+1}:v]format=rgba,scale=w='{W}*(1+0.35*max(0\\,1-(t-{a:.2f})/0.18))':h=-1:eval=frame[p{k}]")
            fc.append(f"[{last}][p{k}]overlay=x='(W-w)/2':y='(H-h)/2':enable='between(t,{a:.2f},{e:.2f})'[o{k}]")
        else:
            fc.append(f"[{k+1}:v]format=rgba,fade=t=in:st={a:.2f}:d=0.5:alpha=1[p{k}]")
            fc.append(f"[{last}][p{k}]overlay=0:0:enable='between(t,{a:.2f},{e:.2f})'[o{k}]")
        last = f"o{k}"
    out = os.path.join(OUT, f"fx_{n:02d}.mp4")
    run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(fc) if fc else "null", "-map", f"[{last}]" if fc else "0:v",
         "-t", f"{D:.3f}", "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out])
    print("fx", n, round(D, 1), flush=True); return out

if __name__ == "__main__":
    S = json.load(open(os.path.join(HERE, "fx.json"), encoding="utf-8"))
    # 글자 카드
    P = {}
    for k, c in S["cards"].items():
        t = c.pop("type"); P[k] = {"slam": slam, "quote": quote, "big": big, "split": split, "checklist": checklist}[t](k, **c)
    for n, spec in S["lines"].items():
        n = int(n)
        if os.environ.get("ONLY") and str(n) not in os.environ["ONLY"].split(","): continue
        ovs = [(P[o[0]], o[1], o[2] if len(o) > 2 else None, o[3] if len(o) > 3 else "pop") for o in spec["ov"]]
        fx(n, [tuple(b) for b in spec["bg"]], ovs)
