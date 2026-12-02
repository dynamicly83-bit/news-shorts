#!/usr/bin/env python3
"""완성된 영상을 유튜브에 올린다 (YouTube Data API v3, 한주임 업로드).

업로드 요청: jobs/<작업>/youtube.json  (대표가 사무실 결재함에서 '업로드 결재'를 승인했을 때만 만든다)
  {
    "title": "제목(100자 이내)",
    "description": "설명",
    "tags": ["태그", ...],
    "privacy": "private" | "unlisted" | "public",   # 기본 private
    "publish_at": "2026-12-03T19:00:00+09:00",       # 선택: 예약 공개(이때는 private로 올리고 이 시각에 공개)
    "channel": "game" | "senior" | ...,               # 선택: 채널별 토큰(YT_REFRESH_TOKEN_GAME 등). 없으면 YT_REFRESH_TOKEN
    "made_for_kids": false,
    "synthetic": true                                  # AI로 만든 사실적 장면이 있으면 true(유튜브 'AI 생성 콘텐츠' 표시)
  }
영상: jobs/<작업>/result.json 의 video_url (상태 '완료'), 썸네일: thumbnail_url(있으면)
결과: jobs/<작업>/youtube-result.json  {"status": "업로드 완료", "video_id", "url", "privacy", "uploaded_at"} 또는 {"status": "실패", "error"}

쇼츠(풀버전 유도): jobs/<작업>/youtube-short.json  — 위와 같은 항목 + "render_short": "short1.json"
  롱폼 컷 그림·목소리로 render/teaser_short.py 를 돌려 9:16 쇼츠를 만들어 올린다.
  description 안의 {long} 은 같은 작업 youtube-result.json 의 롱폼 주소로 바뀐다(롱폼이 먼저 올라가 있어야 함).
  제목에 #Shorts 가 없으면 붙인다. 결과: jobs/<작업>/youtube-short-result.json
  ※ 쇼츠 '관련 동영상' 연결은 유튜브 API 로 할 수 없어 스튜디오에서 직접(설명 첫 줄에 롱폼 링크는 자동으로 들어감).

필요한 비밀 값: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN (채널별이면 YT_REFRESH_TOKEN_<CHANNEL>)
"""
import datetime
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

UA = {"User-Agent": "news-shorts/1.0"}


