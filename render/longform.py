#!/usr/bin/env python3
"""시니어 사연 롱폼 렌더러 (16:9, 1920x1080, 30fps)

입력 (작업 폴더 안):
  episode.json                 장면/대사/화자
  voice/s{장면}_l{대사}.mp3     대사별 음성 (화자 목소리로 미리 생성. .wav 도 가능)
  images/s{장면}.jpg            장면별 사진 (없으면 어두운 배경)
출력:
  out/<name>.mp4

사용:  python3 make_longform.py <작업폴더>
       python3 make_longform.py <작업폴더> --test   (음성 없이 무음으로 미리보기)
"""
import json, os, subprocess, sys, shutil, textwrap

FONT = os.environ.get("KFONT") or next((p for p in ["/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"] if os.path.exists(p)), "")
W, H, FPS = 1920, 1080, 30
GAP = 0.45        # 대사 사이 쉼(초)
TAIL = 0.6        # 장면 끝 여유(초)
VENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS)]
AENC = ["-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-ac", "2"]
COLORS = {"narrator": "#FFE08A", "son": "#8EC5FF", "daughter_in_law": "#FF9E9E",
          "granddaughter": "#B8F2B0", "lawyer": "#D9C2FF"}


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write(r.stderr[-3000:])
        raise SystemExit(f"실패: {' '.join(cmd[:6])} ...")


