"""워크래프트 로그 공식 API(v2)로 전문화별 상위/하위 유저를 같은 아이템 레벨끼리 비교한다.
사용: python3 pipeline/wcl_compare.py <결과 폴더>   (환경변수 WCL_CLIENT_ID, WCL_CLIENT_SECRET)
결과: <폴더>/compare.json — 전문화별 분당 시전, 피해 비중, 활동 시간, 특성, 표본 정보. 캐릭터 이름은 저장하지 않는다."""
import base64, json, os, statistics as st, sys, time, urllib.error, urllib.parse, urllib.request
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
API = "https://forever.warcraftlogs.com/api/v2/client"; AUTH = "https://www.warcraftlogs.com/oauth/token"
ZONE = int(os.environ.get("WCL_ZONE", "3002")); N = int(os.environ.get("WCL_N", "10"))
SPECS = [("Warrior", "Fury"), ("Paladin", "Retribution"), ("Hunter", "Marksmanship"), ("Rogue", "Subtlety"), ("Priest", "Shadow"), ("Shaman", "Enhancement"), ("Mage", "Arcane"), ("Warlock", "Affliction"), ("Druid", "Feral")]
def post(url, data, head):
    for k in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data=data, headers={"User-Agent": "news-shorts-analysis", "Accept": "application/json", **head}), timeout=60) as r: return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code == 429: print("요청 한도, 10분 대기", flush=True); time.sleep(600); continue
            if e.code >= 500: time.sleep(5 * (k + 1)); continue
            raise SystemExit(f"API 오류 {e.code}: {e.read()[:200]!r}")
    raise SystemExit("API 응답 없음")
cid, sec = os.environ["WCL_CLIENT_ID"].strip(), os.environ["WCL_CLIENT_SECRET"].strip()
tok = post(AUTH, urllib.parse.urlencode({"grant_type": "client_credentials"}).encode(), {"Authorization": "Basic " + base64.b64encode(f"{cid}:{sec}".encode()).decode()})["access_token"]
def gql(q, **v):
    r = post(API, json.dumps({"query": q, "variables": v}).encode(), {"Authorization": "Bearer " + tok, "Content-Type": "application/json"})
    if r.get("errors"): print("경고", str(r["errors"])[:300], flush=True)
    time.sleep(.4); return r.get("data") or {}
RANK = "query($e:Int!,$c:String,$s:String,$p:Int){worldData{encounter(id:$e){name characterRankings(className:$c,specName:$s,metric:dps,page:$p,includeCombatantInfo:true)}}}"
def page(e, c, s, p):
    x = ((gql(RANK, e=e, c=c, s=s, p=p).get("worldData") or {}).get("encounter") or {}).get("characterRankings") or {}; return x.get("rankings") or []
def last_page(e, c, s):
    lo, hi = 1, 2
    while hi < 2000 and page(e, c, s, hi): lo, hi = hi, hi * 2
    while hi - lo > 1:
        m = (lo + hi) // 2
        if page(e, c, s, m): lo = m
        else: hi = m
    return lo
REP = """query($r:String!,$f:[Int]!){reportData{report(code:$r){masterData{actors(type:"Player"){id name}} fights(fightIDs:$f){startTime endTime} }}}"""
TAB = """query($r:String!,$f:[Int]!,$i:Int!){reportData{report(code:$r){casts:table(dataType:Casts,fightIDs:$f,sourceID:$i) dmg:table(dataType:DamageDone,fightIDs:$f,sourceID:$i) buffs:table(dataType:Buffs,fightIDs:$f,sourceID:$i)}}}"""
def ilvl(x): return x.get("bracketData") or 0
def detail(x):
    code, fid = x["report"]["code"], x["report"]["fightID"]; r = ((gql(REP, r=code, f=[fid]).get("reportData") or {}).get("report")) or {}
    a = [z["id"] for z in ((r.get("masterData") or {}).get("actors") or []) if z["name"] == x["name"]]
    if not a or not r.get("fights"): print("캐릭터 못 찾음", flush=True); return None
    t = ((gql(TAB, r=code, f=[fid], i=a[0]).get("reportData") or {}).get("report")) or {}; g = lambda k: ((t.get(k) or {}).get("data") or {}); mins = (r["fights"][0]["endTime"] - r["fights"][0]["startTime"]) / 60000
    if not mins: return None
    tot = sum(z.get("total", 0) for z in g("dmg").get("entries", [])) or 1
    return {"dps": x["amount"], "ilvl": ilvl(x), "min": mins, "cpm": {z["name"]: z.get("total", 0) / mins for z in g("casts").get("entries", [])},
            "active": max([z.get("activeTime", 0) for z in g("casts").get("entries", [])] or [0]) / (mins * 60000), "share": {z["name"]: z.get("total", 0) / tot for z in g("dmg").get("entries", [])},
            "buffs": {z["name"]: z.get("totalUptime", 0) / (mins * 60000) for z in g("buffs").get("auras", [])}, "talents": x.get("talents")}
def med(L, k):
    ks = {n for d in L for n in d[k]}; return {n: round(st.median([d[k].get(n, 0) for d in L]), 3) for n in ks}
z = gql("query($z:Int!){worldData{zone(id:$z){name encounters{id name}}}}", z=ZONE)["worldData"]["zone"]; enc = [e for e in z["encounters"] if not os.environ.get("WCL_BOSS") or str(e["id"]) == os.environ["WCL_BOSS"]][0]; print(z["name"], enc, flush=True)
res = {"zone": z["name"], "encounter": enc, "date": time.strftime("%Y-%m-%d"), "specs": {}}
for c, s in SPECS:
    e = enc["id"]; last = last_page(e, c, s); top = page(e, c, s, 1); low = []
    for p in range(max(2, round(last * .75)), last + 1):          # 하위 25% 구간
        low += page(e, c, s, p)
        if len(low) >= 300: break
    if c == "Warrior": print("표본", {k: v for k, v in (top[0] if top else {}).items() if k not in ("name", "guild", "server")}, "\n하위 수", len(low), flush=True)
    pairs, used = [], set()
    for a in top:                                                   # 같은 아이템 레벨, 비슷한 전투 시간끼리 짝짓기
        for k, b in enumerate(low):
            if k not in used and ilvl(a) and abs(ilvl(a) - ilvl(b)) <= 1 and abs(a["duration"] - b["duration"]) <= .3 * a["duration"]: used.add(k); pairs.append((a, b)); break
        if len(pairs) >= N: break
    A, B = [], []
    for a, b in pairs:
        x, y = detail(a), detail(b)
        if x and y: A.append(x); B.append(y)
    f = lambda L: {"dps": round(st.median([d["dps"] for d in L]), 1), "ilvl": st.median([d["ilvl"] for d in L]), "active": round(st.median([d["active"] for d in L]), 3), "cpm": med(L, "cpm"), "share": med(L, "share"), "buffs": med(L, "buffs"), "talents": [d["talents"] for d in L]}
    res["specs"][f"{s} {c}"] = {"pages": last, "pairs": len(A), "top": f(A) if A else None, "low": f(B) if B else None}; print(c, s, "쪽수", last, "짝", len(A), flush=True)
    json.dump(res, open(OUT + "/compare.json", "w"), ensure_ascii=False, indent=1)
