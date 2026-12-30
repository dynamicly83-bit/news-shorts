"""등장인물 얼굴을 컷마다 똑같이 맞추는 그림 만들기 (OpenAI gpt-image).
1) chars 의 인물마다 기준 얼굴 사진 refs/<NAME>.png 를 먼저 만든다.
2) shots 의 컷마다, 그 컷에 나오는 인물의 기준 사진을 함께 넣어(images/edits) 같은 얼굴로 그린다.
사용: python3 pipeline/ref_images.py jobs/<작업>   (jobs/<작업>/refimg.json 필요)
refimg.json: {"style": "...", "size": "portrait|landscape", "quality": "medium",
              "chars": {"MOM": "설명"}, "shots": [{"id": "s01", "chars": ["MOM"], "prompt": "...", "quality": "high"}]}
결과: refs/<NAME>.png, img/<id>.jpg (이미 있으면 건너뜀), img/log.json"""
import base64, io, json, os, sys, time
import requests

KEY = os.environ.get("OPENAI_API_KEY", "").strip()
if not KEY:
    sys.exit("OPENAI_API_KEY 가 없습니다")
H = {"Authorization": f"Bearer {KEY}"}
job = sys.argv[1].rstrip("/")
cfg = json.load(open(f"{job}/refimg.json", encoding="utf-8"))
os.makedirs(f"{job}/refs", exist_ok=True); os.makedirs(f"{job}/img", exist_ok=True)
logp = f"{job}/img/log.json"
log = json.load(open(logp)) if os.path.exists(logp) else {}
style = cfg.get("style", "")
portrait = cfg.get("size", "portrait") == "portrait"
MODELS = [os.environ.get("IMAGE_MODEL") or "gpt-image-2", "gpt-image-1.5", "gpt-image-1"]


import threading
class _Size(threading.local):   # 여러 컷을 동시에 그릴 때 컷마다 따로 기억
    v = None
    def __getitem__(self, i): return self.v
    def __setitem__(self, i, x): self.v = x
SHOT_SIZE = _Size()   # 컷마다 "portrait" | "landscape" | "square" 로 바꿀 수 있음


def size_for(m):
    sz = SHOT_SIZE[0] or ("portrait" if portrait else "landscape")
    if sz == "square":
        return "1024x1024"
    if m.startswith("gpt-image-2"):
        return "864x1536" if sz == "portrait" else "1536x864"
    return "1024x1536" if sz == "portrait" else "1536x1024"


def save(b64, path):
    from PIL import Image
    im = Image.open(io.BytesIO(base64.b64decode(b64))).convert("RGB")
    if path.endswith(".png"):
        im.save(path)
    else:
        im.save(path, quality=92)


DEAD = []   # OpenAI 크레딧이 떨어지면 Gemini 로 (기준 얼굴 사진은 그대로 함께 넣음)


def gemini(prompt, refs, out):
    gk = os.environ.get("GEMINI_API_KEY", "").strip()
    if not gk:
        raise RuntimeError("GEMINI_API_KEY 없음")
    parts = [{"inline_data": {"mime_type": "image/png", "data": base64.b64encode(open(r, "rb").read()).decode()}} for r in refs]
    parts.append({"text": prompt})
    last = ""
    for m in ("gemini-2.5-flash-image", "gemini-3-pro-image-preview"):
        r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent",
                          headers={"x-goog-api-key": gk, "Content-Type": "application/json"},
                          json={"contents": [{"parts": parts}], "generationConfig": {"responseModalities": ["IMAGE"],
                                "imageConfig": {"aspectRatio": "9:16" if portrait else "16:9"}}}, timeout=300)
        if r.status_code == 200:
            for p in r.json()["candidates"][0]["content"]["parts"]:
                inl = p.get("inlineData") or p.get("inline_data")
                if inl:
                    save(inl["data"], out); return m
        last = f"{m} {r.status_code} {r.text[:300]}"; print("실패", last, flush=True)
    raise RuntimeError(last)


