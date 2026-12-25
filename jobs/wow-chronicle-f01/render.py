"""와우 연대기 1편 시네마틱 렌더러
화면 2.39:1 레터박스, 색보정·필름 질감, 장면 사이 페이드, 세리프 자막, 인물 이름, 장 제목,
장별 음악(반전 직전 끊김), 심장박동·저음 충격 효과.
사용: python3 render_chron.py <출력.mp4> [녹화 폴더]"""
import json, os, subprocess, sys
W, H, BAR = 1920, 1080, 0
PH = H - 2 * BAR
C = "/mnt/user-data/uploads/뉴스쇼츠/클립/"
MUS = "/home/claude/news-shorts/music/"
SERIF = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"
JOB = os.path.dirname(os.path.abspath(__file__))
TMP = "/tmp/chronf1"; os.makedirs(TMP, exist_ok=True)
REC = sys.argv[2] if len(sys.argv) > 2 else None

S = {  # 별명: (파일, 유효 화면 비율 crop[x,y,w,h])
 "WC":  ("ryZ2jiW95qo_00000_00141.mp4", [0, 0, 1, 1]),
 "W3I": ("c2vm-QjK2xQ_00000_00300.mp4", [0, 0, 1, 1]),
 "W3R": ("72UbFQO5-m0_00000_00219.mp4", [0, 0.1306, 1, 0.739]),
 "CUL": ("ICMpPrg77g0_00000_00131.mp4", [0, 0, 1, 1]),
 "WOW": ("vlVSJ0AvZe0_00000_00257.mp4", [0, 0.0944, 1, 0.811]),
 "WOD": ("TLzhlsEFcVQ_00000_00453.mp4", [0, 0.1222, 1, 0.7556]),
 "LEG": ("eYNCCu0y-Is_00000_00406.mp4", [0, 0.1222, 1, 0.7556]),
 # 워크래프트 1 (1994) — Old Nerd Playing Old PC Games, CC BY
 "AZ1": ("xVxksquqRDs_00000_01300.mp4", [0.11, 0, 0.78, 0.78]),
 "AZ2": ("gVpj3bgPCdk_00000_01822.mp4", [0.11, 0, 0.78, 0.78]),
 "BM": ("u-AaWuQojRU_00000_00210.mp4", [0.11, 0, 0.78, 0.78]),
 "HSD": ("7Ifb0vFk4Is_00000_00626.mp4", [0.21, 0, 0.78, 0.78]),   # 하스스톤 공식 '와우! 하스속으로! 죽음의 폐광 이야기'
 "HSC": ("ZXRDmCoqVCA_00000_00132.mp4", [0, 0, 1, 1]),           # 하스스톤 공식 죽음의 폐광 시네마틱
 "SWC": ("o_m8Z4ohBPg_00000_00147.mp4", [0, 0, 1, 1]),           # 하스스톤 공식 스톰윈드 시네마틱
 "ST1": ("ffE-sBZZWjM_00000_00918.mp4", [0.17, 0, 0.66, 0.66]),  # 하스스톤 공식 '스톰윈드 이야기 1편' (위쪽만)
 "INT": ("2cfScxCX47A_00000_00128.mp4", [0, 0.125, 1, 0.75]),
 "H1": ("rN7-TNuQ6rM_00210_00340.mp4", [0.235, 0.03, 0.76, 0.94]),
 "O12": ("rN7-TNuQ6rM_81100_81820.mp4", [0.235, 0.03, 0.76, 0.94]),
 "O1B": ("rN7-TNuQ6rM_33809_34040.mp4", [0, 0, 1, 0.62]),
 "H11B": ("rN7-TNuQ6rM_30830_31209.mp4", [0, 0, 1, 0.6]),
}
DL = {"AZ1": "delogo=x=2:y=2:w=204:h=162,", "AZ2": "delogo=x=2:y=2:w=204:h=162,", "BM": "delogo=x=2:y=2:w=236:h=122,"}   # 원본 채널 로고 지우기
MAP = C + "map_azeroth_vanilla.jpg"
RECS = {}
L = {
 1: ("HSC", 64, 0, 0.0, None, None),
 2: ("HSD", 236, 1, 0.08, None, None),
 3: ("HSD", 80, 0, 0.0, "에드윈 밴클리프|데피아즈단의 두목", None),
 4: ("QUOTE:어리석은 것들!|우린 정의의 수호자란 말이다!", 0, 0, 0, None, None),
 5: ("HSC", 16, 1, 0.0, None, None),
 6: ("SWC", 6, 0, 0.0, None, None),
 7: ("WC", 2, 1, -0.05, "TITLE", None),
 8: ("O12", 128, 1, 0.0, None, None),
 9: ("AZ1", 108, 0, 0.0, None, None),
 10: ("img:vc_tcg", 0, 1, 0.0, "에드윈 밴클리프|석공 조합의 우두머리", None),
 11: ("img:baros", 0, 1, 0.0, "바로스 알렉스턴|석공", None),
 12: ("SWC", 79.5, 0, 0.0, None, None),
 13: ("AZ2", 496, 0, 0.0, None, None),
 14: ("AZ1", 109, 0, -0.05, None, None),
 15: ("AZ2", 494, 0, -0.08, None, None),
 16: ("AZ2", 498, 0, -0.16, "BIG:돌아온 대답은|조합 해산 명령", None),
 17: ("SWC", 12, 1, -0.06, None, None),
 18: ("img:tiffin", 0, 1, 0.0, "티핀 린|스톰윈드의 왕비", None),
 19: ("img:varian_tiffin", 0, 1, 0.0, None, None),
 20: ("AZ2", 1076, -1, -0.04, None, None),
 21: ("SPLIT:baros|vc_tcg", 0, 0, 0, None, None),
 22: ("SPLIT:baros|vc_tcg|R", 0, 0, 0, None, None),
 23: ("HSD", 62, 1, 0.0, "서부 몰락지대|스톰윈드 서쪽", None),
 24: ("HSD", 93, 1, 0.0, None, None),
 25: ("img:defias_pirate", 0, 1, 0.0, None, None),
 26: ("HSD", 100, 0, 0.0, None, None),
 27: ("HSD", 69.5, 0, 0.0, None, None),
 28: ("img:gryan", 0, 1, 0.0, "그라이언 스타우트맨틀|감시의 언덕 민병대", None),
 29: ("img:defias_tcg", 0, 1, -0.05, None, None),
 30: ("HSD", 120, 1, 0.0, None, None),
 31: ("PARCH:바다가 우리를|기다리고 있다", 0, 0, 0, None, None),
 32: ("HSD", 135.3, 0, 0.0, "죽음의 폐광|문브룩 아래 버려진 광산", None),
 33: ("HSD", 125, 1, 0.04, None, None),
 34: ("HSD", 216, 1, 0.08, None, None),
 35: ("AZ2", 1065, 0, 0.0, None, None),
 36: ("HSD", 237, 1, 0.02, None, None),
 37: ("QUOTE:우린 정의의 수호자란 말이다", 0, 0, 0, None, None),
 38: ("PARCH:부치지 않은 편지|— 바로스에게 —", 0, 0, 0, None, None),
 39: ("SPLIT:baros|vc_tcg|R", 0, 0, 0, None, None),
 40: ("SWC", 49, 0, -0.22, None, None),
 41: ("img:prestor_tcg", 0, 1, 0.0, "카트라나 프레스톨|왕실 고문", None),
 42: ("img:prestor_hs2", 0, 1, -0.08, "BIG:귀족에게도, 석공에게도|속삭였다", None),
 43: ("img:tiffin", 0, -1, 0.0, "GRAY", None),
 44: ("img:varian_kidnap", 0, 1, 0.0, None, None),
 45: ("img:prestor_anduin", 0, 1, 0.0, None, None),
 46: ("QUOTE:정의의 수호자", 0, 0, 0, None, None),
 47: ("img:prestor_hs", 0, -1, -0.10, None, None),
 48: ("SWC", 80, 0, 0.0, None, None),
}
CHARS = {}
TITLE_N, TITLE_TOP, TITLE_MAIN = 7, "와우 연대기 1", "정의의 수호자"
LEAD = {1: 0.6, 4: 0.4, 7: 0.3, 8: 0.6, 14: 0.6, 23: 0.6, 30: 0.6, 36: 0.8, 40: 0.8}
PAD = {4: 1.2, 6: 0.8, 7: 2.6, 22: 0.8, 29: 0.8, 31: 1.2, 35: 0.8, 37: 1.2, 39: 1.0, 43: 0.8, 46: 1.2, 47: 1.0, 48: 2.0}
MUSIC = []
SILENT = set()
CHAP = {8: "1막  돌을 쌓는 사람", 14: "2막  배신", 23: "3막  붉은 두건", 30: "4막  바다", 36: "다시, 마지막 갑판", 40: "에필로그  각본을 쓴 사람"}

