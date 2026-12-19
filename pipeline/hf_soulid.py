"""힉스필드 Soul ID(등장인물 얼굴 고정): 인물 사진들로 캐릭터 학습 → 그 캐릭터로 그림 생성.
사용: python3 pipeline/hf_soulid.py jobs/<작업>   (jobs/<작업>/soulid.json 필요)
soulid.json: {"style": "...", "aspect_ratio": "9:16", "strength": 1,
  "chars": {"MOM": {"images": ["refs/MOM.png", "img/s01.jpg"], "desc": "..."}},
  "tests": [{"id": "t_mom1", "char": "MOM", "prompt": "..."}]}
결과: soulid_out/chars.json (캐릭터 번호), soulid_out/<id>.jpg, soulid_out/log.json (응답 기록)"""
import json, os, sys, time
import requests

key = os.environ.get("HF_KEY", "").strip()
if not key and os.environ.get("HF_API_KEY_ID"):
    key = os.environ["HF_API_KEY_ID"].strip() + ":" + os.environ.get("HF_API_KEY_SECRET", "").strip()
if not key:
    sys.exit("HF_KEY 없음")
KID, KSEC = (key.split(":", 1) + [""])[:2]
HOSTS = ["https://platform.higgsfield.ai", "https://api.higgsfield.ai"]
HDRS = [{"Authorization": f"Key {key}"}, {"hf-api-key": KID, "hf-secret": KSEC}]
job = sys.argv[1].rstrip("/"); cfg = json.load(open(f"{job}/soulid.json", encoding="utf-8"))
out = f"{job}/soulid_out"; os.makedirs(out, exist_ok=True)
logp = f"{out}/log.json"; log = json.load(open(logp)) if os.path.exists(logp) else {"calls": []}
cp = f"{out}/chars.json"; chars = json.load(open(cp)) if os.path.exists(cp) else {}
def save():
    json.dump(log, open(logp, "w"), ensure_ascii=False, indent=1); json.dump(chars, open(cp, "w"), ensure_ascii=False, indent=1)

def call(method, path, body=None, timeout=60):
    """주소·인증 방식 조합을 차례로 시도 (문서마다 달라서)"""
    last = None
    for host in HOSTS:
        for h in HDRS:
            url = path if path.startswith("http") else host + path
            try:
                r = requests.request(method, url, json=body, headers={**h, "Content-Type": "application/json", "User-Agent": "news-shorts/1.0"}, timeout=timeout)
            except requests.RequestException as e:
                last = (url, 0, str(e)); continue
            log["calls"].append({"m": method, "url": url, "auth": list(h)[0], "code": r.status_code, "body": r.text[:400]})
            if r.status_code < 300:
                return r.json() if r.text else {}
            last = (url, r.status_code, r.text[:300])
            if path.startswith("http"): break
    raise RuntimeError(f"{method} {path} 실패: {last}")

def upload(path):
    u = call("POST", "/files/generate-upload-url", {"content_type": "image/jpeg" if path.endswith(".jpg") else "image/png"})
    requests.put(u["upload_url"], data=open(path, "rb").read(), headers=u.get("upload_headers", {"Content-Type": "image/jpeg"}), timeout=120).raise_for_status()
    return u["public_url"]

def wait(fn, limit=1500):
    t0 = time.time()
    while True:
        s = fn()
        st = s.get("status")
        if st in ("completed", "failed", "nsfw", "canceled"): return s
        if time.time() - t0 > limit: raise RuntimeError("시간 초과 " + json.dumps(s)[:200])
        time.sleep(8)

def img_url(s):
    return (s.get("images") or [{}])[0].get("url") or s.get("image", {}).get("url")

def gen(body, paths=None):
    paths = paths or cfg.get("gen_paths", ["/higgsfield-ai/soul/character"])   # cinema 등 다른 모델은 Soul ID를 무시함(시험에서 확인)
    last = ""
    for p in paths:
        try:
            r = call("POST", p, body)
        except RuntimeError as e:
            last = str(e); continue
        st = r.get("status_url") or (f"/requests/{r['request_id']}/status" if r.get("request_id") else None)
        s = wait(lambda: call("GET", st)) if st and r.get("status") not in ("completed",) else r
        if s.get("status") == "completed": return p, s
        last = json.dumps(s)[:300]
    raise RuntimeError(last)


