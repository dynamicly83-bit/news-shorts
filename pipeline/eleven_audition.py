#!/usr/bin/env python3
"""ElevenLabs 한국어 목소리 오디션: 공유 라이브러리에서 한국어 목소리를 찾아 같은 대사로 들어 보기.

사용: python3 pipeline/eleven_audition.py jobs/eleven-audition/audition.json
audition.json: {"roles": {"narrator": {"gender": "female", "age": "middle_aged", "line": "..."}, ...}, "per_role": 4}
결과: jobs/eleven-audition/<역할>_<번호>_<이름>.mp3 와 voices.json (목소리 ID·설명)
"""
import json, os, pathlib, sys, urllib.error, urllib.parse, urllib.request

KEY = os.environ["ELEVENLABS_API_KEY"]; API = "https://api.elevenlabs.io"

EL_MODELS = ("eleven_v4", "eleven_v3", "eleven_multilingual_v2")


def tts_eleven(text, path, voice_id, speed=1.0, model=None):
    last = None
    for m in ([model] if model else []) + [x for x in EL_MODELS if x != model]:
        body = {"text": text, "model_id": m, "language_code": "ko"}
        req = urllib.request.Request(f"{API}/v1/text-to-speech/{voice_id}?output_format=mp3_44100_128", data=json.dumps(body).encode(),
                                     method="POST", headers={"xi-api-key": KEY, "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                open(path, "wb").write(r.read())
            return m
        except urllib.error.HTTPError as e:
            last = RuntimeError(f"{m}: {e.code} {e.read()[:300]!r}")
            print(last)
    raise last


def call(method, path, body=None):
    req = urllib.request.Request(API + path, data=json.dumps(body).encode() if body is not None else None, method=method,
                                 headers={"xi-api-key": KEY, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read() or b"{}")

def shared(gender, age, n):
    q = {"language": "ko", "page_size": 50, "sort": "usage_character_count_1y"}
    if gender: q["gender"] = gender
    if age: q["age"] = age
    vs = call("GET", "/v1/shared-voices?" + urllib.parse.urlencode(q)).get("voices", [])
    return vs[:n]

def main():
    cfg = pathlib.Path(sys.argv[1]); out = cfg.parent; c = json.loads(cfg.read_text(encoding="utf-8"))
    mine = {v["voice_id"] for v in call("GET", "/v2/voices?page_size=100").get("voices", [])}
    rec = {}
    for role, r in c["roles"].items():
        rec[role] = []
        for i, v in enumerate(shared(r.get("gender"), r.get("age"), c.get("per_role", 4)), 1):
            vid = v["voice_id"]
            if vid not in mine:   # 공유 목소리는 내 목록에 추가해야 API로 쓸 수 있음
                try:
                    call("POST", f"/v1/voices/add/{v['public_owner_id']}/{vid}", {"new_name": v["name"][:40]}); mine.add(vid)
                except urllib.error.HTTPError as e:
                    print("추가 실패", v["name"], e.code, e.read()[:200]); continue
            name = "".join(ch for ch in v["name"] if ch.isalnum())[:20]
            p = out / f"{role}_{i}_{name}.mp3"
            try:
                model = tts_eleven(r["line"], p, vid, 1.0)
            except Exception as e:  # noqa: BLE001
                print("생성 실패", v["name"], e); continue
            rec[role].append({"file": p.name, "voice_id": vid, "name": v["name"], "model": model,
                              "desc": v.get("description", "")[:200], "age": v.get("age"), "gender": v.get("gender"), "accent": v.get("accent")})
            print(role, i, v["name"], model)
    (out / "voices.json").write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")

if __name__ == "__main__":
    main()
