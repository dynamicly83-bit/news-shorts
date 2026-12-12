#!/usr/bin/env python3
"""목성 낙하 1인칭 영상 렌더러 (롱폼 16:9 / 쇼츠 9:16 공통)
사용: python3 render.py long|short  → out/<name>.mp4
장면 정의는 scenes_long.py / scenes_short.py 의 SCENES 리스트.
"""
import json, os, subprocess, sys, wave, random, math, importlib
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
CLIP = "/mnt/user-data/uploads/뉴스쇼츠/클립/"
FB = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
FK = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
MODE = sys.argv[1] if len(sys.argv) > 1 else "long"
V = MODE == "short"
W, H = (1080, 1920) if V else (1920, 1080)
FPS = 30
VOICE_DIR = os.path.join(HERE, "..", "science-jupiter-fall-short-01" if V else "science-jupiter-fall-01", "voice")
TMP = f"/tmp/jup_{MODE}"; os.makedirs(TMP, exist_ok=True)
OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)

SRC = {  # 키: (파일, 크롭(w:h:x:y) 또는 None, 4:3 여부, 출처표기)
    "earth": ("iTHUUjTA-LI_00000_00124.mp4", None, False, "NASA"),
    "io": ("yJUJmI8YI_E_00000_00047.mp4", None, False, "NASA/JPL-Caltech/SwRI/MSSS"),
    "gany": ("CC7OJ7gFLvE_00000_00400.mp4", None, False, "NASA/JPL-Caltech/SwRI/MSSS"),
    "flight": ("xh3EKDghbuU_00000_00507.mp4", None, False, "NASA/JPL-Caltech/SwRI/MSSS/Kevin M. Gill (CC BY)"),
    "grs": ("uj3Lq7Gu94Y_00000_00115.mp4", "960:540:300:90", False, "NASA/JPL/SwRI"),
    "rad": ("GGz_on91pFs_00000_00021.mp4", None, False, "NASA/JPL-Caltech/SwRI"),
    "light": ("tq_6DClZ0Ns_00000_00053.mp4", None, False, "NASA/JPL-Caltech/SwRI/MSSS"),
    "inside": ("p1YjtEfUJ70_00000_00024.mp4", None, False, "NASA/JPL-Caltech/SwRI"),
    "gal": ("9olyvfRtJEc_00000_00805.mp4", None, True, "NASA Ames"),
}


def font(s, f=FB):
    return ImageFont.truetype(f, s)


def vdur(i):
    w = wave.open(os.path.join(VOICE_DIR, f"voice_{i:02d}.wav"))
    return w.getnframes() / w.getframerate()


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit("ffmpeg 오류\n" + " ".join(cmd)[:600] + "\n" + r.stderr[-1500:])


# ---------- 그래픽 요소 ----------
def cockpit_png():
    p = f"{TMP}/cockpit.png"
    if os.path.exists(p): return p
    ck = Image.open(os.path.join(HERE, "cockpit", "cockpit_keyed.png"))
    if V:
        ck = ck.resize((int(1920 * 1920 / 1080), 1920), Image.LANCZOS)
        x = (ck.width - W) // 2; ck = ck.crop((x, 0, x + W, H))
    ck.save(p); return p


def wrap(text, maxc):
    words, lines, cur = text.split(" "), [], ""
    for w in words:
        if len(cur) + len(w) + (1 if cur else 0) > maxc and cur:
            lines.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur: lines.append(cur)
    return lines


