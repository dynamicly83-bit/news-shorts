#!/usr/bin/env python3
"""우주 롱폼(16:9) 편집기: jobs/<작업>/plan.json + voice/voice_NN.wav -> 1920x1080 영상

사용: python3 pipeline/space_longform.py jobs/<작업>/plan.json <클립폴더> <출력폴더>
plan.json:
  {"name": "...", "sources": {"키": {"file": "...", "credit": "영상: NASA", "kind": "video|image"}},
   "shots": [{"src": "키", "ss": 12.0, "chapter": "기 · 왜 다시 달인가", "fade": "out|in",
              "zoom": "in|out" (사진일 때 천천히 확대/축소), "title": "큰 제목(선택)"}]}
샷과 voice_NN.wav 는 1:1. 자막은 voice.json 문장을 그대로 쓰고, 길면 쉼표·마침표에서 나눠 차례로 띄운다.
원본 소리는 쓰지 않는다(목소리만, 음악은 대표가 나중에).
"""
import json, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

PLAN = sys.argv[1]; CLIPS = sys.argv[2]; OUT = sys.argv[3]
JOBDIR = os.path.dirname(PLAN)
J = json.load(open(PLAN, encoding="utf-8"))
LINES = json.load(open(os.path.join(JOBDIR, "voice.json"), encoding="utf-8"))["lines"]
_SJ = os.path.join(JOBDIR, "captions.json")  # 숫자 표기용 자막(목소리는 한글 읽기, 자막은 숫자)
if os.path.exists(_SJ):
    _C = json.load(open(_SJ, encoding="utf-8"))["lines"]
    assert len(_C) == len(LINES), "captions.json 문장 수가 voice.json 과 다름"
    LINES = _C
SHOTS = J["shots"]
assert len(SHOTS) == len(LINES), f"샷 {len(SHOTS)}개, 문장 {len(LINES)}개 — 1:1 이어야 함"
W, H, FPS = 1920, 1080, 30
GAP = 0.35
ACC = (120, 205, 255)
F = "/usr/share/fonts/opentype/noto/NotoSansCJK-{}.ttc"
def font(w, s): return ImageFont.truetype(F.format(w), s, index=1)
os.makedirs(OUT, exist_ok=True)
TMP = os.path.join(OUT, "_tmp"); os.makedirs(TMP, exist_ok=True)

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: print(r.stderr[-1500:]); raise SystemExit(1)
    return r.stdout

def dur(p): return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).strip())


def spoken_len(c):
    """자막 덩어리를 읽는 데 걸리는 길이(음절 수 추정): 숫자·기호는 읽는 소리 길이로 센다."""
    n = 0.0
    for m in re.finditer(r"\d[\d,]*(?:\.\d+)?|%|[가-힣]|[A-Za-z]+|[.,?!]", c):
        g = m.group()
        if g[0].isdigit():
            ip, _, fp = g.replace(",", "").partition(".")
            n += sum(1 for ch in ip if ch != "0") * 1.6 + len(fp) * 1.2 + (1 if fp else 0)
        elif g == "%": n += 3
        elif g in ".,?!": n += 0.8
        elif g.isascii(): n += len(g) * 0.7
        else: n += 1
    return max(n, 1)

def pauses(wav):
    """목소리 파일의 무음 구간 [(시작, 끝)]"""
    r = subprocess.run(["ffmpeg", "-i", wav, "-af", "silencedetect=noise=-38dB:d=0.12", "-f", "null", "-"], capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r)]; en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r)]
    return list(zip(st, en + [None] * (len(st) - len(en))))

def cap_times(wav, vd, cs):
    """자막 덩어리별 시작 시각: 실제 말 시작점과 문장 중간 쉼에 맞춘다."""
    ps = pauses(wav); on, off = 0.0, vd
    if ps and ps[0][0] < 0.05 and ps[0][1]: on = ps[0][1]
    if ps and ps[-1][1] is None: off = ps[-1][0]
    inner = [((a + b) / 2) for a, b in ps if b and a > on + 0.2 and b < off - 0.2]
    w = [spoken_len(c) for c in cs]; tot = sum(w); starts = [on]; acc = 0
    for k in range(len(cs) - 1):
        acc += w[k]; est = on + (off - on) * acc / tot
        near = [x for x in inner if abs(x - est) < 0.7 and x > starts[-1] + 0.3]
        starts.append(min(near, key=lambda x: abs(x - est)) if near else est)
    return starts

