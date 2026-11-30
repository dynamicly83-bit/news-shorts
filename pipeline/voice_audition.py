"""한국어 이름 목소리 오디션: 같은 문장을 읽혀서 음높이(F0) 측정 + 들어볼 샘플 모음 만들기
결과: cache/audition/<이름>.mp3, cache/audition/result.json, cache/audition/all.mp3"""
import json, os, re, subprocess, sys, pathlib, urllib.request
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from make_video import heygen

TEXT = "저는 올해 일흔하나, 정순자입니다. 스물여덟에 시집와서 삼십삼 년을 법원 서기로 일했습니다."
PAT = r"[가-힣]|Seoyeon|Soomin|Yejin|Ji-?soo|Hana|Minseo|sunmi|Choi|^Jin |Yuna|Minho|Korean"
out = pathlib.Path("cache/audition"); out.mkdir(parents=True, exist_ok=True)
voices = json.load(open("cache/heygen_voices_ko.json", encoding="utf-8"))


def f0(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                         capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768
    fr, hop, vals = 640, 320, []
    thr = 0.3 * np.sqrt(np.mean(x ** 2))
    for i in range(0, len(x) - fr, hop):
        w = x[i:i + fr] - x[i:i + fr].mean()
        if np.sqrt(np.mean(w ** 2)) < thr:
            continue
        ac = np.correlate(w, w, "full")[fr - 1:]
        lo, hi = 16000 // 400, 16000 // 70
        k = lo + int(np.argmax(ac[lo:hi]))
        if ac[k] > 0.45 * ac[0]:
            vals.append(16000 / k)
    return float(np.median(vals)) if vals else 0.0


res = []
for g in ("female", "male"):
    for v in voices[g]:
        if not re.search(PAT, v["name"]) or "gym" in v["name"] or "inside" in v["name"]:
            continue
        safe = re.sub(r"[^A-Za-z0-9가-힣]+", "_", v["name"]).strip("_")
        p = out / f"{g}_{safe}.mp3"
        try:
            if not p.exists():
                d = heygen("POST", "/v3/models/audio/tts", {"voice_id": v["voice_id"], "text": TEXT, "language": "ko",
                                                             "model": "heygen-voice-1-turbo", "speed": 0.9})["data"]
                urllib.request.urlretrieve(d["audio_url"], p)
            res.append({"name": v["name"], "gender": g, "voice_id": v["voice_id"], "f0": round(f0(p), 1), "file": p.name})
        except Exception as e:
            print("실패", v["name"], e, file=sys.stderr)
res.sort(key=lambda r: (r["gender"], r["f0"]))
json.dump(res, open(out / "result.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for r in res:
    print(r["gender"], r["name"], r["f0"])
