"""힉스필드 사진 편집: 원본 사진에서 사람만 바꾸기 (제품·배경 유지).
사용: python3 pipeline/hf_edit.py jobs/<작업>   (jobs/<작업>/hfedit.json 필요)
hfedit.json: {"faces": {"KW": "인물 묘사(영어)"},          # 기준 얼굴(없으면 soul/cinema 로 먼저 그림)
              "shots": [{"id": "hero", "src": "orig/hero.png", "faces": ["KW"], "prompt": "...", "aspect_ratio": "9:16"}],
              "endpoints": ["/nano-banana-pro/edit", ...]}   # 선택: 시도 순서
결과: hf_edit/<id>.jpg, hf_edit/faces/<KW>.jpg, hf_edit/log.json"""
import json, os, sys, time, urllib.request
import requests

key = os.environ.get("HF_KEY", "").strip()
if not key and os.environ.get("HF_API_KEY_ID"):
    key = os.environ["HF_API_KEY_ID"].strip() + ":" + os.environ.get("HF_API_KEY_SECRET", "").strip()
if not key:
    sys.exit("HF_KEY 없음")
KID, KSEC = (key.split(":", 1) + [""])[:2]
HOSTS = ["https://platform.higgsfield.ai", "https://api.higgsfield.ai"]
HDRS = [{"Authorization": f"Key {key}"}, {"hf-api-key": KID, "hf-secret": KSEC}]
job = sys.argv[1].rstrip("/"); cfg = json.load(open(f"{job}/hfedit.json", encoding="utf-8"))
out = f"{job}/hf_edit"; os.makedirs(f"{out}/faces", exist_ok=True)
logp = f"{out}/log.json"; log = json.load(open(logp)) if os.path.exists(logp) else {}
log.setdefault("calls", []); log.setdefault("urls", {})
def save(): json.dump(log, open(logp, "w"), ensure_ascii=False, indent=1)

def call(method, path, body=None, timeout=60):
    last = None
    for host in HOSTS:
        for h in HDRS:
            url = path if path.startswith("http") else host + path
            try:
                r = requests.request(method, url, json=body, headers={**h, "Content-Type": "application/json", "User-Agent": "news-shorts/1.0"}, timeout=timeout)
            except requests.RequestException as e:
                last = (url, 0, str(e)); continue
            if method == "POST":
                log["calls"].append({"url": url, "code": r.status_code, "body": r.text[:300], "sent": {k: (v if k != "prompt" else v[:60]) for k, v in (body or {}).items()}})
            if r.status_code < 300:
                return r.json() if r.text else {}
            last = (url, r.status_code, r.text[:300])
            if r.status_code in (400, 404, 422) and host == HOSTS[0]:
                break      # 인증 문제가 아니면 다른 인증 방식은 의미 없음
            if path.startswith("http"): break
    raise RuntimeError(f"{method} {path} 실패: {last}")

def upload(path):
    if path in log["urls"]: return log["urls"][path]
    ct = "image/jpeg" if path.endswith(".jpg") else "image/png"
    u = call("POST", "/files/generate-upload-url", {"content_type": ct})
    requests.put(u["upload_url"], data=open(path, "rb").read(), headers=u.get("upload_headers", {"Content-Type": ct}), timeout=120).raise_for_status()
    log["urls"][path] = u["public_url"]; save(); return u["public_url"]

def wait(st, limit=900):
    t0 = time.time()
    while True:
        s = call("GET", st)
        if s.get("status") in ("completed", "failed", "nsfw", "canceled"): return s
        if time.time() - t0 > limit: raise RuntimeError("시간 초과")
        time.sleep(6)

def run(path, body):
    r = call("POST", path, body)
    st = r.get("status_url") or (f"/requests/{r['request_id']}/status" if r.get("request_id") else None)
    s = wait(st) if st and r.get("status") != "completed" else r
    if s.get("status") != "completed": raise RuntimeError(f"{path} 상태 {s.get('status')}: {json.dumps(s)[:200]}")
    return s

def img_url(s):
    return (s.get("images") or [{}])[0].get("url") or (s.get("image") or {}).get("url") or (s.get("output") or [None])[0]

def fetch(url, dst):
    req = urllib.request.Request(url, headers={"User-Agent": "news-shorts/1.0"})
    with urllib.request.urlopen(req, timeout=120) as r, open(dst, "wb") as f: f.write(r.read())

# 시도할 편집 모델과 요청 모양 (문서가 모델마다 달라서 차례로)
def bodies(prompt, urls, ar):
    yield {"prompt": prompt, "image_urls": urls, "aspect_ratio": ar, "num_images": 1}
    yield {"prompt": prompt, "image_urls": urls}
    yield {"prompt": prompt, "input_images": [{"type": "image_url", "image_url": u} for u in urls], "aspect_ratio": ar}
    yield {"prompt": prompt, "image_url": urls[0], "num_images": 1}
EPS = cfg.get("endpoints") or ["/nano-banana-pro/edit", "/google/nano-banana-pro/edit", "/nano-banana/edit", "/nano-banana-2/edit",
                               "/bytedance/seedream/v4.5/edit", "/bytedance/seedream/v4/edit", "/seedream/v4/edit", "/reve/edit"]

def edit(prompt, urls, ar):
    good = log.get("works")
    order = ([tuple(good)] if good else []) + [(e, i) for e in EPS for i in range(4)]
    last = ""
    for ep, bi in order:
        body = list(bodies(prompt, urls, ar))[bi]
        try:
            s = run(ep, body)
            u = img_url(s)
            if u:
                log["works"] = [ep, bi]; save(); return ep, u
            last = "주소 없음 " + json.dumps(s)[:200]
        except RuntimeError as e:
            last = str(e)[:300]
            if "404" in last and bi == 0:   # 없는 모델이면 다른 모양 시도도 건너뜀
                continue
    raise RuntimeError(last)

# 1) 기준 얼굴
for name, desc in cfg.get("faces", {}).items():
    p = f"{out}/faces/{name}.jpg"
    if os.path.exists(p): continue
    try:
        s = run("/higgsfield-ai/soul/cinema", {"prompt": f"Photorealistic portrait photo of {desc}, front-facing, head and shoulders, soft natural light, plain light background, wearing a plain white t-shirt",
                                                 "aspect_ratio": "3:4", "resolution": "1080p", "batch_size": 1})
        fetch(img_url(s), p); print("기준 얼굴", name, flush=True)
    except Exception as e:
        log.setdefault("errors", {})[name] = str(e)[:300]; print("기준 얼굴 실패", name, e, flush=True)
    save()

# 2) 편집
for sh in cfg["shots"]:
    dst = f"{out}/{sh['id']}.jpg"
    if os.path.exists(dst): continue
    try:
        urls = [upload(f"{job}/{sh['src']}")] + [upload(f"{out}/faces/{f}.jpg") for f in sh.get("faces", []) if os.path.exists(f"{out}/faces/{f}.jpg")]
        ep, u = edit(sh["prompt"], urls, sh.get("aspect_ratio", "auto"))
        fetch(u, dst); log.setdefault("done", {})[sh["id"]] = ep
        print("편집", sh["id"], ep, flush=True)
    except Exception as e:
        log.setdefault("errors", {})[sh["id"]] = str(e)[:400]; print("편집 실패", sh["id"], e, flush=True)
    save()
