"""롱폼 컷 그림 만들기: longform.json 의 대사마다 shot 설명으로 AI 그림을 그려 images/s{장면}_l{대사}.png 로 저장
이미 있는 그림은 건너뜀(다시 그리지 않음 = 비용 안 듦).
키: OPENAI_API_KEY (gpt-image-1) 또는 GEMINI_API_KEY (Gemini 이미지). 둘 다 있으면 OPENAI 먼저.
모델 바꾸기: IMAGE_MODEL 환경변수. 품질: 대사의 "q" > longform.json 의 "image_quality" > IMAGE_QUALITY > medium.
사용: python3 pipeline/gen_images.py jobs/<작업>
"""
import base64, json, os, pathlib, sys, time, urllib.error, urllib.request


WORKERS = int(os.environ.get("IMAGE_WORKERS") or 6)


def post(url, body, headers):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json", **headers})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="ignore")[:400]
            if e.code in (429, 500, 502, 503, 504) and attempt < 4 and "insufficient_quota" not in msg:
                time.sleep(10 * (attempt + 1)); continue
            raise RuntimeError(f"그림 API {e.code}: {msg}")


def openai_image(prompt, quality=None):
    models = [os.environ.get("IMAGE_MODEL") or "gpt-image-2", "gpt-image-1.5", "gpt-image-1"]
    last = None
    for m in dict.fromkeys(models):
        size = "1536x864" if m.startswith("gpt-image-2") else "1536x1024"   # gpt-image-2 는 16:9 크기 지원
        try:
            d = post("https://api.openai.com/v1/images/generations",
                     {"model": m, "prompt": prompt, "size": size,
                      "quality": quality or os.environ.get("IMAGE_QUALITY") or "medium", "n": 1},
                     {"Authorization": "Bearer " + os.environ["OPENAI_API_KEY"]})
            return base64.b64decode(d["data"][0]["b64_json"])
        except RuntimeError as e:
            last = e
            if "model" not in str(e).lower():
                raise
            print("모델 안 됨:", m, str(e)[:200], file=sys.stderr)
    raise last


def gemini_image(prompt, quality=None):
    model = os.environ.get("IMAGE_MODEL") or "gemini-2.5-flash-image"
    d = post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
             {"contents": [{"parts": [{"text": prompt}]}],
              "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": "16:9"}}},
             {"x-goog-api-key": os.environ["GEMINI_API_KEY"]})
    for part in d["candidates"][0]["content"]["parts"]:
        inline = part.get("inlineData") or part.get("inline_data")
        if inline:
            return base64.b64decode(inline["data"])
    raise RuntimeError("Gemini 응답에 그림이 없습니다: " + json.dumps(d)[:300])


_OPENAI_DEAD = []


def openai_or_gemini(prompt, quality=None):
    """OpenAI 크레딧이 떨어지면(429 insufficient_quota) Gemini 로 자동 전환."""
    if not _OPENAI_DEAD:
        try:
            return openai_image(prompt, quality)
        except RuntimeError as e:
            msg = str(e)
            if not (("insufficient_quota" in msg or "credit" in msg or "billing" in msg) and os.environ.get("GEMINI_API_KEY")):
                raise
            _OPENAI_DEAD.append(1)
            print("OpenAI 크레딧 없음 → Gemini 로 전환", file=sys.stderr, flush=True)
    return gemini_image(prompt)


def build_prompt(ep, shot):
    chars = [f"{k}: {v}" for k, v in ep.get("characters", {}).items() if k in shot]
    return (ep.get("style", "") + "\n" + ("Characters (keep exactly consistent): " + "; ".join(chars) + "\n" if chars else "")
            + "Scene: " + shot)


def main():
    job = pathlib.Path(sys.argv[1])
    ep = json.loads((job / "longform.json").read_text(encoding="utf-8"))
    if os.environ.get("OPENAI_API_KEY"):
        gen, who = openai_or_gemini, "OpenAI(잔액 없으면 Gemini)"
    elif os.environ.get("GEMINI_API_KEY"):
        gen, who = gemini_image, "Gemini"
    else:
        print("그림 API 키가 없어 AI 그림을 건너뜁니다 (사진으로 대신)", file=sys.stderr)
        return
    (job / "images").mkdir(exist_ok=True)
    todo = []
    for si, sc in enumerate(ep["scenes"], 1):
        for li, ln in enumerate(sc["lines"], 1):
            p = job / "images" / f"s{si}_l{li}.png"
            if not p.exists() and ln.get("shot"):
                todo.append((p, build_prompt(ep, ln["shot"]), ln.get("q") or ep.get("image_quality")))
    print(f"{who} 그림 {len(todo)}장 그리기 (동시 {WORKERS}장)", file=sys.stderr, flush=True)
    errors = []

    def one(item):
        p, prompt, q = item
        try:
            p.write_bytes(gen(prompt, q))
            print("그림", p.name, file=sys.stderr, flush=True)
        except Exception as e:
            errors.append(f"{p.name}: {e}")

    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(WORKERS) as ex:
        list(ex.map(one, todo))
    if errors:
        raise RuntimeError(f"그림 {len(errors)}장 실패: " + " | ".join(errors[:3]))


if __name__ == "__main__":
    main()