# 1) 캐릭터 학습
for name, c in cfg["chars"].items():
    if chars.get(name, {}).get("status") == "completed": continue
    try:
        if not chars.get(name, {}).get("id"):
            imgs = list(c.get("images", []))
            if not imgs and c.get("ref"):        # 기준 사진이 없으면 먼저 한 장 그림
                rp = f"{out}/ref_{name}.jpg"
                if not os.path.exists(rp):
                    _, s0 = gen({"prompt": f"{c['ref']}. {cfg.get('style', '')}"[:4900], "aspect_ratio": "3:4", "resolution": "1080p", "batch_size": 1},
                                ["/higgsfield-ai/soul/cinema"])
                    open(rp, "wb").write(requests.get(img_url(s0), timeout=120).content)
                imgs = [os.path.relpath(rp, job)]
            urls = [upload(f"{job}/{p}") for p in imgs]
            body = {"name": f"{os.path.basename(job)[:60]}-{name}", "input_images": [{"type": "image_url", "image_url": u} for u in urls]}
            if cfg.get("model_version"): body["model_version"] = cfg["model_version"]
            r = call("POST", "/v1/custom-references", body)
            chars[name] = {"id": r["id"], "status": r.get("status")}; save(); print("학습 시작", name, r.get("id"), flush=True)
        s = wait(lambda: call("GET", f"/v1/custom-references/{chars[name]['id']}"))
        chars[name]["status"] = s.get("status"); chars[name]["thumb"] = s.get("thumbnail_url"); print("학습", name, s.get("status"), flush=True)
    except Exception as e:
        chars.setdefault(name, {})["error"] = str(e)[:400]; print("학습 실패", name, e, flush=True)
    save()

# 2) 시험 그림
for t in cfg.get("tests", []):
    o = f"{out}/{t['id']}.jpg"
    if os.path.exists(o): continue
    ch = chars.get(t["char"], {})
    if ch.get("status") != "completed": print("건너뜀(학습 안 됨)", t["id"]); continue
    body = {"prompt": f"{t['prompt']}. {cfg.get('style', '')}"[:4900], "custom_reference_id": ch["id"],
            "custom_reference_strength": cfg.get("strength", 1), "aspect_ratio": cfg.get("aspect_ratio", "9:16"),
            "resolution": "1080p", "batch_size": 1}
    try:
        p, s = gen(body)
        url = (s.get("images") or [{}])[0].get("url") or s.get("image", {}).get("url")
        open(o, "wb").write(requests.get(url, timeout=120).content); log.setdefault("tests", {})[t["id"]] = p; print("그림", t["id"], p, flush=True)
    except Exception as e:
        log.setdefault("test_errors", {})[t["id"]] = str(e)[:400]; print("그림 실패", t["id"], e, flush=True)
    save()

# 3) 회차 컷: shots → <out>/s{장면}_l{대사}.jpg (인물 컷은 Soul ID, 없는 컷은 일반 cinema)
odir = f"{job}/{cfg.get('out', 'soulid_out')}"; os.makedirs(odir, exist_ok=True)
for t in cfg.get("shots", []):
    a, b = t["id"].split(".")
    o = f"{odir}/s{a}_l{b}.jpg"
    if os.path.exists(o): continue
    ch = chars.get(t["char"], {}) if t.get("char") else None
    if t.get("char") and ch.get("status") != "completed":
        print("건너뜀(학습 안 됨)", t["id"], t["char"], flush=True); continue
    desc = cfg["chars"].get(t.get("char") or "", {}).get("desc", "")
    pr = t["prompt"] if (not desc or "younger" in t["prompt"]) else f"{desc}, {t['prompt']}"   # 나이·외모를 매 컷 명시(없으면 나이가 흔들림)
    body = {"prompt": f"{pr}. {cfg.get('style', '')}"[:4900], "aspect_ratio": cfg.get("aspect_ratio", "16:9"), "resolution": "1080p", "batch_size": 1}
    if ch:
        body.update(custom_reference_id=ch["id"], custom_reference_strength=cfg.get("strength", 1))
    try:
        p, s_ = gen(body, None if ch else ["/higgsfield-ai/soul/cinema"])
        open(o, "wb").write(requests.get(img_url(s_), timeout=120).content); print("컷", t["id"], p, flush=True)
    except Exception as e:
        log.setdefault("shot_errors", {})[t["id"]] = str(e)[:300]; print("컷 실패", t["id"], e, flush=True)
        if "credits" in str(e).lower(): break
    save()