def gen(prompt, quality, refs, out):
    if DEAD or os.environ.get("FORCE_GEMINI"):
        return gemini(prompt, refs, out)
    last = ""
    for m in dict.fromkeys(MODELS):
        for attempt in range(2):
            try:
                if refs:
                    files = [("image[]", (os.path.basename(r), open(r, "rb"), "image/png")) for r in refs]
                    data = {"model": m, "prompt": prompt, "size": size_for(m), "quality": quality, "n": "1"}
                    if not m.startswith("gpt-image-2"):
                        data["input_fidelity"] = "high"
                    r = requests.post("https://api.openai.com/v1/images/edits", headers=H, data=data, files=files, timeout=300)
                else:
                    r = requests.post("https://api.openai.com/v1/images/generations", headers={**H, "Content-Type": "application/json"},
                                      json={"model": m, "prompt": prompt, "size": size_for(m), "quality": quality, "n": 1}, timeout=300)
                if r.status_code == 200:
                    save(r.json()["data"][0]["b64_json"], out)
                    return m
                last = f"{m} {r.status_code} {r.text[:300]}"
                print("실패", last, flush=True)
                if "insufficient_quota" in r.text or "credit_balance" in r.text:
                    DEAD.append(1); return gemini(prompt, refs, out)
                if r.status_code in (400, 404) and ("model" in r.text.lower() or "size" in r.text.lower() or "fidelity" in r.text.lower()):
                    break          # 이 모델이 안 되면 다음 모델로
                time.sleep(5)
            except requests.RequestException as e:
                last = str(e); time.sleep(5)
    raise RuntimeError(last)


chars = cfg.get("chars", {})
for name, desc in chars.items():
    p = f"{job}/refs/{name}.png"
    if os.path.exists(p):
        continue
    prompt = (f"Character reference portrait for a drama: {desc}. Front-facing, head and shoulders, neutral soft studio light, "
              f"plain light gray background, clear detailed face. {style}")
    try:
        log.setdefault("refs", {})[name] = gen(prompt, cfg.get("ref_quality", "high"), [], p)
        print("기준 얼굴", name, flush=True)
    except Exception as e:
        log.setdefault("errors", {})[name] = str(e)[:300]; print("기준 얼굴 실패", name, e, flush=True)
    json.dump(log, open(logp, "w"), ensure_ascii=False, indent=1)

def draw(s):
    out = f"{job}/img/{s['id']}.jpg"
    if os.path.exists(out):
        return
    SHOT_SIZE[0] = s.get("size")
    refs = [f"{job}/refs/{c}.png" for c in s.get("chars", []) if os.path.exists(f"{job}/refs/{c}.png")]
    who = ""
    if s.get("raw"):   # 참고 그림 목록과 지시문을 그대로 보내는 컷 (그림체 맞추기 등)
        refs = [f"{job}/{r}" for r in s["raw"]]
        prompt = f"{s['prompt']} {style}"
    elif s.get("edit"):   # 원본 사진(1번)을 고치는 컷: 사람 얼굴 기준은 2번부터
        refs = [f"{job}/{s['edit']}"] + refs
        who = "Image 1 is the original product photo to edit. " + " ".join(
            f"Image {i+2} shows {c} ({chars.get(c, '')}): use exactly this face, hairstyle and age." for i, c in enumerate(s.get("chars", [])))
        prompt = f"{who} Edit: {s['prompt']}. {style}"
    else:
        if refs:
            who = " ".join(f"Image {i+1} shows {c} ({chars.get(c, '')}): keep exactly the same face, hairstyle and age." for i, c in enumerate(s["chars"]) if os.path.exists(f"{job}/refs/{c}.png"))
        prompt = f"{who} Scene: {s['prompt']}. {style}"
    try:
        log.setdefault("shots", {})[s["id"]] = gen(prompt[:3900], s.get("quality", cfg.get("quality", "medium")), refs, out)
        print("컷", s["id"], flush=True)
    except Exception as e:
        log.setdefault("errors", {})[s["id"]] = str(e)[:300]; print("컷 실패", s["id"], e, flush=True)
    json.dump(log, open(logp, "w"), ensure_ascii=False, indent=1)


# "parallel": N 이면 같은 "stage" 끼리 N장씩 동시에 그린다 (없으면 예전처럼 한 장씩)
from concurrent.futures import ThreadPoolExecutor
if cfg.get("parallel"):
    for st in sorted({s.get("stage", 0) for s in cfg["shots"]}):
        with ThreadPoolExecutor(int(cfg["parallel"])) as ex:
            list(ex.map(draw, [s for s in cfg["shots"] if s.get("stage", 0) == st]))
else:
    for s in cfg["shots"]:
        draw(s)
