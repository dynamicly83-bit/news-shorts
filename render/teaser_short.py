#!/usr/bin/env python3
"""롱폼의 목소리·컷 그림으로 풀버전 유도 쇼츠(1080x1920) 만들기
사용: python3 render/teaser_short.py <작업폴더> <short.json> <출력.mp4>
short.json: {"hook": ["윗줄", "강조줄"], "notice": "...",
             "clips": [{"key": "s1_l3", "tag": "1년 전"(선택)}, ...],
             "end": {"key": "s2_l3", "image": "s2_l2", "lines": ["...", "..."], "cta": "..."}}
"""
import json, os, subprocess, sys, textwrap

FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
FONTB = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
W, H, FPS = 1080, 1920, 30
IMG_Y, IMG_H = 620, 608
VENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS)]
AENC = ["-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-ac", "2"]
COLORS = {"son": "#8EC5FF", "daughter_in_law": "#FF9E9E", "granddaughter": "#B8F2B0", "lawyer": "#D9C2FF"}


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.stderr.write(r.stderr[-2500:]); raise SystemExit("실패")


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout)


def tf(tmp, name, text):
    p = os.path.join(tmp, name); open(p, "w", encoding="utf-8").write(text); return p


def dt(path, size, color, x, y, font=FONT, border=6, extra=""):
    return (f"drawtext=fontfile={font}:textfile={path}:fontsize={size}:fontcolor={color}:borderw={border}:"
            f"bordercolor=black:x={x}:y={y}{extra}")


def clip(job, tmp, n, img, voice, total, lead, draw, zoom_in=True):
    frames = int(total * FPS)
    z = f"(1+0.10*on/{frames})" if zoom_in else f"(1.10-0.10*on/{frames})"
    fc = (f"[0]format=yuv420p,split[a][b];"
          f"[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=28:2,eq=brightness=-0.28,"
          f"loop=-1:1,trim=duration={total:.3f},setpts=N/{FPS}/TB[bg];"
          f"[b]scale=2160:-2,zoompan=z='{z}':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)/2':d={frames}:s={W}x{IMG_H}:fps={FPS}[fg];"
          f"[bg][fg]overlay=0:{IMG_Y}:shortest=1," + ",".join(draw) + "[v]")
    aud = os.path.join(tmp, f"a{n}.wav")
    run(["ffmpeg", "-y", "-f", "lavfi", "-i", f"anullsrc=r=44100:cl=stereo", "-i", voice, "-filter_complex",
         f"[1]adelay={int(lead*1000)}|{int(lead*1000)},apad[x];[0][x]amix=inputs=2:duration=longest:normalize=0,"
         f"atrim=0:{total:.3f}", "-ar", "44100", "-ac", "2", aud])
    out = os.path.join(tmp, f"c{n:02d}.mp4")
    vin = ["-framerate", str(FPS), "-i", img]
    if img.endswith(".mp4"):       # 움직이는 영상 컷: 한 번 재생 후 마지막 장면 정지
        vin = ["-i", img]
        fc = (f"[0]fps={FPS},tpad=stop_mode=clone:stop_duration=60,format=yuv420p,split[a][b];"
              f"[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=28:2,eq=brightness=-0.28[bg];"
              f"[b]scale={W}:{IMG_H}:force_original_aspect_ratio=increase,crop={W}:{IMG_H}[fg];"
              f"[bg][fg]overlay=0:{IMG_Y}," + ",".join(draw) + "[v]")
    run(["ffmpeg", "-y", *vin, "-i", aud, "-filter_complex", fc, "-map", "[v]", "-map", "1:a",
         "-t", f"{total:.3f}", *VENC, *AENC, out])
    return out


def img_for(job, key):
    """그 대사의 컷 그림, 없으면 같은 장면의 앞 컷 그림"""
    si, li = key[1:].split("_l")
    v = os.path.join(job, "images", key + ".mp4")
    if os.path.exists(v):
        return v
    for k in list(range(int(li), 0, -1)) + list(range(int(li) + 1, int(li) + 6)):
        for ext in (".png", ".jpg"):
            p = os.path.join(job, "images", f"s{si}_l{k}{ext}")
            if os.path.exists(p):
                return p
    return os.path.join(job, "images", f"s{si}.jpg")


