#!/usr/bin/env python3
"""키플릭 비상용 라디오 쇼츠 v4 (1080x1920): 빠른 컷, 깔끔한 자막, 효과음, 일레븐랩스 목소리. 화면에 출처 글자 없음(설명란에 표기).
사용: python3 make_short.py <클립폴더> <출력폴더> <음악.mp3>"""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
CLIP, OUT, MUSIC = sys.argv[1], sys.argv[2], sys.argv[3]; os.makedirs(OUT, exist_ok=True)
W, H, FPS = 1080, 1920, 30
F = "/usr/share/fonts/opentype/noto/NotoSansCJK-{}.ttc"
def font(w, s): return ImageFont.truetype(F.format(w), s, index=1)
YEL, WHITE, RED, GREY = (255, 206, 84), (255, 255, 255), (255, 72, 60), (185, 190, 200)
N = 13
VOICE = [os.path.join(HERE, "voice", f"voice_{i:02d}.wav") for i in range(1, N + 1)]
P = lambda f: os.path.join(CLIP, f)
PROD, CRANK = P("IQz1sUPV9IA_00001_00424.mp4"), P("MZOD-pjWXjE_00001_00227.mp4")
KYIV, KYIV2, QUAKE, FLOOD, OUTAGE = P("kyiv_attack_2025a.webm"), P("kyiv_attack_2025b.webm"), P("iskenderun_quake.webm"), P("harvey_guard_rescue.webm"), P("outage_sandy_portrait.webm")

def run(c):
    r = subprocess.run([str(x) for x in c], capture_output=True, text=True)
    if r.returncode: print(r.stderr[-2000:]); raise SystemExit(1)
    return r.stdout
def dur(p): return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).strip())
def blank(): return Image.new("RGBA", (W, H), (0, 0, 0, 0))

def soft_text(im, xy, s, f, fill=WHITE, anchor="mm"):
    """그림자만 은은하게 (두꺼운 테두리 없음)"""
    sh = blank(); ImageDraw.Draw(sh).text((xy[0], xy[1] + 4), s, font=f, fill=(0, 0, 0, 200), anchor=anchor)
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    ImageDraw.Draw(im).text(xy, s, font=f, fill=fill, anchor=anchor)

def shade(im, y0=1020, y1=1560):
    """자막 뒤 아래쪽 은은한 어둠(밝은 화면에서도 읽히게)"""
    g = Image.new("L", (1, H), 0)
    for y in range(y0, min(H, y1 + 200)):
        a = min(1.0, (y - y0) / 220) if y < y1 else max(0.0, 1 - (y - y1) / 200)
        g.putpixel((0, y), int(175 * a))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 255)); lay.putalpha(g.resize((W, H))); im.alpha_composite(lay)

def cap(name, lines, y=1250, size=58, weight="Medium", hl=None):
    """lines: [(글, 강조여부)] 한 줄씩. 강조는 노란색."""
    im = blank(); shade(im, y - 220, y + int(size * 1.45) * len(lines) + 40)
    for k, ln in enumerate(lines):
        if isinstance(ln, str): ln = (ln, False)
        soft_text(im, (480, y + k * int(size * 1.45)), ln[0], font("Bold" if ln[1] else weight, size), fill=YEL if ln[1] else WHITE)
    p = f"{OUT}/{name}.png"; im.save(p); return p

def big(name, s, size=96, col=WHITE, y=900, sub=None):
    im = blank()
    if y > 1000: shade(im, y - 200, y + 120)
    soft_text(im, (480, y), s, font("Bold", size), fill=col)
    if sub: soft_text(im, (480, y + size + 40), sub, font("Regular", 44), fill=GREY)
    p = f"{OUT}/{name}.png"; im.save(p); return p

