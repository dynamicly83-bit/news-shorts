#!/usr/bin/env python3
"""드워프 행진 쇼츠(1080x1920)와 롱폼·쇼츠 썸네일. 사용: python3 make_short.py <out.mp4> [thumb]"""
import json, os, re, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
J = os.path.dirname(os.path.abspath(__file__)); LJ = J + "/../game-wowf-dwarfmarch-long"; sys.path.insert(0, LJ)
import importlib.util as iu
q = iu.spec_from_file_location("dw", LJ + "/render.py"); g = iu.module_from_spec(q); q.loader.exec_module(g)
from render import font, serif, sh, dur
r = g.r; W, H, PY, PH = 1080, 1920, 380, 960; T = "/tmp/dw/sh"; os.makedirs(T, exist_ok=True); GOLD = (255, 221, 70); WHT = (255, 255, 255); C = r.C; ENC = ["-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p", "-r", "30"]
def tx(d, x, y, s, f, c=WHT, sw=8): d.text((x, y), s, font=f, fill=c, anchor="mm", stroke_width=sw, stroke_fill=(0, 0, 0))
def pill(d, x, y, s, f, fill, out=None, c=WHT, px=36): w = d.textlength(s, font=f); h = f.size * .82; d.rounded_rectangle((x - w / 2 - px, y - h, x + w / 2 + px, y + h), int(h), fill=fill, outline=out, width=6 if out else 0); d.text((x, y), s, font=f, fill=c, anchor="mm")
def grab(t, box, gm=1.75):
    p = T + "/g.png"; sh(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", C + "dm_march.mp4", "-frames:v", "1", p]); i = Image.open(p).convert("RGB"); w, h = i.size; i = i.crop((int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h))); a = (np.array(i) / 255.) ** (1 / gm) * 255; return ImageEnhance.Color(Image.fromarray(a.astype(np.uint8))).enhance(1.25).filter(ImageFilter.UnsharpMask(3, 70))
def cover(i, w, h): s = max(w / i.width, h / i.height); i = i.resize((int(i.width * s) + 1, int(i.height * s) + 1), Image.LANCZOS); x, y = (i.width - w) // 2, (i.height - h) // 2; return i.crop((x, y, x + w, y + h))
def thumbs():
    im = cover(grab(5.5, (.1, .05, 1, .95)), 1280, 720).convert("RGBA"); sd = Image.new("RGBA", im.size, (0, 0, 0, 45)); im.alpha_composite(sd); d = ImageDraw.Draw(im)
    pill(d, 640, 84, "실화 · 2026년 12월", font("Black", 54), (25, 110, 215)); tx(d, 640, 270, "딜미터기를 껐더니", font("Black", 126), WHT, 13); tx(d, 640, 436, "250명이 걸었다", font("Black", 142), GOLD, 13); pill(d, 640, 612, "이길 수 없는 전쟁으로", font("Black", 66), (195, 35, 35)); im.convert("RGB").save(LJ + "/thumb.jpg", quality=93)
    im = cover(grab(12, (.33, 0, .78, 1)), W, H).convert("RGBA"); im.alpha_composite(Image.new("RGBA", im.size, (0, 0, 0, 30))); d = ImageDraw.Draw(im)
    pill(d, 540, 430, "실화", font("Black", 74), (25, 110, 215), px=60); tx(d, 540, 640, "레벨 10도", font("Black", 214), WHT, 15); tx(d, 540, 860, "걸어왔다", font("Black", 214), GOLD, 15); pill(d, 540, 1085, "드워프 250명", font("Black", 92), GOLD, None, (20, 15, 5)); tx(d, 540, 1260, "적의 수도로", font("Black", 110), (255, 80, 70), 11); im.convert("RGB").save(J + "/thumb.jpg", quality=93)
V = lambda s, t, w=1, gm=1.4, cx=.5, o=None, bl=0: ("V", s, t, w, gm, cx, o, bl); F = lambda fn, w=1, fit=1: ("F", fn, 0, w, fit)
def card(a, b, c=GOLD, fs=300):
    def f():
        im = Image.new("RGBA", (W, PH), (0, 0, 0, 0)); d = ImageDraw.Draw(im); tx(d, 540, 420, a, serif("Black", fs), c, 9); tx(d, 540, 420 + fs * .5 + 110, b, font("Black", 66), WHT, 7); return im
    return f
def lab(s):
    def f(): im = Image.new("RGBA", (W, PH), (0, 0, 0, 0)); pill(ImageDraw.Draw(im), 540, 76, s, font("Black", 52), (10, 12, 24, 225), GOLD); return im
    return f
L = {1: [F(g.meter("off"), .8, 0), V("D", 5, 1.1, 1.45, .56)], 2: [V("D", 15, 1, 1.3, .56, card("41", "드워프들의 평균 레벨"), 1)], 3: [V("D", 12, 1, 1.45, .56, lab("레벨 10도 이 줄에"))], 4: [F(g.route("dm_map_215_jpg", ((700, 418), (505, 400), (430, 330), (405, 225)), "드워프", "썬더 블러프", 540, 320, 1.35))], 5: [V("G", 5, 1, 1.15, .5, lab("아이언포지 집결"))], 6: [F(g.versus())],
 7: [V("D", 30, 1, 1.2, .6, card("접속 끊김", "전투 도중, 드워프의 왕", (255, 90, 80), 190), 1)], 8: [F(lambda k, i: g.TITLE(k, "영광스러운 죽음"))], 9: [V("G", 14, 1, 1.15)], 10: [V("D", 37, 1, 1.4, .5)], 11: [V("P", 330, 1, 1.3, .5, None), F(g.count(967, 60, "", WHT, "명", None, pw=1.1), 1.1)], 12: [V("D", 20, 1, 1.4, .62)]}
def piece(s, n, p):
    o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o); tx(d, 540, 222, "적의 수도로 걸어간", font("Black", 62), WHT, 6); tx(d, 540, 318, "드워프 250명", font("Black", 96), GOLD, 8)
    if s[0] == "F":
        bgv = np.full((H, W, 3), (8, 9, 15), np.uint8); a = np.array(o); al = a[..., 3:] / 255.; bgv = (bgv * (1 - al) + a[..., :3] * al).astype(np.uint8)
        def f(k, i):
            z = bgv.copy(); fr = s[1](k, i)
            if s[4]: im = cv2.resize(fr, (1080, 608), interpolation=cv2.INTER_AREA); z[PY + 176:PY + 784] = im
            else: z[PY:PY + PH] = cv2.resize(fr[:, 330:1590][:, :], (1080, 926), interpolation=cv2.INTER_AREA)[:PH] if False else cv2.copyMakeBorder(cv2.resize(fr[:, 330:1590], (1080, 926), interpolation=cv2.INTER_AREA), 17, 17, 0, 0, cv2.BORDER_CONSTANT, value=(8, 9, 15))
            return z
        q = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", *ENC, p], stdin=subprocess.PIPE)
        for i in range(n): q.stdin.write(f(i / max(1, n - 1), i).tobytes())
        q.stdin.close(); assert q.wait() == 0; return
    if s[6]: o.alpha_composite(s[6](), (0, PY))
    o.save(T + "/o.png"); f, x, y, w = g.SRC[s[1]]; iw, ih = r.size(C + f); bw, bh = iw * w, min(ih, iw * w * 9 / 16); ch = int(bh) // 2 * 2; cw = int(ch * W / PH) // 2 * 2; cx = int(iw * x + (bw - cw) * s[5]); ex = "gblur=sigma=12,eq=brightness=-0.14" if s[7] else f"unsharp=5:5:0.6,eq=gamma={s[4]}"; d = n / 30 + .3
    sh(["ffmpeg", "-v", "error", "-y", "-ss", str(s[2]), "-t", f"{d:.3f}", "-i", C + f, "-loop", "1", "-framerate", "30", "-t", f"{d:.3f}", "-i", T + "/o.png", "-filter_complex", f"[0:v]crop={cw}:{ch}:{cx}:{min(int(ih * y), ih - ch)},fps=30,split[a][b];[a]scale=270:480:force_original_aspect_ratio=increase,crop=270:480,gblur=sigma=9,scale={W}:{H},eq=brightness=-0.2[bg];[b]scale={W}:{PH}:flags=lanczos,{ex}[fg];[bg][fg]overlay=0:{PY}[v];[v][1:v]overlay=0:0,setsar=1,tpad=stop_mode=clone:stop_duration=1[z]", "-map", "[z]", "-an", "-frames:v", str(n), *ENC, p])