def dur(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", path], capture_output=True, text=True).stdout
    return float(out.strip())


def esc(p):
    return p.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")


def wrap(text, width=30):
    return "\n".join(textwrap.wrap(text, width=width, break_long_words=True)) or text


def main():
    job = sys.argv[1]
    test = "--test" in sys.argv
    ep = json.load(open(os.path.join(job, os.environ.get("LF_FILE", "longform.json")), encoding="utf-8"))
    tmp = os.path.join(job, "tmp"); out = os.environ.get("LF_OUT") or os.path.join(job, "out")
    os.makedirs(tmp, exist_ok=True); os.makedirs(out, exist_ok=True)
    scene_files = []

    for si, sc in enumerate(ep["scenes"], 1):
        # 1) 대사 음성 모으기 + 타이밍
        parts, cues, t = [], [], 0.25
        for li, ln in enumerate(sc["lines"], 1):
            src = None
            for ext in (".mp3", ".wav", ".m4a"):
                p = os.path.join(job, "voice", f"s{si}_l{li}{ext}")
                if os.path.exists(p):
                    src = p; break
            if src is None:
                if not test:
                    raise SystemExit(f"음성 없음: voice/s{si}_l{li}.mp3")
                d = max(1.5, len(ln["text"]) * 0.17)
                src = os.path.join(tmp, f"silent_{si}_{li}.wav")
                run(["ffmpeg", "-y", "-f", "lavfi", "-i", f"anullsrc=r=44100:cl=stereo", "-t", f"{d:.2f}", src])
            norm = os.path.join(tmp, f"v{si}_{li}.wav")   # 형식을 맞춰야 이어 붙일 때 잘리지 않음
            run(["ffmpeg", "-y", "-i", src, "-ar", "44100", "-ac", "2", "-c:a", "pcm_s16le", norm])
            src = norm
            d = dur(src)
            parts.append(src); cues.append((t, t + d, ln)); t += d + GAP
        total = t - GAP + TAIL

        # 2) 장면 오디오 (쉼 포함)
        alist = os.path.join(tmp, f"a{si}.txt")
        gap = os.path.join(tmp, "gap.wav")
        if not os.path.exists(gap):
            run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", str(GAP), gap])
        lead = os.path.join(tmp, "lead.wav")
        if not os.path.exists(lead):
            run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", "0.25", lead])
        with open(alist, "w") as f:
            f.write(f"file '{os.path.abspath(lead)}'\n")
            for i, p in enumerate(parts):
                f.write(f"file '{os.path.abspath(p)}'\n")
                if i < len(parts) - 1:
                    f.write(f"file '{os.path.abspath(gap)}'\n")
        aud = os.path.join(tmp, f"a{si}.wav")
        run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", alist, "-ar", "44100", "-ac", "2", aud])

        # 3) 그림: 사진 천천히 확대 + 어둡게 + 자막
        img = os.path.join(job, "images", f"s{si}.jpg")
        frames = int(round(total * FPS))
        if os.path.exists(img):
            vin = ["-framerate", str(FPS), "-i", img]
        else:
            vin = ["-f", "lavfi", "-i", f"color=c=0x2a2620:s={W}x{H}:r={FPS}"]
        z_in = si % 2 == 1  # 홀수 장면은 확대, 짝수는 축소
        zexpr = f"1+0.10*on/{frames}" if z_in else f"1.10-0.10*on/{frames}"
        vf = [f"scale={W*2}:{H*2}:force_original_aspect_ratio=increase,crop={W*2}:{H*2}",
              f"zoompan=z='{zexpr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={W}x{H}:fps={FPS}",
              "eq=brightness=-0.06:saturation=0.9",
              f"drawbox=x=0:y={H-300}:w={W}:h=300:color=black@0.55:t=fill"]
        for ci, (a, b, ln) in enumerate(cues):
            name = ep["voices"][ln["speaker"]]["name"].split("(")[0]
            nf = os.path.join(tmp, f"n{si}_{ci}.txt")
            open(nf, "w", encoding="utf-8").write(name)
            col = COLORS.get(ln["speaker"], "#FFFFFF")
            en = f"enable='between(t,{a:.2f},{b+GAP*0.9:.2f})'"
            vf.append(f"drawtext=fontfile='{esc(FONT)}':textfile='{esc(nf)}':fontsize=36:fontcolor={col}:x=140:y={H-285}:{en}")
            rows = textwrap.wrap(ln["text"], width=36, break_long_words=True)[:3]
            top = H - 222 + (3 - len(rows)) * 30      # 줄 수가 적으면 가운데쯤으로
            for ri, row in enumerate(rows):          # 줄마다 따로 그려야 줄바꿈 문자가 네모로 안 나옴
                tf = os.path.join(tmp, f"t{si}_{ci}_{ri}.txt")
                open(tf, "w", encoding="utf-8").write(row)
                vf.append(f"drawtext=fontfile='{esc(FONT)}':textfile='{esc(tf)}':fontsize=48:fontcolor=white:"
                          f"borderw=3:bordercolor=black@0.8:x=(w-text_w)/2:y={top + ri*64}:{en}")
        if si == 1:  # 시작 고지 문구 (5초)
            nt = os.path.join(tmp, "notice.txt")
            open(nt, "w", encoding="utf-8").write(ep["notice"])
            vf.append(f"drawbox=x=0:y=0:w={W}:h=110:color=black@0.6:t=fill:enable='lt(t,5)'")
            vf.append(f"drawtext=fontfile='{esc(FONT)}':textfile='{esc(nt)}':fontsize=36:fontcolor=white:"
                      f"x=(w-text_w)/2:y=38:enable='lt(t,5)'")
        vf.append(f"fade=t=in:st=0:d=0.4,fade=t=out:st={total-0.4:.2f}:d=0.4")
        part = os.path.join(tmp, f"scene{si:02d}.part.mp4")
        final = os.path.join(tmp, f"scene{si:02d}.mp4")
        run(["ffmpeg", "-y", *vin, "-i", aud, "-filter_complex", f"[0:v]{','.join(vf)}[v]",
             "-map", "[v]", "-map", "1:a", "-t", f"{total:.3f}", *VENC, *AENC, "-shortest", part])
        os.replace(part, final)
        scene_files.append(final)
        print(f"장면 {si}/{len(ep['scenes'])} 완료 ({total:.1f}초)", flush=True)

    lst = os.path.join(tmp, "scenes.txt")
    with open(lst, "w") as f:
        for p in scene_files:
            f.write(f"file '{os.path.abspath(p)}'\n")
    dst = os.path.join(out, ep["name"] + ("-test" if test else "") + ".mp4")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-movflags", "+faststart", dst])
    print("완성:", dst, f"{dur(dst)/60:.1f}분")


if __name__ == "__main__":
    main()
