#!/usr/bin/env python3
"""jobs/<작업>/episode.json -> 목소리(HeyGen) + 사진(Pixabay) + 렌더 -> output/<작업>.mp4
GitHub Actions 에서 실행. 필요한 환경변수: HEYGEN_API_KEY, PIXABAY_API_KEY, NEWS_VOICE_ID

episode.json 형식 (Claude 예약 작업이 작성):
{
  "name": "20261125-경제-1", "category": "경제", "brand": "오늘의 인포",
  "source": "고용노동부 발표 (2026.11.25)", "article": "원문 링크",
  "scenes": [
    {"kind": "title", "title": "내년 최저시급<br><b>10,700원</b>", "chip": "...",
     "say": "내레이션 문장", "image_query": "korean won money", "min": 2.2},
    {"kind": "number", "value": "10700", "unit": "원/시간", "delta": "...", "bars": [...], "note": "...", "say": "..."},
    {"kind": "highlight", "icon": "money", "title": "...", "value": "2236300", "unit": "원", "desc": "...", "say": "..."},
    {"kind": "icons", "title": "...<br><mark><b>...</b></mark>", "icons": ["coffee","store","factory","office"], "say": "..."},
    {"kind": "photo", "title": "...", "image_query": "...", "say": "..."},
    {"kind": "list", "title": "...", "items": [{"t": "...", "d": "..."}], "say": "..."},
    {"kind": "outro", "title": "...<br><mark>...</mark>", "image_query": "...", "say": "..."}
  ]
}
첫 장면 후킹: {"kind":"hook","title":"두 줄 후킹 문구(<b>강조</b>)","tag":"작은 딱지(선택)","say":"...","min":1.6}
마지막 장면 참여 유도: outro 에 "cta": {"text":"댓글 질문 한 줄","actions":["comment","like","save","follow"|"share"]} (첫 아이콘이 깜빡임)
썸네일: 최상위 "thumb": {"text":"두~세 줄 후킹 문구(<b>강조</b>,<mark>)","number":"-11.2%"(선택),"tag":"딱지"(선택),"image_query":"영어"(선택)} → <이름>_thumb.jpg
분위기 테마와 그래프 장면(versus, trend, rank, gauge), title 의 "badge" 는 render/looks.py 맨 위 설명.
선택 항목: "theme": basic|alert|growth|home|tech|life|ent (기사 분위기), "tennis"(남색+라임 테마), "voice_env": "TENNIS_VOICE_ID"(시리즈 전용 목소리 비밀값 이름, 없으면 NEWS_VOICE_ID),
장면의 "video_query": Pixabay 스톡 영상을 사진 자리에 소리 없이 넣음(못 찾으면 사진으로). title/photo/outro 장면에서 사용.
설명 도식 장면: {"kind": "diagram", "title": "두 줄 제목", "note": "그림 아래 한 줄", "diagram": {"type": "trajectory"|"angle"|"net"|"court"|"timeline", ...}, "say": "..."}
  (항목은 render/diagrams.py 맨 위 설명. 궤적은 공기 저항·회전을 넣어 계산해서 그림)
3D 더미 장면: {"kind": "dummy", "title": "두 줄 제목", "motion": "split_step"|"forehand"|"ready", "say": "..."} (pipeline/dummy3d.py 의 MOTIONS)
"""
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "render"))
sys.path.insert(0, str(ROOT / "pipeline"))
import hf2  # noqa: E402

UA = {"User-Agent": "news-shorts/1.0"}


def heygen(method, path, body=None):
    req = urllib.request.Request("https://api.heygen.com" + path, method=method,
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={"x-api-key": os.environ["HEYGEN_API_KEY"], "Content-Type": "application/json",
                                          "Accept": "application/json", **UA})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            if e.code in (429, 502, 503, 504) and attempt < 3:
                time.sleep(int(e.headers.get("Retry-After", "5")))
                continue
            raise RuntimeError(f"HeyGen {e.code}: {e.read().decode(errors='ignore')[:300]}")


def tts(text, path, voice_env="NEWS_VOICE_ID", language="ko"):
    voice = os.environ.get(voice_env) or os.environ["NEWS_VOICE_ID"]   # 시리즈 목소리가 없으면 뉴스 목소리
    last = None
    for model in ("heygen-voice-1-turbo", "heygen-voice-1", "heygen-voice-1-turbo-free"):
        try:
            d = heygen("POST", "/v3/models/audio/tts", {"voice_id": voice, "text": text,
                                                         "language": language, "model": model, "speed": 1.05})["data"]
            urllib.request.urlretrieve(d["audio_url"], path)
            return
        except RuntimeError as e:
            last = e
    raise last


def pixabay(query, folder, used):
    params = {"key": os.environ["PIXABAY_API_KEY"], "q": query, "image_type": "photo", "safesearch": "true",
              "orientation": "horizontal", "per_page": 10, "order": "popular"}
    with urllib.request.urlopen(urllib.request.Request("https://pixabay.com/api/?" + urllib.parse.urlencode(params), headers=UA),
                                timeout=30) as r:
        hits = json.loads(r.read().decode()).get("hits", [])
    for h in hits:
        if h["id"] in used:
            continue
        used.add(h["id"])
        fn = f"px_{h['id']}.jpg"
        with urllib.request.urlopen(urllib.request.Request(h["largeImageURL"], headers=UA), timeout=60) as r:
            (folder / fn).write_bytes(r.read())
        return fn, f"{h.get('user', '')} / Pixabay"
    return None, None


