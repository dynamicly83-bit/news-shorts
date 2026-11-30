#!/usr/bin/env python3
"""유튜브에서 크리에이티브 커먼즈(CC BY) 한국어 인기 영상 후보 찾기.
1) 인기 차트(mostPopular, KR) 중 CC 라이선스인 영상
2) 분야별 검색(videoLicense=creativeCommon, 최근 7일, 조회수순)
결과: scans/<날짜>.json, scans/<날짜>.md
필요한 환경변수: YOUTUBE_API_KEY
"""
import datetime as dt
import json
import os
import re
import urllib.parse
import urllib.request
from pathlib import Path

KEY = os.environ["YOUTUBE_API_KEY"]
API = "https://www.googleapis.com/youtube/v3/"
TOPICS_DEFAULT = {
    "경제": ["경제", "재테크", "부동산", "주식"],
    "생활": ["생활 꿀팁", "살림", "요리", "여행"],
    "IT": ["IT 리뷰", "스마트폰", "AI 인공지능", "테크"],
}
TOPICS = json.loads(os.environ["CC_TOPICS"]) if os.environ.get("CC_TOPICS") else TOPICS_DEFAULT
DAYS = int(os.environ.get("CC_DAYS", "7"))
REGION = os.environ.get("CC_REGION") or "KR"     # 해외 게임 영상: US
LANG = os.environ.get("CC_LANG") or "ko"         # 해외 게임 영상: en
CATEGORY = os.environ.get("CC_CATEGORY") or ""   # 인기 차트 분야 (게임: 20)
# 남의 영상을 퍼 와서 CC로 잘못 표시했을 가능성이 높은 신호
RISKY = re.compile(r"(KBS|MBC|SBS|JTBC|tvN|YTN|MBN|TV조선|채널A|연합뉴스|뉴스TV|EBS|Mnet|M/V|MV|뮤직비디오|직캠|full ver|다시보기|무편집|풀영상|드라마|예능|영화 리뷰|하이라이트)", re.I)


def get(path, **params):
    params["key"] = KEY
    with urllib.request.urlopen(API + path + "?" + urllib.parse.urlencode(params), timeout=30) as r:
        return json.loads(r.read().decode())


def details(ids):
    out = []
    for i in range(0, len(ids), 50):
        out += get("videos", part="snippet,statistics,status,contentDetails", id=",".join(ids[i:i + 50])).get("items", [])
    return out


def row(v, topic, how):
    sn, st = v["snippet"], v.get("statistics", {})
    text = f'{sn.get("title","")} {sn.get("channelTitle","")} {" ".join(sn.get("tags", [])[:15])}'
    risk = RISKY.findall(text)
    return {"topic": topic, "found_by": how, "id": v["id"], "url": f'https://www.youtube.com/watch?v={v["id"]}',
            "title": sn.get("title"), "channel": sn.get("channelTitle"), "channel_id": sn.get("channelId"),
            "published": sn.get("publishedAt"), "views": int(st.get("viewCount", 0)), "likes": int(st.get("likeCount", 0) or 0),
            "duration": v.get("contentDetails", {}).get("duration"), "license": v.get("status", {}).get("license"),
            "lang": sn.get("defaultAudioLanguage") or sn.get("defaultLanguage"),
            "desc": (sn.get("description") or "")[:1500],
            "risk": sorted(set(x for x in risk)), "ok": not risk}


def main():
    today = dt.datetime.utcnow() + dt.timedelta(hours=9)
    since = (dt.datetime.utcnow() - dt.timedelta(days=DAYS)).strftime("%Y-%m-%dT%H:%M:%SZ")
    rows, seen, stats = [], set(), {}
    # 1) 인기 차트
    chart = get("videos", part="id", chart="mostPopular", regionCode=REGION, maxResults=50,
                **({"videoCategoryId": CATEGORY} if CATEGORY else {})).get("items", [])
    chart_d = details([c["id"] for c in chart])
    cc_chart = [v for v in chart_d if v.get("status", {}).get("license") == "creativeCommon"]
    stats["인기차트_전체"] = len(chart_d)
    stats["인기차트_CC"] = len(cc_chart)
    for v in cc_chart:
        seen.add(v["id"])
        rows.append(row(v, "인기차트", "chart"))
    # 2) 분야별 검색
    for topic, qs in TOPICS.items():
        ids = []
        for q in qs:
            res = get("search", part="id", type="video", q=q, videoLicense="creativeCommon", regionCode=REGION,
                      relevanceLanguage=LANG, publishedAfter=since, order="viewCount", maxResults=25)
            ids += [it["id"]["videoId"] for it in res.get("items", []) if it["id"]["videoId"] not in seen]
        ids = list(dict.fromkeys(ids))
        found = [v for v in details(ids) if v.get("status", {}).get("license") == "creativeCommon"]
        stats[f"{topic}_CC검색"] = len(found)
        for v in found:
            seen.add(v["id"])
            rows.append(row(v, topic, "search"))
    chans = list({r["channel_id"] for r in rows})
    info = {}
    for i in range(0, len(chans), 50):
        for c in get("channels", part="statistics,snippet", id=",".join(chans[i:i + 50])).get("items", []):
            info[c["id"]] = {"subs": int(c["statistics"].get("subscriberCount", 0) or 0), "custom": c["snippet"].get("customUrl", "")}
    for r in rows:
        r.update(channel_subs=info.get(r["channel_id"], {}).get("subs", 0), channel_handle=info.get(r["channel_id"], {}).get("custom", ""))
    rows.sort(key=lambda r: (not r["ok"], -r["views"]))
    out = Path("scans")
    out.mkdir(exist_ok=True)
    stamp = today.strftime("%Y%m%d") + os.environ.get("CC_SUFFIX", "")
    (out / f"{stamp}.json").write_text(json.dumps({"stats": stats, "rows": rows}, ensure_ascii=False, indent=1), encoding="utf-8")
    md = [f"# CC 영상 후보 {today:%Y-%m-%d}", "", "## 요약", *[f"- {k}: {v}" for k, v in stats.items()], "",
          "| 분야 | 조회수 | 제목 | 채널 (구독자) | 위험 신호 |", "|---|---|---|---|---|"]
    for r in rows[:80]:
        md.append(f'| {r["topic"]} | {r["views"]:,} | [{r["title"][:40]}]({r["url"]}) | {r["channel"]} {r.get("channel_handle","")} ({r.get("channel_subs",0):,}) | {", ".join(r["risk"]) or "-"} |')
    (out / f"{stamp}.md").write_text("\n".join(md), encoding="utf-8")
    print(json.dumps(stats, ensure_ascii=False))


if __name__ == "__main__":
    main()
