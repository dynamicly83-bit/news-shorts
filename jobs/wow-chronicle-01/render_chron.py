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
TMP = "/tmp/chron1"; os.makedirs(TMP, exist_ok=True)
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
 "INT": ("2cfScxCX47A_00000_00128.mp4", [0, 0.125, 1, 0.75]),
 "H1": ("rN7-TNuQ6rM_00210_00340.mp4", [0.235, 0.03, 0.76, 0.94]),
 "O12": ("rN7-TNuQ6rM_81100_81820.mp4", [0.235, 0.03, 0.76, 0.94]),
 "O1B": ("rN7-TNuQ6rM_33809_34040.mp4", [0, 0, 1, 0.62]),
 "H11B": ("rN7-TNuQ6rM_30830_31209.mp4", [0, 0, 1, 0.6]),
}
MAP = C + "map_azeroth_vanilla.jpg"
# 녹화 장면 (있으면 이걸로 교체): 키 → 파일 이름 앞부분
RECS = {"KARA": "카라잔", "MORASS": "검은늪", "KEEP": "A3", "STREET": "A1"}

# 줄 번호 → (소스, 시작초, 확대방향, 밝기, 이름/큰글자, 녹화대체키)
#  소스 "CANDLE" = 촛불만 있는 어둠, "MAP" = 실제 게임 지도
L = {
 1: ("INT", 55, 1, 0.0, None, None),
 2: ("O12", 32, 1, 0.0, None, None),
 3: ("INT", 37, 1, -0.02, None, None),
 4: ("WC", 2, 1, -0.05, "TITLE", None),
 5: ("INT", 4, 1, 0.0, None, None),
 6: ("WOW", 9, 1, 0.0, "레인 린 · 메디브", None),
 7: ("H1", 12, 1, 0.0, None, None),
 8: ("W3R", 30, 1, 0.0, "레인 린|스톰윈드의 왕", None),
 9: ("W3I", 60, 1, -0.05, None, None),
 10: ("O1B", 1, 0, 0.0, "호드|드레노어에서 온 오크 군대", None),
 11: ("art_bloodcurse", 0, 1, 0.0, None, None),
 12: ("art_darkportal", 0, -1, 0.0, "어둠의 문|슬픔의 늪, 검은 늪", "MORASS"),
 13: ("O12", 104, 1, 0.0, None, None),
 14: ("INT", 9, 1, 0.0, None, None),
 15: ("W3I", 24, 1, 0.0, "카라잔|수호자 메디브의 탑", "KARA"),
 16: ("W3I", 24, 1, 0.0, None, None),
 17: ("art_khadgar", 0, -1, 0.0, "카드가|메디브의 견습 마법사", None),
 18: ("W3I", 62, 1, -0.02, "BIG:문을 연 사람은|수호자였다", None),
 19: ("art_sargeras", 0, 1, 0.0, "사르게라스|불타는 군단의 우두머리", None),
 20: ("W3I", 100, 1, 0.0, None, None),
 21: ("H11B", 170, 1, 0.0, "안두인 로서|스톰윈드의 기사", None),
 22: ("W3I", 76, 1, -0.02, "메디브|수호자", None),
 23: ("W3R", 15, 1, 0.0, None, None),
 24: ("W3R", 93, -1, -0.06, None, None),
 25: ("W3I", 36, 1, 0.0, "가로나|인간도 오크도 아닌 첩자", None),
 26: ("W3I", 38, 1, 0.0, None, None),
 27: ("W3I", 36, 1, 0.0, None, None),
 28: ("CUL", 40, 1, 0.0, None, None),
 29: ("W3R", 30, 1, -0.02, None, None),
 30: ("WOD", 40, 1, 0.0, "굴단|오크 흑마법사", None),
 31: ("WOD", 160, 1, 0.0, "오그림 둠해머|호드의 새 대족장", None),
 32: ("O12", 72, 1, 0.0, None, None),
 33: ("CANDLE", 0, 0, 0, None, "KEEP"),
 34: ("CANDLE", 0, 0, 0, None, None),
 35: ("art_llane_assassination", 0, 1, 0.0, "GRAY", None),
 36: ("O12", 128, 1, 0.0, None, None),
 37: ("O12", 176, 1, 0.0, None, None),
 38: ("INT", 30, 1, -0.02, None, None),
 39: ("art_refugees", 0, 1, 0.0, None, None),
 40: ("art_varian_young", 0, 1, 0.0, "바리안 린|레인의 아들", None),
 41: ("LEG", 30, 1, 0.0, "바리안 린|훗날 스톰윈드의 왕", None),
 42: ("WOW", 18, 1, 0.0, None, "STREET"),
 43: ("W3R", 48, -1, 0.0, None, "STREET"),
 44: ("CANDLE", 0, 0, 0, None, None),
 45: ("W3R", 27, 1, -0.04, None, None),
 46: ("W3I", 72, 1, -0.05, None, None),
 47: ("W3I", 24, -1, 0.0, None, None),
 48: ("W3I", 24.5, -1, 0.0, None, None),
}
CHARS = {   # 줄 번호 → [(누끼 이름, 위치 L/R/C, 화면 높이 비율)]
 6: [("npc_llane1", "L", 0.86), ("npc_medivh1", "R", 0.86)],
 8: [("npc_llane2", "R", 0.9)],
 16: [("npc_medivh1", "R", 0.9)],
 18: [("npc_medivh1", "L", 0.9)],
 22: [("npc_medivh1", "R", 0.92)],
 25: [("npc_garona3", "R", 0.9)],
 26: [("npc_garona4", "L", 0.88)],
 28: [("npc_llane1", "R", 0.88)],
 29: [("npc_llane2", "L", 0.9)],
 30: [("npc_guldan1", "R", 0.92)],
 31: [("npc_doomhammer1", "R", 0.9)],
 45: [("npc_garona3", "R", 0.88)],
}
LEAD = {1: 0.6, 5: 0.5, 10: 0.5, 15: 0.6, 25: 0.6, 34: 1.4, 36: 0.6, 42: 0.6, 44: 0.8}
PAD = {3: 2.2, 4: 3.2, 9: 1.0, 14: 0.8, 18: 1.0, 24: 1.2, 34: 1.2, 35: 1.8, 41: 1.0, 46: 1.2, 48: 2.0}
# 장 시작 줄 → 음악 (트랙, 볼륨)
MUSIC = [(1, "lightless_dawn", 0.30), (4, "impact_prelude", 0.40), (5, "dreamer", 0.26), (10, "five_armies", 0.30),
         (15, "interloper", 0.30), (25, "dark_fog", 0.30), (35, "volatile_reaction", 0.30), (36, "crossing_the_chasm", 0.30),
         (42, "sad_trio", 0.28), (47, "impact_prelude", 0.34)]
