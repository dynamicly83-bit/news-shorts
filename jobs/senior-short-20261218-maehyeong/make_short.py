#!/usr/bin/env python3
"""사연 쇼츠: 매형 사기 (1080x1920). 같은 얼굴 그림(img/) + 인물별 목소리(voice/) + 끊기지 않는 음악.
사용: python3 make_short.py <출력폴더> <음악.mp3>"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT, MUSIC = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
W, H, FPS = 1080, 1920, 30
F = "/usr/share/fonts/opentype/noto/NotoSansCJK-{}.ttc"
def font(w, s): return ImageFont.truetype(F.format(w), s, index=1)
YEL, WHITE, RED, GREY = (255, 210, 90), (255, 255, 255), (235, 60, 50), (190, 194, 204)
CX = 500                      # 쇼츠 오른쪽 버튼을 피한 가운데
IMG = lambda k: os.path.join(HERE, "img", f"{k}.jpg")
LINES = [l["text"] for l in json.load(open(os.path.join(HERE, "eleven.json"), encoding="utf-8"))["lines"]]
N = len(LINES)
VOICE = [os.path.join(HERE, "voice", f"voice_{i:02d}.wav") for i in range(1, N + 1)]

def run(c):
    r = subprocess.run([str(x) for x in c], capture_output=True, text=True)
    if r.returncode: print(r.stderr[-2000:]); raise SystemExit(1)
    return r.stdout
def dur(p): return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).strip())
def blank(): return Image.new("RGBA", (W, H), (0, 0, 0, 0))

def soft_text(im, xy, s, f, fill=WHITE, anchor="mm", glow=200):
    sh = blank(); ImageDraw.Draw(sh).text((xy[0], xy[1] + 4), s, font=f, fill=(0, 0, 0, glow), anchor=anchor)
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)))
    ImageDraw.Draw(im).text(xy, s, font=f, fill=fill, anchor=anchor)

def shade(im, y0, y1, a=180):
    g = Image.new("L", (1, H), 0)
    for y in range(max(0, y0), min(H, y1 + 200)):
        k = min(1.0, (y - y0) / 220) if y < y1 else max(0.0, 1 - (y - y1) / 200)
        g.putpixel((0, y), int(a * k))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 255)); lay.putalpha(g.resize((W, H))); im.alpha_composite(lay)

def wrap(s, n=14):
    """한 줄 14자 안팎으로 끊기 (띄어쓰기 기준)"""
    out, cur = [], ""
    for w in s.split():
        if cur and len(cur) + 1 + len(w) > n: out.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    if cur: out.append(cur)
    return out

def chunks(text):
    """문장을 자막 덩어리(최대 2줄)로 나누고, 글자 수 비율로 시간 배분"""
    parts = []
    for p in text.replace("… ", "…|").replace(". ", ".|").replace(", ", ",|").split("|"):
        p = p.strip()
        if not p: continue
        if parts and (len(parts[-1]) + len(p) < 22 or len(parts[-1]) <= 5): parts[-1] += " " + p
        else: parts.append(p)
    return parts

def cap_png(name, text, who=None, size=60):
    im = blank(); ls = wrap(text.rstrip(".,"), 14); lh = int(size * 1.42); y = 1270
    shade(im, y - 260, y + lh * len(ls) + 30)
    if who:
        f = font("Bold", 34); tw = ImageDraw.Draw(im).textlength(who, font=f)
        ImageDraw.Draw(im).rounded_rectangle((CX - tw / 2 - 22, y - 118, CX + tw / 2 + 22, y - 62), 28, fill=(235, 60, 50, 235))
        ImageDraw.Draw(im).text((CX, y - 90), who, font=f, fill=WHITE, anchor="mm")
    for k, ln in enumerate(ls):
        soft_text(im, (CX, y + k * lh), ln, font("Bold" if who else "Medium", size), fill=YEL if who else WHITE)
    p = f"{OUT}/{name}.png"; im.save(p); return p

def big_png(name, s, size=150, col=YEL, y=760, sub=None):
    im = blank(); shade(im, y - 260, y + 140, 150)
    soft_text(im, (CX, y), s, font("Black", size), fill=col, glow=230)
    if sub: soft_text(im, (CX, y + size * 0.75 + 30), sub, font("Medium", 50), fill=WHITE)
    p = f"{OUT}/{name}.png"; im.save(p); return p

def stamp_png(name, pos):
    im = blank(); lay = Image.new("RGBA", (460, 220), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((10, 10, 450, 210), 22, outline=(230, 40, 40, 240), width=14)
    d.text((230, 112), "허위", font=font("Black", 128), fill=(230, 40, 40, 245), anchor="mm")
    lay = lay.rotate(-12, expand=True, resample=Image.BICUBIC)
    im.alpha_composite(lay, (int(pos[0] - lay.width / 2), int(pos[1] - lay.height / 2)))
    p = f"{OUT}/{name}.png"; im.save(p); return p

def notice_png():
    im = blank(); f = font("Medium", 34)
    soft_text(im, (CX, 300), "실화를 바탕으로 재구성 · 인물명은 가명", f, fill=(225, 228, 235))
    p = f"{OUT}/notice.png"; im.save(p); return p

def still(img, D, out, move="in"):
    """사진 한 장에 은은한 카메라 움직임(줌·이동)"""
    if os.environ.get("REUSE") and os.path.exists(out): return
    W2, H2 = int(W * 1.16) // 2 * 2, int(H * 1.16) // 2 * 2
    p = f"min(t/{D:.3f}\\,1)"
    if move == "in":    cw, ch, x, y = f"{W2}/(1+0.14*{p})", f"{H2}/(1+0.14*{p})", "(in_w-out_w)/2", "(in_h-out_h)/2"
    elif move == "out": cw, ch, x, y = f"{W2}/(1.14-0.14*{p})", f"{H2}/(1.14-0.14*{p})", "(in_w-out_w)/2", "(in_h-out_h)/2"
    elif move == "left": cw, ch, x, y = f"{W2}/1.12", f"{H2}/1.12", f"(in_w-out_w)*(1-{p})", "(in_h-out_h)/2"
    elif move == "right": cw, ch, x, y = f"{W2}/1.12", f"{H2}/1.12", f"(in_w-out_w)*{p}", "(in_h-out_h)/2"
    else:               cw, ch, x, y = f"{W2}/1.10", f"{H2}/1.10", "(in_w-out_w)/2", f"(in_h-out_h)*(1-{p})"   # up
    vf = (f"scale={W2}:{H2}:force_original_aspect_ratio=increase,crop={W2}:{H2},"
          f"crop=w='{cw}':h='{ch}':x='{x}':y='{y}',scale={W}:{H},eq=contrast=1.06:saturation=0.92,vignette=PI/5,fps={FPS},setsar=1,format=yuv420p")
    run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", img, "-t", f"{D:.3f}", "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", out])

def concat(parts, out):
    open(f"{out}.txt", "w").write("".join(f"file '{x}'\n" for x in parts))
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", f"{out}.txt", "-c", "copy", out])

def compose(b, ovs, voice, D, out, lead=0.0):
    ins = ["-i", b]; fc = []; last = "0:v"
    for k, (png, a, e) in enumerate(ovs):
        ins += ["-i", png]; fc.append(f"[{last}][{k+1}:v]overlay=0:0:enable='between(t,{a:.2f},{e:.2f})'[o{k}]"); last = f"o{k}"
    ai = len(ovs) + 1
    if voice:
        ins += ["-i", voice]; fc.append(f"[{ai}:a]aresample=48000,adelay={int(lead*1000)}|{int(lead*1000)},apad=whole_dur={D:.3f}[a]")
    else:
        ins += ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono"]; fc.append(f"[{ai}:a]atrim=0:{D:.3f}[a]")
    run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(fc), "-map", f"[{last}]", "-map", "[a]", "-t", f"{D:.3f}",
         "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
         "-ar", "48000", "-ac", "2", out])

# 문장별: (컷 목록[(그림, 움직임)], 말하는 사람, 특수 화면, 효과음)
PLAN = [
 ([("s01", "in")], None, "hook", "boom"),
 ([("s02", "right")], None, None, "whoosh"),
 ([("s03a", "in"), ("s03b", "out")], None, None, None),
 ([("s04", "in")], None, "loan", "hit_late"),
 ([("s05", "in")], None, "lien", "hit_late"),
 ([("s06", "in")], "매형", None, None),
 ([("s07a", "in"), ("s07b", "in")], "어머니", None, "heart"),
 ([("s08", "left")], None, None, None),
 ([("s09", "in")], "매형", None, "drone"),
 ([("s10", "out")], None, None, None),
 ([("s11", "in")], None, "fake", "stamps"),
 ([("s12", "in"), ("s13", "in")], None, None, "hit"),
 ([("s13", "in")], "매형의 어머니", None, None),
 ([("s14", "up")], None, "total", "boom"),
 ([("s15", "out")], None, "end", None),
]
assert len(PLAN) == N, (len(PLAN), N)
# 말 속도 살짝 빠르게(음높이 유지) → 쇼츠 호흡
TEMPO = float(os.environ.get("TEMPO", "1.07"))
for k, v in enumerate(VOICE):
    o = f"{OUT}/v{k+1:02d}.wav"
    run(["ffmpeg", "-y", "-v", "error", "-i", v, "-af", f"atempo={TEMPO}", "-ar", "48000", o]); VOICE[k] = o
V = [dur(v) for v in VOICE]
GAP = 0.35
segs, sfx, t = [], [], 0.0

# 맨 앞 0.5초: 썸네일 화면(쇼츠 앱 표지 고르기용)
thumb = os.path.join(OUT, "thumb.jpg")
segs_thumb = None
if os.path.exists(thumb):
    s = f"{OUT}/s00.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", thumb, "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", "0.5",
         "-vf", f"scale={W}:{H},fps={FPS},format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-c:a", "aac", "-ar", "48000", "-ac", "2", s])
    segs.append(s); t = 0.5

NOTICE = notice_png()
for i, (cuts, who, special, kind) in enumerate(PLAN):
    lead = 0.15
    D = lead + V[i] + (GAP if i < N - 1 else 2.6)
    if i == 0: lead = 0.6; D = lead + V[i] + GAP            # 첫 화면: 숫자가 먼저 '쾅'
    # 화면
    parts = []; share = D / len(cuts)
    for k, (img, mv) in enumerate(cuts):
        p = f"{OUT}/b{i+1:02d}_{k}.mp4"; still(IMG(img), share + 0.04, p, mv); parts.append(p)
    b = f"{OUT}/b{i+1:02d}.mp4"
    if len(parts) > 1: concat(parts, b)
    else: b = parts[0]
    # 자막: 글자 수 비율로 나눠 시간 맞추기
    ch = chunks(LINES[i]); tot = sum(len(c) for c in ch); ov = []; a = lead
    for k, c in enumerate(ch):
        e = a + V[i] * len(c) / tot
        ov.append((cap_png(f"c{i+1:02d}_{k}", c, who), a, e + (0.25 if k == len(ch) - 1 else 0))); a = e
    if special == "hook":
        ov.insert(0, (big_png("big1", "7억 6천만 원", 140, YEL, 960, "사위에게 몰래 건넨 돈"), 0.0, D)); ov.append((NOTICE, 0.0, 3.0))
    elif special == "loan":
        ov.insert(0, (big_png("big4", "8년 · 7,400만 원", 104, WHITE, 720, "매형이 빌려 간 돈"), V[i] * 0.55, D))
    elif special == "lien":
        ov.insert(0, (big_png("big5", "근저당 설정", 120, RED, 720, "어머니 집"), V[i] * 0.55, D))
    elif special == "fake":
        st = [stamp_png("st1", (360, 560)), stamp_png("st2", (640, 760)), stamp_png("st3", (420, 960))]
        ov = [(st[0], lead + V[i] * 0.30, D), (st[1], lead + V[i] * 0.52, D), (st[2], lead + V[i] * 0.74, D)] + ov
        sfx += [(t + lead + V[i] * f, "stamp") for f in (0.30, 0.52, 0.74)]
    elif special == "total":
        ov.insert(0, (big_png("big14", "약 14억 원", 150, YEL, 720, "양쪽 집안 피해액"), 0.1, D))
    elif special == "end":
        ov.append((NOTICE, V[i] + 0.2, D))
        ov.append((big_png("bigend", "용서할 수 있을까요?", 96, WHITE, 760, "여러분의 생각을 댓글로"), lead + V[i] + 0.1, D))
    s = f"{OUT}/s{i+1:02d}.mp4"; compose(b, ov, VOICE[i], D, s, lead); segs.append(s)
    if kind == "hit_late": sfx.append((t + V[i] * 0.55, "hit"))
    elif kind == "heart": sfx += [(t + 0.2, "heart"), (t + 1.1, "heart")]
    elif kind and kind != "stamps": sfx.append((t + (0.55 if i == 0 else 0), kind))
    t += D
concat(segs, f"{OUT}/nomusic.mp4"); total = t

SFX = {
 "boom": "aevalsrc='0.9*sin(2*PI*(70-40*t)*t)*exp(-3.5*t)+0.25*(random(0)-0.5)*exp(-9*t)':d=1.4:s=48000,lowpass=f=900",
 "hit": "aevalsrc='0.8*sin(2*PI*(55-20*t)*t)*exp(-2.5*t)':d=1.6:s=48000,lowpass=f=500",
 "stamp": "aevalsrc='0.9*sin(2*PI*(95-60*t)*t)*exp(-14*t)+0.5*(random(0)-0.5)*exp(-30*t)':d=0.5:s=48000,lowpass=f=1500",
 "heart": "aevalsrc='0.9*sin(2*PI*50*t)*exp(-14*t)+0.7*sin(2*PI*45*(t-0.22))*exp(-14*(t-0.22))*gte(t,0.22)':d=0.7:s=48000,lowpass=f=300",
 "whoosh": "anoisesrc=d=0.45:c=pink:a=0.4:r=48000,bandpass=f=1800:w=1500,afade=t=in:d=0.3,afade=t=out:st=0.3:d=0.15",
 "drone": "aevalsrc='0.3*sin(2*PI*48*t)*(1-exp(-1.2*t))':d=4:s=48000,afade=t=out:st=3:d=1",
}
ins, fc = [], []
for k, (tt, kind) in enumerate(sfx):
    ins += ["-f", "lavfi", "-i", SFX[kind]]; ms = int(tt * 1000)
    fc.append(f"[{k}:a]adelay={ms}|{ms},aformat=channel_layouts=stereo[s{k}]")
fc.append("".join(f"[s{k}]" for k in range(len(sfx))) + f"amix=inputs={len(sfx)}:normalize=0,volume=0.8,apad=whole_dur={total:.3f}[sx]")
run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(fc), "-map", "[sx]", "-t", f"{total:.3f}", "-ar", "48000", f"{OUT}/sfx.wav"])
# 목소리 + 음악(처음부터 끝까지 이어짐) + 효과음
run(["ffmpeg", "-y", "-v", "error", "-i", f"{OUT}/nomusic.mp4", "-stream_loop", "-1", "-i", MUSIC, "-i", f"{OUT}/sfx.wav", "-filter_complex",
     f"[1:a]atrim=0:{total:.3f},volume=0.16,afade=t=in:d=0.4,afade=t=out:st={total-2:.2f}:d=2[m];"
     f"[0:a][m][2:a]amix=inputs=3:normalize=0[a]", "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
     "-t", f"{total:.3f}", f"{OUT}/final.mp4"])
print("done", round(total, 2), "효과음", len(sfx))
