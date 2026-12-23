#!/usr/bin/env python3
"""던전 스토리 폐광 롱폼 (스토리 총정리 연출기 + 인물·보스·아이템·퀘스트 카드): 게임 화면 위에 글자 연출(쾅쾅쾅 제목, 인용, 숫자)을 얹은 영상 조각 만들기.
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


def checks(name, items, done=(), yrs=None):
    """체크리스트 4칸, done 에 든 번호는 초록 체크 + 연도 스티커"""
    im = blank(); lay = blank(); ImageDraw.Draw(lay).rounded_rectangle((480, 170, 1440, 210 + 120 * len(items)), 30, fill=(10, 12, 20, 210)); im.alpha_composite(lay)
    for k, s in enumerate(items):
        y = 250 + k * 120; d = ImageDraw.Draw(im)
        d.rounded_rectangle((540, y - 30, 600, y + 30), 10, outline=GOLD, width=5)
        if k in done:
            d.line([(550, y), (567, y + 20), (595, y - 28)], fill=(90, 230, 120), width=11)
            if yrs: d.rounded_rectangle((1250, y - 26, 1400, y + 26), 26, fill=(40, 160, 90)); stext(im, (1325, y), yrs[k], font("Black", 34), blur=4)
        stext(im, (640, y), s, font("Bold", 56), anchor="lm")
    p = os.path.join(OUT, name + ".png"); im.save(p); return p

def bubble(name, lines, who=None, x=1180, y=360, note=None):
    """말풍선 (NPC 대화 상상 장면)"""
    im = blank(); f = font("Bold", 46); d = ImageDraw.Draw(im)
    w = max(d.textlength(s, font=f) for s in lines) + 90; h = 70 * len(lines) + 60 + (50 if who else 0)
    lay = blank(); dl = ImageDraw.Draw(lay)
    dl.rounded_rectangle((x - w / 2, y, x + w / 2, y + h), 36, fill=(250, 246, 232, 235)); dl.polygon([(x - w / 2 + 70, y + h), (x - w / 2 + 40, y + h + 60), (x - w / 2 + 130, y + h)], fill=(250, 246, 232, 235))
    im.alpha_composite(lay); d = ImageDraw.Draw(im); yy = y + 40
    if who: d.text((x - w / 2 + 45, yy), who, font=font("Black", 34), fill=(170, 110, 20)); yy += 50
    for s in lines: d.text((x - w / 2 + 45, yy), s, font=f, fill=(30, 28, 26)); yy += 70
    if note: stext(im, (W / 2, 990), note, font("Medium", 30), fill=GREY)
    p = os.path.join(OUT, name + ".png"); im.save(p); return p

def bars(name, title, vals, labels, unit="", down=True):
    """막대그래프 카드"""
    im = blank(); lay = blank(); ImageDraw.Draw(lay).rounded_rectangle((460, 150, 1460, 880), 30, fill=(10, 12, 20, 215)); im.alpha_composite(lay)
    stext(im, (W / 2, 220), title, font("Black", 52)); d = ImageDraw.Draw(im); mx = max(vals)
    for k, (v, l) in enumerate(zip(vals, labels)):
        cx = 760 + k * 400; top = 780 - 450 * v / mx; col = BLUE if k == 0 else (RED if down else GOLD)
        d.rounded_rectangle((cx - 110, top, cx + 110, 780), 14, fill=col)
        stext(im, (cx, 830), l, font("Bold", 40)); stext(im, (cx, top - 40), f"{v}{unit}" if unit else "", font("Black", 44))
    p = os.path.join(OUT, name + ".png"); im.save(p); return p

def tag(name, s, x=1700, y=120, col="red"):
    """작은 스티커"""
    C = {"red": (220, 60, 50), "green": (40, 160, 90), "blue": (40, 110, 210), "gold": (200, 150, 30)}
    im = blank(); d = ImageDraw.Draw(im); f = font("Black", 40); w = d.textlength(s, font=f) + 60
    d.rounded_rectangle((x - w / 2, y - 38, x + w / 2, y + 38), 38, fill=C[col]); stext(im, (x, y), s, f, blur=3)
    p = os.path.join(OUT, name + ".png"); im.save(p); return p

def name(name, nm, role="", y=250, col="gold"):
    """인물·보스 이름 카드 (가운데 위, 크게)"""
    C = {"gold": GOLD, "red": (235, 80, 70), "blue": (120, 180, 255), "green": (110, 220, 140), "purple": (190, 130, 255)}
    im = blank(); lay = blank(); dl = ImageDraw.Draw(lay)
    f1 = font("Black", 64); f2 = font("Bold", 32); d = ImageDraw.Draw(im)
    w = max(d.textlength(nm, font=f1), d.textlength(role, font=f2)) + 120
    top = y - (70 if role else 50); bot = y + 55
    dl.rounded_rectangle((W / 2 - w / 2, top, W / 2 + w / 2, bot), 26, fill=(8, 10, 18, 190)); im.alpha_composite(lay)
    d = ImageDraw.Draw(im); d.line([(W / 2 - w / 2 + 40, bot - 6), (W / 2 + w / 2 - 40, bot - 6)], fill=C[col] + (255,), width=4)
    if role: stext(im, (W / 2, top + 30), role, f2, fill=C[col], blur=3)
    stext(im, (W / 2, y + 12 if role else y), nm, f1, blur=4)
    p = os.path.join(OUT, name + ".png"); im.save(p); return p

def item(name, items, y=300):
    """아이템·퀘스트 카드: [[글자, 색이름], ...] (게임 툴팁 느낌)"""
    C = {"quest": (255, 210, 0), "white": (255, 255, 255), "purple": (190, 110, 255), "blue": (80, 150, 255), "green": (30, 255, 0)}
    im = blank(); f = font("Black", 52); d0 = ImageDraw.Draw(im)
    ws = [d0.textlength(t, font=f) + 90 for t, _ in items]; gap = 40; tw = sum(ws) + gap * (len(items) - 1); x = W / 2 - tw / 2
    lay = blank(); dl = ImageDraw.Draw(lay)
    for (t, c), w in zip(items, ws):
        dl.rounded_rectangle((x, y - 55, x + w, y + 55), 12, fill=(6, 10, 32, 225), outline=(190, 190, 200, 255), width=3); x += w + gap
    im.alpha_composite(lay); x = W / 2 - tw / 2
    for (t, c), w in zip(items, ws):
        stext(im, (x + w / 2, y), t, f, fill=C[c], blur=3); x += w + gap
    p = os.path.join(OUT, name + ".png"); im.save(p); return p

YEARS = ["1994", "1995", "2002", "2003", "2004"]
def timeline(name, cur=-1, fork=0, side=None):
    """화면 위 연표 띠. cur: 현재 연도 칸(0~4), fork: 0=갈라지기 전, 1=갈라짐, side: 'up'(본섭)|'down'(포에버) 강조"""
    im = blank(); lay = blank(); dl = ImageDraw.Draw(lay)
    x0, x1, y = 760, 1500, 76
    dl.rounded_rectangle((x0 - 40, 30, 1880, 124 if not fork else 150), 26, fill=(8, 10, 18, 150)); im.alpha_composite(lay)
    d = ImageDraw.Draw(im); f = font("Bold", 24); fb = font("Black", 26)
    xs = [x0 + (x1 - x0) * k / (len(YEARS) - 1) for k in range(len(YEARS))]
    d.line([(x0, y), (x1, y)], fill=(255, 255, 255, 140), width=4)
    if cur >= 0: d.line([(x0, y), (xs[min(cur, 4)], y)], fill=GOLD + (255,), width=6)
    for k, (x, s) in enumerate(zip(xs, YEARS)):
        on = k == cur; r = 11 if on else 7
        d.ellipse((x - r, y - r, x + r, y + r), fill=GOLD if k <= cur else (200, 200, 210))
        stext(im, (x, y + 30), s, fb if on else f, fill=GOLD if on else GREY, blur=4)
    if fork:
        bx = x1 + 70; up, dn = (1860, y - 20), (1860, y + 44)
        d.line([(x1, y), (bx, y)], fill=GOLD + (255,), width=6)
        cu = (120, 190, 255) if side == "up" else (150, 150, 160); cd = (90, 230, 140) if side == "down" else (150, 150, 160)
        d.line([(bx, y), (bx + 60, up[1]), (1700, up[1])], fill=cu, width=6 if side == "up" else 4, joint="curve")
        d.line([(bx, y), (bx + 60, dn[1]), (1700, dn[1])], fill=cd, width=6 if side == "down" else 4, joint="curve")
        d.ellipse((bx - 10, y - 10, bx + 10, y + 10), fill=RED)
        stext(im, (1712, up[1]), "본섭 → 2027", font("Black" if side == "up" else "Bold", 24), fill=cu, anchor="lm", blur=4)
        stext(im, (1712, dn[1]), "포에버 → ?", font("Black" if side == "down" else "Bold", 24), fill=cd, anchor="lm", blur=4)
    p = os.path.join(OUT, name + ".png"); im.save(p); return p

def clip(src, ss, D, out, crop=None, dark=0.0, blur=0, slow=1.0):
    vf = ""
    if crop: x, y, w, h = crop; vf += f"crop=iw*{w}:ih*{h}:iw*{x}:ih*{y},"
    vf += f"setpts=PTS/{slow},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1"
    if blur: vf += f",gblur=sigma={blur}"
    if dark and dark > 0: vf += f",eq=brightness=-{dark}:saturation=0.8"
    if dark and dark < 0: vf += f",eq=brightness={-dark}:gamma=1.45:saturation=1.15"   # 어두운 던전 화면 밝히기
    img = src.lower().endswith((".jpg", ".png"))
    if img:   # 사진(지도)은 천천히 확대
        vf = vf.replace(f"fps={FPS},", f"fps={FPS},zoompan=z='min(1+0.0009*on,1.25)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},")
    inp = ["-loop", "1", "-t", f"{D + 0.3:.3f}", "-i", os.path.join(CLIPS, src)] if img else ["-ss", str(ss), "-t", f"{D * slow + 0.3:.3f}", "-i", os.path.join(CLIPS, src)]
    run(["ffmpeg", "-y", "-v", "error", *inp, "-vf", vf + ",tpad=stop_mode=clone:stop_duration=10",
         "-t", f"{D:.3f}", "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-video_track_timescale", "15360", out])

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
        ins += ["-i", png]; LP = f"loop=loop=-1:size=1:start=0,setpts=N/{FPS}/TB,trim=end={D:.3f},"
        if mode == "pop":   # 1.35배에서 0.18초 만에 제자리로 '쾅'
            fc.append(f"[{k+1}:v]{LP}format=rgba,scale=w='{W}*(1+0.35*max(0\\,min(1\\,1-(t-{a:.2f})/0.18)))':h=-1:eval=frame[p{k}]")
            fc.append(f"[{last}][p{k}]overlay=x='(W-w)/2':y='(H-h)/2':enable='between(t,{a:.2f},{e:.2f})'[o{k}]")
        elif mode == "static":
            fc.append(f"[{k+1}:v]{LP}format=rgba[p{k}]")
            fc.append(f"[{last}][p{k}]overlay=0:0:enable='between(t,{a:.2f},{e:.2f})'[o{k}]")
        else:
            fc.append(f"[{k+1}:v]{LP}format=rgba,fade=t=in:st={a:.2f}:d=0.5:alpha=1[p{k}]")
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
        t = c.pop("type"); P[k] = {"slam": slam, "quote": quote, "big": big, "split": split, "checklist": checklist, "checks": checks, "bubble": bubble, "bars": bars, "tag": tag, "timeline": timeline, "name": name, "item": item}[t](k, **c)
    for n, spec in S["lines"].items():
        n = int(n)
        if os.environ.get("ONLY") and str(n) not in os.environ["ONLY"].split(","): continue
        ovs = [(P[o[0]], o[1], o[2] if len(o) > 2 else None, o[3] if len(o) > 3 else "pop") for o in spec["ov"]]
        fx(n, [tuple(b) for b in spec["bg"]], ovs)
