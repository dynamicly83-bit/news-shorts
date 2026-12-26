"""와우 연대기 2편 시네마틱 렌더러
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
TMP = "/tmp/chronf2"; os.makedirs(TMP, exist_ok=True)
REC = sys.argv[2] if len(sys.argv) > 2 else None

S = {  # 별명: (파일, 유효 화면 비율 crop[x,y,w,h])
 "ETH": ("EtuhVofQyfU.mp4", [0.15, 0.14, 0.70, 0.70]),            # 와우 공식 '옛 힐스브래드 구릉지 던전 가이드' (로고·자막 잘라냄)
 "DUR": ("I0pJtQ5wbz4.mp4", [0.1, 0.12, 0.8, 0.8]),                        # 와우 공식 '전쟁의 군주 3부 – 듀로탄'
 "GROM": ("ezdTpUIKyG0.mp4", [0.1, 0.12, 0.8, 0.8]),                       # 와우 공식 '전쟁의 군주 2부 – 그롬마쉬'
 "W3I": ("c2vm-QjK2xQ_00000_00300.mp4", [0, 0, 1, 1]),            # 워크래프트 3 오프닝 시네마틱
 "WOW": ("vlVSJ0AvZe0_00000_00257.mp4", [0, 0.0944, 1, 0.811]),   # 와우 오리지널 시네마틱
}
DL = {}
RECS = {}
Q1 = "QUOTE:대족장님께서 이런 하찮은 물건에|왜 그리 집착하시는지"
L = {
 1: ("ETH", 21, 0, 0.0, "타렌 밀농장|힐스브래드 구릉지", None),
 2: ("PENDANT:", 0, 1, 0, None, None),
 3: (Q1, 0, 1, 0, None, None),
 4: ("img:t2_thrall_forever", 0, 1, -0.12, None, None),
 5: ("DUR", 45, 1, 0.0, None, None),
 6: ("DUR", 60, 0, -0.04, "TITLE", None),
 7: ("DUR", 128, 1, 0.0, "듀로탄|서리늑대 부족 족장", None),
 8: ("img:guldan", 0, 1, -0.04, "굴단", None),
 9: ("img:t2_blackmoore_hs", 0, 1, 0.0, "블랙무어|오크 수용소 책임자", None),
 10: ("DUR", 150, 0, 0.0, "BIG:인간의 말로 ‘노예’|스랄", None),
 11: ("img:t2_durnholde", 0, 1, 0.0, "던홀드 요새", None),
 12: ("img:t2_durnholde_arena", 0, 1, 0.0, None, None),
 13: ("img:t2_taretha_hs", 0, 1, 0.0, "타레사", None),
 14: ("PARCH:책 사이에 숨긴|편지", 0, 1, 0, None, None),
 15: ("SPLIT:t2_thrall_forever|t2_taretha_hs", 0, 1, 0, None, None),
 16: ("ETH", 33, 1, 0.0, None, None),
 17: ("img:t2_taretha_diversion", 0, 1, 0.0, None, None),
 18: ("img:t2_grom_tcg", 0, 1, 0.0, "그롬 헬스크림|전쟁노래 부족 족장", None),
 19: ("GROM", 52, 0, 0.0, None, None),
 20: ("DUR", 215, 1, 0.0, "서리늑대 부족", None),
 21: ("img:t2_doomhammer_hs", 0, 1, 0.0, "오그림 둠해머|전설의 대족장", None),
 22: ("img:t2_orc_prisoners", 0, 1, 0.0, None, None),
 23: ("img:t2_doomhammer_tcg", 0, -1, -0.04, "GRAY", None),
 24: ("img:t2_thrall_honors_doomhammer", 0, 1, 0.0, None, None),
 25: ("img:t2_hammerfall", 0, 1, 0.0, "BIG:아라시 고원의 호드 마을|해머폴", None),
 26: ("ETH", 121, 1, 0.0, None, None),
 27: ("ETH", 207, 0, 0.0, None, None),
 28: ("img:t2_taretha_hs", 0, -1, -0.06, "GRAY", None),
 29: ("CANDLE", 0, 0, 0, None, None),
 30: ("img:t2_durnholde_destroyed", 0, 1, 0.0, None, None),
 31: ("W3I", 150, 0, 0.08, None, None),
 32: ("WOW", 15, 1, 0.0, None, None),
 33: ("img:t2_orgrimmar2", 0, 1, 0.0, "듀로타 · 오그리마|칼림도어", None),
 34: ("SPLIT:t2_durotan_full|t2_doomhammer_hs", 0, 1, 0, None, None),
 35: ("ETH", 19, 0, 0.0, None, None),
 36: ("img:t2_blackmoore_hs", 0, -1, -0.14, None, None),
 37: (Q1, 0, -1, 0, None, None),
 38: ("PENDANT:타레사의 목걸이", 0, 1, 0, None, None),
 39: ("img:t2_taretha_memory_hs", 0, 1, 0.0, None, None),
 40: ("img:t2_thrall_throne", 0, 1, 0.0, None, None),
 41: ("QUOTE:그대를 보면,|나의 젊은 시절이 생각나는군", 0, 1, 0, None, None),
 42: ("SPLIT:t2_thrall_forever|t2_taretha_hs", 0, -1, 0, None, None),
 43: ("CANDLE", 0, 0, 0, None, None),
 44: ("img:t2_orgrimmar_tcg", 0, 1, 0.0, None, None),
}
CHARS = {}
TITLE_N, TITLE_TOP, TITLE_MAIN = 6, "와우 연대기 2", "노예에서 대족장으로"
LEAD = {1: 0.6, 3: 0.4, 6: 0.3, 7: 0.6, 11: 0.6, 16: 0.6, 22: 0.6, 26: 0.6, 31: 0.6, 35: 0.8, 40: 0.8}
PAD = {3: 1.2, 4: 0.8, 6: 2.6, 10: 1.0, 15: 0.8, 21: 0.8, 25: 0.8, 28: 0.8, 29: 1.2, 34: 0.8, 37: 1.0, 38: 1.2, 39: 1.0, 41: 1.2, 42: 1.0, 44: 2.0}
MUSIC = []
SILENT = set()
CHAP = {7: "1막  눈 속의 아기", 11: "2막  던홀드의 검투사", 16: "3막  탈출", 22: "4막  수용소의 불길", 26: "5막  던홀드", 31: "6막  서쪽 바다 건너", 35: "다시, 타렌 밀농장", 40: "에필로그"}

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
def pendant(cap, out):
    """은빛 목줄 + 초승달 펜던트 (2배로 그린 뒤 줄여 매끈하게)"""
    import numpy as _np
    S2 = 2; w2, h2 = W*S2, H*S2
    yy, xx = _np.mgrid[0:H, 0:W]; r = _np.sqrt(((xx-W/2)/(W*0.6))**2 + ((yy-H*0.46)/(W*0.6))**2)
    v = _np.clip(1-r, 0, 1); base = _np.stack([5+22*v, 5+17*v, 5+14*v], -1).astype("uint8")
    bg = PI.fromarray(base).resize((w2, h2))
    lay = PI.new("RGBA", (w2, h2), (0, 0, 0, 0)); d = PD.Draw(lay)
    cx, cy = w2/2, (H*0.40 if cap else H*0.58)*S2
    for k in range(-15, 16):
        t = k/15; x = cx - 40*S2 + t*250*S2; y = cy - 96*S2 - 330*S2*t*t
        d.ellipse([x-9*S2, y-9*S2, x+9*S2, y+9*S2], outline=(184, 189, 199, 255), width=5*S2)
    R = 120*S2; mk = PI.new("L", (w2, h2), 0); md = PD.Draw(mk)
    md.ellipse([cx-R, cy+40*S2-R, cx+R, cy+40*S2+R], fill=255)
    R2 = 104*S2; ox, oy = cx+48*S2, cy+10*S2; md.ellipse([ox-R2, oy-R2, ox+R2, oy+R2], fill=0)
    gy = _np.linspace(0, 1, h2)[:, None]*_np.ones((1, w2)); gx = _np.linspace(0, 1, w2)[None, :]
    sh = (0.62 + 0.33*_np.abs(_np.sin((gx*3+gy*2)*3.1)))*255
    metal = PI.fromarray(_np.stack([sh, sh*1.01, sh*1.05, _np.zeros_like(sh)+255], -1).clip(0, 255).astype("uint8"), "RGBA")
    lay.paste(metal, (0, 0), mk)
    d.ellipse([cx-40*S2-14*S2, cy-78*S2-14*S2, cx-40*S2+14*S2, cy-78*S2+14*S2], outline=(204, 207, 217, 255), width=6*S2)
    bg = bg.convert("RGBA"); bg.alpha_composite(lay); im = bg.convert("RGB").resize((W, H), PI.LANCZOS)
    if cap:
        dd = PD.Draw(im); f = PF.truetype(SERIF, 78); w = dd.textlength(cap, font=f); dd.text(((W-w)/2, H*0.64), cap, font=f, fill=(232, 199, 122))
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
    if src.startswith("PENDANT:"):
        p = pendant(src[8:], f"{TMP}/pend{n:02d}.png"); anim(p, d, out, zd, f"fade=t=in:st=0:d=0.5,fade=t=out:st={d-0.45:.2f}:d=0.45"); return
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
    if (zd <= 0 or has_black(C + f, ss, d)) and n not in CHARS:   # 멈춘 화면: 잘라서 cv2로 천천히 확대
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
ins += ["-i", MUS + "long_note_four.mp3"]   # 한 곡으로 끝까지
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