GRADE = "eq=contrast=1.12:saturation=0.82:brightness=-0.04,vignette=PI/4"
def base(src, ss, D, out, mode="full", grade=True, punch=True, loop=False, dark=0.0):
    if os.environ.get("REUSE") and os.path.exists(out): return
    g = ("," + GRADE) if grade else ""
    dk = f",eq=brightness={-dark:.2f}" if dark else ""
    W2, H2 = int(W * 1.12) // 2 * 2, int(H * 1.12) // 2 * 2
    pz = (f",scale={W2}:{H2},crop=w='{W2}/(1.12-0.12*min(t/0.4\\,1))':h='{H2}/(1.12-0.12*min(t/0.4\\,1))':x='(in_w-out_w)/2':y='(in_h-out_h)/2',scale={W}:{H}") if punch else ""
    if mode == "full":     # 꽉 찬 9:16
        vf = f"[0:v]scale=-2:{H},crop={W}:{H}{g}{dk}{pz},fps={FPS},setsar=1,format=yuv420p[v]"
    elif mode == "portrait":
        vf = f"[0:v]crop=iw:ih*0.84:0:ih*0.07,scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}{g}{dk}{pz},fps={FPS},setsar=1,format=yuv420p[v]"
    else:                  # 제품: 4:5 화면 + 흐린 배경
        cr = mode[5:] if mode.startswith("crop:") else "ih*0.8:ih"
        bgc = (f"crop={cr}," if mode.startswith("crop:") else "")
        vf = (f"[0:v]split[a][b];[a]{bgc}scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=40:4,eq=brightness=-0.3[bg];"
              f"[b]crop={cr},scale={W}:1350,setsar=1[fg];[bg][fg]overlay=0:(H-h)/2-140{pz},fps={FPS},setsar=1,format=yuv420p[v]")
    pre = ["-stream_loop", "-1"] if loop else []
    run(["ffmpeg", "-y", "-v", "error", *pre, "-ss", str(ss), "-t", f"{D:.3f}", "-i", src, "-filter_complex", vf, "-map", "[v]", "-an", "-t", f"{D:.3f}",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", out])

def solid(D, out, col=(0, 0, 0)):
    Image.new("RGB", (W, H), col).save(f"{OUT}/_solid.png")
    run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", f"{OUT}/_solid.png", "-t", f"{D:.3f}", "-vf", f"fps={FPS},format=yuv420p",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", out])

def concat(parts, out):
    open(f"{out}.txt", "w").write("".join(f"file '{x}'\n" for x in parts))
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", f"{out}.txt", "-c", "copy", out])

def compose(b, ovs, voice, D, out, flash=False):
    ins = ["-i", b]; fc = []; last = "0:v"
    if flash:
        fc.append(f"[0:v]fade=t=in:st=0:d=0.18:color=white[f0]"); last = "f0"
    for k, (png, a, e) in enumerate(ovs):
        ins += ["-i", png]; fc.append(f"[{last}][{k+1}:v]overlay=0:0:enable='between(t,{a:.2f},{e:.2f})'[o{k}]"); last = f"o{k}"
    ai = len(ovs) + 1; ins += ["-i", voice]; fc.append(f"[{ai}:a]aresample=48000,apad=whole_dur={D:.3f}[a]")
    run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(fc), "-map", f"[{last}]", "-map", "[a]", "-t", f"{D:.3f}",
         "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
         "-ar", "48000", "-ac", "2", out])

def checklist():
    im = blank(); d = ImageDraw.Draw(im)
    items = ["식량", "물", "손전등", "상비약", "보조배터리", "라디오"]
    for j, it in enumerate(items):
        y = 470 + j * 110; last = j == len(items) - 1
        d.line((250, y + 50, 710, y + 50), fill=(255, 255, 255, 40), width=2)
        soft_text(im, (330, y), it, font("Bold" if last else "Regular", 64 if last else 56), fill=YEL if last else (225, 228, 235), anchor="lm")
        d = ImageDraw.Draw(im); d.text((270, y), "✓" if not last else "", font=font("Bold", 48), fill=GREY, anchor="lm")
    d.rounded_rectangle((300, 470 + 5 * 110 - 52, 560, 470 + 5 * 110 + 52), radius=52, outline=RED, width=6)
    p = f"{OUT}/check.png"; im.save(p); return p

