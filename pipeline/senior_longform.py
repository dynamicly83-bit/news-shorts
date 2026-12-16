"""시니어 사연 롱폼: jobs/<작업>/longform.json -> 인물별 목소리(HeyGen) + 장면 사진(Pixabay) -> 16:9 영상

1) 인물별 목소리 정하기: longform.json voices.<화자>.voice_id 가 있으면 그대로,
   없으면 HeyGen 목소리 디자인(voices.<화자>.prompt 설명)으로 인물마다 서로 다른 목소리를 찾아 배정.
   정한 결과는 jobs/<작업>/casting.json 에 남김 (마음에 안 들면 voice_id 를 longform.json 에 적고 다시 실행).
2) 대사마다 그 화자 목소리로 voice/s{장면}_l{대사}.mp3 생성 (이미 있으면 건너뜀)
3) 장면 사진: images/s{장면}.jpg (scene.image 로 Pixabay 검색, 이미 있으면 건너뜀)
4) render/longform.py 로 렌더 -> <out_dir>/<name>.mp4
사용: python3 pipeline/senior_longform.py jobs/<작업> output
"""
import json, os, pathlib, subprocess, sys, urllib.error, urllib.parse, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))
from make_video import heygen, pixabay  # noqa: E402

FEMALE_HINT = ("여성", "female", "woman")


def list_v3(params):
    out, token = [], None
    for _ in range(10):
        q = dict(params, limit=100)
        if token:
            q["token"] = token
        try:
            d = heygen("GET", "/v3/voices?" + urllib.parse.urlencode(q))
        except RuntimeError as e:
            print("v3 목록 실패", q, e, file=sys.stderr)
            break
        items = d.get("data") or []
        if isinstance(items, dict):
            items = items.get("voices", [])
        for v in items:
            out.append({"voice_id": v["voice_id"], "name": v.get("name", ""), "gender": (v.get("gender") or "").lower(),
                        "preview": v.get("preview_audio_url") or v.get("preview_audio", "")})
        token = d.get("next_token") or (d.get("pagination") or {}).get("next_token") if isinstance(d, dict) else None
        if not token or not d.get("has_more", True):
            break
    print("v3 목록", params, len(out), file=sys.stderr)
    return out


def list_korean_voices():
    voices = list_v3({"language": "Korean"}) + list_v3({"language": "Multilingual"})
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


def design_voices(prompt, gender, seed, locale=None):
    """HeyGen 목소리 디자인(설명으로 찾기): 최대 3개"""
    body = {"prompt": prompt, "seed": seed}
    if gender:
        body["gender"] = gender
    if locale:
        body["locale"] = locale
    try:
        d = heygen("POST", "/v3/voices", body)
    except RuntimeError as e:
        print("목소리 디자인 실패", e, file=sys.stderr)
        return []
    print("디자인 응답", prompt[:30], gender, seed, json.dumps(d, ensure_ascii=False)[:400], file=sys.stderr)
    data = d.get("data") or {}
    vs = data.get("voices", data) if isinstance(data, dict) else data
    return [{"voice_id": v["voice_id"], "name": v.get("name", ""), "gender": (v.get("gender") or "").lower(),
             "language": v.get("language", ""),
             "preview": v.get("preview_audio_url") or v.get("preview_audio", "")} for v in (vs or []) if v.get("voice_id")]


def korean_native(w, used, found):
    """한국어 원어민 목소리만: 디자인(locale ko-KR) 결과 중 언어가 Korean 인 것, 없으면 한국어 목록에서"""
    cands = []
    for seed in range(6):
        for v in design_voices(w.get("prompt") or w["desc"], w.get("gender"), seed, "ko-KR"):
            found[v["voice_id"]] = v
            if "korean" in v["language"].lower() and v["voice_id"] not in used:
                cands.append(v)
        if len(cands) >= 3:
            break
    if not cands:
        for v in list_v3({"language": "Korean", "gender": w.get("gender") or "female"}):
            v["language"] = "Korean"
            found[v["voice_id"]] = v
            if v["voice_id"] not in used:
                cands.append(v)
    print("한국어 원어민 후보", [(c["name"], c["language"]) for c in cands], file=sys.stderr)
    return cands


EL_API = "https://api.elevenlabs.io"
REG = pathlib.Path(__file__).resolve().parent.parent / "jobs" / "senior-voices.json"   # 회차가 바뀌어도 같은 역할은 같은 목소리


