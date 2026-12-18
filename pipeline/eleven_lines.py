"""jobs/<작업>/eleven.json 의 문장들을 ElevenLabs 목소리로 만든다 → jobs/<작업>/voice/voice_NN.wav
eleven.json: {"voice_id": "(선택)", "pick": {"gender":"male","age":"middle_aged","words":["deep","trailer"]},
              "model": "eleven_v4", "speed": 1.0, "stability": 0.35, "lines": [...]}"""
import json, os, subprocess, sys, urllib.request, urllib.error, urllib.parse
job = sys.argv[1]; cfg = json.load(open(os.path.join(job, "eleven.json")))
KEY = os.environ["ELEVENLABS_API_KEY"]; API = "https://api.elevenlabs.io"
def call(method, path, body=None):
    req = urllib.request.Request(API + path, data=json.dumps(body).encode() if body is not None else None, method=method,
                                 headers={"xi-api-key": KEY, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r: return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e: raise RuntimeError(f"{method} {path}: {e.code} {e.read()[:300]!r}") from None
vid = cfg.get("voice_id")
if not vid:
    p = cfg.get("pick", {}); q = {"language": "ko", "gender": p.get("gender", "male"), "page_size": 100, "sort": "usage_character_count_1y"}
    if p.get("age"): q["age"] = p["age"]
    vs = call("GET", "/v1/shared-voices?" + urllib.parse.urlencode(q)).get("voices", [])
    words = [w.lower() for w in p.get("words", [])]
    def score(v):
        txt = " ".join(str(v.get(k, "")) for k in ("name", "description", "descriptive", "use_case")).lower()
        return sum(3 for w in words if w in txt) + (2 if v.get("use_case") in ("narrative_story", "advertisement", "entertainment_tv") else 0)
    if p.get("name"):
        vs = [v for v in vs if p["name"].lower() in v["name"].lower()] or vs
    vs.sort(key=score, reverse=True)
    print("후보:", [(v["name"], v.get("use_case"), score(v)) for v in vs[:8]])
    v = vs[0]; vid = v["voice_id"]
    try: call("POST", f"/v1/voices/add/{v['public_owner_id']}/{vid}", {"new_name": v["name"][:40]})
    except RuntimeError as e: print("추가:", str(e)[:120])
    cfg["voice_id"] = vid; cfg["voice_name"] = v["name"]
    json.dump(cfg, open(os.path.join(job, "eleven.json"), "w"), ensure_ascii=False, indent=1)
print("목소리", cfg.get("voice_name"), vid)
out = os.path.join(job, "voice"); os.makedirs(out, exist_ok=True)
for i, t in enumerate(cfg["lines"], 1):
    wav = os.path.join(out, f"voice_{i:02d}.wav")
    if os.path.exists(wav): continue
    ln = t if isinstance(t, dict) else {"text": t}   # 문장마다 목소리를 다르게: {"text","voice_id","model","stability","style","speed"}
    lv = ln.get("voice_id", vid)
    body = {"text": ln["text"], "model_id": ln.get("model", cfg.get("model", "eleven_v4")), "language_code": "ko",
            "voice_settings": {"stability": ln.get("stability", cfg.get("stability", 0.35)), "similarity_boost": 0.8,
                               "style": ln.get("style", cfg.get("style", 0.5)), "speed": ln.get("speed", cfg.get("speed", 1.0))}}
    req = urllib.request.Request(f"{API}/v1/text-to-speech/{lv}?output_format=mp3_44100_128", data=json.dumps(body).encode(), method="POST",
                                 headers={"xi-api-key": KEY, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=180) as r: open("/tmp/_v.mp3", "wb").write(r.read())
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "/tmp/_v.mp3", "-ar", "48000", "-ac", "1", wav], check=True); print("만듦", wav)