def http(method, url, data=None, headers=None, timeout=600):
    req = urllib.request.Request(url, data=data, method=method, headers={**UA, **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read()
            return r.status, dict(r.headers), body
    except urllib.error.HTTPError as e:
        msg = e.read().decode(errors="ignore")
        try:
            msg = json.loads(msg)["error"]["message"]
        except Exception:
            msg = msg[:300]
        raise RuntimeError(f"유튜브 API {e.code}: {msg}")


def fetch(url):
    """비공개 저장소의 릴리스 파일은 주소로 바로 못 받으므로(404) gh 로 받음"""
    import re, subprocess, tempfile
    m = re.match(r"https://github\.com/([^/]+/[^/]+)/releases/download/([^/]+)/([^/?#]+)", url)
    if m:
        d = tempfile.mkdtemp()
        r = subprocess.run(["gh", "release", "download", m.group(2), "-R", m.group(1), "-p", m.group(3), "-D", d],
                           capture_output=True, text=True)
        if r.returncode:
            raise RuntimeError("영상 파일 받기 실패: " + (r.stderr or r.stdout)[-200:])
        return (Path(d) / m.group(3)).read_bytes()
    return http("GET", url, timeout=600)[2]


def access_token(channel):
    cid, sec = os.environ.get("YT_CLIENT_ID", ""), os.environ.get("YT_CLIENT_SECRET", "")
    rt = os.environ.get(f"YT_REFRESH_TOKEN_{channel.upper()}", "") if channel else ""
    rt = rt or os.environ.get("YT_REFRESH_TOKEN", "")
    if not (cid and sec and rt):
        raise RuntimeError("유튜브 연결 비밀값(YT_CLIENT_ID·YT_CLIENT_SECRET·YT_REFRESH_TOKEN)이 없어요")
    data = urllib.parse.urlencode({"client_id": cid, "client_secret": sec, "refresh_token": rt, "grant_type": "refresh_token"}).encode()
    _, _, body = http("POST", "https://oauth2.googleapis.com/token", data, {"Content-Type": "application/x-www-form-urlencoded"}, 60)
    return json.loads(body)["access_token"]


def render_short(job, spec):
    import subprocess, tempfile
    dst = Path(tempfile.mkdtemp()) / "short.mp4"
    root = Path(__file__).resolve().parent.parent
    r = subprocess.run([sys.executable, str(root / "render" / "teaser_short.py"), str(job), str(job / spec), str(dst)],
                       capture_output=True, text=True)
    if r.returncode or not dst.exists():
        raise RuntimeError("쇼츠 만들기 실패: " + (r.stderr or r.stdout)[-300:])
    return dst.read_bytes()


def main(job_dir, req_name="youtube.json"):
    job = Path(job_dir)
    req = json.loads((job / req_name).read_text(encoding="utf-8"))
    res = json.loads((job / "result.json").read_text(encoding="utf-8"))
    if res.get("status") != "완료" or not res.get("video_url"):
        raise RuntimeError("완성된 영상이 없어요 (result.json 상태가 완료가 아님)")
    short = bool(req.get("render_short"))
    desc = req.get("description") or ""
    if "{long}" in desc:
        lr = job / "youtube-result.json"
        lres = json.loads(lr.read_text(encoding="utf-8")) if lr.exists() else {}
        if lres.get("status") != "업로드 완료":
            raise RuntimeError("롱폼이 아직 업로드되지 않아 쇼츠 설명에 넣을 링크가 없어요")
        desc = desc.replace("{long}", lres["url"])
    req["description"] = desc
    title = (req.get("title") or res.get("name") or job.name).strip()
    if short and "#shorts" not in title.lower():
        title = title[:91] + " #Shorts"
    title = title[:100]
    privacy = req.get("privacy") or "private"
    status = {"privacyStatus": privacy, "selfDeclaredMadeForKids": bool(req.get("made_for_kids", False))}
    if req.get("publish_at"):
        status["privacyStatus"] = "private"
        status["publishAt"] = req["publish_at"]
    if req.get("synthetic") is not None:
        status["containsSyntheticMedia"] = bool(req["synthetic"])
    meta = {
        "snippet": {"title": title, "description": (req.get("description") or "")[:4900],
                    "tags": [t.lstrip("#") for t in (req.get("tags") or [])][:30], "categoryId": str(req.get("category", "22"))},
        "status": status,
    }
    tok = access_token(req.get("channel", ""))
    auth = {"Authorization": f"Bearer {tok}"}

    video = render_short(job, req["render_short"]) if short else fetch(res["video_url"])
    # 재개 가능 업로드: 세션 만들고 → 파일 한 번에 보냄
    _, h, _ = http("POST", "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status&notifySubscribers=true",
                   json.dumps(meta).encode(), {**auth, "Content-Type": "application/json; charset=UTF-8",
                                              "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(len(video))}, 60)
    loc = h.get("Location") or h.get("location")
    if not loc:
        raise RuntimeError("업로드 주소를 받지 못했어요")
    _, _, body = http("PUT", loc, video, {**auth, "Content-Type": "video/mp4"}, 1800)
    v = json.loads(body)
    vid = v["id"]
    note = ""
    if res.get("thumbnail_url") and not short:
        try:
            img = fetch(res["thumbnail_url"])
            http("POST", f"https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={vid}", img, {**auth, "Content-Type": "image/jpeg"}, 120)
        except Exception as e:  # 썸네일은 채널 인증(전화번호)이 안 됐으면 실패할 수 있음 — 영상 업로드는 그대로 둠
            note = f"썸네일 실패: {e}"
    out = {"status": "업로드 완료", "video_id": vid, "url": f"https://youtu.be/{vid}",
           "privacy": v.get("status", {}).get("privacyStatus", privacy), "publish_at": req.get("publish_at"),
           "uploaded_at": datetime.datetime.utcnow().isoformat() + "Z"}
    if note:
        out["note"] = note
    (job / req_name.replace(".json", "-result.json")).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    d = sys.argv[1]
    name = sys.argv[2] if len(sys.argv) > 2 else "youtube.json"
    try:
        main(d, name)
    except Exception as e:
        Path(d, name.replace(".json", "-result.json")).write_text(json.dumps({"status": "실패", "error": str(e)}, ensure_ascii=False, indent=1), encoding="utf-8")
        print("실패:", e)