def gov_card(name, who, quote, when):
    im = blank()
    soft_text(im, (480, 760), who, font("Regular", 54), fill=GREY)
    soft_text(im, (480, 880), quote, font("Bold", 92), fill=WHITE)
    soft_text(im, (480, 1000), when, font("Medium", 46), fill=YEL)
    p = f"{OUT}/{name}.png"; im.save(p); return p

def end_card():
    im = blank(); d = ImageDraw.Draw(im)
    lay = blank(); ImageDraw.Draw(lay).rectangle((0, 1090, W, 1500), fill=(8, 9, 12, 225)); im.alpha_composite(lay)
    soft_text(im, (480, 1170), "키플릭 비상용 라디오", font("Bold", 74))
    soft_text(im, (480, 1265), "손발전 · 태양광 · 손전등 · SOS · 휴대폰 충전", font("Regular", 34), fill=GREY)
    soft_text(im, (480, 1360), "그날이 오기 전에", font("Medium", 52), fill=YEL)
    soft_text(im, (480, 1445), "정부 인증·지정 제품 아님 · 휴대폰 완전 충전용 아님", font("Regular", 24), fill=(150, 155, 165))
    p = f"{OUT}/end.png"; im.save(p); return p

V = [dur(v) for v in VOICE]
def D(i): return V[i] + (0.15 if i in (1, 2, 3) else 0.3 if i < N - 1 else 1.4)
segs, sfx = [], []   # sfx: (시간, 종류)
t = 0.0
for i in range(N):
    d_ = D(i); b = f"{OUT}/b{i+1:02d}.mp4"; ov = []; flash = False; kind = None
    if i == 0:
        base(OUTAGE, 0, d_, b, "portrait", punch=False, loop=True)
        ov = [(cap("c1", [("전기도, 인터넷도 없는 세상", False), ("상상해 본 적 있나요?", True)], y=1200, size=62), 0.2, d_)]; kind = "drone"
    elif i == 1:
        base(KYIV, 0.3, d_, b); ov = [(big("c2", "미사일 한 발에", 84, y=1250), 0.05, d_)]; flash = True; kind = "boom"
    elif i == 2:
        base(QUAKE, 13.0, d_, b); ov = [(big("c3", "지진 한 번에", 84, y=1250), 0.05, d_)]; flash = True; kind = "boom"
    elif i == 3:
        base(FLOOD, 9.0, d_, b); ov = [(big("c4", "폭우 한 번에", 84, y=1250), 0.05, d_)]; flash = True; kind = "boom"
    elif i == 4:
        solid(d_, b); ov = [(big("c5", "모든 게, 멈춥니다.", 92, y=900), 0.25, d_)]; kind = "hit"
    elif i == 5:
        base(KYIV2, 30.0, d_, b, dark=0.35, punch=False); ov = [(cap("c6", [("각국 정부가 경고합니다", True)], y=900, size=70), 0.1, d_)]; kind = "whoosh"
    elif i == 6:
        base(QUAKE, 60.0, d_, b, dark=0.5, punch=False); s3 = d_ / 3
        ov = [(gov_card("g1", "영국 정부", "\"3일을 버텨라\"", "2026. 10"), 0, s3), (gov_card("g2", "일본 정부", "\"최소 3일 비축\"", "2026. 11"), s3, 2 * s3),
              (gov_card("g3", "뉴질랜드 정부", "\"라디오를 잊지 마라\"", "2026. 12"), 2 * s3, d_)]; kind = "tick3"
    elif i == 7:
        solid(d_, b, (10, 12, 18)); ov = [(checklist(), 0, d_)]; kind = "hit_late"
    elif i == 8:
        base(PROD, 87.0, d_, b, "crop45", grade=False); ov = [(cap("c9", [("건전지도, 전기도", False), ("필요 없습니다", True)], y=1220, size=64), 0.1, d_)]; flash = True; kind = "whoosh"
    elif i == 9:
        base(CRANK, 135.2, d_, b, "crop:440:550:290:0", grade=False); ov = [(cap("c10", [("돌리면, 충전", True)], size=72), 0.05, d_)]; kind = "whoosh"
    elif i == 10:
        base(PROD, 68.5, d_, b, "crop45", grade=False); ov = [(cap("c11", [("햇빛만 있어도, 충전", True)], size=68), 0.05, d_)]; kind = "whoosh"
    elif i == 11:
        parts = []
        for k, ss in enumerate((85.5, 120.0, 214.0)):
            p = f"{OUT}/m{k}.mp4"; base(PROD, ss, d_ / 3 + 0.04, p, "crop45", grade=False); parts.append(p)
        concat(parts, b); s3 = d_ / 3
        ov = [(cap("c12a", [("손전등", True)], size=72), 0, s3), (cap("c12b", [("재난 방송", True)], size=72), s3, 2 * s3),
              (cap("c12c", [("휴대폰 비상 충전", True)], size=72), 2 * s3, d_)]; kind = "tick3"
    else:
        base(PROD, 34.0, d_, b, "crop45", grade=False, punch=False); ov = [(end_card(), 0.15, d_)]; kind = "hit"
    s = f"{OUT}/s{i+1:02d}.mp4"; compose(b, ov, VOICE[i], d_, s, flash); segs.append(s)
    if kind == "tick3": sfx += [(t, "whoosh"), (t + d_ / 3, "whoosh"), (t + 2 * d_ / 3, "whoosh")]
    elif kind == "hit_late": sfx.append((t + d_ * 0.55, "hit"))
    elif kind: sfx.append((t, kind))
    t += d_
