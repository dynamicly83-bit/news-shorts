#!/usr/bin/env python3
"""완성 영상에 실제 게임 효과음(한국어판) 얹기: python3 add_sfx.py <입력.mp4> <샷 폴더(_tmp)> <소리 폴더> <출력.mp4>"""
import os, subprocess, sys
src, tmp, snd, out = sys.argv[1:5]
def dur(p): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout)
# (문장 번호, 문장 안 초, 소리, 음량)
EV = [(1, 0.0, "snd_vc_aggro.ogg", 0.9), (39, 0.0, "snd_vc_aggro.ogg", 0.9),
      (41, 0.2, "snd_quest_complete.ogg", 0.55), (57, 2.3, "snd_quest_activate.ogg", 0.6), (60, 0.4, "snd_quest_activate.ogg", 0.6),
      (65, 0.0, "snd_dragon_preaggro.ogg", 0.8), (65, 1.7, "snd_dragon_aggro.ogg", 1.0), (65, 2.6, "snd_wingflap.ogg", 0.8),
      (76, 0.4, "snd_wingflap.ogg", 0.7)]
start, t = {}, 0.0
n = 1
while os.path.exists(os.path.join(tmp, f"s{n:02d}.mp4")):
    start[n] = t; t += dur(os.path.join(tmp, f"s{n:02d}.mp4")); n += 1
ins, fc = ["-i", src], []
for k, (ln, off, f, vol) in enumerate(EV, 1):
    ins += ["-i", os.path.join(snd, f)]
    ms = int((start[ln] + off) * 1000)
    fc.append(f"[{k}:a]aresample=48000,volume={vol},adelay={ms}|{ms}[e{k}]")
fc.append("[0:a]" + "".join(f"[e{k}]" for k in range(1, len(EV) + 1)) + f"amix=inputs={len(EV) + 1}:normalize=0:duration=first[a]")
subprocess.run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(fc), "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", out], check=True)
print("효과음", len(EV), "개 →", out)