def chunks(text, maxc=24):
    """문장을 자막 덩어리로: 마침표·물음표 뒤, 그다음 쉼표에서 나눈다."""
    parts = [p.strip() for p in re.split(r"(?<=[.?!])\s+", text) if p.strip()]
    out = []
    for p in parts:
        if len(p) <= maxc: out.append(p); continue
        segs = [s.strip() for s in re.split(r"(?<=,)\s+", p) if s.strip()]
        cur = ""
        for s in segs:
            if cur and len(cur) + 1 + len(s) > maxc: out.append(cur); cur = s
            else: cur = (cur + " " + s).strip()
        if cur: out.append(cur)
    res = []
    for c in out:                       # 그래도 길면 띄어쓰기에서 반으로
        while len(c) > maxc + 8:
            sp = [m.start() for m in re.finditer(" ", c)]
            k = min(sp, key=lambda x: abs(x - len(c) / 2)) if sp else len(c) // 2
            res.append(c[:k].strip()); c = c[k:].strip()
        res.append(c)
    return res

def shadow_text(im, xy, text, f, fill="white", anchor="mm", blur=8, alpha=200):
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).text(xy, text, font=f, fill=alpha, anchor=anchor)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.putalpha(m.filter(ImageFilter.GaussianBlur(blur)))
    im.alpha_composite(sh, (0, 3))
    ImageDraw.Draw(im).text(xy, text, font=f, fill=fill, anchor=anchor, stroke_width=1, stroke_fill=(0, 0, 0, 120))

def cap_png(text, path):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f = font("Bold", 50)
    while d.textlength(text, font=f) > 1500 and f.size > 34: f = font("Bold", f.size - 2)
    tw = d.textlength(text, font=f); y = 960
    b = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(b).rounded_rectangle((W / 2 - tw / 2 - 34, y - 42, W / 2 + tw / 2 + 34, y + 42), radius=42, fill=(8, 12, 22, 150))
    im.alpha_composite(b.filter(ImageFilter.GaussianBlur(4)))
    shadow_text(im, (W / 2, y), text, f)
    im.save(path)

def frame_png(shot, credit, path):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for y in range(H - 300, H):        # 아래쪽 자막 자리만 살짝 어둡게
        d.line([(0, y), (W, y)], fill=(0, 0, 0, int(120 * ((y - (H - 300)) / 300) ** 1.4)))
    ch = shot.get("chapter")
    if ch:
        f = font("Bold", 28); tw = d.textlength(ch, font=f)
        box = (56, 48, 56 + tw + 70, 48 + 54)
        d.rounded_rectangle(box, radius=27, fill=(10, 14, 24, 150), outline=(255, 255, 255, 110), width=2)
        d.ellipse((76, 68, 90, 82), fill=ACC)
        d.text((102, 75), ch, font=f, fill="white", anchor="lm")
    fc = font("Regular", 24); tw = d.textlength(credit, font=fc)
    d.text((W - 56 - tw, H - 52), credit, font=fc, fill=(255, 255, 255, 190), stroke_width=1, stroke_fill=(0, 0, 0, 120))
    if shot.get("title"):
        b = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(b).rectangle((0, 0, W, H), fill=(0, 0, 0, 90))
        im.alpha_composite(b)
        t1, t2 = shot["title"]
        shadow_text(im, (W / 2, 440), t1, font("Bold", 46), fill=ACC, blur=10)
        shadow_text(im, (W / 2, 540), t2, font("Black", 104), blur=14, alpha=230)
    im.save(path)