def subtitle_png(i, text):
    fs = 50 if not V else 54
    lines = wrap(text, 26 if not V else 15)
    f = font(fs)
    tw = max(ImageDraw.Draw(Image.new("L", (1, 1))).textlength(l, font=f) for l in lines)
    bw, bh = int(tw + 110), int(len(lines) * fs * 1.32 + 46)
    random.seed(i)
    band = Image.new("L", (bw + 80, bh + 40), 0); d = ImageDraw.Draw(band)
    pts = [(40 + x, 20 + random.randint(-7, 6)) for x in range(0, bw + 1, 16)] + \
          [(40 + bw - x, 20 + bh + random.randint(-6, 7)) for x in range(0, bw + 1, 16)]
    d.polygon(pts, fill=230)
    for _ in range(26):
        xx = random.choice([random.randint(15, 60), random.randint(bw + 20, bw + 65)]); yy = random.randint(24, 16 + bh)
        d.line((xx, yy, xx + random.randint(-35, 35), yy + random.randint(-2, 2)), fill=230, width=random.randint(3, 8))
    band = band.filter(ImageFilter.GaussianBlur(1.3))
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    by = (H - band.height - 30) if not V else int(H * 0.70)
    bx = (W - band.width) // 2
    im.paste(Image.new("RGBA", band.size, (8, 8, 8, 255)), (bx, by), band)
    d = ImageDraw.Draw(im)
    for k, l in enumerate(lines):
        lw = d.textlength(l, font=f)
        d.text(((W - lw) / 2, by + 20 + 23 + k * fs * 1.32), l, font=f, fill="white")
    p = f"{TMP}/sub_{i:02d}.png"; im.save(p); return p


def panel_png(i, panel):
    """panel: {"t": 제목, "rows": [(키, 값) 또는 문자열]}"""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x, y = (150, 230) if not V else (80, 330)
    tf = font(40, FK); rf = font(34)
    tw = d.textlength(panel["t"], font=tf)
    d.rounded_rectangle((x, y, x + tw + 44, y + 64), 10, fill=(170, 20, 30, 235))
    d.text((x + 22, y + 5), panel["t"], font=tf, fill="white")
    yy = y + 92
    for r in panel.get("rows", []):
        if isinstance(r, (list, tuple)):
            d.text((x + 8, yy), r[0], font=rf, fill=(255, 226, 120), stroke_width=4, stroke_fill=(0, 0, 0))
            kw = max(110, d.textlength(r[0], font=rf) + 24)
            d.text((x + 8 + kw, yy), r[1], font=rf, fill="white", stroke_width=4, stroke_fill=(0, 0, 0))
        else:
            d.text((x + 8, yy), r, font=rf, fill="white", stroke_width=4, stroke_fill=(0, 0, 0))
        yy += 58
    p = f"{TMP}/panel_{i:02d}.png"; im.save(p); return p


SENSE_COL = {"냄새": (255, 196, 60), "소리": (90, 200, 255), "몸": (120, 230, 140), "빛": (240, 240, 240), "눈": (255, 120, 110), "귀": (90, 200, 255), "폐": (255, 120, 110)}


def sense_png(i, cards):
    """cards: [(종류, 큰 문구, 작은 문구)]"""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x, y = (W - 470, 240) if not V else (W - 520, 760)
    for k, (kind, big, small) in enumerate(cards):
        c = SENSE_COL.get(kind, (255, 255, 255))
        h = 150 if small else 112
        d.rounded_rectangle((x, y, x + 420, y + h), 18, fill=(10, 14, 20, 205), outline=c + (255,), width=3)
        d.text((x + 22, y + 10), kind, font=font(32, FK), fill=c)
        d.text((x + 22, y + 56), big, font=font(34), fill="white")
        if small: d.text((x + 22, y + 102), small, font=font(26), fill=(215, 215, 215))
        y += h + 18
    p = f"{TMP}/sense_{i:02d}.png"; im.save(p); return p


def crack_png():
    p = f"{TMP}/crack.png"
    if os.path.exists(p): return p
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); random.seed(7)
    for cx, cy in [(W * 0.62, H * 0.33), (W * 0.36, H * 0.42)]:
        for _ in range(9):
            x, y, ang = cx, cy, random.uniform(0, 6.28)
            for _ in range(random.randint(4, 8)):
                ang += random.uniform(-0.6, 0.6); L = random.uniform(30, 110)
                nx, ny = x + L * math.cos(ang), y + L * math.sin(ang)
                d.line((x, y, nx, ny), fill=(235, 245, 255, 210), width=random.randint(1, 3)); x, y = nx, ny
    im.save(p); return p


