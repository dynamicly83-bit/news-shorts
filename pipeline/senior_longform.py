"""시니어 사연 롱폼: jobs/<작업>/longform.json -> 인물별 목소리(HeyGen) + 장면 사진(Pixabay) -> 16:9 영상

1) 인물별 목소리 정하기: longform.json voices.<화자>.voice_id 가 있으면 그대로,
   없으면 HeyGen 한국어 목소리 목록에서 성별·나이 설명에 맞춰 서로 다른 목소리를 자동 배정.
   정한 결과는 jobs/<작업>/casting.json 에 남김 (마음에 안 들면 voice_id 를 longform.json 에 적고 다시 실행).
2) 대사마다 그 화자 목소리로 voice/s{장면}_l{대사}.mp3 생성 (이미 있으면 건너뜀)
3) 장면 사진: images/s{장면}.jpg (scene.image 로 Pixabay 검색, 이미 있으면 건너뜀)
4) render/longform.py 로 렌더 -> <out_dir>/<name>.mp4
사용: python3 pipeline/senior_longform.py jobs/<작업> output
"""
import json, os, pathlib, subprocess, sys, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))
from make_video import heygen, pixabay  # noqa: E402

FEMALE_HINT = ("여성", "female", "woman")


def list_korean_voices():
    voices = []
    for path in ("/v2/voices",):
        try:
            d = heygen("GET", path)
        except RuntimeError as e:
            print("목소리 목록 실패", path, e, file=sys.stderr)
            continue
        for v in (d.get("data") or {}).get("voices", []) or []:
            lang = (v.get("language") or "").lower()
            if "korean" in lang or lang.startswith("ko"):
                voices.append({"voice_id": v["voice_id"], "name": v.get("name", ""),
                               "gender": (v.get("gender") or "").lower(),
                               "preview": v.get("preview_audio", "")})
    return voices


def cast(ep, job):
    want = ep["voices"]
    chosen = {k: v["voice_id"] for k, v in want.items() if v.get("voice_id")}
    env_default = os.environ.get("NEWS_VOICE_ID")
    pool = list_korean_voices()
    print(f"HeyGen 한국어 목소리 {len(pool)}개", file=sys.stderr)
    used = set(chosen.values())
    # 말이 많은 화자부터 배정
    order = sorted(want, key=lambda k: -sum(1 for s in ep["scenes"] for l in s["lines"] if l["speaker"] == k))
    for k in order:
        if k in chosen:
            continue
        female = any(h in want[k]["desc"] for h in FEMALE_HINT)
        cands = [v for v in pool if v["voice_id"] not in used and (v["gender"].startswith("f") if female else v["gender"].startswith("m"))]
        if not cands:
            cands = [v for v in pool if v["voice_id"] not in used]
        if cands:
            chosen[k] = cands[0]["voice_id"]
        elif env_default:
            chosen[k] = env_default
        else:
            raise SystemExit(f"{k} 에게 줄 목소리가 없습니다")
        used.add(chosen[k])
    info = {k: {"name": want[k]["name"], "voice_id": chosen[k],
                "heygen_name": next((v["name"] for v in pool if v["voice_id"] == chosen[k]), ""),
                "preview": next((v["preview"] for v in pool if v["voice_id"] == chosen[k]), "")} for k in want}
    info["_korean_voices"] = pool
    (job / "casting.json").write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding="utf-8")
    return chosen


def tts(text, path, voice, speed):
    last = None
    for model in ("heygen-voice-1-turbo", "heygen-voice-1", "heygen-voice-1-turbo-free"):
        try:
            d = heygen("POST", "/v3/models/audio/tts", {"voice_id": voice, "text": text, "language": "ko",
                                                         "model": model, "speed": speed})["data"]
            urllib.request.urlretrieve(d["audio_url"], path)
            return
        except RuntimeError as e:
            last = e
    raise last


def main():
    job = pathlib.Path(sys.argv[1]); out = pathlib.Path(sys.argv[2]); out.mkdir(exist_ok=True)
    ep = json.loads((job / "longform.json").read_text(encoding="utf-8"))
    voices = cast(ep, job)
    (job / "voice").mkdir(exist_ok=True); (job / "images").mkdir(exist_ok=True)
    used = set()
    for si, sc in enumerate(ep["scenes"], 1):
        for li, ln in enumerate(sc["lines"], 1):
            p = job / "voice" / f"s{si}_l{li}.mp3"
            if not p.exists():
                tts(ln["text"], p, voices[ln["speaker"]], ep["voices"][ln["speaker"]].get("speed", 1.0))
        img = job / "images" / f"s{si}.jpg"
        if not img.exists() and sc.get("image"):
            fn, _ = pixabay(sc["image"], job / "images", used)
            if fn:
                (job / "images" / fn).rename(img)
        print(f"장면 {si} 재료 준비", file=sys.stderr)
    env = dict(os.environ, LF_FILE="longform.json", LF_OUT=str(out.resolve()))
    subprocess.run([sys.executable, str(ROOT / "render" / "longform.py"), str(job)], check=True, env=env,
                   stdout=sys.stderr)
    mp4 = out / f"{ep['name']}.mp4"
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp4)],
                               capture_output=True, text=True).stdout.strip())
    print(json.dumps({"name": ep["name"], "title": ep["title"], "minutes": round(dur / 60, 1)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