concat(segs, f"{OUT}/nomusic.mp4"); total = t

# 효과음 만들기 (합성)
SFX = {
 "boom": "aevalsrc='0.9*sin(2*PI*(70-40*t)*t)*exp(-3.5*t)+0.25*(random(0)-0.5)*exp(-9*t)':d=1.4:s=48000,lowpass=f=900",
 "hit": "aevalsrc='0.8*sin(2*PI*(55-20*t)*t)*exp(-2.5*t)':d=1.6:s=48000,lowpass=f=500",
 "whoosh": "anoisesrc=d=0.45:c=pink:a=0.5:r=48000,bandpass=f=1800:w=1500,afade=t=in:d=0.3,afade=t=out:st=0.3:d=0.15",
 "drone": "aevalsrc='0.35*sin(2*PI*48*t)*(1-exp(-1.2*t))':d=4:s=48000,afade=t=out:st=3:d=1",
}
ins, fc = [], []
for k, (tt, kind) in enumerate(sfx):
    ins += ["-f", "lavfi", "-i", SFX[kind]]
    ms = int(tt * 1000); fc.append(f"[{k}:a]adelay={ms}|{ms},aformat=channel_layouts=stereo[s{k}]")
fc.append("".join(f"[s{k}]" for k in range(len(sfx))) + f"amix=inputs={len(sfx)}:normalize=0,volume=0.9,apad=whole_dur={total:.3f}[sx]")
run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(fc), "-map", "[sx]", "-t", f"{total:.3f}", "-ar", "48000", f"{OUT}/sfx.wav"])
# 목소리 + 음악(끊김 없이, 처음 6초는 낮게) + 효과음
run(["ffmpeg", "-y", "-v", "error", "-i", f"{OUT}/nomusic.mp4", "-stream_loop", "-1", "-i", MUSIC, "-i", f"{OUT}/sfx.wav", "-filter_complex",
     f"[1:a]atrim=0:{total:.3f},volume='if(lt(t,5),0.18,0.32)':eval=frame,afade=t=out:st={total-1.5:.2f}:d=1.5[m];"
     f"[0:a][m][2:a]amix=inputs=3:normalize=0[a]", "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
     "-t", f"{total:.3f}", f"{OUT}/final.mp4"])
print("done", round(total, 2), "효과음", len(sfx))