def main():
    job, spec_p, dst = sys.argv[1:4]
    ep = json.load(open(os.path.join(job, "longform.json"), encoding="utf-8"))
    sp = json.load(open(spec_p, encoding="utf-8"))
    tmp = os.path.join(job, "tmp_short"); os.makedirs(tmp, exist_ok=True)
    lines = {f"s{si}_l{li}": ln for si, sc in enumerate(ep["scenes"], 1) for li, ln in enumerate(sc["lines"], 1)}
    hook1 = tf(tmp, "h1.txt", sp["hook"][0]); hook2 = tf(tmp, "h2.txt", sp["hook"][1])
    notice = tf(tmp, "notice.txt", sp["notice"])
    common = [dt(notice, 30, "white@0.85", "(w-text_w)/2", 150, FONTB, 3),
              dt(hook1, 76, "white", "(w-text_w)/2", 250, border=8),
              dt(hook2, 118, "#FFE14D", "(w-text_w)/2", 350, border=10)]
    clips = []
    for n, c in enumerate(sp["clips"], 1):
        ln = lines[c["key"]]
        voice = os.path.join(job, "voice", c["key"] + ".mp3")
        lead = 0.15
        total = lead + dur(voice) + 0.3
        draw = list(common)
        if c.get("tag"):
            draw.append(f"drawbox=x=(iw-300)/2:y={IMG_Y-90}:w=300:h=70:color=#E02424:t=fill")
            draw.append(dt(tf(tmp, f"tag{n}.txt", c["tag"]), 44, "white", "(w-text_w)/2", IMG_Y - 80, border=0))
        y0 = IMG_Y + IMG_H + 70
        if ln["speaker"] != "narrator":
            name = ep["voices"][ln["speaker"]]["name"].split("(")[0]
            draw.append(dt(tf(tmp, f"n{n}.txt", name), 42, COLORS.get(ln["speaker"], "white"), "(w-text_w)/2", y0, FONTB, 4))
            y0 += 70
        for ri, row in enumerate(textwrap.wrap(ln["text"], 17)[:5]):
            draw.append(dt(tf(tmp, f"t{n}_{ri}.txt", row), 58, "white", "(w-text_w)/2", y0 + ri * 78, border=7))
        clips.append(clip(job, tmp, n, img_for(job, c["key"]), voice, total, lead, draw, n % 2 == 1))
    # 마지막: 풀버전 유도
    e = sp["end"]
    voice = os.path.join(job, "voice", e["key"] + ".mp3")
    total = 0.15 + dur(voice) + 1.6
    draw = [dt(notice, 30, "white@0.85", "(w-text_w)/2", 150, FONTB, 3)]
    for i, row in enumerate(e["lines"]):
        draw.append(dt(tf(tmp, f"e{i}.txt", row), 96 if i else 80, "#FFE14D" if i else "white", "(w-text_w)/2", 290 + i * 130, border=9))
    draw.append(f"drawbox=x=90:y={IMG_Y+IMG_H+90}:w={W-180}:h=150:color=#E02424:t=fill")
    draw.append(dt(tf(tmp, "cta.txt", e["cta"]), 66, "white", "(w-text_w)/2", IMG_Y + IMG_H + 120, border=0))
    draw.append(dt(tf(tmp, "arrow.txt", "▼"), 110, "white", "(w-text_w)/2",
                   f"{IMG_Y+IMG_H+300}+20*sin(t*6)", FONTB, 6))
    clips.append(clip(job, tmp, 99, img_for(job, e["image"]), voice, total, 0.15, draw))
    lst = os.path.join(tmp, "list.txt")
    open(lst, "w").write("".join(f"file '{os.path.abspath(c)}'\n" for c in clips))
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-movflags", "+faststart", dst])
    if sp.get("bgm"):              # 배경음악: 처음부터 끝까지 한 번에 깔아 대사 사이에서 끊기지 않게
        t = dur(dst); mus = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "music", sp["bgm"]); mx = dst + ".bgm.mp4"
        run(["ffmpeg", "-y", "-i", dst, "-stream_loop", "-1", "-ss", str(sp.get("bgm_start", 0)), "-i", mus, "-filter_complex",
             f"[1:a]volume={sp.get('bgm_volume', 0.16)},atrim=0:{t:.2f},afade=t=in:d=0.4,afade=t=out:st={t-1.5:.2f}:d=1.5[b];"
             f"[0:a][b]amix=inputs=2:duration=first:normalize=0[a]", "-map", "0:v", "-map", "[a]", "-c:v", "copy", *AENC, "-movflags", "+faststart", mx])
        os.replace(mx, dst)
    print("완성", dst, round(dur(dst), 1), "초")


if __name__ == "__main__":
    main()
