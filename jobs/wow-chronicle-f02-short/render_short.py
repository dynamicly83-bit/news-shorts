"""연대기 2편 쇼츠 (1080x1920, 시네마틱). 음악은 끊지 않고 대사 아래에서만 낮춤.
사용: python3 render_short.py <출력.mp4> <썸네일.jpg>"""
import json, os, subprocess, sys
W, H = 1080, 1920
C = "/mnt/user-data/uploads/뉴스쇼츠/클립/"
MUS = "/home/claude/news-shorts/music/"
SERIF = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"
SERIFB = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Black.ttc"
J = os.path.dirname(os.path.abspath(__file__)); LJ = J[:-len("-short")]
TMP = "/tmp/chronf2s"; os.makedirs(TMP, exist_ok=True)
def dur(f): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))
def run(a):
    r = subprocess.run(a, capture_output=True, text=True)
    if r.returncode: raise RuntimeError(r.stderr[-1500:])
def esc(t): return t.replace("\\", "\\\\").replace(":", "\\:").replace("'", "’").replace(",", "\\,").replace("%", "\\%")
# (목소리, 자막 줄들, 소스, 시작초, 중심x, 밝기, 앞 쉼, 뒤 쉼, 금색)
SEQ = [
 (f"{J}/voice/voice_01.wav", ["호드 퀘스트 중에,", "대족장이 인간 여인의 목걸이를", "찾아오라는 부탁이 있습니다."], "/tmp/chronf2/pend_v.png", 0, 0.5, 0.0, 0.4, 0.3, False),
 (f"{J}/voice/voice_02.wav", ["심부름을 시킨 오크조차", "이해를 못 하죠.", "왜 이런 하찮은 물건에 집착하시는지."], "/tmp/chronf2/eth21.png", 0, 0.45, 0.0, 0.1, 0.3, False),
 (f"{J}/voice/voice_03.wav", ["그 목걸이의 주인은,", "노예로 자란 어린 스랄에게", "처음 손을 내민 인간 소녀였습니다."], "t2_taretha_hs", 0, 0.5, 0.0, 0.1, 0.3, False),
 (f"{J}/voice/voice_04.wav", ["그리고 그녀는,", "그를 도운 대가로", "목숨을 잃었죠."], "t2_taretha_memory_hs", 0, 0.5, -0.06, 0.1, 0.4, False),
 (f"{J}/voice/voice_05.wav", ["그 이야기는,", "연대기 본편에서 이어집니다."], "CANDLE", 0, 0.5, 0, 0.2, 1.6, False),
]
PRE = {"EtuhVofQyfU.mp4": "crop=iw*0.70:ih*0.70:iw*0.15:ih*0.14,"}
segs, t = [], 0.5   # 맨 앞 0.5초는 썸네일
for i, (v, sub, src, ss, cx, br, lead, pad, gold) in enumerate(SEQ):
    d = lead + dur(v) + pad; p = f"{TMP}/q{i}.mp4"
    tail = (f"eq=contrast=1.05:brightness={br+0.06}:saturation=0.95:gamma=1.1,vignette=PI/6,noise=alls=3:allf=t,"
            f"fade=t=in:st=0:d=0.4,fade=t=out:st={d-0.35:.2f}:d=0.35")
    if src == "CANDLE":
        run(["ffmpeg", "-y", "-f", "lavfi", "-i", f"color=c=black:s={W}x{H}:d={d:.2f}:r=30", "-filter_complex",
             f"[0]format=rgba,geq=r='58':g='26':b='8':a='255*exp(-((X-{W/2})*(X-{W/2})+(Y-{H*0.45})*(Y-{H*0.45}))/120000)*(0.7+0.3*sin(T*9))'[c];"
             f"color=c=black:s={W}x{H}:d={d:.2f}:r=30[b];[b][c]overlay,format=yuv420p,noise=alls=8:allf=t,fade=t=in:st=0:d=0.4,fade=t=out:st={d-0.35:.2f}:d=0.35",
             "-t", f"{d:.2f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", p])
    elif src.startswith("cut:"):
        from PIL import Image as _I
        import numpy as _np, cv2 as _cv
        _, bgf, nm = src.split(":")
        pp = f"{TMP}/cut_{nm}.png"
        im = _I.open(f"{LJ}/cutout/out/{nm}.png").convert("RGBA"); a = _np.array(im)
        n_, lab, st_, _c = _cv.connectedComponentsWithStats((a[:, :, 3] > 24).astype(_np.uint8), 8)
        if n_ > 2:
            big = st_[1:, 4].max(); keep = [i for i in range(1, n_) if st_[i, 4] >= big * 0.08]; a[~_np.isin(lab, keep), 3] = 0
        im = _I.fromarray(a); im = im.crop(im.getbbox()); im.save(pp)
        iw, ih = im.size; ch = int(H * 0.56) // 2 * 2; cw = int(iw * ch / ih) // 2 * 2
        if cw > W * 0.95: cw = int(W * 0.95) // 2 * 2; ch = int(ih * cw / iw) // 2 * 2
        px = (W - cw) // 2; py = int(H * 0.62) - ch
        run(["ffmpeg", "-y", "-ss", str(ss), "-i", C + bgf, "-loop", "1", "-framerate", "30", "-i", pp, "-t", f"{d:.2f}", "-filter_complex",
             f"[0]crop=iw:ih*0.78:0:0,scale=-2:{H},crop={W}:{H}:'(iw-{W})*{cx}':0,fps=30,setsar=1,eq=brightness=-0.08:saturation=0.85,gblur=sigma=4,format=rgba[bg];"
             f"[1]scale={cw}:{ch},format=rgba,fade=t=in:st=0.1:d=0.5:alpha=1[c];[bg][c]overlay={px}:{py}:shortest=1,format=yuv420p,{tail}",
             "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", p])
    elif src.startswith(("art_", "t2_", "/")):
        from PIL import Image as _I
        path = src if src.startswith("/") else C + src + (".png" if os.path.exists(C + src + ".png") else ".jpg"); iw, ih = _I.open(path).size
        r = min(W * 1.0 / iw, H * 0.62 / ih)
        if src.startswith("/"): r = max(W / iw, H / ih)   # 통째로 화면 채우기
        fw, fh = int(iw * r) // 2 * 2, int(ih * r) // 2 * 2
        z = f"(1.0+0.06*t/{d:.2f})"
        run(["ffmpeg", "-y", "-loop", "1", "-framerate", "30", "-i", path, "-t", f"{d:.2f}", "-filter_complex",
             f"[0]split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=30:2,eq=brightness=-0.2[bg];"
             f"[b]scale={fw}:{fh},scale=w='trunc({fw}*{z}/2)*2':h='trunc({fh}*{z}/2)*2':eval=frame[fg];"
             f"[bg][fg]overlay=x='({W}-w)/2':y='{H/2 if src.startswith("/") else H*0.36}-h/2',setsar=1,format=yuv420p,{tail}",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", p])
    else:
        z = f"(1.0+0.08*t/{d:.2f})"
        run(["ffmpeg", "-y", "-ss", str(ss), "-i", C + src, "-t", f"{d:.2f}", "-vf",
             f"{PRE.get(src, '')}scale=-2:{H},crop={W}:{H}:'(iw-{W})*{cx}':0,fps=30,setsar=1,{tail}",
             "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", p])
    segs.append((p, t, d, t + lead, v, sub, gold)); t += d
TOTAL = t
th = sys.argv[2]
run(["ffmpeg", "-y", "-loop", "1", "-i", th, "-t", "0.5", "-vf", f"scale={W}:{H},fps=30,setsar=1", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", f"{TMP}/th.mp4"])
open(f"{TMP}/l.txt", "w").write(f"file '{TMP}/th.mp4'\n" + "".join(f"file '{s[0]}'\n" for s in segs))
dr = []
for p, st, d, vt, v, sub, gold in segs:
    for k, ln in enumerate(sub):
        y = 1180 + k * 78
        dr.append(f"drawtext=fontfile={SERIF}:text='{esc(ln)}':fontsize={60 if gold else 54}:fontcolor={'0xe8c77a' if gold else 'white'}:"
                  f"x=(w-tw)/2:y={y}:box=1:boxcolor=black@0.55:boxborderw=14:enable='between(t,{vt:.2f},{st+d-0.25:.2f})'")
# 첫 장면 위 훅 제목 (가운데 크게)
a, b = segs[0][1], segs[1][1] + 1.5
dr.append(f"drawbox=x=100:y=330:w=880:h=86:c=0x5a0e0e@0.85:t=fill:enable='between(t,{a:.2f},{b:.2f})'")
dr.append(f"drawtext=fontfile={SERIF}:text='와우 연대기 2 · 노예에서 대족장으로':fontsize=44:fontcolor=white:x=(w-tw)/2:y=350:enable='between(t,{a:.2f},{b:.2f})'")
dr.append(f"drawtext=fontfile={SERIFB}:text='대족장이 찾던':fontsize=96:fontcolor=white:x=(w-tw)/2:y=470:borderw=4:bordercolor=black@0.7:enable='between(t,{a:.2f},{b:.2f})'")
dr.append(f"drawtext=fontfile={SERIFB}:text='인간의 목걸이':fontsize=110:fontcolor=0xe8c77a:x=(w-tw)/2:y=590:borderw=4:bordercolor=black@0.7:enable='between(t,{a:.2f},{b:.2f})'")
open(f"{TMP}/vf.txt", "w").write(",".join(dr))
run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", f"{TMP}/l.txt", "-filter_complex_script", f"{TMP}/vf.txt",
     "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", f"{TMP}/v.mp4"])
ins, fl = [], []
for k, s in enumerate(segs, 1):
    ins += ["-i", s[4]]; fl.append(f"[{k}:a]aresample=48000,volume={1.35 if s[6] else 1.0},adelay={int(s[3]*1000)}:all=1[v{k}]")
n = len(segs)
# 음악: 끊지 않고 이어짐 (대사 구간 낮춤은 sidechain)
ins += ["-stream_loop", "-1", "-i", MUS + "long_note_four.mp3"]
fl.append(f"[{n+1}:a]aresample=48000,atrim=0:{TOTAL:.2f},volume=0.34,afade=t=in:d=0.6,afade=t=out:st={TOTAL-1.5:.2f}:d=1.5[mus]")
vo = "".join(f"[v{k}]" for k in range(1, n + 1))
fl.append(f"{vo}amix=inputs={n}:normalize=0,asplit=2[vox][sc]")
fl.append("[mus][sc]sidechaincompress=threshold=0.04:ratio=4:attack=20:release=400[duck]")
fl.append("[vox][duck]amix=inputs=2:normalize=0,alimiter=limit=0.95[a]")
open(f"{TMP}/af.txt", "w").write(";".join(fl))
run(["ffmpeg", "-y", "-i", f"{TMP}/v.mp4"] + ins + ["-filter_complex_script", f"{TMP}/af.txt", "-map", "0:v", "-map", "[a]",
     "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{TOTAL:.2f}", sys.argv[1]])
print("완성", sys.argv[1], f"{TOTAL:.1f}초")
