#!/usr/bin/env python3
"""세로 상품 쇼츠(크리스마스 테마) 편집기
사용: python3 pipeline/product_xmas.py jobs/<작업>/plan.json <클립폴더> <출력폴더>
plan.json: {"name","sources":{키:{file,credit}},"shots":[{"parts":[{"src","ss","dur"(비율),"zoom":[시작,끝],"cx","cy","speed"}],
            "caps":[...],"sticker":"문구","credit":true}], "end":{"bg":{src,ss},"title","cta"}, "music":{"file","offset","db"}}
샷과 voice_NN.wav 는 1:1 (마지막 샷 = 엔딩). 자막은 voice.json 문장 그대로 나눠 띄운다.
"""
import json, os, random, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

PLAN, CLIPS, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
JD = os.path.dirname(PLAN); J = json.load(open(PLAN, encoding="utf-8"))
W, H, FPS, GAP = 1080, 1920, 30, 0.3
GOLD, RED, GREEN = (255, 214, 120), (232, 52, 46), (60, 170, 90)
F = "/usr/share/fonts/opentype/noto/NotoSansCJK-{}.ttc"; FS = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"
font = lambda w, s: ImageFont.truetype(F.format(w), s, index=1)
TMP = os.path.join(OUT, "_tmp"); os.makedirs(TMP, exist_ok=True)

def run(c):
    r = subprocess.run(c, capture_output=True, text=True)
    if r.returncode: print(r.stderr[-1500:]); raise SystemExit(1)
    return r.stdout
dur = lambda p: float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).strip())

def shadow_text(im, xy, text, f, fill, anchor="mm", blur=9, alpha=210, stroke=2):
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).text(xy, text, font=f, fill=alpha, anchor=anchor, stroke_width=stroke)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.putalpha(m.filter(ImageFilter.GaussianBlur(blur))); im.alpha_composite(sh, (0, 4))
    ImageDraw.Draw(im).text(xy, text, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0, 140))

def rich(im, cx, y, text, size, maxw=820):
    segs = [(q[1:-1], GOLD) if q.startswith("{") else (q, (255, 255, 255)) for q in re.split(r"(\{[^}]*\})", text) if q]
    d = ImageDraw.Draw(im); f = font("Bold", size)
    tw = lambda f: sum(d.textlength(t, font=f) for t, _ in segs)
    while tw(f) > maxw and f.size > 40: f = font("Bold", f.size - 2)
    w = tw(f)
    b = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(b).rounded_rectangle((cx - w / 2 - 34, y - f.size * 0.82, cx + w / 2 + 34, y + f.size * 0.82), radius=int(f.size * 0.82), fill=(12, 10, 18, 150))
    im.alpha_composite(b.filter(ImageFilter.GaussianBlur(4)))
    x = cx - w / 2
    for t, c in segs:
        shadow_text(im, (x, y), t, f, c, anchor="lm", blur=7, alpha=170); x += d.textlength(t, font=f)

def cap_png(text, path):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); rich(im, 470, 1290, text, 60); im.save(path)

def frame_png(shot, path, credit_txt):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for y in range(H - 760, H):
        d.line([(0, y), (W, y)], fill=(0, 0, 0, int(110 * ((y - (H - 760)) / 760) ** 1.5)))
    if shot.get("sticker"):
        t = shot["sticker"]; f = font("Black", 50); w = d.textlength(t, font=f)
        x0, y0 = 470 - w / 2 - 40, 430
        d.rounded_rectangle((x0, y0, x0 + w + 80, y0 + 96), radius=48, fill=RED + (235,), outline=GOLD + (255,), width=4)
        d.text((470, y0 + 48), t, font=f, fill="white", anchor="mm")
    if credit_txt:
        fc = font("Regular", 24); d.text((470, 1400), credit_txt, font=fc, fill=(255, 255, 255, 200), anchor="mm", stroke_width=1, stroke_fill=(0, 0, 0, 140))
    im.save(path)

