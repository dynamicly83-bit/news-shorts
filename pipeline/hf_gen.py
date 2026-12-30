"""힉스필드(Higgsfield) API로 실사 그림과 짧은 움직이는 영상을 만든다.
사용: python3 pipeline/hf_gen.py jobs/<작업>   (jobs/<작업>/hf.json 필요)
hf.json: {"style": "...", "chars": {"NAME": "설명"}, "image_model": "soul/cinema",
          "items": [{"id":"1.2","prompt":"...","video":{"prompt":"...","duration":5}}]}
결과: jobs/<작업>/hf_out/<id>.jpg, <id>.mp4 (이미 있으면 건너뜀), hf_out/log.json
"""
import json, os, sys, time, urllib.request, urllib.error

API = "https://api.higgsfield.ai"
key = os.environ.get("HF_KEY", "").strip()
if not key and os.environ.get("HF_API_KEY_ID"):
    key = os.environ["HF_API_KEY_ID"].strip() + ":" + os.environ.get("HF_API_KEY_SECRET", "").strip()
if not key:
    sys.exit("HF_KEY 비밀키가 없습니다")
H = {"Authorization": f"Key {key}", "Content-Type": "application/json", "User-Agent": "news-shorts/1.0"}


def call(method, url, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url if url.startswith("http") else API + url, data=data, headers=H, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode() or "{}")
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{e.code} {e.read().decode()[:500]}")


def run(path, body, limit=900):
    r = call("POST", path, body)
    st_url = r.get("status_url") or f"{API}/requests/{r['request_id']}/status"
    t0 = time.time()
    while True:
        s = call("GET", st_url)
        if s.get("status") in ("completed", "failed", "nsfw", "canceled"):
            return s
        if time.time() - t0 > limit:
            raise RuntimeError("시간 초과")
        time.sleep(4)


def fetch(url, out):
    req = urllib.request.Request(url, headers={"User-Agent": "news-shorts/1.0"})
    with urllib.request.urlopen(req, timeout=120) as r, open(out, "wb") as f:
        f.write(r.read())


job = sys.argv[1].rstrip("/")
cfg = json.load(open(f"{job}/hf.json"))
out = f"{job}/hf_out"; os.makedirs(out, exist_ok=True)
logp = f"{out}/log.json"
log = json.load(open(logp)) if os.path.exists(logp) else {}
chars = cfg.get("chars", {})
style = cfg.get("style", "")
model = cfg.get("image_model", "soul/cinema")


def expand(p):
    for k, v in chars.items():
        p = p.replace(k, f"{k.title()} ({v})")
    return p


for it in cfg["items"]:
    i = it["id"]; img = f"{out}/{i}.jpg"; vid = f"{out}/{i}.mp4"
    try:
        if not os.path.exists(img):
            body = {"prompt": (expand(it["prompt"]) + ". " + style)[:4900], "aspect_ratio": cfg.get("aspect_ratio", "16:9"),
                    "resolution": cfg.get("resolution", "1080p"), "batch_size": 1}
            if "seed" in it: body["seed"] = it["seed"]
            s = run(f"/higgsfield-ai/{model}", body)
            if s.get("status") != "completed":
                raise RuntimeError("그림 실패: " + s.get("status", "?"))
            url = s["images"][0]["url"]; fetch(url, img)
            log.setdefault(i, {})["image_url"] = url
            print("그림", i, flush=True)
        v = it.get("video")
        if v and not os.path.exists(vid):
            src = log.get(i, {}).get("image_url")
            if not src:
                # 예전에 만든 그림이면 다시 올려서 주소 받기
                u = call("POST", "/files/generate-upload-url", {"content_type": "image/jpeg"})
                req = urllib.request.Request(u["upload_url"], data=open(img, "rb").read(), method="PUT",
                                             headers=u.get("upload_headers", {"Content-Type": "image/jpeg"}))
                urllib.request.urlopen(req, timeout=120).read(); src = u["public_url"]
            models = [v["model"]] if v.get("model") else ["/pixverse/v6/image-to-video", "/lightricks/ltx-2.5/image-to-video/fast"]
            s = {}
            for m in models:
                if "ltx" in m:
                    body = {"prompt": v["prompt"], "image_url": src, "duration": 6, "resolution": "720p",
                            "aspect_ratio": "16:9", "generate_audio": False, "camera_movement": v.get("camera", "dolly_in")}
                elif "kling" in m:   # 클링: 정해진 칸만 받음
                    body = {"prompt": v["prompt"][:2400], "image_url": src, "duration": v.get("duration", 5),
                            "resolution": v.get("resolution", "1080p")}
                else:
                    body = {"prompt": v["prompt"], "image_url": src, "duration": v.get("duration", 5),
                            "resolution": v.get("resolution", "720p"), "generate_audio": False}
                try:
                    s = run(m, body, 1500)
                except Exception as e:
                    s = {"status": "error", "detail": str(e)}
                print("영상 응답", i, m, json.dumps(s, ensure_ascii=False)[:600], flush=True)
                if s.get("status") == "completed":
                    log.setdefault(i, {})["video_model"] = m
                    break
            if s.get("status") != "completed":
                raise RuntimeError("영상 실패: " + json.dumps(s, ensure_ascii=False)[:300])
            fetch(s["video"]["url"], vid)
            log.setdefault(i, {})["video"] = True
            print("영상", i, flush=True)
    except Exception as e:
        print("실패", i, e, flush=True)
        log.setdefault(i, {})["error"] = str(e)[:300]
    json.dump(log, open(logp, "w"), ensure_ascii=False, indent=1)
