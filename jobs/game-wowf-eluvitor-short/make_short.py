#!/usr/bin/env python3
"""엘루비토르 쇼츠(1080x1920)와 롱폼·쇼츠 썸네일. 사용: python3 make_short.py <out.mp4> [thumb]"""
import json, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
J = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, J + "/../game-wowf-eluvitor-long"); import render as r
from render import font, serif, tooltip, sh, dur, C, SRC, GOLD, WHT, Q
W, H = 1080, 1920; T = "/tmp/ev/sh"; PY, PH = 360, 1000
def grab(src, t, box):
    f = C + SRC[src][0]; p = T + "/g.png"; sh(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", f, "-frames:v", "1", p]); i = Image.open(p).convert("RGB"); w, h = i.size; return i.crop((int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h)))
def cover(i, w, h):
    s = max(w / i.width, h / i.height); i = i.resize((int(i.width * s) + 1, int(i.height * s) + 1), Image.LANCZOS); x, y = (i.width - w) // 2, (i.height - h) // 2; return i.crop((x, y, x + w, y + h))
def txt(d, x, y, s, f, c=WHT, sw=8): d.text((x, y), s, font=f, fill=c, anchor="mm", stroke_width=sw, stroke_fill=(0, 0, 0))
def pillc(d, x, y, s, f, fill, out=None, c=WHT, px=36):
    w = d.textlength(s, font=f); h = f.size * .82; d.rounded_rectangle((x - w / 2 - px, y - h, x + w / 2 + px, y + h), int(h), fill=fill, outline=out, width=6 if out else 0); d.text((x, y), s, font=f, fill=c, anchor="mm")
def bgimg(): return ImageEnhance.Contrast(grab("KL", 1451, (0, 0, 1, 1)).filter(ImageFilter.UnsharpMask(2, 60))).enhance(1.1)
def thumbs():
    b = bgimg()
    im = cover(b, 1280, 720).convert("RGBA"); d = ImageDraw.Draw(im); pillc(d, 640, 76, "숨겨진 비밀 퀘스트", font("Black", 52), (25, 110, 215))
    txt(d, 640, 245, "비밀퀘로 에픽 검을", font("Black", 118), sw=12); txt(d, 640, 398, "얻을 수 있다고?", font("Black", 118), (255, 221, 70), sw=12)
    t = tooltip("tor", upto=8, fs=30, w=640).crop((0, 0, 820, 400)); t = tooltip("tor", (10,), 1, fs=62, w=640)
    k = Image.new("RGBA", (900, 190), (0, 0, 0, 0)); e = ImageDraw.Draw(k); e.rounded_rectangle((180, 6, 890, 182), 16, fill=(7, 11, 33, 240), outline=(183, 82, 255), width=5); k.paste(Image.open(C + r.TIPS["tor"][2]).convert("RGB").resize((166, 166), Image.LANCZOS), (6, 11)); e.rectangle((4, 9, 174, 179), outline=(183, 82, 255), width=5)
    e.text((215, 22), "[Eluvi'tor]", font=font("Black", 66), fill=(200, 110, 255)); e.text((215, 112), "아이템 레벨 52 · 요구 레벨 55", font=font("Bold", 42), fill=GOLD); r.cent(im, r.big("tor", 780, 0, (130, 50, 230)), 650, 572)
    im.convert("RGB").save(J + "/../game-wowf-eluvitor-long/thumb.jpg", quality=93)
    im = cover(b, W, H).convert("RGBA"); d = ImageDraw.Draw(im); pillc(d, 540, 420, "숨겨진 비밀 퀘스트", font("Black", 60), (25, 110, 215))
    txt(d, 540, 600, "비밀퀘로", font("Black", 180), sw=14); txt(d, 540, 800, "에픽 검?!", font("Black", 180), (255, 221, 70), sw=14); r.cent(im, r.big("tor", 940, 0, (130, 50, 230)), 540, 1090); pillc(d, 540, 1345, "1분 공략", font("Black", 72), (0, 0, 0, 200), (255, 221, 70)); txt(d, 540, 1480, "횃불 하나로 시작", font("Black", 74), (255, 80, 70), sw=8)
    im.convert("RGB").save(J + "/thumb.jpg", quality=93)
def tipc(k, hi=()):
    im = Image.new("RGBA", (W, PH), (0, 0, 0, 0)); t = tooltip(k, hi, fs=35, w=740); m = min(960 / t.width, 960 / t.height); t = t.resize((int(t.width * m), int(t.height * m)), Image.LANCZOS); im.alpha_composite(t, ((W - t.width) // 2, (PH - t.height) // 2)); return im
def sword():
    im = Image.new("RGBA", (W, PH), (0, 0, 0, 0)); d = ImageDraw.Draw(im); r.cent(im, r.big("tor", 960, 0, (130, 60, 225)), 540, 380); txt(d, 540, 720, "엘루비토르", serif("Black", 150), (205, 130, 255), 5); return im
def lab(s):
    im = Image.new("RGBA", (W, PH), (0, 0, 0, 0)); pillc(ImageDraw.Draw(im), 540, 70, s, font("Black", 50), (10, 12, 24, 220), GOLD); return im
def pic(k):
    im = Image.new("RGBA", (W, PH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if k == "wisp": r.cent(im, r.big("wisp", 820), 540, 430); txt(d, 540, 850, "셴도레이 위습", serif("Black", 92), (200, 243, 255), 4)
    else: r.cent(im, r.big("wisp", 480), 540, 280); r.cent(im, r.big("tor", 900, 0, (120, 50, 210)), 540, 640)
    return im
def dia():
    a = r.diagram(1).crop((230, 210, 1690, 810)); a = a.resize((1040, int(600 * 1040 / 1460)), Image.LANCZOS); im = Image.new("RGBA", (W, PH), (0, 0, 0, 0)); im.alpha_composite(a, (20, 270)); return im
#  문장: [(원본, 초, 중심x, y시작, 덮는 그림, 흐리게, 밝기)]
S = {2: [("KL", 1482, .5, .02, lambda: tipc("tor", (10,)), 1, 1)], 3: [("DC", 230, .5, .06, lambda: lab("그늘숲 · 비운의 최후"), 0, 1.15), ("DC", 263, .5, .06, lambda: lab("밤의 감시자의 횃불"), 0, 1.1)],
 4: [("HS", 197, .5, .1, lambda: lab("제프라스 섬 폐허"), 0, 1.3), ("HS", 245.5, .45, .1, lambda: lab("고대의 칼자루"), 0, 1.3)], 5: [("HS", 440, .5, .05, lambda: tipc("ana"), 1, 1)],
 6: [("KL", 566, .5, .02, lambda: lab("명가 영혼"), 0, 1.1), ("KL", 730, .5, .02, lambda: lab("네 명이 동시에!"), 0, 1.1)], 7: [("KL", 1198, .5, .02, lambda: lab("하이잘 산"), 0, 1), ("KL", 1332, .5, .02, lambda: lab("혈투의 전장"), 0, 1.1)],
 8: [("KL", 1476, .5, .02, lambda: lab("용 · 알타이루스"), 0, 1.4)], 9: [("KL", 1464, .5, .02, dia, 1, 1)], 10: [("KL", 1484, .5, .02, lambda: sword(), 1, 1)], 11: [("KL", 1200, .5, .02, lambda: pic("wisp"), 1, 1)], 12: [("HS", 199, .5, .05, lambda: pic("both"), 1, 1)]}
CAP = json.load(open(J + "/caps.json"))
ENC = ["-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p", "-r", "30"]
def main(out):
    thumbs(); vs = [f"{J}/voice/voice_{i:02d}.wav" for i in range(1, 13)]; t = 0; segs = []; ev = []; au = []
    for n, v in enumerate(vs, 1):
        vd = dur(v); d = round((.1 + vd + (1.8 if n == 12 else .22)) * 30) / 30; left = round(d * 30)
        if n == 1:
            p = T + "/01.mp4"; sh(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", "30", "-i", J + "/thumb.jpg", "-vf", "setsar=1", "-frames:v", str(left), *ENC, p]); segs.append(p)
        else:
            sc = S[n]
            for i, (s, ss, cx, y, fn, bl, br) in enumerate(sc):
                k = left if i == len(sc) - 1 else round(d * 30 / len(sc)); left -= k; assert k >= 36, (n, i, k); f = C + SRC[s][0]; iw, ih = r.size(f); ch = int(ih * .60) // 2 * 2; cw = int(ch * W / PH) // 2 * 2; x = int(iw * cx - cw / 2); p = f"{T}/{n:02d}_{i}.mp4"; g = f"{T}/o.png"
                o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); e = ImageDraw.Draw(o); txt(e, 540, 215, "비밀퀘로 에픽 검?!", font("Black", 84), (255, 221, 70), 8); txt(e, 540, 308, "엘루비토르 얻는 법", font("Bold", 48), WHT, 5); o.alpha_composite(fn(), (0, PY)); o.save(g)
                e2 = "gblur=sigma=14,eq=brightness=-0.12" if bl else f"unsharp=5:5:0.7,eq=gamma={br}"
                sh(["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-t", str(k / 30 + .2), "-i", f, "-loop", "1", "-framerate", "30", "-t", str(k / 30 + .2), "-i", g, "-filter_complex", f"[0:v]crop={cw}:{ch}:{x}:{int(ih * y)},fps=30,split[a][b];[a]scale={W//4}:{H//4}:force_original_aspect_ratio=increase,crop={W//4}:{H//4},gblur=sigma=9,scale={W}:{H},eq=brightness=-0.22[bg];[b]scale={W}:{PH}:flags=lanczos,{e2}[fg];[bg][fg]overlay=0:{PY}[v];[v][1:v]overlay=0:0,setsar=1,tpad=stop_mode=clone:stop_duration=1[z]", "-map", "[z]", "-an", "-frames:v", str(k), *ENC, p]); segs.append(p)
            cs = CAP[n - 1]; ln = [len(re.sub(r"[\s{}\\N]", "", c)) + 3 for c in cs]; u = t + .1
            for c, k in zip(cs, ln): e = u + (vd + .1) * k / sum(ln); ev.append((u, e, re.sub(r"\{([^{}]*)\}", r"{\\c&H46DDFF&}\1{\\c&HFFFFFF&}", c))); u = e
        au.append((v, t + .1)); t += d
    ass = "[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\nStyle: D,Noto Sans CJK KR Black,66,&HFFFFFF,&HFFFFFF,&H000000,&H80000000,0,0,0,0,100,100,0,0,1,6,2,8,40,140,1385,1\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n" + "".join(f"Dialogue: 0,{r.tc(a)},{r.tc(b)},D,,0,0,0,,{c}\n" for a, b, c in ev)
    open(T + "/s.ass", "w").write(ass); open(T + "/l.txt", "w").write("".join(f"file '{p}'\n" for p in segs)); mix = np.zeros(int((t + .1) * 48000), np.float32)
    for v, s in au:
        a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", v, "-f", "f32le", "-ac", "1", "-ar", "48000", "-"], capture_output=True).stdout, np.float32); i = int(s * 48000); mix[i:i + len(a)] += a
    mix.tofile(T + "/v.f32")
    sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", T + "/l.txt", "-f", "f32le", "-ar", "48000", "-ac", "1", "-i", T + "/v.f32", "-ss", "30", "-i", r.MUS, "-filter_complex", f"[0:v]ass={T}/s.ass[v];[1:a]loudnorm=I=-15:TP=-1.5,aresample=48000[a];[2:a]loudnorm=I=-30:TP=-6,aresample=48000,afade=t=in:d=0.5,afade=t=out:st={t - 1.5:.2f}:d=1.5[m];[a][m]amix=inputs=2:duration=first:normalize=0[x]", "-map", "[v]", "-map", "[x]", "-t", f"{t:.3f}", "-c:v", "libx264", "-preset", "fast", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out]); print("완성", round(t, 1), "초")
if __name__ == "__main__":
    if len(sys.argv) > 2: thumbs()
    else: main(sys.argv[1])
