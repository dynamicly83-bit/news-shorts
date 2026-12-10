#!/usr/bin/env python3
"""배경음악 넣기 (쇼츠·롱폼 공통) — 음악이 대사 사이마다 튀거나 끊기지 않게.

예전 방식(sidechaincompress, 빠른 복귀)은 대사와 대사 사이 0.2~0.4초 틈마다 음악이 확 커졌다 작아져서
'음악이 끊기는' 느낌이 났다. 이 스크립트는 목소리 구간을 찾아 짧은 틈(기본 1.5초 미만)은 하나로 이어 붙이고,
그 구간 동안만 음악을 부드럽게(0.6초에 걸쳐) 낮춘다. 대사 중에는 일정한 크기로 유지된다.

사용:
  python3 pipeline/mix_music.py 영상.mp4 음악.mp3 출력.mp4            # 한 곡 (쇼츠)
  python3 pipeline/mix_music.py 영상.mp4 music.json 출력.mp4          # 구간별 여러 곡 (롱폼, space_music 형식)
옵션(환경변수): MUSIC_DB(대사 없을 때 음악 크기, 목소리 대비 dB, 기본 -9), DUCK_DB(대사 중 추가로 낮출 양, 기본 -8),
               GAP(이어 붙일 최대 틈 초, 기본 1.5), START(곡 시작 위치 초, 기본 0)
"""
import json, os, subprocess, sys
import numpy as np

SR = 48000


def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))


def read(p, ss=0.0, t=None, ch=2):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(ss)] + (["-t", str(t)] if t else []) + ["-i", p, "-vn", "-ac", str(ch), "-ar", str(SR), "-f", "f32le", "-"]
    a = np.frombuffer(subprocess.check_output(cmd), np.float32)
    return a.reshape(-1, ch).copy()


def music_bed(spec, T):
    """spec: 음악 파일 하나, 또는 music.json (구간별 곡). 반환: (n,2) 배열."""
    n = int(T * SR); bed = np.zeros((n, 2), np.float32)
    if spec.endswith(".json"):
        cues = json.load(open(spec))
        base = os.environ.get("MUSIC_DIR", "music")
        for c in cues:
            a, b = float(c["from"]), min(float(c["to"]), T)
            if b <= a: continue
            f = c["track"] if c["track"].endswith(".mp3") else os.path.join(base, c["track"] + ".mp3")
            seg = loop(read(f, float(c.get("offset", 0))), int((b - a) * SR))
            seg *= 10 ** (float(c.get("gain_db", 0)) / 20)
            fade(seg, 2.0 if a > 0 else 0.5, 2.0)
            i = int(a * SR); bed[i:i + len(seg)] += seg[: n - i]
    else:
        seg = loop(read(spec, float(os.environ.get("START", 0))), n)
        fade(seg, 0.4, 1.5); bed[:] = seg
    return bed


def loop(a, n):
    if len(a) >= n:
        return a[:n].copy()
    k = int(np.ceil(n / len(a)))
    x = np.concatenate([a] * k)[:n]
    return x


def fade(a, fi, fo):
    ni, no = int(fi * SR), int(fo * SR)
    if ni: a[:ni] *= np.linspace(0, 1, ni)[:, None]
    if no: a[-no:] *= np.linspace(1, 0, no)[:, None]


def voice_mask(v, gap):
    """목소리 있는 곳 1, 없는 곳 0 (짧은 틈은 메움)."""
    mono = np.abs(v).mean(1)
    hop = int(0.02 * SR)
    env = np.array([mono[i:i + hop].max() if i < len(mono) else 0 for i in range(0, len(mono), hop)])
    th = max(0.01, np.percentile(env[env > 0], 60) * 0.12) if (env > 0).any() else 1
    on = env > th
    # 짧은 틈 메우기
    g = int(gap / 0.02); i = 0
    idx = np.where(on)[0]
    for a, b in zip(idx[:-1], idx[1:]):
        if 1 < b - a <= g:
            on[a:b] = True
    m = np.repeat(on.astype(np.float32), hop)[: len(mono)]
    # 부드럽게 (0.6초 경사)
    k = int(0.6 * SR); ker = np.ones(k, np.float32) / k
    return np.convolve(m, ker, mode="same")


def main(video, spec, out):
    T = dur(video)
    v = read(video)
    bed = music_bed(spec, T)[: len(v)]
    if len(bed) < len(v):
        bed = np.vstack([bed, np.zeros((len(v) - len(bed), 2), np.float32)])
    base_db = float(os.environ.get("MUSIC_DB", -9)); duck_db = float(os.environ.get("DUCK_DB", -8))
    m = voice_mask(v, float(os.environ.get("GAP", 1.5)))
    # 음악 크기를 목소리 크기 기준으로 맞춤 (대사 없을 때 목소리보다 base_db, 대사 중엔 base_db+duck_db)
    vr = np.sqrt(np.mean(v[m > 0.5] ** 2)) + 1e-9 if (m > 0.5).any() else 0.1
    mr = np.sqrt(np.mean(bed[np.abs(bed).max(1) > 1e-4] ** 2)) + 1e-9
    bed *= vr * 10 ** (base_db / 20) / mr
    gain = 10 ** ((duck_db * m) / 20)
    mix = v + bed * gain[:, None]
    peak = np.abs(mix).max()
    if peak > 0.97:
        mix *= 0.97 / peak
    wav = out + ".mix.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", wav], input=mix.astype(np.float32).tobytes(), check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-shortest", out], check=True)
    os.remove(wav)
    print("음악 완료", out)


if __name__ == "__main__":
    main(*sys.argv[1:4])
