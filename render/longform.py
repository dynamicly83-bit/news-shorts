#!/usr/bin/env python3
"""시니어 사연 롱폼 렌더러 (16:9, 1920x1080, 30fps) — 대사마다 컷이 바뀜

입력 (작업 폴더 안):
  longform.json                장면/대사/화자 (LF_FILE 로 파일 이름 변경 가능)
  voice/s{장면}_l{대사}.mp3     대사별 음성
  images/s{장면}_l{대사}.png    대사별 컷 그림 (없으면 images/s{장면}.jpg, 그것도 없으면 어두운 배경)
출력: <LF_OUT 또는 작업폴더/out>/<name>.mp4
사용: python3 render/longform.py <작업폴더> [--test]   (--test: 음성 없으면 무음)
"""
import glob, re, json, os, subprocess, sys, textwrap

FONT = os.environ.get("KFONT") or next((p for p in ["/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
                                                     "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"]
                                        if os.path.exists(p)), "")
W, H, FPS = 1920, 1080, 30
LEAD = 0.3   # 장면 첫 컷 앞 여유
GAP = 0.45   # 대사 뒤 쉼
TAIL = 0.8   # 장면 끝 여유
VENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS)]
AENC = ["-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-ac", "2"]
COLORS = {"son": "#8EC5FF", "daughter_in_law": "#FF9E9E", "granddaughter": "#B8F2B0", "lawyer": "#D9C2FF",
          "jeongsuk": "#FFD66B", "miseon": "#FF9E9E", "park": "#8EC5FF", "minho": "#B8F2B0", "jongman": "#E8C39E",
          "hyunwoo": "#C9E4A6", "sales": "#D9C2FF", "young_ms": "#FFB3C7", "young_js": "#FFE9A8"}
# 컷마다 카메라 움직임을 바꿔 지루하지 않게: (시작 확대, 끝 확대, 가로 이동, 세로 이동)
MOVES = [(1.0, 1.12, 0, 0), (1.12, 1.0, 0, 0), (1.08, 1.08, -1, 0), (1.08, 1.08, 1, 0), (1.0, 1.1, 0, -1), (1.1, 1.02, 1, 1)]


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write(r.stderr[-3000:])
        raise SystemExit("실패: " + " ".join(cmd[:8]))


def dur(path):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                                capture_output=True, text=True).stdout.strip())


def esc(p):
    return p.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")


def silence(path, sec):
    run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", f"{sec:.3f}", "-c:a", "pcm_s16le", path])


