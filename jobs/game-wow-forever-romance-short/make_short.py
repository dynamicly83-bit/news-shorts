#!/usr/bin/env python3
"""와우 포에버 낭만 쇼츠 (1080x1920). 공식 영상 세로 크롭 + 쾅쾅 제목 + 데이비드 목소리 + 끊기지 않는 음악.
사용: python3 make_short.py <클립폴더> <출력폴더> <음악.mp3>"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__)); CLIPS, OUT, MUSIC = sys.argv[1], sys.argv[2], sys.argv[3]; os.makedirs(OUT, exist_ok=True)
W, H, FPS = 1080, 1920, 30
F = "/usr/share/fonts/opentype/noto/NotoSansCJK-{}.ttc"
def font(w, s): return ImageFont.truetype(F.format(w), s, index=1)
GOLD, RED, WHITE, GREY = (255, 205, 70), (255, 80, 70), (255, 255, 255), (205, 210, 220)
CX = 500
R, G, C, N, A, Q = ("SiSLScfbQmQ_00001_00249.mp4", "uQuKE0KDgiM_00001_00258.mp4", "azGecvMQKJk_00001_00556.mp4",
                    "xXaXYxcbA6A_00001_00352.mp4", "dg28HuLT2C0_00001_00546.mp4", "dvueCoFTkCk_00001_00445.mp4")
CAP = ["\"블리자드가 와우 포에버를 리테일로 만들고 있다\" 이 영상, 닷새 만에 140만.",
       "\"사람들이 떠나는 이유\" \"망함\" 위기론이 쏟아지고 있습니다.",
       "너무 어렵고 비싼 레이드. 블리자드도 실수를 인정했죠.",
       "시간당 골드, 직업 티어, 딜미터 순위. 어느새 게임이 숙제가 됐습니다.",
       "그런데, 효율만 놓고 보면 와우보다 나은 게임은 이미 많습니다.",
       "포에버의 모닥불은, 한 사람이 1시간에 하나만 놓을 수 있습니다. 캠프를 채우려면, 낯선 사람이 필요하죠.",
       "공략을 몰라 전멸해도 웃는 공대, 낚시 상자 1,000개를 직접 여는 사람들.",
       "와우는 효율의 게임일까요, 아니면 낭만의 세계일까요?",
       "여러분은 어느 쪽이신가요? 더 자세한 이야기는, 아래 관련 영상에서 확인해 보세요."]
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

def vclip(src, ss, D, out, cx=0.5, dark=0.0, blur=0, crop_bars=False):
    """16:9 영상 → 세로 9:16 (가운데 cx 기준으로 잘라냄)"""
    pre = "crop=iw:ih*0.76:0:ih*0.12," if crop_bars else ""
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
        ins += ["-loop", "1", "-t", f"{D:.3f}", "-i", png]
        if mode == "pop":
            fc.append(f"[{k+1}:v]format=rgba,scale=w='{W}*(1+0.35*max(0\\,1-(t-{a:.2f})/0.18))':h=-1:eval=frame[p{k}]")
            fc.append(f"[{last}][p{k}]overlay=x='(W-w)/2':y='(H-h)/2':enable='between(t,{a:.2f},{e:.2f})'[o{k}]")
        else:
            fc.append(f"[{last}][{k+1}:v]overlay=0:0:enable='between(t,{a:.2f},{e:.2f})'[o{k}]")
        last = f"o{k}"
    ai = len(ovs) + 1; ins += ["-i", voice]
    fc.append(f"[{ai}:a]aresample=48000,adelay={int(lead*1000)}|{int(lead*1000)},apad=whole_dur={D:.3f}[a]")
    run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(fc), "-map", f"[{last}]", "-map", "[a]", "-t", f"{D:.3f}", "-r", str(FPS),
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", out])

def thumb(out):
    vclip(A, 197, 0.1, os.path.join(OUT, "_t.mp4"))
    run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(OUT, "_t.mp4"), "-frames:v", "1", os.path.join(OUT, "_t.png")])
    im = Image.open(os.path.join(OUT, "_t.png")).convert("RGBA"); d = ImageDraw.Draw(im)
    def T(xy, s, f, fill=WHITE): d.text(xy, s, font=f, fill=fill, anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))
    d.rounded_rectangle((CX - 200, 300, CX + 200, 370), 35, fill=(30, 120, 220)); d.text((CX, 335), "WOW FOREVER", font=font("Black", 38), fill=WHITE, anchor="mm")
    T((CX, 520), "다들 떠난다는데", font("Black", 110)); T((CX, 660), "정말 망했을까?", font("Black", 110))
    d.rounded_rectangle((CX - 300, 760, CX + 300, 860), 50, fill=(0, 0, 0, 170), outline=(255, 214, 70), width=6); d.text((CX, 810), "출시 한 달 반의 진실", font=font("Black", 54), fill=WHITE, anchor="mm")
    T((CX, 960), "우리가 잃어버린 한 가지", font("Black", 64), fill=RED)
    im.convert("RGB").save(out, quality=92)

# 문장별 컷과 글자 연출
NC = True
PLAN = [
 ([(R, 107, 0.5, 0.35, 5)], [("s1", 0.25, "pop")]),
 ([(R, 75, 0.5, 0.35, 5)], [("s2a", 0.15, "pop"), ("s2b", 0.9, "pop"), ("s2c", 1.7, "pop")]),
 ([(R, 53, 0.62, 0, 0), (R, 120, 0.5, 0, 0)], [("q3", 1.4, "fade")]),
 ([(C, 24, 0.35, 0.25, 3)], [("ck4", 0.2, "fade")]),
 ([(G, 30, 0.5, 0, 0)], [("q5", 1.2, "fade")]),
 ([(A, 48, 0.5, 0, 0), (C, 80, 0.45, 0, 0)], [("b6", 0.6, "pop")]),
 ([(R, 130, 0.5, 0, 0), (C, 282, 0.5, 0, 0)], [("b7", 2.6, "pop")]),
 ([(N, 86, 0.4, 0, 0, NC), (A, 192, 0.5, 0, 0)], [("q8", 1.0, "fade")]),
 ([(N, 196, 0.5, 0, 0, NC)], []),
]
def build_cards():
    return {"s1": slam("s1", ["블리자드가 와우 포에버를", "리테일로 만들고 있다"], "조회수 140만 · 5일 만에", y=620),
            "s2a": slam("s2a", ["사람들이 떠나는 이유"], "조회수 100만+", y=420, tilt=-2),
            "s2b": slam("s2b", ["[와우 포에버] 망함"], y=690, col=RED, tilt=2),
            "s2c": slam("s2c", ["두 동강 난 커뮤니티"], y=930, size=72, tilt=-1),
            "q3": quote("q3", [("너무 어렵고,", WHITE), ("너무 비쌌다", GOLD)]),
            "ck4": checklist("ck4", ["시간당 골드", "직업 티어", "딜미터 순위"]),
            "q5": quote("q5", [("효율적인 게임은,", WHITE), ("이미 많다", GOLD)]),
            "b6": big("b6", "1시간·1개", "한 사람이 놓을 수 있는 캠프 시설", size=130),
            "b7": big("b7", "1,000개", "직접 열어 본 낚시 상자"),
            "q8": quote("q8", [("효율의 게임일까", WHITE), ("낭만의 세계일까", GOLD)])}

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
            p = os.path.join(OUT, f"b{i+1}_{j}.mp4"); vclip(b[0], b[1], cd + 0.04, p, b[2], b[3], b[4], len(b) > 5 and b[5]); parts.append(p)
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