def dur(f): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))
def run(a):
    r = subprocess.run(a, capture_output=True, text=True)
    if r.returncode: raise RuntimeError(r.stderr[-1500:])
def esc(t): return t.replace("\\", "\\\\").replace(":", "\\:").replace("'", "’").replace(",", "\\,").replace("%", "\\%")
def rec_file(key):
    if not REC or key not in RECS: return None
    for f in sorted(os.listdir(REC)):
        if f.startswith(RECS[key]) and f.lower().endswith((".mov", ".mp4")): return os.path.join(REC, f)
    return None

lines = json.load(open(f"{JOB}/lines.json"))
voices = [f"{JOB}/voice/voice_{i:02d}.wav" for i in range(1, len(lines) + 1)]
GRADE = "eq=contrast=1.06:brightness={br}:saturation=0.95:gamma=1.12,colorbalance=bs=0.03:bh=-0.02,vignette=PI/6,noise=alls=3:allf=t"

def has_black(path, ss, d):
    import numpy as _np
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), "-i", path, "-t", f"{d:.2f}", "-vf", "fps=2,scale=64:36,format=gray",
                        "-f", "rawvideo", "-"], capture_output=True)
    a = _np.frombuffer(r.stdout, _np.uint8)
    if a.size == 0: return True
    fr = a[: a.size // 2304 * 2304].reshape(-1, 2304).mean(1)
    return fr.min() < 14

def freeze(path, ss, out):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(ss), "-i", path, "-frames:v", "1", out], check=True)
    return out

