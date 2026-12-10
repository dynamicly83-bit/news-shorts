"""게임 팁 쇼츠: 게임 화면 풀스크린 + 큰 자막 + 빠른 컷 (클로드 작업 공간에서 실행)
사용: python3 pipeline/game_render.py jobs/<작업>/shots.json <원본클립폴더> <출력폴더>
shots.json: {"tag":"GTA 6 꿀팁","title":"돈 {날리지 않는} 법","out":"파일이름.mp4",
  "sources":{"키":{"file":"영상ID.mp4","credit":"영상: 채널 · CC BY"}},
  "shots":[{"src":"키","ss":101,"cx":640,"bright":true,"caps":["자막 {강조}"],"sticker":["TIP 1","orange"]}]}
목소리는 jobs/<작업>/voice/voice_NN.wav (make-voice 워크플로가 voice.json 으로 만듦), 샷 순서와 1:1.
"""
import subprocess, json, re, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1920
JOB = json.load(open(sys.argv[1], encoding="utf-8"))
JOBDIR = os.path.dirname(os.path.abspath(sys.argv[1]))
SRC, OUT = sys.argv[2], sys.argv[3]; os.makedirs(OUT, exist_ok=True)
VOICE = os.path.join(JOBDIR, "voice", "voice_{:02d}.wav")
F = "/usr/share/fonts/opentype/noto/NotoSansCJK-{}.ttc"
def font(w, s): return ImageFont.truetype(F.format(w), s, index=1)
YEL = (255, 221, 0)
COL = {"red": (240, 60, 70), "green": (40, 210, 110), "orange": (255, 122, 26), "blue": (40, 120, 235)}
ORG = COL["orange"]
TAGC = COL[JOB.get("tag_color", "orange")]   # 게임별 배지 색 (GTA 주황, 와우 파랑)
SRCS = {k: (os.path.join(SRC, v["file"]), v["credit"]) for k, v in JOB["sources"].items()}
CR = {p: c for p, c in SRCS.values()}
ANIM = {os.path.join(SRC, v["file"]) for v in JOB["sources"].values() if v.get("anim")}
SHOTS = [(SRCS[s["src"]][0], s["ss"], s.get("cx", 656), s.get("bright", False), s["caps"],
          (s["sticker"][0], COL[s["sticker"][1]]) if s.get("sticker") else None) for s in JOB["shots"]]
def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))

# 쇼츠 안전 영역: 오른쪽 버튼(약 x>900), 위 아이콘(y<230), 아래 제목·채널(y>1500) 피하기
SAFE_CX, SAFE_W = 470, 820

def rich(d, y, text, f, stroke=9, cx=SAFE_CX, maxw=SAFE_W):
    parts = re.split(r"(\{[^}]*\})", text)
    segs = [(p[1:-1], YEL) if p.startswith("{") else (p, (255, 255, 255)) for p in parts if p]
    total = sum(d.textlength(s, font=f) for s, _ in segs)
    while total > maxw and f.size > 40:
        f = font("Black", f.size - 4)
        total = sum(d.textlength(s, font=f) for s, _ in segs)
    x = cx - total / 2
    for s, c in segs:
        d.text((x, y), s, font=f, fill=c, stroke_width=stroke, stroke_fill=(0, 0, 0))
        x += d.textlength(s, font=f)

# ---- 깔끔한 스타일 (shots.json "style":"clean") : 얇은 그림자·하늘색 강조·납작한 라벨 ----
STYLE = JOB.get("style", "game")
# clean 스타일 자막 위치: 화면 가운데(피사체)를 덜 가리고, 아래 유튜브 제목·채널(y>1500)과 오른쪽 버튼(x>900)은 피함
CAP_Y, CREDIT_Y = 1270, 1400
ACC = tuple(JOB.get("accent", [120, 205, 255]))