def snow_layer(total, path):
    """화면 전체에 내리는 눈송이(알파 포함) 영상을 만든다."""
    random.seed(7); n = int(total * FPS) + 2; w, h = 540, 960
    flakes = [[random.uniform(0, w), random.uniform(-h, h), random.uniform(1.2, 4.2), random.uniform(0.6, 1.6), random.uniform(0, 6.28)] for _ in range(140)]
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-",
                          "-c:v", "qtrle", path], stdin=subprocess.PIPE)
    import math
    for i in range(n):
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        for fl in flakes:
            fl[1] += fl[3] * 2.2; fl[0] += math.sin(i / 25 + fl[4]) * 0.6
            if fl[1] > h + 6: fl[1] = -6; fl[0] = random.uniform(0, w)
            r = fl[2]; a = int(150 + 80 * (r / 4.2))
            d.ellipse((fl[0] - r, fl[1] - r, fl[0] + r, fl[1] + r), fill=(255, 255, 255, a))
        p.stdin.write(im.filter(ImageFilter.GaussianBlur(0.6)).tobytes())
    p.stdin.close(); p.wait()

def end_png(path):
    e = J["end"]; im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, H), fill=(8, 6, 20, 120))
    # 리본 테두리 (빨간 띠 + 금색 테두리)
    for (x0, y0, x1, y1) in [(0, 0, W, 34), (0, H - 34, W, H), (0, 0, 34, H), (W - 34, 0, W, H)]:
        d.rectangle((x0, y0, x1, y1), fill=RED + (255,))
    d.rectangle((40, 40, W - 40, H - 40), outline=GOLD + (255,), width=5)
    d.rectangle((W // 2 - 22, 0, W // 2 + 22, H), fill=RED + (120,))
    # 리본 매듭
    cx, cy = W // 2, 300
    d.polygon([(cx, cy), (cx - 170, cy - 95), (cx - 170, cy + 95)], fill=RED + (255,), outline=GOLD + (255,))
    d.polygon([(cx, cy), (cx + 170, cy - 95), (cx + 170, cy + 95)], fill=RED + (255,), outline=GOLD + (255,))
    d.ellipse((cx - 42, cy - 42, cx + 42, cy + 42), fill=(200, 30, 30, 255), outline=GOLD + (255,), width=4)
    shadow_text(im, (W // 2, 560), "Merry Christmas", ImageFont.truetype(FS, 104, index=0), GOLD, blur=12)
    shadow_text(im, (W // 2, 820), e["title"], font("Black", 92), (255, 255, 255), blur=12)
    shadow_text(im, (W // 2, 930), e.get("sub", ""), font("Bold", 46), (255, 255, 255), blur=9)
    f = font("Bold", 56); t = e["cta"]; w = d.textlength(t, font=f)
    d.rounded_rectangle((W / 2 - w / 2 - 50, 1060, W / 2 + w / 2 + 50, 1170), radius=55, fill=RED + (245,), outline=GOLD + (255,), width=4)
    d.text((W / 2, 1115), t, font=f, fill="white", anchor="mm")
    im.save(path)

lines = json.load(open(os.path.join(JD, "voice.json"), encoding="utf-8"))["lines"]
shots = J["shots"]; assert len(shots) == len(lines)
vd = [dur(os.path.join(JD, "voice", f"voice_{i+1:02d}.wav")) + GAP for i in range(len(lines))]
vd[-1] += 1.2
total = sum(vd); snow = os.path.join(TMP, "snow.mov")
if not os.path.exists(snow): snow_layer(total + 1, snow)
segs = []; t0 = 0.0
for i, (s, D) in enumerate(zip(shots, vd)):
    n = i + 1; vo = os.path.join(JD, "voice", f"voice_{n:02d}.wav"); vlen = D - GAP - (1.2 if n == len(shots) else 0)
    # 1) 영상 부분 이어 붙이기
    parts = s["parts"]; tot_share = sum(p.get("dur", 1) for p in parts); pfiles = []
    for k, p in enumerate(parts):
        pd = D * p.get("dur", 1) / tot_share; src = os.path.join(CLIPS, J["sources"][p["src"]]["file"])
        sp = p.get("speed", 1.0); z0, z1 = p.get("zoom", [1.0, 1.06]); cxf, cyf = p.get("cx", 0.5), p.get("cy", 0.5)
        z = f"({z0}+({z1}-{z0})*t/{pd:.3f})"
        vf = (f"setpts=PTS/{sp},fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
              f"scale=w='{W}*{z}':h='{H}*{z}':eval=frame,crop={W}:{H}:x='(iw-{W})*{cxf}':y='(ih-{H})*{cyf}',setsar=1"
              + (",eq=brightness=0.04:saturation=1.15" if p.get("bright") else "") + ",tpad=stop_mode=clone:stop_duration=6")
        pf = os.path.join(TMP, f"p{n}_{k}.mp4")
        run(["ffmpeg", "-y", "-v", "error", "-ss", str(p.get("ss", 0)), "-t", f"{pd * sp + 0.3:.3f}", "-i", src, "-vf", vf,
             "-t", f"{pd:.3f}", "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", pf])
        pfiles.append(pf)
    base = os.path.join(TMP, f"b{n}.mp4")
    if len(pfiles) == 1: os.replace(pfiles[0], base)
    else:
        open(os.path.join(TMP, f"l{n}.txt"), "w").write("".join(f"file '{x}'\n" for x in pfiles))
        run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(TMP, f"l{n}.txt"), "-c", "copy", base])
    # 2) 덮을 그림들
    ins = ["-i", base, "-ss", f"{t0:.3f}", "-i", snow]; fc = ["[1:v]scale=1080:1920[sn]", "[0:v][sn]overlay=0:0:shortest=1[v0]"]; last = "v0"; k = 2
    if n == len(shots):
        ep = os.path.join(TMP, "end.png"); end_png(ep); ins += ["-i", ep]
        fc.append(f"[{last}]boxblur=12:2[bl];[bl][{k}:v]overlay=0:0:enable='gte(t,0)'[e]"); last = "e"; k += 1
    else:
        cr = None
        if s.get("credit"): cr = " · ".join(J["sources"][p["src"]]["credit"] for p in parts if J["sources"][p["src"]].get("credit"))
        fp = os.path.join(TMP, f"f{n}.png"); frame_png(s, fp, cr); ins += ["-i", fp]
        fc.append(f"[{last}][{k}:v]overlay=0:0[f]"); last = "f"; k += 1
        caps = s["caps"]; tl = sum(len(c) for c in caps); a = 0.0
        for j, c in enumerate(caps):
            cp = os.path.join(TMP, f"c{n}_{j}.png"); cap_png(c, cp); ins += ["-i", cp]
            b = a + vlen * len(re.sub(r"[{}]", "", c)) / max(1, len(re.sub(r"[{}]", "", "".join(caps)))); b = b if j < len(caps) - 1 else D
            fc.append(f"[{last}][{k}:v]overlay=0:0:enable='between(t,{a:.2f},{b:.2f})'[c{j}]"); last = f"c{j}"; k += 1; a = b
    ins += ["-i", vo]; fc.append(f"[{k}:a]aresample=48000,apad=whole_dur={D:.3f}[a]")
    seg = os.path.join(TMP, f"s{n:02d}.mp4")
    run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(fc), "-map", f"[{last}]", "-map", "[a]", "-t", f"{D:.3f}",
         "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000", "-ac", "2", seg])
    segs.append(seg); t0 += D; print(f"샷 {n} {D:.1f}초", flush=True)

lst = os.path.join(TMP, "all.txt"); open(lst, "w").write("".join(f"file '{x}'\n" for x in segs))
raw = os.path.join(TMP, "raw.mp4"); run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", raw])
m = J.get("music"); out = os.path.join(OUT, J["name"] + ".mp4"); T = dur(raw)
if m:
    run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-i", m["file"], "-filter_complex",
         f"[1:a]atrim={m.get('offset',0)}:{m.get('offset',0)+T:.2f},asetpts=PTS-STARTPTS,aresample=48000,volume={m.get('db',-20)}dB,"
         f"afade=t=in:d=1,afade=t=out:st={T-2:.2f}:d=2[mu];[0:a]asplit=2[v1][v2];[mu][v1]sidechaincompress=threshold=0.05:ratio=4:attack=40:release=500[du];"
         f"[v2][du]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[a]",
         "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out])
else:
    os.replace(raw, out)
print("완성", out, round(T, 1), "초")