from PIL import Image as PI, ImageDraw as PD, ImageFont as PF, ImageFilter as PFl
def card(src, out):
    kind, body = src.split(":", 1)
    if kind == "QUOTE":
        im = PI.new("RGB", (W, H), (8, 6, 5)); col = (232, 199, 122); size = 74
    else:   # 양피지
        import numpy as _np
        a = _np.random.default_rng(7).normal(0, 9, (H // 4, W // 4)).repeat(4, 0).repeat(4, 1)
        yy, xx = _np.mgrid[0:H, 0:W]; v = 1 - (((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2)
        base = _np.stack([196 + a, 168 + a, 120 + a], -1) * _np.clip(v, 0.25, 1)[..., None]
        im = PI.fromarray(_np.clip(base, 0, 255).astype("uint8")).filter(PFl.GaussianBlur(1.5)); col = (58, 34, 18); size = 70
    d = PD.Draw(im); f = PF.truetype(SERIF, size); parts = body.split("|")
    hs = [d.textbbox((0, 0), t, font=f)[3] for t in parts]; tot = sum(hs) + 36 * (len(parts) - 1); y = (H - tot) / 2
    for t, h in zip(parts, hs):
        w = d.textlength(t, font=f); d.text(((W - w) / 2, y), t, font=f, fill=col); y += h + 36
    im.save(out); return out
def split(src, out):
    a, b, dim = (src[6:].split("|") + ["", ""])[:3]
    bg = PI.new("RGB", (W, H), (10, 8, 7))
    for i, nm in enumerate((a, b)):
        im = PI.open(C + nm + ".jpg").convert("RGB"); im.thumbnail((W // 2 - 160, H - 140))
        if dim == "LR"[i]: im = PI.eval(im, lambda v: int(v * 0.35))
        bg.paste(im, (W // 4 + i * W // 2 - im.width // 2, (H - im.height) // 2))
    bg.save(out); return out

def anim(png, d, out, zd, vf):
    """멈춘 그림을 천천히 확대(또는 축소) — cv2로 프레임을 만들어 바로 인코딩 (빠르고 흔들림 없음)"""
    import cv2 as _cv, numpy as _np
    im = _cv.cvtColor(_cv.imread(png), _cv.COLOR_BGR2RGB); im = _cv.resize(im, (W, PH), interpolation=_cv.INTER_AREA)
    nf = int(round(d * 30)); p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{PH}",
        "-r", "30", "-i", "-", "-vf", f"setsar=1,format=yuv420p,{vf}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", out], stdin=subprocess.PIPE)
    for k in range(nf):
        t = k / max(1, nf - 1); sc = 1 + 0.07 * (t if zd >= 0 else 1 - t)
        M = _np.float32([[sc, 0, W / 2 * (1 - sc)], [0, sc, PH / 2 * (1 - sc)]])
        p.stdin.write(_cv.warpAffine(im, M, (W, PH), flags=_cv.INTER_LINEAR, borderMode=_cv.BORDER_REFLECT).tobytes())
    p.stdin.close(); p.wait()
    if p.returncode: raise RuntimeError("anim 실패 " + out)

def shot(n, d, out):
    src, ss, zd, br, ov, rk = L[n]
    br = br + 0.07
    rf = rec_file(rk) if rk else None
    z = f"(1.0+0.07*t/{d:.2f})" if zd >= 0 else f"(1.07-0.07*t/{d:.2f})"
    zoom = (f"scale={W*2}:{PH*2},scale=w='trunc({W*2}*{z}/2)*2':h='trunc({PH*2}*{z}/2)*2':eval=frame,"
            f"crop={W*2}:{PH*2},scale={W}:{PH}:flags=lanczos")   # 2배로 키운 뒤 확대 → 흔들림 줄임
    still = "null"   # 영상 소스는 확대 안 함 (영상 자체 움직임만)
    tail = f"{GRADE.format(br=br)},fade=t=in:st=0:d=0.5,fade=t=out:st={d-0.45:.2f}:d=0.45"
    if ov == "GRAY": tail = "hue=s=0," + tail
    if src == "CANDLE" and not rf:
        run(["ffmpeg", "-y", "-f", "lavfi", "-i", f"color=c=black:s={W}x{PH}:d={d:.2f}:r=30", "-filter_complex",
             f"[0]format=rgba,geq=r='58':g='26':b='8':a='255*exp(-((X-{W/2})*(X-{W/2})+(Y-{PH*0.55})*(Y-{PH*0.55}))/90000)*(0.7+0.3*sin(T*9))'[c];"
             f"color=c=black:s={W}x{PH}:d={d:.2f}:r=30[b];[b][c]overlay,format=yuv420p,noise=alls=9:allf=t,fade=t=in:st=0:d=0.5,fade=t=out:st={d-0.45:.2f}:d=0.45",
             "-t", f"{d:.2f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", out]); return
    if src.startswith(("QUOTE:", "PARCH:")):
        p = card(src, f"{TMP}/card{n:02d}.png"); anim(p, d, out, zd, f"fade=t=in:st=0:d=0.5,fade=t=out:st={d-0.45:.2f}:d=0.45"); return
    if src.startswith("SPLIT:"):
        p = split(src, f"{TMP}/split{n:02d}.png"); anim(p, d, out, zd, tail); return
    if src.startswith("img:"): src = "art_" + src[4:]
    if src.startswith("art_") and not rf:
        from PIL import Image as _I
        nm = src[4:] if os.path.exists(C + src[4:] + ".jpg") else src
        path = C + nm + (".png" if os.path.exists(C + nm + ".png") else ".jpg")
        iw, ih = _I.open(path).size
        r = min(W / iw, H * 0.94 / ih); fw, fh = int(iw * r) // 2 * 2, int(ih * r) // 2 * 2
        if fw > W * 0.8:
            r = max(W / iw, H / ih); fw, fh = int(iw * r) // 2 * 2 + 2, int(ih * r) // 2 * 2 + 2
        im = _I.open(path).convert("RGB"); bg = im.resize((W, H)) if False else im.copy()
        from PIL import ImageFilter as _F, ImageEnhance as _E
        r2 = max(W / iw, H / ih); bg = im.resize((int(iw * r2) + 2, int(ih * r2) + 2)); bx, by = (bg.width - W) // 2, (bg.height - H) // 2
        bg = bg.crop((bx, by, bx + W, by + H)).filter(_F.GaussianBlur(28)); bg = _E.Brightness(bg).enhance(0.62)
        bg.paste(im.resize((fw, fh), _I.LANCZOS), ((W - fw) // 2, (H - fh) // 2)); bp = f"{TMP}/art{n:02d}.png"; bg.save(bp)
        anim(bp, d, out, zd, tail); return
    if src in ("MAP", "MAPROUTE") and not rf:
        cx, cy = (0.47, 0.76) if src == "MAPROUTE" else ss
        extra = ""
        if src == "MAPROUTE":  # 스톰윈드 → 로데론 점선 화살표 (지도 위 상대 좌표)
            extra = (f",drawbox=x='iw*0.455':y='ih*0.29+(ih*0.47)*(1-min(1,t/{d*0.7:.2f}))':w=8:h='ih*0.47*min(1,t/{d*0.7:.2f})':c=0xd9b25f@0.9:t=fill")
        run(["ffmpeg", "-y", "-loop", "1", "-i", MAP, "-t", f"{d:.2f}", "-vf",
             f"scale={W*1.6:.0f}:-2,crop={W}:{PH}:'max(0,min(iw-{W},iw*{cx}-{W/2}))':'max(0,min(ih-{PH},ih*{cy}-{PH/2}))'{extra},"
             f"fps=30,{zoom},setsar=1,{tail}" if src == "MAP" else
             f"scale={W}:-2{extra},crop={W}:{PH}:0:'(ih-{PH})/2',fps=30,setsar=1,{tail}",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", out]); return
    if rf:
        run(["ffmpeg", "-y", "-ss", "1", "-i", rf, "-t", f"{d:.2f}", "-vf",
             f"scale={W}:{PH}:force_original_aspect_ratio=increase,crop={W}:{PH},fps=30,setsar=1,{tail}",
             "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", out]); return
    f, (x, y, w, h) = S[src]
    inp = ["-ss", str(ss), "-i", C + f]
    if (zd == 0 or has_black(C + f, ss, d)) and n not in CHARS:   # 멈춘 화면: 잘라서 cv2로 천천히 확대
        fz = freeze(C + f, ss, f"{TMP}/fz{n:02d}.png"); fc = f"{TMP}/fzc{n:02d}.png"
        run(["ffmpeg", "-y", "-v", "error", "-i", fz, "-vf", f"{DL.get(src, '')}crop=iw*{w}:ih*{h}:iw*{x}:ih*{y},scale={W}:{PH}:force_original_aspect_ratio=increase,crop={W}:{PH}", fc])
        anim(fc, d, out, zd, tail); return
    if n in CHARS:
        from PIL import Image as _I
        ins, fl, last = [], [f"[0]{DL.get(src, '')}crop=iw*{w}:ih*{h}:iw*{x}:ih*{y},scale={W}:{PH}:force_original_aspect_ratio=increase,crop={W}:{PH},fps=30,setsar=1,"
                              f"eq=brightness=-0.10:saturation=0.85,gblur=sigma=3,format=rgba[bg0]"], "bg0"
        for k, (nm, side, hr) in enumerate(CHARS[n], 1):
            p = f"{TMP}/cut_{nm}.png"
            if not os.path.exists(p):
                import numpy as _np, cv2 as _cv
                im = _I.open(f"{JOB}/cutout/out/{nm}.png").convert("RGBA"); a = _np.array(im)
                n_, lab, st_, _c = _cv.connectedComponentsWithStats((a[:, :, 3] > 24).astype(_np.uint8), 8)
                if n_ > 2:   # 떨어진 작은 조각 제거
                    big = st_[1:, 4].max(); keep = [i for i in range(1, n_) if st_[i, 4] >= big * 0.08]
                    a[~_np.isin(lab, keep), 3] = 0
                im = _I.fromarray(a); im = im.crop(im.getbbox()); im.save(p)
            iw, ih = _I.open(p).size; ch = int(H * hr) // 2 * 2; cw = int(iw * ch / ih) // 2 * 2
            cx = {"L": 0.25, "R": 0.75, "C": 0.5}[side]; px = int(W * cx - cw / 2); py = H - ch + int(H * 0.04)
            ins += ["-loop", "1", "-framerate", "30", "-i", p]
            fl.append(f"[{k}]scale={cw}:{ch},format=rgba,fade=t=in:st=0.15:d=0.6:alpha=1[c{k}]")
            fl.append(f"[{last}][c{k}]overlay={px}:{py}:shortest=1[o{k}]"); last = f"o{k}"
        fl.append(f"[{last}]format=yuv420p,{tail}")
        run(["ffmpeg", "-y"] + inp + ins + ["-t", f"{d:.2f}", "-filter_complex", ";".join(fl),
             "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", out]); return
    run(["ffmpeg", "-y"] + inp + ["-t", f"{d:.2f}", "-vf",
         f"{DL.get(src, '')}crop=iw*{w}:ih*{h}:iw*{x}:ih*{y},scale={W}:{PH}:force_original_aspect_ratio=increase,crop={W}:{PH},fps=30,"
         + (f"{zoom}," if inp[0] == "-loop" else "") + f"setsar=1,{tail}",
         "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", out])

# 1) 시간표
T, segs = 0.0, []
DROP = set()
for i, ln in enumerate(lines, 1):
    if i in DROP: continue
    lead = LEAD.get(i, 0.15); pad = PAD.get(i, 0.45 if ln["who"] == "해설" else 0.35)
    d = lead + dur(voices[i - 1]) + pad
    segs.append({"n": i, "t": T, "d": d, "vt": T + lead, "who": ln["who"], "text": ln["text"]}); T += d
TOTAL = T
# 2) 장면
import hashlib
for s in segs:
    p = f"{TMP}/s{s['n']:02d}.mp4"; key = hashlib.md5(repr((S.get(L[s['n']][0]), DL.get(L[s['n']][0]), L[s['n']], round(s['d'], 3), rec_file(L[s['n']][5]) if L[s['n']][5] else None, GRADE)).encode()).hexdigest()
    if not (os.path.exists(p) and os.path.exists(p + ".key") and open(p + ".key").read() == key):
        shot(s["n"], s["d"], p); open(p + ".key", "w").write(key)
    s["file"] = p
open(f"{TMP}/l.txt", "w").write("".join(f"file '{s['file']}'\n" for s in segs))
# 3) 레터박스 + 자막 + 이름 + 장 제목
dr = ["null"]
for s in segs:
    a, b = s["vt"], s["t"] + s["d"] - 0.3
    gold = s["who"] != "해설"
    txt = s["text"]
    # 자막 줄바꿈 (32자 넘으면 둘로)
    parts = [txt]
    if len(txt) > 32:
        mid = len(txt) // 2; k = txt.rfind(" ", 0, mid + 6)
        parts = [txt[:k], txt[k + 1:]] if k > 0 else [txt]
    for j, p in enumerate(parts):
        y = H - 115 + (j - (len(parts) - 1)) * 58
        dr.append(f"drawtext=fontfile={SERIF}:text='{esc(p)}':fontsize=44:fontcolor={'0xf0d38a' if gold else 'white'}:x=(w-tw)/2:y={y}:"
                  f"box=1:boxcolor=black@0.45:boxborderw=12:enable='between(t,{a:.2f},{b:.2f})'")
    ov = L[s["n"]][4]
    if ov and ov not in ("TITLE", "GRAY"):
        st, en = s["t"] + 0.5, s["t"] + s["d"] - 0.5
        al = f"alpha='min(1,(t-{st:.2f})/0.6)*min(1,({en:.2f}-t)/0.5)'"
        if ov.startswith("BIG:"):
            l1, l2 = ov[4:].split("|")
            dr.append(f"drawtext=fontfile={SERIF}:text='{esc(l1)}':fontsize=64:fontcolor=white:x=(w-tw)/2:y=h/2-90:shadowcolor=black:shadowx=3:shadowy=3:{al}:enable='between(t,{st:.2f},{en:.2f})'")
            dr.append(f"drawtext=fontfile={SERIF}:text='{esc(l2)}':fontsize=96:fontcolor=0xe8c77a:x=(w-tw)/2:y=h/2-10:shadowcolor=black:shadowx=3:shadowy=3:{al}:enable='between(t,{st:.2f},{en:.2f})'")
        else:
            nm, role = (ov.split("|") + [""])[:2]
            rt = any(c[1] == "L" for c in CHARS.get(s["n"], [])) and not any(c[1] == "R" for c in CHARS.get(s["n"], []))
            bx = W - 116 if rt else 110; tx = f"w-tw-146" if rt else "140"; rx = f"w-tw-148" if rt else "142"
            dr.append(f"drawbox=x={bx}:y={H-340}:w=6:h=110:c=0xe8c77a@0.9:t=fill:enable='between(t,{st:.2f},{en:.2f})'")
            dr.append(f"drawtext=fontfile={SERIF}:text='{esc(nm)}':fontsize=62:fontcolor=white:x={tx}:y={H-346}:shadowcolor=black:shadowx=3:shadowy=3:{al}:enable='between(t,{st:.2f},{en:.2f})'")
            if role:
                dr.append(f"drawtext=fontfile={SERIF}:text='{esc(role)}':fontsize=32:fontcolor=0xe8c77a:x={rx}:y={H-268}:shadowcolor=black:shadowx=2:shadowy=2:{al}:enable='between(t,{st:.2f},{en:.2f})'")
    if s["n"] in CHAP and CHAP[s["n"]]:
        st = s["t"] + 0.3; en = st + 3.2
        al = f"alpha='min(1,(t-{st:.2f})/0.7)*min(1,({en:.2f}-t)/0.7)'"
        dr.append(f"drawtext=fontfile={SERIF}:text='{esc(CHAP[s['n']])}':fontsize=46:fontcolor=0xe8c77a:x=w-tw-100:y=60:shadowcolor=black:shadowx=2:shadowy=2:{al}:enable='between(t,{st:.2f},{en:.2f})'")
st7 = next(x for x in segs if x["n"] == TITLE_N); t4 = st7["vt"]; t5 = st7["t"] + st7["d"]
dr.append(f"drawtext=fontfile={SERIF}:text='{TITLE_TOP}':fontsize=40:fontcolor=0xd9b25f:x=(w-tw)/2:y=h/2-130:alpha='min(1,max(0,(t-{t4:.2f})/0.8))':enable='between(t,{t4:.2f},{t5:.2f})'")
dr.append(f"drawtext=fontfile={SERIF}:text='{TITLE_MAIN}':fontsize=120:fontcolor=white:x=(w-tw)/2:y=h/2-70:shadowcolor=black:shadowx=3:shadowy=3:alpha='min(1,max(0,(t-{t4+0.3:.2f})/1.0))':enable='between(t,{t4+0.3:.2f},{t5:.2f})'")
dr.append(f"drawtext=fontfile={SERIF}:text='영상·그림\\: Blizzard Entertainment (월드 오브 워크래프트·하스스톤 공식 영상) · 워크래프트 1 플레이 영상\\: Old Nerd Playing Old PC Games (CC BY)':fontsize=22:fontcolor=white@0.6:x=40:y=36")
vid = f"{TMP}/v.mp4"
open(f"{TMP}/vf.txt", "w").write(",".join(dr))
run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", f"{TMP}/l.txt", "-filter_complex_script", f"{TMP}/vf.txt",
     "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-maxrate", "16M", "-bufsize", "32M", "-pix_fmt", "yuv420p", vid])
# 4) 오디오
ins, flt = [], []
k = 1
for s in segs:
    v = 1.35 if s["who"] == "가로나" else 1.0
    ins += ["-i", voices[s["n"] - 1]]
    flt.append(f"[{k}:a]aresample=48000,volume={v},adelay={int(s['vt']*1000)}:all=1[v{k}]"); k += 1
nv = k - 1
ins += ["-i", MUS + "lightless_dawn.mp3"]   # 한 곡으로 끝까지
flt.append(f"[{k}:a]aresample=48000,atrim=0:{TOTAL:.2f},volume=0.28,afade=t=in:d=2,afade=t=out:st={TOTAL-4:.2f}:d=4[m0]")
allin = "".join(f"[v{i}]" for i in range(1, nv + 1)) + "[m0]"
cnt = nv + 1
flt.append(f"{allin}amix=inputs={cnt}:normalize=0,alimiter=limit=0.95[a]")
open(f"{TMP}/af.txt", "w").write(";".join(flt))
out = sys.argv[1]
run(["ffmpeg", "-y", "-i", vid] + ins + ["-filter_complex_script", f"{TMP}/af.txt", "-map", "0:v", "-map", "[a]",
     "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{TOTAL:.2f}", out])
json.dump([{k2: s[k2] for k2 in ("n", "t", "d", "vt", "who", "text")} for s in segs], open(f"{JOB}/timeline.json", "w"), ensure_ascii=False, indent=1)
print("완성", out, f"{TOTAL/60:.1f}분")