def main():
    job = sys.argv[1]
    test = "--test" in sys.argv
    ep = json.load(open(os.path.join(job, os.environ.get("LF_FILE", "longform.json")), encoding="utf-8"))
    tmp = os.path.join(job, "tmp"); out = os.environ.get("LF_OUT") or os.path.join(job, "out")
    os.makedirs(tmp, exist_ok=True); os.makedirs(out, exist_ok=True)
    clips, cut_no, last_img = [], 0, None
    scene_len = []

    for si, sc in enumerate(ep["scenes"], 1):
        n = len(sc["lines"]); scene_len.append(0.0)
        for li, ln in enumerate(sc["lines"], 1):
            cut_no += 1
            # 1) 음성: (장면 첫 컷이면 앞 여유) + 대사 + 뒤 쉼
            src = next((os.path.join(job, "voice", f"s{si}_l{li}{e}") for e in (".mp3", ".wav", ".m4a")
                        if os.path.exists(os.path.join(job, "voice", f"s{si}_l{li}{e}"))), None)
            if src is None:
                if not test:
                    raise SystemExit(f"음성 없음: voice/s{si}_l{li}.mp3")
                src = os.path.join(tmp, f"sil_{si}_{li}.wav"); silence(src, max(1.5, len(ln["text"]) * 0.17))
            voice = os.path.join(tmp, f"v{si}_{li}.wav")
            run(["ffmpeg", "-y", "-i", src, "-ar", "44100", "-ac", "2", "-c:a", "pcm_s16le", voice])
            vd = dur(voice)
            pre = LEAD if li == 1 else 0.0
            post = TAIL if li == n else GAP
            total = pre + vd + post; scene_len[-1] += round(total * FPS) / FPS
            parts = []
            if pre:
                p = os.path.join(tmp, "pre.wav"); silence(p, pre); parts.append(p)
            parts.append(voice)
            p = os.path.join(tmp, f"post{int(post*100)}.wav"); silence(p, post); parts.append(p)
            alist = os.path.join(tmp, f"a{si}_{li}.txt")
            open(alist, "w").write("".join(f"file '{os.path.abspath(x)}'\n" for x in parts))
            aud = os.path.join(tmp, f"a{si}_{li}.wav")
            run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", alist, "-c:a", "pcm_s16le", aud])

            # 2) 그림: 컷 그림 → 장면 사진 → 어두운 배경
            img = next((os.path.join(job, "images", f) for f in (f"s{si}_l{li}.mp4", f"s{si}_l{li}.png", f"s{si}_l{li}.jpg")
                        if os.path.exists(os.path.join(job, "images", f))), None)
            if img is None and li > 1 and last_img and not last_img.endswith(".mp4"):      # 그림이 없는 대사는 앞 컷 그림을 다른 카메라 움직임으로
                img = last_img
            if img is None and li == 1:   # 장면 첫 대사에 그림이 없으면 같은 장면의 다음 그림
                nxt = sorted(glob.glob(os.path.join(job, "images", f"s{si}_l*.jpg")) + glob.glob(os.path.join(job, "images", f"s{si}_l*.png")),
                             key=lambda f: int(re.search(r"_l(\d+)\.", f).group(1)))
                img = nxt[0] if nxt else None
            if img is None and os.path.exists(os.path.join(job, "images", f"s{si}.jpg")):
                img = os.path.join(job, "images", f"s{si}.jpg")
            if img is None and li > 1 and last_img and last_img.endswith(".mp4"):
                still = last_img[:-4] + ".jpg"      # 영상 컷 다음 대사는 그 영상의 원본 그림으로
                img = still if os.path.exists(still) else None
            last_img = img
            vin = ["-framerate", str(FPS), "-i", img] if img else ["-f", "lavfi", "-i", f"color=c=0x2a2620:s={W}x{H}:r={FPS}"]
            frames = int(round(total * FPS))
            z0, z1, dx, dy = MOVES[cut_no % len(MOVES)]
            z = f"({z0}+({z1}-{z0})*on/{frames})"
            x = f"(iw-iw/zoom)/2+{dx}*(iw-iw/zoom)/2*(on/{frames}-0.5)"
            y = f"(ih-ih/zoom)/2+{dy}*(ih-ih/zoom)/2*(on/{frames}-0.5)"
            if img and img.endswith(".mp4"):    # 움직이는 영상 컷: 한 번 재생 후 마지막 장면 정지
                vin = ["-i", img]
                vf = [f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},"
                      f"tpad=stop_mode=clone:stop_duration=120,setpts=PTS-STARTPTS"]
            else:
                vf = [f"scale={W*2}:{H*2}:force_original_aspect_ratio=increase,crop={W*2}:{H*2}",
                      f"zoompan=z='{z}':x='{x}':y='{y}':d={frames}:s={W}x{H}:fps={FPS}"]
            vf += [
                  f"drawbox=x=0:y={H-260}:w={W}:h=260:color=black@0.5:t=fill"]
            # 자막 (대화면 이름 표시)
            en = f"enable='between(t,{pre:.2f},{pre+vd+min(post,0.4):.2f})'"
            rows = textwrap.wrap(ln["text"], width=36, break_long_words=True)[:3]
            top = H - 200 + (3 - len(rows)) * 28
            if ln["speaker"] != "narrator" and ln["speaker"] in ep["voices"]:
                nf = os.path.join(tmp, f"n{si}_{li}.txt")
                open(nf, "w", encoding="utf-8").write(ep["voices"][ln["speaker"]]["name"].split("(")[0])
                vf.append(f"drawtext=fontfile='{esc(FONT)}':textfile='{esc(nf)}':fontsize=34:"
                          f"fontcolor={COLORS.get(ln['speaker'], '#FFFFFF')}:x=140:y={H-250}:{en}")
            for ri, row in enumerate(rows):
                tf = os.path.join(tmp, f"t{si}_{li}_{ri}.txt")
                open(tf, "w", encoding="utf-8").write(row)
                vf.append(f"drawtext=fontfile='{esc(FONT)}':textfile='{esc(tf)}':fontsize=48:fontcolor=white:"
                          f"borderw=3:bordercolor=black@0.8:x=(w-text_w)/2:y={top + ri*62}:{en}")
            if si == 1 and li == 1:   # 시작 고지 문구 5초
                nt = os.path.join(tmp, "notice.txt"); open(nt, "w", encoding="utf-8").write(ep["notice"])
                vf.append(f"drawbox=x=0:y=0:w={W}:h=100:color=black@0.6:t=fill:enable='lt(t,5)'")
                vf.append(f"drawtext=fontfile='{esc(FONT)}':textfile='{esc(nt)}':fontsize=34:fontcolor=white:"
                          f"x=(w-text_w)/2:y=34:enable='lt(t,5)'")
            if li == 1:
                vf.append("fade=t=in:st=0:d=0.35")
            if li == n:
                vf.append(f"fade=t=out:st={total-0.35:.2f}:d=0.35")
            part = os.path.join(tmp, f"c{cut_no:03d}.part.mp4"); final = os.path.join(tmp, f"c{cut_no:03d}.mp4")
            run(["ffmpeg", "-y", *vin, "-i", aud, "-filter_complex", f"[0:v]{','.join(vf)}[v]", "-map", "[v]", "-map", "1:a",
                 "-t", f"{total:.3f}", *VENC, *AENC, part])
            os.replace(part, final)
            clips.append(final)
        print(f"장면 {si}/{len(ep['scenes'])} 완료", flush=True)

    lst = os.path.join(tmp, "clips.txt")
    open(lst, "w").write("".join(f"file '{os.path.abspath(c)}'\n" for c in clips))
    dst = os.path.join(out, ep["name"] + ("-test" if test else "") + ".mp4")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-movflags", "+faststart", dst])
    for c in clips:   # 디스크 확보: 이어 붙인 뒤 조각 삭제
        try: os.remove(c)
        except OSError: pass
    credits = add_bgm(ep, dst, tmp, scene_len)
    if credits:
        open(os.path.join(out, ep["name"] + ".music.txt"), "w", encoding="utf-8").write("\n".join(credits))
    print("완성:", dst, f"{dur(dst)/60:.1f}분, 컷 {len(clips)}개")