def red_png():
    p = f"{TMP}/red.png"
    if os.path.exists(p): return p
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rectangle((W * 0.08, H * 0.1, W * 0.92, H * 0.9), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(120))
    im = Image.new("RGBA", (W, H), (230, 20, 20, 0)); im.putalpha(m.point(lambda v: int((255 - v) * 0.42)))
    im.save(p); return p


def hud_text(h, dur):
    """h: dict, 값이 (a,b) 튜플이면 시간에 따라 변함"""
    parts = []
    def val(k, fmt):
        v = h.get(k)
        if v is None: return None
        if isinstance(v, tuple):
            a, b = v
            return fmt.replace("{}", "%{eif\\:" + f"{a}+({b}-({a}))*min(t/{dur:.2f}\\,1)" + "\\:d}")
        return fmt.replace("{}", str(v))
    for k, fmt in [("alt", "고도 {}km"), ("spd", "시속 {}km"), ("p", "{}기압"), ("tmp", "{}℃"), ("g", "{}G")]:
        s = val(k, fmt)
        if s: parts.append(s)
    if h.get("txt"): parts.insert(0, h["txt"])
    return "   ·   ".join(parts)


# ---------- 장면 렌더 ----------
def bg_chain(src, ss, dur, mode, fx):
    f, crop, sd, _ = SRC[src]
    pre = f"trim=start={ss}:duration={dur + 0.1},setpts=PTS-STARTPTS,"
    if crop: pre += f"crop={crop},"
    z = 0.012 if mode == "c" else 0.006
    BW, BH = int(W * 1.1) // 2 * 2, int(H * 1.1) // 2 * 2
    if sd:  # 4:3 → 흐린 배경 + 가운데
        chain = (f"[0:v]{pre}fps={FPS},split[g1][g2];[g1]scale={BW}:{BH}:force_original_aspect_ratio=increase,crop={BW}:{BH},boxblur=30:3,eq=brightness=-0.15[gb];"
                 f"[g2]scale=-2:{BH if not V else int(BW*0.75)//2*2}[gf];[gb][gf]overlay=(W-w)/2:(H-h)/2,")
    else:
        chain = f"[0:v]{pre}fps={FPS},scale={BW}:{BH}:force_original_aspect_ratio=increase,crop={BW}:{BH},"
    shake = ("shake" in fx) or mode == "c"
    amp = 14 if "strong" in fx else (6 if shake else 0)
    chain += (f"tpad=stop_mode=clone:stop_duration=30,"
              f"scale=w='trunc({BW}*(1+{z}*t)/2)*2':h='trunc({BH}*(1+{z}*t)/2)*2':eval=frame,"
              f"crop={W}:{H}:'(iw-{W})/2+{amp}*sin(t*23)':'(ih-{H})/2+{amp * 0.8:.1f}*sin(t*31)',setsar=1")
    eqs = []
    if "dark" in fx: eqs.append("eq=brightness=-0.18:saturation=0.75")
    if "darker" in fx: eqs.append("eq=brightness=-0.22:saturation=0.7,colorbalance=rs=0.12:gs=-0.03:bs=-0.08")
    if "white" in fx: eqs.append(f"eq=brightness='0.75*exp(-1.2*t)+0.15*sin(t*40)*exp(-t)':contrast=1.1:eval=frame")
    if "flash" in fx: eqs.append("eq=brightness='0.85*lt(mod(t+1.6\\,2.7)\\,0.12)':eval=frame")
    if "glitch" in fx: eqs.append("noise=alls=35:allf=t,rgbashift=rh=8:bh=-8")
    if eqs: chain += "," + ",".join(eqs)
    return chain + "[bg]"


