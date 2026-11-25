#!/usr/bin/env python3
"""완성된 쇼츠를 인스타그램 릴스로 게시한다 (Instagram API with Instagram Login).

게시 요청: jobs/<작업>/instagram.json  (예약 작업이 시트 L열 "게시 승인" 행에만 만든다)
  {"caption": "직접 쓴 본문(선택, 비우면 자동 작성)", "hashtags": ["#뉴스", ...](선택), "share_to_feed": true}
게시 결과: jobs/<작업>/instagram-result.json
  {"status": "게시 완료", "media_id": ..., "permalink": ..., "posted_at": ...}
  {"status": "실패", "error": "..."}

필요한 비밀 값: IG_ACCESS_TOKEN (장기 토큰), IG_USER_ID (인스타 계정 ID)
선택 환경변수: IG_API_VERSION (기본 v23.0)
"""
import datetime
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://graph.instagram.com/" + os.environ.get("IG_API_VERSION", "v23.0")
RUPLOAD = "https://rupload.facebook.com/ig-api-upload/" + os.environ.get("IG_API_VERSION", "v23.0")
TOKEN = os.environ.get("IG_ACCESS_TOKEN", "")
USER = os.environ.get("IG_USER_ID", "")
DEFAULT_TAGS = {"경제": ["#경제뉴스", "#재테크"], "생활": ["#생활정보", "#생활뉴스"],
                "IT": ["#IT뉴스", "#테크"], "연예": ["#연예뉴스", "#K팝"]}


def call(method, path, params=None, headers=None, data=None, base=API):
    params = dict(params or {})
    url = path if path.startswith("http") else f"{base}/{path}"
    if method == "GET":
        params["access_token"] = TOKEN
        url += "?" + urllib.parse.urlencode(params)
        body = None
    else:
        body = data if data is not None else urllib.parse.urlencode({**params, "access_token": TOKEN}).encode()
    req = urllib.request.Request(url, data=body, method=method, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        msg = e.read().decode(errors="ignore")
        try:
            msg = json.loads(msg)["error"]["message"]
        except Exception:
            msg = msg[:300]
        raise RuntimeError(f"인스타 API {e.code}: {msg}")


def plain(html):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html.replace("<br>", " "))).strip()


def build_caption(ep, res, req):
    if req.get("caption"):
        text = req["caption"].strip()
    else:
        scenes = ep["scenes"]
        lines = [plain(scenes[0].get("title", "")), ""]
        lines += [s["say"] for s in scenes if s.get("say")]
        text = "\n".join(lines)
    tail = ["", f"출처: {ep.get('source', '')}"]
    credits = res.get("photo_credits") or []
    if credits:
        tail.append("사진: " + ", ".join(credits))
    for c in req.get("credits", []):          # CC 영상 원작자 표기 (CC BY 조건)
        tail.append(c)
    cat = ep.get("category", "").split("·")[0].strip()
    tags = req.get("hashtags") or (["#오늘의인포", "#뉴스", "#쇼츠"] + DEFAULT_TAGS.get(cat, []))
    tail += ["", " ".join(tags[:30])]
    return (text + "\n" + "\n".join(tail))[:2200]


def wait_ready(cid):
    for _ in range(60):                       # 최대 10분
        st = call("GET", cid, {"fields": "status_code,status"})
        code = st.get("status_code")
        if code == "FINISHED":
            return
        if code in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"영상 처리 실패: {st.get('status', code)}")
        time.sleep(10)
    raise RuntimeError("영상 처리 시간이 10분을 넘었어요")


def create_by_url(video_url, caption, feed):
    c = call("POST", f"{USER}/media", {"media_type": "REELS", "video_url": video_url,
                                       "caption": caption, "share_to_feed": "true" if feed else "false"})
    wait_ready(c["id"])
    return c["id"]


def create_by_upload(video_url, caption, feed):
    with urllib.request.urlopen(urllib.request.Request(video_url, headers={"User-Agent": "news-shorts/1.0"}), timeout=300) as r:
        blob = r.read()
    c = call("POST", f"{USER}/media", {"media_type": "REELS", "upload_type": "resumable",
                                       "caption": caption, "share_to_feed": "true" if feed else "false"})
    call("POST", f"{RUPLOAD}/{c['id']}", data=blob, base="",
         headers={"Authorization": f"OAuth {TOKEN}", "offset": "0", "file_size": str(len(blob))})
    wait_ready(c["id"])
    return c["id"]


def publish(job):
    job = Path(job)
    ep = json.loads((job / "episode.json").read_text(encoding="utf-8"))
    res = json.loads((job / "result.json").read_text(encoding="utf-8"))
    req = json.loads((job / "instagram.json").read_text(encoding="utf-8") or "{}")
    if res.get("status") != "완료" or not res.get("video_url"):
        raise RuntimeError("완성된 영상이 없어요 (result.json 상태가 완료가 아님)")
    if not TOKEN or not USER:
        raise RuntimeError("비밀 값 IG_ACCESS_TOKEN / IG_USER_ID 가 없어요")
    caption = build_caption(ep, res, req)
    feed = req.get("share_to_feed", True)
    try:
        cid = create_by_url(res["video_url"], caption, feed)
    except RuntimeError as e:
        print(f"링크 방식 실패, 파일 업로드로 다시 시도: {e}", file=sys.stderr)
        cid = create_by_upload(res["video_url"], caption, feed)
    media = call("POST", f"{USER}/media_publish", {"creation_id": cid})
    link = call("GET", media["id"], {"fields": "permalink"}).get("permalink", "")
    return {"status": "게시 완료", "media_id": media["id"], "permalink": link,
            "posted_at": datetime.datetime.now(datetime.timezone.utc).isoformat()}


if __name__ == "__main__":
    job = Path(sys.argv[1])
    try:
        out = publish(job)
    except Exception as e:  # noqa: BLE001
        out = {"status": "실패", "error": str(e)[:500]}
    (job / "instagram-result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False))