def scene_bgm(ep, tmp, mdir, meta, scene_len, total, bgm):
    """장면마다 지정한 곡(scene.bgm)을 2초씩 겹쳐 이어 한 줄기로 만든다(중간에 끊기지 않음)."""
    seg, t0 = [], 0.0
    k = total / max(sum(scene_len), 1)
    for sc, L in zip(ep["scenes"], scene_len):
        f = sc.get("bgm") or (seg[-1][0] if seg else ep["scenes"][0].get("bgm"))
        if seg and seg[-1][0] == f: seg[-1][2] += L * k
        else: seg.append([f, t0, L * k])
        t0 += L * k
    vin, fc = [], []
    for i, (f, st, L) in enumerate(seg):
        vin += ["-stream_loop", "-1", "-i", os.path.join(mdir, f)]
        a = max(st - 1, 0); n = L + 2; fc.append(f"[{i}:a]atrim=0:{n:.2f},loudnorm=I=-18:TP=-2,aresample=44100,"
                  f"afade=t=in:d=2,afade=t=out:st={n-2:.2f}:d=2,adelay={int(a*1000)}|{int(a*1000)}[s{i}]")
    fc.append("".join(f"[s{i}]" for i in range(len(seg))) + f"amix=inputs={len(seg)}:duration=longest:normalize=0[o]")
    run(["ffmpeg", "-y", *vin, "-filter_complex", ";".join(fc), "-map", "[o]", "-t", f"{total + 2:.2f}", "-ac", "2", "-c:a", "aac", "-b:a", "192k", bgm])
    cr = {t["file"]: t["credit"] for t in meta}
    return list(dict.fromkeys(cr.get(f, "") for f, _, _ in seg))


def add_bgm(ep, dst, tmp, scene_len=None):
    """배경음악 깔기: music/ 의 곡을 이어 붙여 영상 길이만큼 반복, 말할 때는 자동으로 작아짐(덕킹)."""
    if ep.get("bgm") is False:
        return []
    mdir = os.environ.get("LF_MUSIC") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "music")
    tracks = []
    tj = os.path.join(mdir, "tracks.json")
    meta = json.load(open(tj, encoding="utf-8")) if os.path.exists(tj) else []
    if ep.get("bgm_tracks"):      # 회차에 맞는 곡만, 적힌 순서대로
        by = {t["file"]: t for t in meta}
        meta = [by[f] for f in ep["bgm_tracks"] if f in by]
    for t in meta:
        p = os.path.join(mdir, t["file"])
        if os.path.exists(p):
            tracks.append((p, t["credit"]))
    if not tracks and os.path.exists(os.path.join(mdir, "ambient_piano.wav")):
        tracks = [(os.path.join(mdir, "ambient_piano.wav"), "")]
    if not tracks:
        return []
    total = dur(dst)
    lst = os.path.join(tmp, "bgm.txt")
    open(lst, "w").write("".join(f"file '{os.path.abspath(p)}'\n" for p, _ in tracks))
    bgm = os.path.join(tmp, "bgm_all.m4a")
    by_scene = None
    if scene_len and any(sc.get("bgm") for sc in ep["scenes"]):
        by_scene = scene_bgm(ep, tmp, mdir, meta, scene_len, total, bgm)
    else:
        run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-t", f"{total + 2:.2f}",
             "-ar", "44100", "-ac", "2", "-c:a", "aac", "-b:a", "192k", bgm])
    vol = ep.get("bgm_volume", 0.18)
    mixed = dst.replace(".mp4", ".bgm.mp4")
    fc = (f"[0:a]asplit[v1][v2];"
          f"[1:a]volume={vol},atrim=0:{total:.2f},afade=t=in:st=0:d=3,afade=t=out:st={max(total-5,0):.2f}:d=5[b];"
          f"[b][v1]sidechaincompress=threshold=0.02:ratio=4:attack=30:release=600[bd];"
          f"[v2][bd]amix=inputs=2:duration=first:normalize=0[a]")
    run(["ffmpeg", "-y", "-i", dst, "-stream_loop", "-1", "-i", bgm, "-filter_complex", fc,
         "-map", "0:v", "-map", "[a]", "-c:v", "copy", *AENC, "-movflags", "+faststart", mixed])
    os.replace(mixed, dst)
    return [c for c in (by_scene or [c for _, c in tracks]) if c]


if __name__ == "__main__":
    main()