def pixabay_video(query, folder, used):
    """Pixabay 스톡 영상(소리 없이 사용). 가로 영상 중 1080p 이하 파일을 받는다."""
    params = {"key": os.environ["PIXABAY_API_KEY"], "q": query, "video_type": "film", "safesearch": "true",
              "per_page": 10, "order": "popular"}
    with urllib.request.urlopen(urllib.request.Request("https://pixabay.com/api/videos/?" + urllib.parse.urlencode(params), headers=UA),
                                timeout=30) as r:
        hits = json.loads(r.read().decode()).get("hits", [])
    for h in hits:
        if ("v" + str(h["id"])) in used or h.get("duration", 0) < 3:
            continue
        v = h.get("videos", {})
        f = next((v[k] for k in ("medium", "large", "small") if v.get(k, {}).get("url") and v[k].get("width", 0) <= 1920), None)
        if not f:
            continue
        used.add("v" + str(h["id"]))
        fn = f"pxv_{h['id']}.mp4"
        with urllib.request.urlopen(urllib.request.Request(f["url"], headers=UA), timeout=120) as r:
            (folder / fn).write_bytes(r.read())
        return fn, f"{h.get('user', '')} / Pixabay"
    return None, None


def make(job_dir, out_dir):
    job_dir, out_dir = Path(job_dir).resolve(), Path(out_dir).resolve()
    ep = json.loads((job_dir / "episode.json").read_text(encoding="utf-8"))
    work = out_dir / ep["name"]
    src = work / "src"
    src.mkdir(parents=True, exist_ok=True)
    used, credits = set(), []
    import shutil
    for n, sc in enumerate(ep["scenes"], 1):
        if sc["kind"] == "clip":   # 원본 클립 장면: 저장소의 구간 파일을 쓰고 목소리는 만들지 않는다
            name = f"clip_{n:02d}.mp4"
            shutil.copy(ROOT / sc["clip_path"], src / name)
            sc["clip"], sc["sub"] = name, ""
            print(f"장면 {n} 준비 완료 (원본 클립)", flush=True)
            continue
        fn = f"voice_{n:02d}.wav"
        tts(sc["say"], src / fn, ep.get("voice_env", "NEWS_VOICE_ID"))
        sc["voice"] = fn
        sc["sub"] = sc.get("sub") or sc["say"]
        if sc["kind"] == "dummy":   # 3D 분석 더미 동작 (pipeline/dummy3d.py)
            import dummy3d
            name = f"dummy_{n:02d}.mp4"
            dummy3d.render_cached(sc["motion"], src / name, ROOT / "cache" / "dummy", 900, 1000, speed=sc.get("speed", 1.0))
            sc["bvideo"], sc["credit"] = name, "3D 재현 · 테니스 과학 노트"
        if sc.get("video_query") and not sc.get("bvideo"):   # 스톡 영상(Pixabay). 못 찾으면 아래 사진으로
            vid, credit = pixabay_video(sc["video_query"], src, used)
            if vid:
                sc["bvideo"], sc["credit"] = vid, credit
                credits.append(credit)
        if sc.get("bvideo"):
            pass
        elif sc.get("image_path"):   # 저장소에 있는 사진(예: CC 원본의 한 장면)
            name = f"img_{n:02d}.jpg"
            shutil.copy(ROOT / sc["image_path"], src / name)
            sc["image"], sc["credit"] = name, sc.get("credit", "")
        elif sc.get("image_query") or sc.get("video_query"):
            img, credit = pixabay(sc.get("image_query") or sc["video_query"], src, used)
            if img:
                sc["image"], sc["credit"] = img, credit
                credits.append(credit)
            elif sc["kind"] == "photo":          # 사진을 못 찾으면 사진 장면은 글자 장면으로
                sc["kind"] = "title"
        print(f"장면 {n} 준비 완료", flush=True)
    th = ep.get("thumb") or {}
    if th.get("image_query"):   # 썸네일 전용 사진 (없으면 첫 사진 장면 사진)
        img, credit = pixabay(th["image_query"], src, used)
        if img:
            th["image"] = img
            credits.append(credit)
    (work / "episode.json").write_text(json.dumps(ep, ensure_ascii=False, indent=1), encoding="utf-8")
    res = hf2.build(work / "episode.json", src, work, preview=True)
    final = out_dir / f'{ep["name"]}.mp4'
    Path(res["preview"]).rename(final)
    out = {"name": ep["name"], "video": final.name, "duration": res["duration"], "photo_credits": credits}
    try:
        thumb = hf2.thumbnail(ep, src, out_dir / f'{ep["name"]}_thumb.jpg')
        out["thumb"] = thumb.name
    except Exception as e:   # 썸네일이 실패해도 영상은 살린다
        print(f"썸네일 실패: {e}", file=sys.stderr)
    return out


if __name__ == "__main__":
    print(json.dumps(make(sys.argv[1], sys.argv[2]), ensure_ascii=False))
