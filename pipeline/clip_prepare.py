#!/usr/bin/env python3
"""CC 영상 준비: 라이선스 재확인 -> 내려받기(yt-dlp) -> 받아쓰기(faster-whisper)
결과: clips/<id>/info.json (라이선스·채널 기록), clips/<id>/transcript.json (구간별 자막)
영상 파일은 Release 'clip-<id>' 에 올린다 (워크플로가 처리).
사용: python3 pipeline/clip_prepare.py <youtube_id> <작업폴더>
"""
import datetime as dt
import json
import os
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path


def yt(path, **params):
    params["key"] = os.environ["YOUTUBE_API_KEY"]
    with urllib.request.urlopen("https://www.googleapis.com/youtube/v3/" + path + "?" + urllib.parse.urlencode(params), timeout=30) as r:
        return json.loads(r.read().decode())


def main(vid, work):
    work = Path(work)
    work.mkdir(parents=True, exist_ok=True)
    v = yt("videos", part="snippet,status,statistics,contentDetails", id=vid)["items"][0]
    ch = yt("channels", part="snippet,statistics", id=v["snippet"]["channelId"])["items"][0]
    info = {"id": vid, "url": f"https://www.youtube.com/watch?v={vid}", "title": v["snippet"]["title"],
            "channel": v["snippet"]["channelTitle"], "channel_id": v["snippet"]["channelId"],
            "channel_handle": ch["snippet"].get("customUrl", ""), "channel_subs": int(ch["statistics"].get("subscriberCount", 0) or 0),
            "license": v["status"].get("license"), "checked_at": dt.datetime.utcnow().isoformat() + "Z",
            "views": int(v["statistics"].get("viewCount", 0)), "duration": v["contentDetails"]["duration"]}
    if info["license"] != "creativeCommon":
        raise SystemExit(f"CC 라이선스가 아님: {info['license']}")
    out = Path("clips") / vid
    out.mkdir(parents=True, exist_ok=True)
    (out / "info.json").write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding="utf-8")
    if os.environ.get("CHECK_ONLY") == "1":   # 받기 직전 라이선스만 다시 확인 (cc-check.yml)
        print(json.dumps({"id": vid, "license": info["license"], "checked_at": info["checked_at"]}, ensure_ascii=False))
        return
    src = work / f"{vid}.mp4"
    if not src.exists():   # 보통은 맥에서 받아 Release 로 올린 파일을 쓴다 (서버에서는 유튜브가 자주 막음)
      subprocess.run(["yt-dlp", "-f", "bv*[height<=1080][ext=mp4]+ba[ext=m4a]/b[ext=mp4]/b", "--merge-output-format", "mp4",
                    "-o", str(src), info["url"]], check=True)
    wav = work / f"{vid}.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-ac", "1", "-ar", "16000", str(wav)], check=True)
    from faster_whisper import WhisperModel
    model = WhisperModel("small", device="cpu", compute_type="int8")
    import wave, numpy as np
    with wave.open(str(wav)) as w:   # 파일 대신 소리 배열을 넘긴다 (av 라이브러리 버전 문제 회피)
        audio = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    segs, _ = model.transcribe(audio, language="ko", vad_filter=True, word_timestamps=True, beam_size=1)
    rows = []
    for s in segs:
        rows.append({"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip(),
                     "words": [{"s": round(w.start, 2), "e": round(w.end, 2), "w": w.word} for w in (s.words or [])]})
    (out / "transcript.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "transcript.txt").write_text("\n".join(f'[{r["start"]:7.2f}-{r["end"]:7.2f}] {r["text"]}' for r in rows), encoding="utf-8")
    print(json.dumps({"id": vid, "segments": len(rows), "file": str(src)}, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