segs = []
for i, (s, line) in enumerate(zip(SHOTS, LINES)):
    n = i + 1
    vo = os.path.join(JOBDIR, "voice", f"voice_{n:02d}.wav"); vd = dur(vo); D = vd + GAP
    src = J["sources"][s["src"]]; path = os.path.join(CLIPS, src["file"])
    fr = os.path.join(TMP, f"f{n}.png"); frame_png(s, src["credit"], fr)
    cs = chunks(line); st = cap_times(vo, vd, cs); capin = []; filt = []
    for k, c in enumerate(cs):
        p = os.path.join(TMP, f"c{n}_{k}.png"); cap_png(c, p)
        a = 0.0 if k == 0 else st[k]; b = st[k + 1] if k < len(cs) - 1 else D
        capin += ["-i", p]; filt.append((a, b))
    if s.get("cuts"):                       # 한 문장에 여러 컷: [{"src","ss","crop","bright"}] → 미리 이어 붙인 영상 한 개로
        parts = []; cd = D / len(s["cuts"])
        for j, c in enumerate(s["cuts"]):
            cs_ = J["sources"][c["src"]]; cp = os.path.join(CLIPS, cs_["file"]); kp = os.path.join(TMP, f"k{n}_{j}.mp4")
            vf = ""
            if c.get("crop"):
                x_, y_, w_, h_ = c["crop"]; vf += f"crop=iw*{w_}:ih*{h_}:iw*{x_}:ih*{y_},"
            vf += f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1" + (",eq=brightness=0.06:saturation=1.05" if c.get("bright") else "")
            if cs_.get("kind") == "image":
                vf = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1"
                run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-t", f"{cd + 0.05:.3f}", "-i", cp, "-vf", vf, "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", kp])
            else:
                run(["ffmpeg", "-y", "-v", "error", "-ss", str(c.get("ss", 0)), "-t", f"{cd + 0.05:.3f}", "-i", cp, "-vf", vf + ",tpad=stop_mode=clone:stop_duration=5", "-t", f"{cd + 0.05:.3f}", "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", kp])
            parts.append(kp)
        kl = os.path.join(TMP, f"k{n}.txt"); open(kl, "w").write("".join(f"file '{p}'\n" for p in parts))
        path = os.path.join(TMP, f"k{n}.mp4"); run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", kl, "-c", "copy", path])
        vin = ["-i", path]
        base = f"[0:v]scale={W}:{H},fps={FPS},setsar=1,tpad=stop_mode=clone:stop_duration=30[v0]"
    elif src.get("kind") == "image" and s.get("zoom") == "none":
        vin = ["-loop", "1", "-t", f"{D:.3f}", "-i", path]
        base = f"[0:v]scale={W}:{H},fps={FPS},setsar=1[v0]"
    elif src.get("kind") == "image":
        z = "min(zoom+0.0006,1.15)" if s.get("zoom", "in") == "in" else "if(eq(on,0),1.15,max(zoom-0.0006,1.0))"
        vin = ["-loop", "1", "-t", f"{D:.3f}", "-i", path]
        base = (f"[0:v]scale=2560:-2,crop=2560:1440,zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
                f":d={int(D * FPS) + 2}:s={W}x{H}:fps={FPS},setsar=1[v0]")
    else:
        sp = s.get("speed", 1.0)
        vin = ["-ss", str(s.get("ss", 0)), "-t", f"{D * sp + 0.2:.3f}", "-i", path]
        top = "crop=iw/1.4:ih/1.4:(iw-ow)/2:0," if s.get("crop_top") else ""
        if s.get("crop"):                   # [x, y, w, h] 비율 — 방송 화면의 웹캠 등을 잘라냄
            cx, cy, cw, ch = s["crop"]; top += f"crop=iw*{cw}:ih*{ch}:iw*{cx}:ih*{cy},"   # 원본 아래 글자(영문 자막) 잘라내기
        base = (f"[0:v]setpts=PTS/{sp},{top}scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1"
                + (",eq=brightness=0.06:saturation=1.05" if s.get("bright") else "") + ",tpad=stop_mode=clone:stop_duration=30[v0]")  # 짧은 클립(설명 애니메이션)은 마지막 화면 유지
    fc = [base, "[v0][1:v]overlay=0:0[v1]"]; last = "v1"
    for k, (a, b) in enumerate(filt):
        fc.append(f"[{last}][{k + 2}:v]overlay=0:0:enable='between(t,{a:.2f},{b:.2f})'[w{k}]"); last = f"w{k}"
    fd = s.get("fade")
    if fd == "out": fc.append(f"[{last}]fade=t=out:st={max(0, D - 0.9):.2f}:d=0.9[vf]"); last = "vf"
    if fd == "in": fc.append(f"[{last}]fade=t=in:st=0:d=0.8[vf]"); last = "vf"
    ai = 2 + len(filt)
    fc.append(f"[{ai}:a]aresample=48000,apad=whole_dur={D:.3f}[a]")
    seg = os.path.join(TMP, f"s{n:02d}.mp4")
    run(["ffmpeg", "-y", "-v", "error", *vin, "-i", fr, *capin, "-i", vo, "-filter_complex", ";".join(fc),
         "-map", f"[{last}]", "-map", "[a]", "-t", f"{D:.3f}", "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast",
         "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", seg])
    segs.append(seg); print(f"샷 {n}/{len(SHOTS)} {D:.1f}초", flush=True)

lst = os.path.join(TMP, "list.txt")
open(lst, "w").write("".join(f"file '{p}'\n" for p in segs))
out = os.path.join(OUT, J["name"] + ".mp4")
run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-movflags", "+faststart", out])
print("완성", out, round(dur(out) / 60, 2), "분")