def render_scene(i, sc, prev_mode, next_mode):
    vd = vdur(i)
    dur = vd + 0.45 + sc.get("hold", 0)
    mode, fx = sc["m"], sc.get("fx", [])
    src, ss = sc["src"], sc["ss"]
    inputs = ["-i", CLIP + SRC[src][0]]
    fc = [bg_chain(src, ss, dur, mode, fx)]
    cur = "bg"; n = 1
    def add_png(p, extra=""):
        nonlocal n, cur
        inputs.extend(["-loop", "1", "-t", f"{dur:.2f}", "-i", p])
        fc.append(f"[{n}:v]format=rgba{extra}[o{n}];[{cur}][o{n}]overlay=0:0:eof_action=pass[v{n}]")
        cur = f"v{n}"; n += 1
    if "blackout" in fx:
        fc.append(f"[{cur}]drawbox=c=black:t=fill:enable='gte(t\\,0)'[bk]"); cur = "bk"
    if sc.get("panel") and mode != "c":
        add_png(panel_png(i, sc["panel"]), ",fade=in:st=0.3:d=0.4:alpha=1")
    if mode == "c" and "crack" in fx:
        add_png(crack_png(), f",fade=in:st={max(0.3, dur * 0.4):.2f}:d=0.15:alpha=1")
    if mode == "c":
        ck = cockpit_png()
        inputs.extend(["-loop", "1", "-t", f"{dur:.2f}", "-i", ck])
        sc_expr = "1"
        if prev_mode != "c":  # 들어올 때: 크게 → 원래 크기
            sc_expr = "1+2.2*clip(0.8-t\\,0\\,0.8)/0.8"
        fade = ",fade=in:st=0:d=0.6:alpha=1" if prev_mode != "c" else ""
        if V:
            fc.append(f"[{n}:v]format=rgba,scale=w='trunc({W}*({sc_expr})/2)*2':h=-2:eval=frame{fade}[o{n}];"
                      f"[{cur}][o{n}]overlay='(W-w)/2':'{H*0.42:.0f}-h*0.42':eval=frame:eof_action=pass[v{n}]")
        else:
            fc.append(f"[{n}:v]format=rgba,scale=w='trunc({W}*({sc_expr})/2)*2':h=-2:eval=frame{fade}[o{n}];"
                      f"[{cur}][o{n}]overlay='(W-w)/2':'420-h*420/1080':eval=frame:eof_action=pass[v{n}]")
        cur = f"v{n}"; n += 1
    elif prev_mode == "c":  # 조종석에서 빠져나갈 때: 원래 → 크게 + 사라짐
        ck = cockpit_png()
        inputs.extend(["-loop", "1", "-t", "1.0", "-i", ck])
        oy = f"'{H*0.42:.0f}-h*0.42'" if V else "'420-h*420/1080'"
        fc.append(f"[{n}:v]format=rgba,scale=w='trunc({W}*(1+2.2*clip(t\\,0\\,0.8)/0.8)/2)*2':h=-2:eval=frame,fade=out:st=0.25:d=0.55:alpha=1[o{n}];"
                  f"[{cur}][o{n}]overlay='(W-w)/2':{oy}:eval=frame:eof_action=pass[v{n}]")
        cur = f"v{n}"; n += 1
    if sc.get("panel") and mode == "c":
        add_png(panel_png(i, sc["panel"]), ",fade=in:st=0.3:d=0.4:alpha=1")
    if sc.get("sense"):
        add_png(sense_png(i, sc["sense"]), ",fade=in:st=0.6:d=0.4:alpha=1")
    if "alarm" in fx or "crack" in fx:
        add_png(red_png(), ",fade=out:st=0:d=0.01:alpha=1" if False else "")
        # 깜빡임: 직전 overlay에 enable 걸기
        fc[-1] = fc[-1].replace("overlay=0:0:eof_action=pass", "overlay=0:0:eof_action=pass:enable='lt(mod(t\\,0.9)\\,0.45)'")
    add_png(subtitle_png(i, sc["text"]))
    # 상단 계기 표시줄 + 경고 + 출처
    dt = []
    if sc.get("hud") and "blackout" not in fx:
        ht = hud_text(sc["hud"], dur).replace("'", "")
        fs = 28 if not V else 30
        dt.append(f"drawtext=fontfile={FB}:text='{ht}':x=(w-text_w)/2:y={118 if not V else 260}:fontsize={fs}:fontcolor=0x7FE3FF:box=1:boxcolor=0x05121A@0.65:boxborderw=12")
    if sc.get("warn"):
        dt.append(f"drawtext=fontfile={FK}:text='⚠ {sc['warn']}':x=(w-text_w)/2:y={175 if not V else 320}:fontsize={32 if not V else 40}:fontcolor=0xFF5A4E:borderw=3:bordercolor=black@0.8:enable='lt(mod(t\\,0.8)\\,0.5)'")
    if sc.get("big"):
        dt.append(f"drawtext=fontfile={FK}:text='{sc['big']}':x=(w-text_w)/2:y=(h-text_h)/2-60:fontsize={80 if not V else 72}:fontcolor=white:borderw=6:bordercolor=black@0.8")
    if "blackout" not in fx:
        cr = SRC[src][3].replace(":", "\\:")
        dt.append(f"drawtext=fontfile={FB}:text='영상\\: {cr}':x=w-text_w-24:y={H-34 if not V else H-300}:fontsize=18:fontcolor=white@0.6")
    if dt:
        fc.append(f"[{cur}]" + ",".join(dt) + "[vout]"); cur = "vout"
    # 오디오: 목소리 + 효과음
    a_in = n
    inputs.extend(["-i", os.path.join(VOICE_DIR, f"voice_{i:02d}.wav")])
    afc = [f"[{a_in}:a]aresample=48000,aformat=channel_layouts=stereo,adelay=150|150,apad,atrim=0:{dur:.2f}[vo]"]
    mix = ["[vo]"]
    if mode == "c" and "blackout" not in fx:
        afc.append(f"anoisesrc=color=brown:amplitude=0.5:r=48000:d={dur:.2f},lowpass=f=140,volume={0.5 if 'strong' in fx else 0.22},aformat=channel_layouts=stereo,afade=in:d=0.5[rb]"); mix.append("[rb]")
    if "alarm" in fx or "crack" in fx:
        afc.append(f"aevalsrc='0.18*sin(2*PI*880*t)*lt(mod(t\\,0.9)\\,0.18)':s=48000:d={dur:.2f},aformat=channel_layouts=stereo[al]"); mix.append("[al]")
    if "flash" in fx:
        afc.append(f"anoisesrc=color=brown:amplitude=0.9:r=48000:d={dur:.2f},lowpass=f=400,volume='0.9*exp(-2.5*mod(t+1.6\\,2.7))':eval=frame,aformat=channel_layouts=stereo[th]"); mix.append("[th]")
    if "white" in fx:
        afc.append(f"anoisesrc=color=pink:amplitude=0.6:r=48000:d={dur:.2f},lowpass=f=900,volume='0.5*exp(-0.6*t)+0.12':eval=frame,aformat=channel_layouts=stereo[wh]"); mix.append("[wh]")
    if "glitch" in fx:
        afc.append(f"anoisesrc=color=white:amplitude=0.25:r=48000:d={dur:.2f},volume='0.3*gt(t\\,{dur-1.6:.2f})':eval=frame,aformat=channel_layouts=stereo[gl]"); mix.append("[gl]")
    afc.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=first[aout]")
    out = f"{TMP}/scene_{i:02d}.mp4"
    cmd = ["ffmpeg", "-v", "error", "-y"] + inputs + ["-filter_complex", ";".join(fc + afc), "-map", f"[{cur}]", "-map", "[aout]",
           "-t", f"{dur:.2f}", "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-ar", "48000", out]
    run(cmd)
    return out, dur


def main():
    S = importlib.import_module("scenes_short" if V else "scenes_long").SCENES
    only = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None
    parts = []
    for k, sc in enumerate(S, start=1):
        prev = S[k - 2]["m"] if k > 1 else "f"
        nxt = S[k]["m"] if k < len(S) else "f"
        if only and k not in only:
            parts.append(f"{TMP}/scene_{k:02d}.mp4"); continue
        p, d = render_scene(k, sc, prev, nxt); parts.append(p)
        print(f"장면 {k}/{len(S)} {d:.1f}초", flush=True)
    if only: return
    lst = f"{TMP}/list.txt"; open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    raw = f"{TMP}/raw.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", raw])
    print("합치기 완료", raw)


if __name__ == "__main__":
    sys.path.insert(0, HERE)
    main()