def eleven_call(method, path, body=None):
    req = urllib.request.Request(EL_API + path, data=json.dumps(body).encode() if body is not None else None, method=method,
                                 headers={"xi-api-key": os.environ["ELEVENLABS_API_KEY"], "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"ElevenLabs {method} {path}: {e.code} {e.read()[:300]!r}") from None


def el_age(w):
    """나이 → ElevenLabs 나이 구분 (young / middle_aged / old)"""
    a = w.get("age")
    if a is None:
        import re
        m = re.search(r"\((\d+)\)", w.get("name", "")); a = int(m.group(1)) if m else 50
    return "young" if a < 38 else "middle_aged" if a < 62 else "old"


def eleven_pick(w, used):
    """한국어 원어민 목소리 중 성별·나이대가 맞는 것을 자동으로 고른다. 고정 역할(fixed)은 다음 회차에도 같은 목소리."""
    reg = json.loads(REG.read_text(encoding="utf-8")) if REG.exists() else {}
    if w.get("fixed") and w["fixed"] in reg:
        return reg[w["fixed"]]
    gender, age = w.get("gender") or "female", el_age(w)
    q = {"language": "ko", "gender": gender, "age": age, "page_size": 50, "sort": "usage_character_count_1y"}
    vs = eleven_call("GET", "/v1/shared-voices?" + urllib.parse.urlencode(q)).get("voices", [])
    vs = [v for v in vs if (v.get("language") == "ko") and v["voice_id"] not in used]
    if not vs:
        raise SystemExit(f"{w.get('name')}: 맞는 한국어 목소리를 못 찾음 ({gender}, {age})")
    v = vs[0]
    mine = {x["voice_id"] for x in eleven_call("GET", "/v2/voices?page_size=100").get("voices", [])}
    if v["voice_id"] not in mine:     # 공유 목소리는 내 목록에 넣어야 API로 쓸 수 있음
        eleven_call("POST", f"/v1/voices/add/{v['public_owner_id']}/{v['voice_id']}", {"new_name": v["name"][:40]})
    rec = {"voice_id": v["voice_id"], "name": v["name"], "gender": gender, "age": age, "accent": v.get("accent", "")}
    if w.get("fixed"):
        reg[w["fixed"]] = rec; REG.write_text(json.dumps(reg, ensure_ascii=False, indent=1), encoding="utf-8")
    print("ElevenLabs 배정:", w.get("name"), rec, file=sys.stderr)
    return rec


def cast(ep, job):
    want = ep["voices"]
    chosen = {k: v["voice_id"] for k, v in want.items() if v.get("voice_id")}
    prev = job / "casting.json"            # 이미 정한 목소리가 있으면 그대로 (다시 만들 때 목소리가 바뀌지 않게)
    if prev.exists():
        for k, v in json.loads(prev.read_text(encoding="utf-8")).items():
            if k in want and k not in chosen and isinstance(v, dict) and v.get("voice_id"):
                chosen[k] = v["voice_id"]
    used = set(chosen.values())
    found = {}
    order = sorted(want, key=lambda k: -sum(1 for s in ep["scenes"] for l in s["lines"] if l["speaker"] == k))
    for k in order:
        if k in chosen:
            continue
        w = want[k]
        if w.get("provider") == "elevenlabs":
            v = eleven_pick(w, used)
            chosen[k] = v["voice_id"]; used.add(chosen[k]); found[chosen[k]] = v
            continue
        if w.get("native_korean"):
            cands = korean_native(w, used, found)
            if cands:
                chosen[k] = cands[0]["voice_id"]
                used.add(chosen[k])
                found["_cands_" + k] = cands
                continue
        tries = [(w.get("prompt") or w["desc"], w.get("gender"), sd) for sd in range(3)] + \
                [(w.get("prompt") or w["desc"], None, sd) for sd in range(2)]
        for prompt, gender, seed in tries:
            for v in design_voices(prompt, gender, seed):
                found[v["voice_id"]] = v
                if v["voice_id"] not in used:
                    chosen[k] = v["voice_id"]
                    break
            if k in chosen:
                break
        if k not in chosen:   # 디자인이 안 되면 한국어 목록에서
            for v in list_korean_voices():
                found[v["voice_id"]] = v
                if v["voice_id"] not in used and (not w.get("gender") or v["gender"].startswith(w["gender"][0])):
                    chosen[k] = v["voice_id"]
                    break
        if k not in chosen:
            raise SystemExit(f"{k} 에게 줄 다른 목소리를 찾지 못했습니다")
        used.add(chosen[k])
    info = {k: {"name": want[k]["name"], "voice_id": chosen[k],
                "heygen_name": found.get(chosen[k], {}).get("name", ""), "provider": want[k].get("provider", "heygen"),
                "preview": found.get(chosen[k], {}).get("preview", "")} for k in want}
    for k in want:
        if found.get("_cands_" + k):
            info["_후보_" + k] = found["_cands_" + k]
    (job / "casting.json").write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding="utf-8")
    print("배정:", {k: v["heygen_name"] for k, v in info.items() if isinstance(v, dict)}, file=sys.stderr)
    return chosen


EL_MODELS = ("eleven_v4", "eleven_v3", "eleven_multilingual_v2")       # 대사: 1글자 1크레딧, 감정 표현 최상
EL_CHEAP = ("eleven_v4_turbo", "eleven_flash_v2_5", "eleven_turbo_v2_5")  # 해설: 1글자 0.5크레딧
EL_DEFAULT = {"narrator": "eleven_v4_turbo"}                              # 역할별 기본 모델 (나머지 인물 대사는 v4)


def tts_eleven(text, path, voice_id, speed=1.0, model=None):
    """ElevenLabs 음성 (키: ELEVENLABS_API_KEY). 모델은 v4 → v3 → multilingual v2 순서로 시도."""
    key = os.environ["ELEVENLABS_API_KEY"]; last = None
    chain = EL_CHEAP if model in EL_CHEAP else EL_MODELS       # 저렴한 모델이 안 되면 저렴한 쪽에서만 대체
    for m in ([model] if model else []) + [x for x in chain if x != model]:
        body = {"text": text, "model_id": m, "language_code": "ko"}
        if speed and abs(speed - 1.0) > 0.01:
            body["voice_settings"] = {"speed": speed}
        req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}?output_format=mp3_44100_128",
                                     data=json.dumps(body).encode(), method="POST",
                                     headers={"xi-api-key": key, "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                open(path, "wb").write(r.read())
            return m
        except urllib.error.HTTPError as e:
            last = RuntimeError(f"ElevenLabs {m}: {e.code} {e.read()[:300]!r}")
    raise last


def tts(text, path, voice, speed, provider="heygen", model=None):
    if provider == "elevenlabs":
        return tts_eleven(text, path, voice, speed, model)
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
                vc = ep["voices"][ln["speaker"]]; tts(ln["text"], p, voices[ln["speaker"]], vc.get("speed", 1.0), vc.get("provider", "heygen"), vc.get("model") or EL_DEFAULT.get(ln["speaker"], "eleven_v4"))
        img = job / "images" / f"s{si}.jpg"
        has_shots = any(l.get("shot") for s2 in ep["scenes"] for l in s2["lines"])
        if not img.exists() and sc.get("image") and not has_shots:
            fn, _ = pixabay(sc["image"], job / "images", used)
            if fn:
                (job / "images" / fn).rename(img)
        print(f"장면 {si} 재료 준비", file=sys.stderr)
    if any(l.get("shot") for s2 in ep["scenes"] for l in s2["lines"]):
        if not (os.environ.get("OPENAI_API_KEY") or os.environ.get("GEMINI_API_KEY")):
            print(json.dumps({"status": "대기", "reason": "AI 그림 키(OPENAI_API_KEY 또는 GEMINI_API_KEY)가 없어 목소리만 만들고 멈춤"},
                             ensure_ascii=False))
            sys.exit(3)
        import gen_images
        sys.argv = ["gen_images.py", str(job)]
        gen_images.main()
    env = dict(os.environ, LF_FILE="longform.json", LF_OUT=str(out.resolve()))
    subprocess.run([sys.executable, str(ROOT / "render" / "longform.py"), str(job)], check=True, env=env,
                   stdout=sys.stderr)
    mp4 = out / f"{ep['name']}.mp4"
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp4)],
                               capture_output=True, text=True).stdout.strip())
    mt = out / f"{ep['name']}.music.txt"
    music = mt.read_text(encoding="utf-8").splitlines() if mt.exists() else []
    print(json.dumps({"name": ep["name"], "title": ep["title"], "minutes": round(dur / 60, 1), "music_credit": music},
                     ensure_ascii=False))


if __name__ == "__main__":
    main()
