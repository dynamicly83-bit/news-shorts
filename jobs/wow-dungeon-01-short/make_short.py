#!/usr/bin/env python3
"""던전 스토리 폐광 쇼츠 (1080x1920). 공식 영상 세로 크롭 + 쾅쾅 제목 + 데이비드 목소리 + 끊기지 않는 음악.
사용: python3 make_short.py <클립폴더> <출력폴더> <음악.mp3>"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__)); CLIPS, OUT, MUSIC = sys.argv[1], sys.argv[2], sys.argv[3]; os.makedirs(OUT, exist_ok=True)
W, H, FPS = 1080, 1920, 30
F = "/usr/share/fonts/opentype/noto/NotoSansCJK-{}.ttc"
def font(w, s): return ImageFont.truetype(F.format(w), s, index=1)
GOLD, RED, WHITE, GREY = (255, 205, 70), (255, 80, 70), (255, 255, 255), (205, 210, 220)
CX = 500
import json as _j
B544 = (0, 0.1222, 1, 0.7556)
GW = (0.1, 0.0, 0.8, 0.6)
SRC = {"VCF": ("KIhKL_PWrqA_00000_00214.mp4", (0.04, 0.12, 0.92, 0.62)), "DM": ("Meh2V4N8WAw_00000_04952.mp4", (0.13, 0.08, 0.74, 0.70)),
       "G3": ("fbfa6xPs9DM_00000_00320.mp4", GW), "G4": ("p029qn8T_ng_00000_00306.mp4", GW), "G5": ("HDMX9JrJlQs_00000_00750.mp4", GW),
       "W3I": ("c2vm-QjK2xQ_00000_00300.mp4", None), "SWT": ("vnMliwf0HeU_00000_01631.mp4", (0.14, 0.09, 0.68, 0.58))}
BRIGHT = {"DM"}
CAP = _j.load(open(os.path.join(HERE, "captions.json"), encoding="utf-8"))["lines"]
N_ = len(CAP); VOICE = [os.path.join(HERE, "voice", f"voice_{i:02d}.wav") for i in range(1, N_ + 1)]

def run(c):
    r = subprocess.run([str(x) for x in c], capture_output=True, text=True)
    if r.returncode: print(r.stderr[-2000:]); raise SystemExit(1)
    return r.stdout
def dur(p): return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).strip())
def blank(): return Image.new("RGBA", (W, H), (0, 0, 0, 0))
def stext(im, xy, s, f, fill=WHITE, anchor="mm", blur=8, a=220):
    sh = blank(); ImageDraw.Draw(sh).text((xy[0], xy[1] + 4), s, font=f, fill=(0, 0, 0, a), anchor=anchor)
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur))); ImageDraw.Draw(im).text(xy, s, font=f, fill=fill, anchor=anchor)
def save(im, n): p = os.path.join(OUT, n + ".png"); im.save(p); return p

def wrap(s, n):
    out, cur = [], ""
    for w in s.split():
        if cur and len(cur) + 1 + len(w) > n: out.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    if cur: out.append(cur)
    return out

def chunks(text):
    parts = []
    for p in text.replace(". ", ".|").replace(", ", ",|").replace("? ", "?|").split("|"):
        p = p.strip()
        if not p: continue
        if parts and (len(parts[-1]) + len(p) < 20 or len(parts[-1]) <= 5): parts[-1] += " " + p
        else: parts.append(p)
    return parts

def cap_png(name, text):
    im = blank(); ls = wrap(text, 14); lh = 84; y = 1250
    lay = blank(); ImageDraw.Draw(lay).rectangle((0, y - 120, W, y + lh * len(ls) + 40), fill=(0, 0, 0, 120)); im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(40)))
    for k, l in enumerate(ls): stext(im, (CX, y + k * lh), l, font("Bold", 60))
    return save(im, name)

def slam(name, lines, meta=None, y=640, col=WHITE, size=82, tilt=0):
    im = blank(); d = ImageDraw.Draw(im); f = font("Black", size)
    tw = max(d.textlength(l, font=f) for l in lines); h = size * 1.25 * len(lines)
    lay = blank(); ImageDraw.Draw(lay).rounded_rectangle((CX - tw / 2 - 40, y - h / 2 - 30, CX + tw / 2 + 40, y + h / 2 + 30 + (60 if meta else 0)), 28, fill=(12, 10, 14, 215), outline=(255, 70, 60, 220), width=5)
    im.alpha_composite(lay)
    for k, l in enumerate(lines): stext(im, (CX, y - h / 2 + size * 0.62 + k * size * 1.25), l, f, fill=col)
    if meta: stext(im, (CX, y + h / 2 + 40), meta, font("Bold", 40), fill=GOLD)
    if tilt: im = im.rotate(tilt, resample=Image.BICUBIC, center=(CX, y))
    return save(im, name)

def big(name, num, unit, y=700, col=GOLD, size=170):
    im = blank(); lay = blank(); ImageDraw.Draw(lay).ellipse((CX - 520, y - 230, CX + 520, y + 230), fill=(0, 0, 0, 150)); im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(50)))
    stext(im, (CX, y - 20), num, font("Black", size), fill=col, blur=14); stext(im, (CX, y + 120), unit, font("Bold", 46))
    return save(im, name)

def quote(name, lines, y=660):
    im = blank(); lay = blank(); ImageDraw.Draw(lay).rectangle((0, y - 200, W, y + 200), fill=(0, 0, 0, 130)); im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(40)))
    for k, (s, c) in enumerate(lines): stext(im, (CX, y - 60 + k * 130), s, font("Black", 92), fill=c)
    return save(im, name)

def checklist(name, items, y0=470):
    im = blank(); lay = blank(); ImageDraw.Draw(lay).rounded_rectangle((180, y0 - 80, 820, y0 + 120 * len(items) - 20), 30, fill=(10, 12, 20, 210)); im.alpha_composite(lay)
    for k, s in enumerate(items):
        y = y0 + k * 120; ImageDraw.Draw(im).rounded_rectangle((230, y - 30, 290, y + 30), 10, outline=GOLD, width=5); stext(im, (330, y), s, font("Bold", 58), anchor="lm")
    return save(im, name)

def vclip(key, ss, D, out, cx=0.5, dark=0.0, blur=0, _=None):
    """16:9 영상 → 세로 9:16 (가운데 cx 기준으로 잘라냄)"""
    src, cr = SRC[key]
    pre = f"crop=iw*{cr[2]}:ih*{cr[3]}:iw*{cr[0]}:ih*{cr[1]}," if cr else ""
    if key in BRIGHT: pre += "eq=brightness=0.06:gamma=1.45:saturation=1.15,"
    vf = (f"{pre}scale=-2:{H},crop={W}:{H}:'min(max(0,iw*{cx}-{W}/2),iw-{W})':0,fps={FPS},setsar=1"
          + (f",gblur=sigma={blur}" if blur else "") + (f",eq=brightness=-{dark}:saturation=0.85" if dark else ",eq=contrast=1.05:saturation=1.08"))
    run(["ffmpeg", "-y", "-v", "error", "-ss", str(ss), "-t", f"{D + 0.3:.3f}", "-i", os.path.join(CLIPS, src), "-vf", vf + ",tpad=stop_mode=clone:stop_duration=10",
         "-t", f"{D:.3f}", "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", out])

def concat(parts, out):
    open(f"{out}.txt", "w").write("".join(f"file '{x}'\n" for x in parts))
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", f"{out}.txt", "-c", "copy", out])

def compose(b, ovs, voice, D, out, lead):
    ins = ["-i", b]; fc = []; last = "0:v"
    for k, (png, a, e, mode) in enumerate(ovs):
        ins += ["-i", png]; LP = f"loop=loop=-1:size=1:start=0,setpts=N/{FPS}/TB,trim=end={D:.3f},"
        if mode == "pop":
            fc.append(f"[{k+1}:v]{LP}format=rgba,scale=w='{W}*(1+0.35*max(0\\,min(1\\,1-(t-{a:.2f})/0.18)))':h=-1:eval=frame[p{k}]")
            fc.append(f"[{last}][p{k}]overlay=x='(W-w)/2':y='(H-h)/2':enable='between(t,{a:.2f},{e:.2f})'[o{k}]")
        else:
            fc.append(f"[{k+1}:v]{LP}format=rgba[p{k}]"); fc.append(f"[{last}][p{k}]overlay=0:0:enable='between(t,{a:.2f},{e:.2f})'[o{k}]")
        last = f"o{k}"
    ai = len(ovs) + 1; ins += ["-i", voice]
    fc.append(f"[{ai}:a]aresample=48000,adelay={int(lead*1000)}|{int(lead*1000)},apad=whole_dur={D:.3f}[a]")
    run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(fc), "-map", f"[{last}]", "-map", "[a]", "-t", f"{D:.3f}", "-r", str(FPS),
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", out])

def thumb(out):
    vclip("DM", 1225, 0.1, os.path.join(OUT, "_t.mp4"), 0.45)
    run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(OUT, "_t.mp4"), "-frames:v", "1", os.path.join(OUT, "_t.png")])
    im = Image.open(os.path.join(OUT, "_t.png")).convert("RGBA")
    lay = blank(); ImageDraw.Draw(lay).rectangle((0, 380, W, 1100), fill=(0, 0, 0, 140)); im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(60)))
    d = ImageDraw.Draw(im)
    def T(xy, s, f, fill=WHITE): d.text(xy, s, font=f, fill=fill, anchor="mm", stroke_width=7, stroke_fill=(0, 0, 0))
    d.rounded_rectangle((CX - 230, 300, CX + 230, 372), 36, fill=(180, 40, 40)); d.text((CX, 336), "죽음의 폐광", font=font("Black", 44), fill=WHITE, anchor="mm")
    T((CX, 540), "폐광 보스의", font("Black", 110)); T((CX, 690), "원래 직업?!", font("Black", 130), fill=GOLD)
    d.rounded_rectangle((CX - 330, 800, CX + 330, 900), 50, fill=(0, 0, 0, 180), outline=(255, 200, 80), width=6); d.text((CX, 850), "정의를 외친 도적의 정체", font=font("Black", 50), fill=WHITE, anchor="mm")
    im.convert("RGB").save(out, quality=92)

PLAN = [
 ([("DM", 2505, 0.5, 0, 0), ("DM", 1500, 0.5, 0, 0)], [("q1", 0.3, "fade")]),
 ([("DM", 0.5, 0.5, 0, 0), ("DM", 330, 0.5, 0, 0)], [("q2", 0.2, "fade")]),
 ([("G3", 125, 0.5, 0, 0), ("G4", 72, 0.5, 0, 0)], [("s3", 0.4, "pop")]),
 ([("G4", 30, 0.5, 0, 0), ("W3I", 118, 0.5, 0, 0)], [("s4", 0.4, "pop")]),
 ([("G5", 390, 0.5, 0, 0), ("DM", 2500, 0.5, 0, 0)], [("q5", 0.3, "fade")]),
 ([("SWT", 12, 0.5, 0.15, 0), ("SWT", 22, 0.5, 0.2, 0)], [("s6", 0.5, "pop")]),
 ([("SWT", 2, 0.5, 0.1, 0)], [("q7", 0.3, "fade")]),
]
def build_cards():
    return {"q1": quote("q1", [("폐광 보스의 외침", GOLD)]),
            "q2": quote("q2", [("에드윈 밴클리프", WHITE), ("데피아즈단 두목", RED)]),
            "s3": slam("s3", ["원래 직업은", "석공"], y=640, col=GOLD),
            "s4": slam("s4", ["품삯 대신", "추방"], y=640, col=RED),
            "q5": quote("q5", [("폐광 깊은 곳엔", WHITE), ("거대한 군함", GOLD)]),
            "s6": slam("s6", ["진짜 범인은", "따로 있다"], y=640, col=RED),
            "q7": quote("q7", [("그 정체는", WHITE), ("관련 영상에서", GOLD)])}

if __name__ == "__main__":
    P = build_cards(); V = [dur(v) for v in VOICE]; GAP = 0.3; segs = []; t = 0.0
    th = os.path.join(OUT, "thumb.jpg"); thumb(th)
    s0 = os.path.join(OUT, "s00.mp4")
    run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", th, "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", "0.5", "-vf", f"scale={W}:{H},fps={FPS},format=yuv420p",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-c:a", "aac", "-ar", "48000", "-ac", "2", s0]); segs.append(s0); t = 0.5
    hits = []
    for i, (bgs, ovs) in enumerate(PLAN):
        lead = 0.1; D = lead + V[i] + (GAP if i < N_ - 1 else 1.6); parts = []; cd = D / len(bgs)
        for j, b in enumerate(bgs):
            p = os.path.join(OUT, f"b{i+1}_{j}.mp4"); vclip(b[0], b[1], cd + 0.04, p, b[2], b[3], b[4]); parts.append(p)
        bg = os.path.join(OUT, f"b{i+1}.mp4"); concat(parts, bg)
        ov = [(P[k], a, D, m) for k, a, m in ovs]
        cs = chunks(CAP[i]); tot = sum(len(c) for c in cs); a = lead
        for k, c in enumerate(cs):
            e = a + V[i] * len(c) / tot; ov.append((cap_png(f"c{i+1}_{k}", c), a, e + (0.2 if k == len(cs) - 1 else 0), "fade")); a = e
        hits += [t + a_ for _, a_, m in ovs if m == "pop" for a_ in [a_]]
        s = os.path.join(OUT, f"s{i+1:02d}.mp4"); compose(bg, ov, VOICE[i], D, s, lead); segs.append(s); t += D
    concat(segs, os.path.join(OUT, "nomusic.mp4")); total = t
    ins, fc = [], []
    for k, tt in enumerate(hits):
        ins += ["-f", "lavfi", "-i", "aevalsrc='0.9*sin(2*PI*(70-40*t)*t)*exp(-4*t)+0.3*(random(0)-0.5)*exp(-12*t)':d=1:s=48000,lowpass=f=1000"]
        ms = int(tt * 1000); fc.append(f"[{k}:a]adelay={ms}|{ms},aformat=channel_layouts=stereo[s{k}]")
    fc.append("".join(f"[s{k}]" for k in range(len(hits))) + f"amix=inputs={len(hits)}:normalize=0,volume=0.7,apad=whole_dur={total:.3f}[x]")
    run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(fc), "-map", "[x]", "-t", f"{total:.3f}", "-ar", "48000", os.path.join(OUT, "sfx.wav")])
    run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(OUT, "nomusic.mp4"), "-stream_loop", "-1", "-i", MUSIC, "-i", os.path.join(OUT, "sfx.wav"), "-filter_complex",
         f"[1:a]atrim=0:{total:.3f},volume=0.14,afade=t=in:d=0.5,afade=t=out:st={total-1.5:.2f}:d=1.5[m];[0:a][m][2:a]amix=inputs=3:normalize=0[a]",
         "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.3f}", os.path.join(OUT, "final.mp4")])
    print("done", round(total, 1))