SILENT = {(3, 4), (33, 35)}   # 이 줄 사이 음악 끊고 심장박동
CHAP = {1: None, 5: "1  세 친구", 10: "2  다른 세계에서 온 손님", 15: "3  첫 번째 배신", 25: "4  두 번째 배신", 36: "5  불타는 스톰윈드", 42: "6  끝나지 않은 질문"}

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
    if src.startswith("art_") and not rf:
        from PIL import Image as _I
        path = C + src + (".png" if src.endswith("_hs") else ".jpg")
        iw, ih = _I.open(path).size
        r = min(W / iw, H * 0.94 / ih); fw, fh = int(iw * r) // 2 * 2, int(ih * r) // 2 * 2
        if fw > W * 0.8:
            r = max(W / iw, H / ih); fw, fh = int(iw * r) // 2 * 2 + 2, int(ih * r) // 2 * 2 + 2
        run(["ffmpeg", "-y", "-loop", "1", "-framerate", "30", "-i", path, "-t", f"{d:.2f}", "-filter_complex",
             f"[0]split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=28:2,eq=brightness=-0.18:saturation=0.8[bg];"
             f"[b]scale={fw}:{fh}[fg];"
             f"[bg][fg]overlay=x='({W}-w)/2':y='({H}-h)/2',crop={W}:{H},setsar=1,format=yuv420p,{tail}",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", out]); return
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
    if zd == 0 or has_black(C + f, ss, d):   # 중간에 검은 화면이 끼면 첫 장면을 멈춘 화면으로 사용
        fz = freeze(C + f, ss, f"{TMP}/fz{n:02d}.png"); inp = ["-loop", "1", "-framerate", "30", "-i", fz]
    if n in CHARS:
        from PIL import Image as _I
        ins, fl, last = [], [f"[0]crop=iw*{w}:ih*{h}:iw*{x}:ih*{y},scale={W}:{PH}:force_original_aspect_ratio=increase,crop={W}:{PH},fps=30,setsar=1,"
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
         f"crop=iw*{w}:ih*{h}:iw*{x}:ih*{y},scale={W}:{PH}:force_original_aspect_ratio=increase,crop={W}:{PH},fps=30,setsar=1,{tail}",
         "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", out])

# 1) 시간표
T, segs = 0.0, []
for i, ln in enumerate(lines, 1):
    lead = LEAD.get(i, 0.15); pad = PAD.get(i, 0.45 if ln["who"] == "해설" else 0.35)
    d = lead + dur(voices[i - 1]) + pad
    segs.append({"n": i, "t": T, "d": d, "vt": T + lead, "who": ln["who"], "text": ln["text"]}); T += d
TOTAL = T
# 2) 장면
import hashlib
for s in segs:
    p = f"{TMP}/s{s['n']:02d}.mp4"; key = hashlib.md5(repr((L[s['n']], round(s['d'], 3), rec_file(L[s['n']][5]) if L[s['n']][5] else None, GRADE)).encode()).hexdigest()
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
t4 = segs[3]["vt"] + dur(voices[3]) - 0.3
dr.append(f"drawtext=fontfile={SERIF}:text='와우 연대기 1':fontsize=40:fontcolor=0xd9b25f:x=(w-tw)/2:y=h/2-130:alpha='min(1,max(0,(t-{t4:.2f})/0.8))':enable='between(t,{t4:.2f},{segs[4]['t']:.2f})'")
dr.append(f"drawtext=fontfile={SERIF}:text='스톰윈드 함락':fontsize=120:fontcolor=white:x=(w-tw)/2:y=h/2-70:shadowcolor=black:shadowx=3:shadowy=3:alpha='min(1,max(0,(t-{t4+0.3:.2f})/1.0))':enable='between(t,{t4+0.3:.2f},{segs[4]['t']:.2f})'")
dr.append(f"drawtext=fontfile={SERIF}:text='영상·그림\\: Blizzard Entertainment · 워크래프트 1 플레이 영상\\: Old Nerd Playing Old PC Games (CC BY)':fontsize=22:fontcolor=white@0.6:x=40:y=36")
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
mlabels = []
for j, (start, trk, vol) in enumerate(MUSIC):
    t0 = segs[start - 1]["t"] if start != 4 else segs[3]["vt"] + dur(voices[3]) - 0.6
    t1 = segs[MUSIC[j + 1][0] - 1]["t"] if j + 1 < len(MUSIC) else TOTAL
    if MUSIC[j + 1:] and MUSIC[j + 1][0] == 4: t1 = segs[2]["vt"] + dur(voices[2]) + 0.3
    if start == 25: t1 = segs[32]["vt"] + dur(voices[32]) + 0.2   # 가로나 앞 정적
    if start == 35: t0 = segs[34]["vt"]
    d = max(0.5, t1 - t0)
    ins += ["-stream_loop", "-1", "-i", MUS + trk + ".mp3"]
    fi = 0.3 if start in (4, 35, 47) else 1.5
    flt.append(f"[{k}:a]aresample=48000,atrim=0:{d:.2f},volume={vol},afade=t=in:d={fi},afade=t=out:st={max(0,d-1.2):.2f}:d=1.2,adelay={int(t0*1000)}:all=1[m{j}]")
    mlabels.append(f"[m{j}]"); k += 1
# 심장박동 (정적 구간) + 저음 충격
hb = []
for a, b in [(segs[2]["vt"] + dur(voices[2]) + 0.2, segs[3]["vt"]), (segs[32]["vt"] + dur(voices[32]) + 0.1, segs[34]["vt"])]:
    hb.append((a, b - a))
for j, (a, d) in enumerate(hb):
    flt.append(f"aevalsrc='0.9*sin(2*PI*52*t)*exp(-18*mod(t,0.85))+0.6*sin(2*PI*48*t)*exp(-22*mod(t-0.22,0.85))*gte(mod(t,0.85),0.22)':s=48000:d={d:.2f},volume=0.5,afade=t=in:d=0.3,adelay={int(a*1000)}:all=1[hb{j}]")
for j, a in enumerate([segs[3]["vt"] + dur(voices[3]) - 0.6, segs[34]["vt"] - 0.1, segs[17]["vt"] - 0.1]):
    flt.append(f"aevalsrc='sin(2*PI*(38+30*exp(-3*t))*t)*exp(-1.6*t)':s=48000:d=3,volume=0.85,adelay={int(a*1000)}:all=1[bm{j}]")
allin = "".join(f"[v{i}]" for i in range(1, nv + 1)) + "".join(mlabels) + "[hb0][hb1][bm0][bm1][bm2]"
cnt = nv + len(mlabels) + 5
flt.append(f"{allin}amix=inputs={cnt}:normalize=0,alimiter=limit=0.95[a]")
open(f"{TMP}/af.txt", "w").write(";".join(flt))
out = sys.argv[1]
run(["ffmpeg", "-y", "-i", vid] + ins + ["-filter_complex_script", f"{TMP}/af.txt", "-map", "0:v", "-map", "[a]",
     "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{TOTAL:.2f}", out])
json.dump([{k2: s[k2] for k2 in ("n", "t", "d", "vt", "who", "text")} for s in segs], open(f"{JOB}/timeline.json", "w"), ensure_ascii=False, indent=1)
print("완성", out, f"{TOTAL/60:.1f}분")
