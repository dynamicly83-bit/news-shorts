#!/usr/bin/env python3
"""키플릭 비상용 라디오 판매 쇼츠 v6 (1080x1920). 사용: python3 make_short.py <클립폴더> <출력폴더> <음악.mp3>
- 가로 영상은 잘라내지 않고 크게 보여 주고 위아래는 같은 화면을 흐리게 채움(답답하지 않게)
- 제품 부분은 밝고 선명하게, 재난 부분도 너무 어둡지 않게 / 배경음악 작게, 처음부터 끝까지 이어짐"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__)); CLIPS, OUT, MUSIC = sys.argv[1], sys.argv[2], sys.argv[3]; os.makedirs(OUT, exist_ok=True)
W, H, FPS, CX = 1080, 1920, 30, 500
F = "/usr/share/fonts/opentype/noto/NotoSansCJK-{}.ttc"
def font(w, s): return ImageFont.truetype(F.format(w), s, index=1)
YEL, WHITE, RED, GREY = (255, 214, 70), (255, 255, 255), (240, 70, 60), (215, 220, 228)
P = lambda f: os.path.join(CLIPS, f)
TT, PVP, CRK = P("tt_action_guia.mp4"), P("IQz1sUPV9IA_00001_00424.mp4"), P("MZOD-pjWXjE_00001_00227.mp4")
KYIV, KYIV2, QUAKE, FLOOD, OUT_ = P("kyiv_attack_2025a.webm"), P("kyiv_attack_2025b.webm"), P("iskenderun_quake.webm"), P("harvey_guard_rescue.webm"), P("outage_sandy_portrait.webm")
CAP = ["전쟁, 지진, 대정전. 남의 나라 이야기 같으시죠?", "하지만 재난은, 언제 어디서 올지 아무도 모릅니다.",
       "그래서 유럽과 영국은 지금, 국민들에게 사흘치 비상물품을 준비하라고 합니다.",
       "그 순간 전기도, 인터넷도 끊긴다면? 소식은 무엇으로 듣고, 불은 무엇으로 밝히시겠어요?",
       "그래서 하나쯤은 꼭 있어야 할, 비상용 라디오.", "손잡이만 돌리면 전기가 만들어지고, 햇빛으로도 충전됩니다.",
       "LED 손전등과 SOS 경보, AM·FM 재난 방송에 휴대폰 비상 충전까지.", "키플릭 비상용 라디오, 쿠팡에서 검색하세요."]
N = len(CAP); VOICE = [os.path.join(HERE, "voice", f"voice_{i:02d}.wav") for i in range(1, N + 1)]

def run(c):
    r = subprocess.run([str(x) for x in c], capture_output=True, text=True)
    if r.returncode: print(r.stderr[-2000:]); raise SystemExit(1)
    return r.stdout
def dur(p): return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).strip())
def blank(): return Image.new("RGBA", (W, H), (0, 0, 0, 0))
def stext(im, xy, s, f, fill=WHITE, anchor="mm", blur=8, a=210):
    sh = blank(); ImageDraw.Draw(sh).text((xy[0], xy[1] + 4), s, font=f, fill=(0, 0, 0, a), anchor=anchor)
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur))); ImageDraw.Draw(im).text(xy, s, font=f, fill=fill, anchor=anchor)
def save(im, n): p = os.path.join(OUT, n + ".png"); im.save(p); return p

def wrap(s, n=14):
    out, cur = [], ""
    for w in s.split():
        if cur and len(cur) + 1 + len(w) > n: out.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    if cur: out.append(cur)
    return out
def chunks(t):
    parts = []
    for p in t.replace(". ", ".|").replace(", ", ",|").replace("? ", "?|").split("|"):
        p = p.strip()
        if not p: continue
        if parts and (len(parts[-1]) + len(p) < 18 or len(parts[-1]) <= 5): parts[-1] += " " + p
        else: parts.append(p)
    return parts
def cap_png(n, text):
    im = blank(); ls = wrap(text.rstrip("."), 14); y = 1330
    lay = blank(); ImageDraw.Draw(lay).rounded_rectangle((CX - 400, y - 60, CX + 400, y + 82 * len(ls) - 20), 30, fill=(0, 0, 0, 120)); im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(6)))
    for k, l in enumerate(ls): stext(im, (CX, y + k * 82), l, font("Bold", 60))
    return save(im, n)
def big(n, s, sub=None, y=560, col=WHITE, size=120, box=None):
    im = blank()
    if box:
        f = font("Black", size); tw = ImageDraw.Draw(im).textlength(s, font=f)
        ImageDraw.Draw(im).rounded_rectangle((CX - tw / 2 - 40, y - size * 0.75, CX + tw / 2 + 40, y + size * 0.75), 30, fill=box)
    stext(im, (CX, y), s, font("Black", size), fill=col, blur=12, a=230)
    if sub: stext(im, (CX, y + size * 0.75 + 46), sub, font("Bold", 46), fill=YEL)
    return save(im, n)
def endcard():
    im = blank(); lay = blank(); ImageDraw.Draw(lay).rounded_rectangle((90, 1060, 910, 1560), 40, fill=(255, 255, 255, 235)); im.alpha_composite(lay)
    d = ImageDraw.Draw(im)
    d.text((CX, 1150), "키플릭 비상용 라디오", font=font("Black", 72), fill=(20, 20, 24), anchor="mm")
    d.text((CX, 1240), "손발전 · 태양광 · LED · SOS · 비상 충전", font=font("Bold", 36), fill=(90, 95, 105), anchor="mm")
    d.rounded_rectangle((170, 1310, 830, 1430), 60, fill=(225, 45, 40))
    d.text((CX, 1370), "쿠팡에서 검색하세요", font=font("Black", 60), fill=WHITE, anchor="mm")
    d.text((CX, 1500), "휴대폰은 비상 충전용 (완전 충전용 아님)", font=font("Regular", 26), fill=(120, 125, 135), anchor="mm")
    return save(im, "end")

def clip(src, ss, D, out, mode="fit", bright=0.0, crop=None, zoom=1.25, punch=True):
    """mode fit: 가로 영상을 크게(가로 기준 zoom배) 가운데에 두고 위아래는 흐린 같은 화면 / fill: 세로 영상 꽉 채움"""
    pre = f"crop={crop}," if crop else ""
    grade = f"eq=brightness={bright:.2f}:contrast=1.05:saturation=1.12"
    pz = f",scale=w='{W}*(1.08-0.08*min(t/0.35\\,1))':h=-2:eval=frame,crop={W}:ih" if punch else ""
    if mode == "fill":
        vf = f"[0:v]{pre}scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},{grade},fps={FPS},setsar=1[v]"
    else:
        fw = int(W * zoom) // 2 * 2
        vf = (f"[0:v]{pre}split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=30:3,eq=brightness={bright - 0.12:.2f}:saturation=0.9[bg];"
              f"[b]scale={fw}:-2,crop={W}:ih,{grade}[fg];[bg][fg]overlay=0:(H-h)/2,fps={FPS},setsar=1[v]")
    run(["ffmpeg", "-y", "-v", "error", "-ss", str(ss), "-t", f"{D + 0.3:.3f}", "-i", src, "-filter_complex", vf + ";[v]tpad=stop_mode=clone:stop_duration=10[o]", "-map", "[o]",
         "-t", f"{D:.3f}", "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", out])

def concat(parts, out):
    open(out + ".txt", "w").write("".join(f"file '{x}'\n" for x in parts))
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", out + ".txt", "-c", "copy", out])

def compose(b, ovs, voice, D, out, lead, flash=False):
    ins = ["-i", b]; fc = []; last = "0:v"
    if flash: fc.append("[0:v]fade=t=in:st=0:d=0.2:color=white[f0]"); last = "f0"
    for k, (png, a, e, mode) in enumerate(ovs):
        ins += ["-loop", "1", "-t", f"{D:.3f}", "-i", png]
        if mode == "pop":
            fc.append(f"[{k+1}:v]format=rgba,scale=w='{W}*(1+0.3*max(0\\,1-(t-{a:.2f})/0.16))':h=-1:eval=frame[p{k}]")
            fc.append(f"[{last}][p{k}]overlay=x='(W-w)/2':y='(H-h)/2':enable='between(t,{a:.2f},{e:.2f})'[o{k}]")
        else:
            fc.append(f"[{last}][{k+1}:v]overlay=0:0:enable='between(t,{a:.2f},{e:.2f})'[o{k}]")
        last = f"o{k}"
    ai = len(ovs) + 1; ins += ["-i", voice]
    fc.append(f"[{ai}:a]aresample=48000,adelay={int(lead*1000)}|{int(lead*1000)},apad=whole_dur={D:.3f}[a]")
    run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(fc), "-map", f"[{last}]", "-map", "[a]", "-t", f"{D:.3f}", "-r", str(FPS),
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", out])

# 문장별: 컷 [(영상, 시작초, 모드, 밝기, crop, zoom)], 글자 [(카드, 등장초, 방식)], 효과음, 흰 번쩍
PLAN = [
 ([(KYIV, 0.3, "fit", 0.02, None, 1.5), (QUAKE, 13.0, "fit", 0.04, None, 1.5), (FLOOD, 9.0, "fit", 0.04, None, 1.5)], [("b1", 0.15, "pop")], "boom", True),
 ([(OUT_, 2.0, "fill", 0.06, None, 1)], [("b2", 0.4, "pop")], "hit", False),
 ([(KYIV2, 30.0, "fit", 0.04, None, 1.5)], [("b3a", 1.2, "pop"), ("b3b", 2.4, "pop")], None, False),
 ([(P("hatay_quake_rescue.webm"), 8.0, "fit", 0.0, None, 1.5)], [("b4", 0.3, "pop")], "drone", False),
 ([(TT, 19.5, "fill", 0.08, None, 1)], [("b5", 0.5, "pop")], "whoosh", True),
 ([(CRK, 134.6, "fit", 0.06, "440:550:290:0", 1.0), (PVP, 68.0, "fit", 0.06, None, 1.45)], [("b6a", 0.3, "pop"), ("b6b", 2.4, "pop")], None, False),
 ([(TT, 37.0, "fill", 0.08, None, 1), (PVP, 85.3, "fit", 0.06, None, 1.45), (PVP, 120.0, "fit", 0.06, None, 1.45), (PVP, 214.0, "fit", 0.06, None, 1.45)], [("b7", 0.2, "pop")], None, False),
 ([(PVP, 34.0, "fit", 0.08, None, 1.45)], [("end", 0.3, "fade")], "whoosh", False),
]
CARDS = lambda: {
 "b1": big("b1", "남의 나라 이야기?", y=540, size=104),
 "b2": big("b2", "언제 · 어디서", "아무도 모릅니다", y=560, col=YEL, size=120),
 "b3a": big("b3a", "EU · 72시간", y=330, size=100, box=(20, 60, 160, 220)),
 "b3b": big("b3b", "영국 · 3일", "비상물품 준비 권고", y=760, size=100, box=(180, 30, 40, 220)),
 "b4": big("b4", "전기도, 인터넷도", "끊긴다면?", y=560, size=100),
 "b5": big("b5", "비상용 라디오", "정전 대비 필수템", y=520, size=112, box=(225, 45, 40, 235)),
 "b6a": big("b6a", "손발전", y=500, size=110, box=(0, 0, 0, 150)),
 "b6b": big("b6b", "태양광 충전", y=500, size=110, box=(0, 0, 0, 150)),
 "b7": big("b7", "LED · SOS · AM/FM", "휴대폰 비상 충전", y=470, size=90, box=(0, 0, 0, 150)),
 "end": endcard(),
}

if __name__ == "__main__":
    C = CARDS(); V = [dur(v) for v in VOICE]; segs, sfx, t = [], [], 0.0
    for i, (cuts, ovs, kind, flash) in enumerate(PLAN):
        lead = 0.1; D = lead + V[i] + (0.25 if i < N - 1 else 1.8); cd = D / len(cuts); parts = []
        for j, (src, ss, mode, br, crop, zoom) in enumerate(cuts):
            p = os.path.join(OUT, f"c{i}_{j}.mp4"); clip(src, ss, cd + 0.04, p, mode, br, crop, zoom); parts.append(p)
        bg = os.path.join(OUT, f"bg{i}.mp4"); concat(parts, bg)
        ov = [(C[k], a, D, m) for k, a, m in ovs]
        if i < N - 1:
            cs = chunks(CAP[i]); tot = sum(len(c) for c in cs); a = lead
            for k, c in enumerate(cs):
                e = a + V[i] * len(c) / tot; ov.append((cap_png(f"t{i}_{k}", c), a, e + (0.15 if k == len(cs) - 1 else 0), "fade")); a = e
        s = os.path.join(OUT, f"s{i}.mp4"); compose(bg, ov, VOICE[i], D, s, lead, flash); segs.append(s)
        if kind: sfx.append((t, kind))
        sfx += [(t + a_, "hit") for k_, a_, m in ovs if m == "pop" and i in (2, 5)]
        t += D
    concat(segs, os.path.join(OUT, "nomusic.mp4")); total = t
    S = {"boom": "aevalsrc='0.9*sin(2*PI*(70-40*t)*t)*exp(-3.5*t)+0.25*(random(0)-0.5)*exp(-9*t)':d=1.4:s=48000,lowpass=f=900",
         "hit": "aevalsrc='0.7*sin(2*PI*(60-25*t)*t)*exp(-6*t)':d=0.8:s=48000,lowpass=f=600",
         "whoosh": "anoisesrc=d=0.45:c=pink:a=0.4:r=48000,bandpass=f=1800:w=1500,afade=t=in:d=0.3,afade=t=out:st=0.3:d=0.15",
         "drone": "aevalsrc='0.12*sin(2*PI*48*t)*(1-exp(-1.2*t))':d=4:s=48000,afade=t=out:st=3:d=1"}
    ins, fc = [], []
    for k, (tt, kd) in enumerate(sfx):
        ins += ["-f", "lavfi", "-i", S[kd]]; ms = int(tt * 1000); fc.append(f"[{k}:a]adelay={ms}|{ms},aformat=channel_layouts=stereo[s{k}]")
    fc.append("".join(f"[s{k}]" for k in range(len(sfx))) + f"amix=inputs={len(sfx)}:normalize=0,volume=0.6,apad=whole_dur={total:.3f}[x]")
    run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(fc), "-map", "[x]", "-t", f"{total:.3f}", "-ar", "48000", os.path.join(OUT, "sfx.wav")])
    # 음악 2곡: 재난 파트(긴장) → 제품 등장(5번 문장)부터 밝은 곡. 말할 때 음악 자동으로 작아짐. 최종 -14 LUFS.
    MD = os.path.dirname(MUSIC)
    sw = sum(0.1 + V[k] + 0.25 for k in range(4))
    fc = (f"[1:a]atrim=0:{sw+0.3:.3f},volume=0.30,afade=t=in:d=0.3,afade=t=out:st={sw-0.2:.2f}:d=0.5[m1];"
          f"[2:a]atrim=0:{total-sw+0.2:.3f},volume=0.24,afade=t=in:d=0.25,afade=t=out:st={total-sw-1.4:.2f}:d=1.5,adelay={int((sw-0.1)*1000)}|{int((sw-0.1)*1000)}[m2];"
          f"[m1][m2]amix=inputs=2:normalize=0:duration=longest[m];"
          f"[0:a]highpass=f=80,acompressor=threshold=0.08:ratio=3:attack=5:release=120:makeup=2.2,asplit[v][vk];"
          f"[m][vk]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350[md];"
          f"[v][md][3:a]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=9[a]")
    run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(OUT, "nomusic.mp4"),
         "-i", os.path.join(MD, "impact_prelude.mp3"), "-ss", "6", "-i", os.path.join(MD, "inspired.mp3"),
         "-i", os.path.join(OUT, "sfx.wav"), "-filter_complex", fc,
         "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", f"{total:.3f}", os.path.join(OUT, "final.mp4")])
    print("done", round(total, 1))
