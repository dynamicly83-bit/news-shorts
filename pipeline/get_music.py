"""배경음악 받기: music/tracks.json 의 곡을 music/ 에 받아 둠(이미 있으면 건너뜀). 실패한 곡은 건너뜀.
곡이 하나도 없으면 music/ambient_piano.wav 를 직접 만들어 둠(저작권 걱정 없는 합성음)."""
import json, os, pathlib, sys, urllib.request
import numpy as np, wave

M = pathlib.Path(__file__).resolve().parent.parent / "music"


def synth(path, minutes=6, sr=44100):
    # 잔잔한 피아노풍 화음 (C - Am - F - G), 화음마다 4초, 부드러운 감쇠
    chords = [[261.6, 329.6, 392.0], [220.0, 261.6, 329.6], [174.6, 220.0, 261.6], [196.0, 246.9, 293.7]]
    seg = 4.0
    n = int(minutes * 60 / seg)
    out = []
    t = np.arange(int(seg * sr)) / sr
    env = np.exp(-t * 0.9)
    for i in range(n):
        c = chords[i % 4]
        s = np.zeros_like(t)
        for j, f in enumerate(c):
            onset = (t >= j * 0.35)
            tt = np.clip(t - j * 0.35, 0, None)
            e = np.exp(-tt * 0.9) * onset
            s += e * (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt) + 0.1 * np.sin(6 * np.pi * f * tt))
        s += 0.4 * env * np.sin(2 * np.pi * c[0] / 2 * t)   # 낮은 베이스
        out.append(s)
    x = np.concatenate(out)
    x = x / np.abs(x).max() * 0.6
    st = np.stack([x, np.roll(x, 300)], axis=1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((st * 32767).astype(np.int16).tobytes())


def main():
    M.mkdir(exist_ok=True)
    got = []
    for t in json.loads((M / "tracks.json").read_text(encoding="utf-8")):
        p = M / t["file"]
        if not p.exists():
            try:
                req = urllib.request.Request(t["url"], headers={"User-Agent": "Mozilla/5.0"})
                data = urllib.request.urlopen(req, timeout=60).read()
                if len(data) < 100_000:
                    raise RuntimeError("파일이 너무 작음")
                p.write_bytes(data)
            except Exception as e:
                print("음악 받기 실패", t["file"], e, file=sys.stderr)
                continue
        got.append(t["file"])
    if not got and not (M / "ambient_piano.wav").exists():
        synth(M / "ambient_piano.wav")
        print("합성 배경음악 생성", file=sys.stderr)
    print("배경음악:", got or ["ambient_piano.wav"], file=sys.stderr)


if __name__ == "__main__":
    main()