def soft(im, draw_fn, blur=10, alpha=170, off=(0, 4)):
    """글자 모양 그대로 부드러운 그림자를 깔고 그 위에 글자를 그린다."""
    m = Image.new("RGBA", im.size, (0, 0, 0, 0)); draw_fn(ImageDraw.Draw(m), True)
    a = m.split()[3].point(lambda v: v * alpha // 255).filter(ImageFilter.GaussianBlur(blur))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.putalpha(a)
    im.alpha_composite(sh, off); draw_fn(ImageDraw.Draw(im), False)

def clean_text(im, y, text, size, weight="Bold", cx=SAFE_CX, maxw=SAFE_W, blur=10, alpha=170, back=False):
    parts = re.split(r"(\{[^}]*\})", text)
    segs = [(q[1:-1], ACC) if q.startswith("{") else (q, (255, 255, 255)) for q in parts if q]
    d0 = ImageDraw.Draw(im); f = font(weight, size)
    tot = lambda f: sum(d0.textlength(t, font=f) for t, _ in segs)
    while tot(f) > maxw and f.size > 36: f = font(weight, f.size - 4)
    if back:   # 글자 뒤 반투명 어두운 판(가장자리 흐리게) — 밝은 불꽃·하늘 위에서도 잘 읽히게
        bw, bh = tot(f) + size * 1.1, size * 1.55
        b = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(b).rounded_rectangle((cx - bw / 2, y - size * 0.12, cx + bw / 2, y - size * 0.12 + bh),
                                            radius=int(bh / 2), fill=(8, 12, 22, 135))
        im.alpha_composite(b.filter(ImageFilter.GaussianBlur(6)))
    def draw(d, mask):
        x = cx - tot(f) / 2
        for t, c in segs:
            d.text((x, y), t, font=f, fill=(0, 0, 0, 255) if mask else c,
                   stroke_width=2, stroke_fill=(0, 0, 0, 255 if mask else 90))
            x += d.textlength(t, font=f)
    soft(im, draw, blur, alpha)

def clean_label(im, x_c, y, txt, size=40, dot=None, fill=(10, 14, 24, 150)):
    d = ImageDraw.Draw(im); f = font("Bold", size); w = d.textlength(txt, font=f)
    pad = int(size * 0.7); dw = int(size * 0.55) if dot else 0
    bw, bh = int(w + pad * 2 + dw), int(size * 1.75)
    x0 = int(x_c - bw / 2)
    box = Image.new("RGBA", (bw, bh), (0, 0, 0, 0)); bd = ImageDraw.Draw(box)
    bd.rounded_rectangle((0, 0, bw - 1, bh - 1), radius=bh // 2, fill=fill, outline=(255, 255, 255, 110), width=2)
    if dot:
        r = size * 0.18; cy = bh / 2
        bd.ellipse((pad - 4, cy - r, pad - 4 + 2 * r, cy + r), fill=dot)
    bd.text((pad + dw, bh / 2), txt, font=f, fill="white", anchor="lm")
    im.alpha_composite(box, (x0, y))

def cap_png(text, path):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if STYLE == "clean":
        clean_text(im, CAP_Y, text, 64 if len(re.sub(r"[{}]", "", text)) <= 12 else 56, alpha=210, back=True)
        im.save(path); return
    f = font("Black", 96 if len(re.sub(r"[{}]", "", text)) <= 10 else 84)
    rich(d, 1060, text, f)
    im.save(path)

CUR_CREDIT = ""
def frame_png(src, sticker, path):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if src in ANIM:   # 설명 애니메이션: 제목·출처 없이 아래 자막 받침만
        for y in range(1150, H):
            d.line([(0, y), (W, y)], fill=(0, 0, 0, int(90 * ((y - 1150) / (H - 1150)) ** 1.2)))
        if CUR_CREDIT:
            fc = font("Regular", 24); w = d.textlength(CUR_CREDIT, font=fc)
            d.text((SAFE_CX - w / 2, CREDIT_Y), CUR_CREDIT, font=fc, fill=(255, 255, 255, 200), stroke_width=1, stroke_fill=(0, 0, 0, 120))
        im.save(path)
        if sticker:
            st = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            clean_label(st, SAFE_CX, 1150, sticker[0], size=44, dot=sticker[1], fill=(10, 14, 24, 165))
            st.save(path.replace(".png", "_st.png"))
        return
    if STYLE == "clean":
        for y in range(480):
            d.line([(0, y), (W, y)], fill=(0, 0, 0, int(110 * (1 - y / 480) ** 1.6)))
        for y in range(1000, H):
            d.line([(0, y), (W, y)], fill=(0, 0, 0, int(120 * ((y - 1000) / (H - 1000)) ** 1.3)))
        clean_label(im, SAFE_CX, 252, JOB["tag"], size=30, dot=ACC)
        clean_text(im, 318, JOB["title"], 60, weight="Bold", blur=8, alpha=150)
        fc = font("Regular", 24); t = CR[src]; w = d.textlength(t, font=fc)
        d.text((SAFE_CX - w / 2, CREDIT_Y), t, font=fc, fill=(255, 255, 255, 200), stroke_width=1, stroke_fill=(0, 0, 0, 120))
        im.save(path)
        if sticker:
            s = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            clean_label(s, SAFE_CX, 470, sticker[0], size=44, dot=sticker[1], fill=(10, 14, 24, 165))
            s.save(path.replace(".png", "_st.png"))
        return
    # 위쪽 어둡게 + 제목
    for y in range(560):
        d.line([(0, y), (W, y)], fill=(0, 0, 0, int(170 * (1 - y / 560))))
    for y in range(950, H):
        d.line([(0, y), (W, y)], fill=(0, 0, 0, int(150 * (y - 950) / (H - 950))))
    f = font("Bold", 36); t = JOB["tag"]
    w = d.textlength(t, font=f)
    d.rounded_rectangle((SAFE_CX - w / 2 - 24, 250, SAFE_CX + w / 2 + 24, 310), radius=30, fill=TAGC)
    d.text((SAFE_CX - w / 2, 254), t, font=f, fill="white")
    rich(d, 325, JOB["title"], font("Black", 74), stroke=7)
    fc = font("Medium", 28); t = CR[src]; w = d.textlength(t, font=fc)
    d.text((SAFE_CX - w / 2, 1330), t, font=fc, fill=(220, 220, 220), stroke_width=2, stroke_fill=(0, 0, 0))
    im.save(path)
    if sticker:
        txt, col = sticker
        s = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(s)
        f = font("Black", 92); w = d.textlength(txt, font=f)
        box = Image.new("RGBA", (int(w) + 90, 150), (0, 0, 0, 0)); bd = ImageDraw.Draw(box)
        bd.rounded_rectangle((0, 0, box.width - 1, 149), radius=36, fill=col + (255,), outline=(255, 255, 255), width=6)
        bd.text((45, 8), txt, font=f, fill="white")
        box = box.rotate(-4, expand=True, resample=Image.BICUBIC)
        s.alpha_composite(box, (int(SAFE_CX - box.width / 2), 460))
        s.save(path.replace(".png", "_st.png"))

def run(c): subprocess.run(c, check=True)

ENC = ["-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", "30"]
voice_d = [dur(VOICE.format(i + 1)) for i in range(len(SHOTS))]
durs = [v + 0.25 for v in voice_d]
TOTAL = sum(durs); off = 0.0
for i, (src, ss, cx, bright, caps, sticker) in enumerate(SHOTS):
    n = i + 1; D = durs[i]; vd = voice_d[i]
    _bg = JOB["shots"][i].get("bg"); CUR_CREDIT = SRCS[_bg["src"]][1] if _bg else ""
    frame_png(src, sticker, f"{OUT}/f{n}.png")
    # 자막 묶음 시간: 글자 수 비례
    lens = [len(re.sub(r"[{}\s]", "", c)) for c in caps]; tot = sum(lens); t0 = 0.05
    cap_in = []
    for j, c in enumerate(caps):
        p = f"{OUT}/c{n}_{j}.png"; cap_png(c, p)
        t1 = t0 + vd * lens[j] / tot
        cap_in.append((p, t0, t1 if j < len(caps) - 1 else D))
        t0 = t1
    eq = ",eq=brightness=0.05:gamma=1.45:saturation=1.15" if bright else ",eq=saturation=1.1:gamma=1.1"
    N = int(D * 30)
    vf = (f"[0:v]trim=duration={D},setpts=PTS-STARTPTS,fps=30,scale=-2:1080,crop=608:1080:{cx}:0,scale=1080:1920{eq},"
          f"zoompan=z='1.0+0.10*on/{N}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30[v0];"
          f"[v0][1:v]overlay=0:0[v1]")
    k0 = 2
    if src in ANIM:
        vf = (f"[0:v]fps=30,tpad=stop_mode=clone:stop_duration=60,trim=duration={D},setpts=PTS-STARTPTS,"
              f"scale=1080:1920,setsar=1[v0];[v0][1:v]overlay=0:0[v1]")
        inputs = ["-ss", str(ss), "-i", src, "-i", f"{OUT}/f{n}.png"]
        bg = JOB["shots"][i].get("bg")
        if bg:   # 설명 애니메이션 뒤에 실제 플레이 영상 깔기 (애니메이션 배경색을 투명 처리)
            bsrc = SRCS[bg["src"]][0]
            panel = f"{OUT}/panel.png"
            if not os.path.exists(panel):   # 설명 그림 뒤 어두운 판 (가장자리 흐리게)
                pm = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                ImageDraw.Draw(pm).rounded_rectangle((28, 190, W - 28, 1250), radius=48, fill=(6, 9, 18, 150))
                pm.filter(ImageFilter.GaussianBlur(14)).save(panel)
            inputs += ["-ss", str(bg["ss"]), "-t", str(D + 0.5), "-i", bsrc, "-i", panel]
            vf = (f"[2:v]trim=duration={D},setpts=PTS-STARTPTS,fps=30,scale=-2:1920,crop=1080:1920:{bg.get('cx', 'iw/2-540')}:0,"
                  f"gblur=sigma={bg.get("blur", 14)},eq=brightness=0.06:gamma=1.25:saturation=1.25[bgv];"
                  f"[0:v]fps=30,tpad=stop_mode=clone:stop_duration=60,trim=duration={D},setpts=PTS-STARTPTS,"
                  f"scale=1080:1920,setsar=1,format=rgba,colorkey=0x0B1426:0.07:0.02[fg];"
                  f"[bgv][3:v]overlay=0:0[bgp];[bgp][fg]overlay=0:0,format=yuv420p[v0];[v0][1:v]overlay=0:0[v1]")
            k0 = 4
    else:
        inputs = ["-ss", str(ss), "-t", str(D + 0.5), "-i", src, "-i", f"{OUT}/f{n}.png"]
    last, k = "v1", k0
    if sticker:
        inputs += ["-loop", "1", "-t", str(D), "-i", f"{OUT}/f{n}_st.png"]
        vf += f";[{k}:v]format=rgba,fade=t=in:st=0.15:d=0.12:alpha=1[st];[{last}][st]overlay=0:0:enable='gte(t,0.15)'[v{k}]"
        last = f"v{k}"; k += 1
    for p, a, b in cap_in:
        inputs += ["-i", p]
        vf += f";[{last}][{k}:v]overlay=0:0:enable='between(t,{a:.2f},{b:.2f})'[v{k}]"
        last = f"v{k}"; k += 1
    inputs += ["-i", VOICE.format(n)]
    vf += (f";[{last}]"
           f"fade=t=in:st=0:d=0.12:color=white,format=yuv420p[vo];"
           f"[{k}:a]adelay=80|80,apad,atrim=0:{D},aformat=sample_rates=48000:channel_layouts=stereo[ao]")
    run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", vf, "-map", "[vo]", "-map", "[ao]",
         "-t", str(D), *ENC, "-c:a", "aac", "-b:a", "160k", f"{OUT}/s{n}.mp4"])
    off += D
    print("shot", n, round(D, 2))