CAP = [["딜미터기를 끄자,", "250명이 {걷기} 시작했습니다."], ["모두 {드워프}입니다.", "평균 레벨은 {41}."], ["이제 막 {레벨 10}이\\N된 사람도 있습니다."], ["이들이 향한 곳은,", "{적의 수도}였습니다."], ["심지어, 간다고\\N{미리 알렸죠}."], ["기다리던 적은,", "똑같이 {250명}."], ["싸움 도중엔, 왕의\\N{접속까지} 끊겼다고 합니다."], ["드워프들은 이 싸움을,", "{영광스러운 죽음}이라\\N불렀습니다."], ["그리고 2주쯤 뒤,", "{또 걸었습니다}."], ["이길 수 없는 걸 알면서,", "{왜} 걸었을까요?"], ["이 길드에 한때\\N{몇 명이} 남았었는지 알면,", "이해가 됩니다."], ["그 이야기는, {본편에서}\\N천천히 들려 드릴게요.", "팔로우하고,\\N함께 걸어 주세요."]]
def main(out):
    thumbs(); t = 0; segs = []; ev = []; au = []
    p = T + "/00.mp4"; sh(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", "30", "-i", J + "/thumb.jpg", "-vf", "setsar=1", "-frames:v", "36", *ENC, p]); segs.append(p); t = 0
    for n in range(1, 13):
        v = f"{J}/voice/voice_{n:02d}.wav"; vd = dur(v); pre = .1; d = round((pre + vd + (2.4 if n == 12 else .24)) * 30) / 30; left = round(d * 30) - (36 if n == 1 else 0); tot = left; sc = L[n]; tw = sum(s[3] for s in sc)
        for i, s in enumerate(sc): k = left if i == len(sc) - 1 else round(tot * s[3] / tw); left -= k; assert k >= 30, (n, i, k); p = f"{T}/{n:02d}_{i}.mp4"; piece(s, k, p); segs.append(p)
        cs = CAP[n - 1]; ln = [len(re.sub(r"[\s{}\\N]", "", c)) + 3 for c in cs]; u = t + pre
        for c, k in zip(cs, ln):
            e = u + (vd + .1) * k / sum(ln)
            if not (n == 1 and c.startswith("딜")): ev.append((u, e, re.sub(r"\{([^{}]*)\}", r"{\\c&H46DDFF&}\1{\\c&HFFFFFF&}", c)))
            u = e
        au.append((v, t + pre)); t += d
    ass = "[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\nStyle: D,Noto Sans CJK KR Black,70,&HFFFFFF,&HFFFFFF,&H000000,&H80000000,0,0,0,0,100,100,0,0,1,6,2,8,40,120,1370,1\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n" + "".join(f"Dialogue: 0,{r.tc(a)},{r.tc(b)},D,,0,0,0,,{c}\n" for a, b, c in ev)
    open(T + "/s.ass", "w").write(ass); open(T + "/l.txt", "w").write("".join(f"file '{p}'\n" for p in segs)); mix = np.zeros(int((t + .1) * 48000), np.float32)
    for v, s in au: a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", v, "-f", "f32le", "-ac", "1", "-ar", "48000", "-"], capture_output=True).stdout, np.float32); i = int(s * 48000); mix[i:i + len(a)] += a
    mix.tofile(T + "/v.f32")
    sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", T + "/l.txt", "-f", "f32le", "-ar", "48000", "-ac", "1", "-i", T + "/v.f32", "-ss", "30", "-i", r.MUS, "-filter_complex", f"[0:v]ass={T}/s.ass[v];[1:a]loudnorm=I=-15:TP=-1.5,aresample=48000[a];[2:a]loudnorm=I=-28:TP=-6,aresample=48000,afade=t=in:d=0.5,afade=t=out:st={t - 2:.2f}:d=2[m];[a][m]amix=inputs=2:duration=first:normalize=0[x]", "-map", "[v]", "-map", "[x]", "-t", f"{t:.3f}", "-c:v", "libx264", "-preset", "fast", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out]); print("완성", round(t, 1), "초")
if __name__ == "__main__":
    if len(sys.argv) > 2: thumbs()
    else: main(sys.argv[1])