with open(f"{OUT}/list.txt", "w") as f:
    for i in range(len(SHOTS)): f.write(f"file 's{i+1}.mp4'\n")
run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{OUT}/list.txt", "-c", "copy", f"{OUT}/{JOB['out']}"])
print("total", TOTAL)

# ---- 후킹 썸네일 (shots.json 의 "thumb") ----
# "thumb": {"src":"키","ss":초,"cx":x,"bright":true,"lines":["큰 문구 {강조}","둘째 줄"],"sticker":["+$5,000","green"],"corner":"GTA 6"}
TH = JOB.get("thumb")
if TH and TH.get("image"):
    tp = f"{OUT}/" + JOB["out"].replace(".mp4", "_thumb.jpg")
    Image.open(os.path.join(JOBDIR, TH["image"])).convert("RGB").resize((W, H)).save(tp, quality=92)
if TH and not TH.get("image"):
    raw = f"{OUT}/thumb_raw.png"
    if TH.get("bg_image"):   # 직접 만든 배경 그림(1080x1920) 위에 글씨만 얹기
        Image.open(os.path.join(JOBDIR, TH["bg_image"])).convert("RGB").resize((W, H)).save(raw)
    else:
        p, _ = SRCS[TH["src"]]
        eq = ",eq=brightness=0.08:gamma=1.6:saturation=1.3:contrast=1.1" if TH.get("bright") else ",eq=saturation=1.25:contrast=1.08"
        run(["ffmpeg", "-v", "error", "-y", "-ss", str(TH["ss"]), "-i", p, "-frames:v", "1",
             "-vf", f"scale=-2:1080,crop=608:1080:{TH.get('cx', 656)}:0,scale=1080:1920{eq}", raw])
    im = Image.open(raw).convert("RGBA")
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    for y in range(950):
        sd.line([(0, y), (W, y)], fill=(0, 0, 0, int(190 * (1 - y / 950))))
    for y in range(1350, H):
        sd.line([(0, y), (W, y)], fill=(0, 0, 0, int(170 * (y - 1350) / (H - 1350))))
    im.alpha_composite(sh); d = ImageDraw.Draw(im)
    if STYLE == "clean":
        clean_label(im, W / 2, 340, TH.get("corner", JOB["tag"]), size=44, dot=ACC)
        y = 470
        for k, ln in enumerate(TH["lines"]):
            size = 128 if k == 0 else 96
            clean_text(im, y, ln, size, weight="Black" if k == 0 else "Bold", cx=W / 2, maxw=880, blur=14, alpha=200)
            y += int(size * 1.3)
        if TH.get("sticker"):
            clean_label(im, W / 2, 1230, TH["sticker"][0], size=60, dot=COL[TH["sticker"][1]], fill=(10, 14, 24, 170))
    else:
        d = ImageDraw.Draw(im)
        # 왼쪽 위 게임 이름
        fc = font("Black", 58); t = TH.get("corner", JOB["tag"]); w = d.textlength(t, font=fc)
        # 썸네일도 가장자리가 잘리므로 가운데 안전 영역(x 110~970, y 300~1450)에만 배치
        d.rounded_rectangle((W / 2 - w / 2 - 30, 330, W / 2 + w / 2 + 30, 430), radius=24, fill=TAGC)
        d.text((W / 2 - w / 2, 342), t, font=fc, fill="white")
        y = 470
        for k, ln in enumerate(TH["lines"]):
            size = 150 if k == 0 else 118
            f = font("Black", size)
            rich(d, y, ln, f, stroke=14, cx=W / 2, maxw=860)
            y += int(size * 1.22)
        if TH.get("sticker"):
            txt, cn = TH["sticker"]; f = font("Black", 120); w = d.textlength(txt, font=f)
            box = Image.new("RGBA", (int(w) + 110, 190), (0, 0, 0, 0)); bd = ImageDraw.Draw(box)
            bd.rounded_rectangle((0, 0, box.width - 1, 189), radius=44, fill=COL[cn] + (255,), outline=(255, 255, 255), width=8)
            bd.text((55, 12), txt, font=f, fill="white")
            box = box.rotate(6, expand=True, resample=Image.BICUBIC)
            im.alpha_composite(box, ((W - box.width) // 2, 1200))
    tp = f"{OUT}/" + JOB["out"].replace(".mp4", "_thumb.jpg")
    im.convert("RGB").save(tp, quality=92)
    print("thumb", tp)
if TH:
    tp = f"{OUT}/" + JOB["out"].replace(".mp4", "_thumb.jpg")
    # 썸네일 화면을 영상 맨 앞 0.5초에 넣기 (쇼츠 앱에서 썸네일로 고르기 쉽게)
    run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", "0.5", "-i", tp,
         "-f", "lavfi", "-t", "0.5", "-i", "anullsrc=r=48000:cl=stereo",
         "-vf", "scale=1080:1920,format=yuv420p", *ENC, "-c:a", "aac", "-b:a", "160k", "-shortest", f"{OUT}/s0.mp4"])
    with open(f"{OUT}/list.txt", "w") as f:
        f.write("file 's0.mp4'\n")
        for i in range(len(SHOTS)): f.write(f"file 's{i+1}.mp4'\n")
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{OUT}/list.txt", "-c", "copy", f"{OUT}/{JOB['out']}"])
    print("thumb intro added")
