"""워크래프트 로그 공식 API(v2)로 전문화별 상위/하위 유저를 같은 아이템 레벨끼리 비교한다.
사용: python3 pipeline/wcl_compare.py <결과 폴더>   (환경변수 WCL_CLIENT_ID, WCL_CLIENT_SECRET)
결과: <폴더>/compare.json — 전문화별 분당 시전, 피해 비중, 활동 시간, 특성, 표본 정보. 캐릭터 이름은 저장하지 않는다."""
import base64, json, os, random, statistics as st, sys, time, urllib.error, urllib.parse, urllib.request
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
API = "https://forever.warcraftlogs.com/api/v2/client"; AUTH = "https://www.warcraftlogs.com/oauth/token"
ZONE = int(os.environ.get("WCL_ZONE", "3002")); N = int(os.environ.get("WCL_N", "10"))
SPECS = [("Warrior", "Fury"), ("Paladin", "Retribution"), ("Hunter", "Marksmanship"), ("Rogue", "Subtlety"), ("Priest", "Shadow"), ("Shaman", "Enhancement"), ("Mage", "Arcane"), ("Warlock", "Affliction"), ("Druid", "Feral")]
def post(url, data, head):
    for k in range(12):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data=data, headers={"User-Agent": "news-shorts-analysis", "Accept": "application/json", **head}), timeout=60) as r: return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code == 429: print("요청 한도, 10분 대기", time.strftime("%H:%M"), flush=True); time.sleep(600); continue
            if e.code >= 500: time.sleep(5 * (k + 1)); continue
            raise SystemExit(f"API 오류 {e.code}: {e.read()[:200]!r}")
    raise SystemExit("API 응답 없음")
cid, sec = os.environ["WCL_CLIENT_ID"].strip(), os.environ["WCL_CLIENT_SECRET"].strip()
tok = post(AUTH, urllib.parse.urlencode({"grant_type": "client_credentials"}).encode(), {"Authorization": "Basic " + base64.b64encode(f"{cid}:{sec}".encode()).decode()})["access_token"]
T0 = time.time(); LIMIT = 315 * 60; cost = {}; last = [0.0]
def late(): return time.time() - T0 > LIMIT
def gql(q, tag="", **v):
    q = q.rstrip()[:-1] + " rateLimitData{limitPerHour pointsSpentThisHour pointsResetIn}}"      # 매번 남은 조회량을 같이 받는다
    for k in range(8):
        r = post(API, json.dumps({"query": q, "variables": v}).encode(), {"Authorization": "Bearer " + tok, "Content-Type": "application/json"}); e = str(r.get("errors") or "")
        if "points remaining" in e: print("한도 소진, 10분 대기", time.strftime("%H:%M"), flush=True); time.sleep(600); continue
        if e: print("경고", e[:250], flush=True)
        d = r.get("data") or {}; x = d.get("rateLimitData")
        if x:
            u = x["pointsSpentThisHour"]; cost.setdefault(tag, []).append(max(0, u - last[0])); last[0] = u
            if u > x["limitPerHour"] * .88: print("리셋까지 대기", time.strftime("%H:%M"), x, {a: round(sum(b) / len(b), 1) for a, b in cost.items()}, flush=True); time.sleep(x["pointsResetIn"] + 20); last[0] = 0
        time.sleep(.3); return d
    return {}
AUTO = os.environ.get("WCL_BOSS") == "auto"; ENC = 3337 if AUTO else int(os.environ.get("WCL_BOSS") or 3337); LO, HI = 5, 40     # 하위: 전체 백분위 5~40
RANK = "query($e:Int!,$c:String,$s:String){worldData{encounter(id:$e){name characterRankings(className:$c,specName:$s,metric:dps,page:1)}}}"
LIST = "query($z:Int!,$p:Int,$e:Int!){reportData{reports(zoneID:$z,page:$p,limit:10){data{code rankings(encounterID:$e,playerMetric:dps)}}}}"
ALL = """query($r:String!,$f:[Int]!){reportData{report(code:$r){fights(fightIDs:$f){startTime endTime} all:table(dataType:DamageDone,fightIDs:$f) who:playerDetails(fightIDs:$f,includeCombatantInfo:true)}}}"""
TAB = """query($r:String!,$f:[Int]!,$i:Int!){reportData{report(code:$r){casts:table(dataType:Casts,fightIDs:$f,sourceID:$i) dmg:table(dataType:DamageDone,fightIDs:$f,sourceID:$i) buffs:table(dataType:Buffs,fightIDs:$f,sourceID:$i) deb:table(dataType:Debuffs,fightIDs:$f,sourceID:$i,hostilityType:Enemies)}}}"""
seen = set(); shown = [0]
def rep(d): return ((d.get("reportData") or {}).get("report")) or {}
def detail(x):
    a = rep(gql(ALL, '피해', r=x["code"], f=[x["fight"]])); es = ((a.get("all") or {}).get("data") or {}).get("entries", [])
    me = [z for z in es if z.get("name") == x["name"]]
    if not me or not a.get("fights"): return None
    me = me[0]; ms = a["fights"][0]["endTime"] - a["fights"][0]["startTime"]; mins = ms / 60000
    pd = a.get("who") or {}; pd = (pd.get("data") or pd).get("playerDetails") or {}; ci = next((z.get("combatantInfo") for g in (pd.values() if isinstance(pd, dict) else []) for z in g if z.get("name") == x["name"]), None) or {}
    if isinstance(ci, list): ci = {}
    t = rep(gql(TAB, '상세', r=x["code"], f=[x["fight"]], i=me["id"])); g = lambda k: ((t.get(k) or {}).get("data") or {})
    if not shown[0]:
        shown[0] = 1; print("구조", {k: (v if not isinstance(v, (list, dict)) else str(v)[:300]) for k, v in me.items() if k != "name"}, "\n장비정보", list(ci), str(ci.get("talentTree") or ci.get("talents"))[:300], "\n디버프", str(g("deb"))[:500], flush=True)
    def cnt(k, f): 
        o = {}
        for z in g(k).get("entries", []): o[z["name"]] = o.get(z["name"], 0) + f(z)
        return o
    def aura(k): return {z["name"]: min(1, z.get("totalUptime", 0) / ms) for z in g(k).get("auras", [])}
    tot = sum(z.get("total", 0) for z in g("dmg").get("entries", [])) or 1
    return {"dps": x["dps"], "ilvl": x["ilvl"], "pct": x.get("pct"), "min": mins, "active": me.get("activeTime", 0) / ms, "cpm": cnt("casts", lambda z: z.get("total", 0) / mins), "share": cnt("dmg", lambda z: z.get("total", 0) / tot), "buffs": aura("buffs"), "debuffs": aura("deb"),
            "talents": ci.get("talentTree") or ci.get("talents") or x.get("talents"), "points": x.get("points"), "boss": sum(z["total"] for z in me.get("targets", []) if z.get("type") == "Boss") / max(1, sum(z["total"] for z in me.get("targets", []))), "gear": [z.get("name") for z in (me.get("gear") or [])]}
if AUTO:                                # 딜이 우두머리 하나에 몰리는 보스를 고른다
    zq = gql("query($z:Int!){worldData{zone(id:$z){encounters{id name}}}}", "보스", z=ZONE)["worldData"]["zone"]["encounters"]; best = []
    for e in zq:
        r = ((gql(RANK, "순위", e=e["id"], c="Hunter", s="Marksmanship").get("worldData") or {}).get("encounter") or {}).get("characterRankings") or {}; L = [x for x in r.get("rankings", []) if not x.get("hidden")]
        if len(L) < 60: print(e["name"], "기록 부족", len(L), flush=True); continue
        x = L[20]; a = rep(gql(ALL, "피해", r=x["report"]["code"], f=[x["report"]["fightID"]])); m = [z for z in ((a.get("all") or {}).get("data") or {}).get("entries", []) if z.get("name") == x["name"]]
        if not m: continue
        T = m[0].get("targets", []); tot = sum(z["total"] for z in T) or 1; top = max([z["total"] for z in T] or [0]) / tot; best.append((round(top, 3), e["id"], e["name"], round(x["duration"] / 60000, 1))); print("보스 비중", best[-1], flush=True)
    best.sort(reverse=True); ENC = next(b for b in best if b[3] >= 1.3)[1]; print("고른 보스", ENC, flush=True)
res = {"encounter": ENC, "date": time.strftime("%Y-%m-%d"), "low_pct": [LO, HI], "low_basis": "지역 순위 안에서의 백분위(캐릭터별 최고 기록)", "specs": {}}; low = {sp: [] for sp in SPECS}; tops = {}
for c, s in SPECS:
    r = ((gql(RANK, '순위', e=ENC, c=c, s=s).get("worldData") or {}).get("encounter") or {}).get("characterRankings") or {}
    tops[c, s] = [{"name": x["name"], "code": x["report"]["code"], "fight": x["report"]["fightID"], "dps": x["amount"], "ilvl": x.get("bracketData") or 0, "dur": x["duration"], "talents": x.get("talents"), "points": x.get("talent_points"), "pct": 99} for x in r.get("rankings", []) if not x.get("hidden")]
REG = "query($e:Int!,$c:String,$s:String,$g:String,$p:Int){worldData{encounter(id:$e){characterRankings(className:$c,specName:$s,metric:dps,serverRegion:$g,page:$p)}}}"
def region(c, s, g):                   # 지역 순위 전체. 20쪽(2,000명)에서 잘리면 진짜 하위가 없으므로 버린다
    L = []
    for p in range(1, 21):
        r = ((gql(REG, "지역", e=ENC, c=c, s=s, g=g, p=p).get("worldData") or {}).get("encounter") or {}).get("characterRankings") or {}; x = r.get("rankings") or []; L += x
        if not r.get("hasMorePages") or not x: return L
    return None
res["pool"] = {}
for sp in SPECS:
    for g in ("KR", "TW", "CN", "EU", "US"):
        L = region(*sp, g); n = len(L or []); print(sp[1], g, "잘림" if L is None else n, flush=True)
        if n < 60: continue
        for k, x in enumerate(L):
            pc = 100 * (1 - (k + 1) / n)
            if LO <= pc <= HI and not x.get("hidden"): low[sp].append({"name": x["name"], "code": x["report"]["code"], "fight": x["report"]["fightID"], "dps": x["amount"], "ilvl": x.get("bracketData") or 0, "dur": x["duration"], "talents": x.get("talents"), "points": x.get("talent_points"), "pct": round(pc)})
        res["pool"].setdefault(sp[1], []).append([g, n])
        if len(low[sp]) >= 60: break
for sp in SPECS: random.Random(7).shuffle(low[sp])
st8 = {sp: {"A": [], "B": [], "used": set(), "top": iter(tops[sp])} for sp in SPECS}
def one(sp):
    q = st8[sp]
    for a in q["top"]:
        k = next((k for k, b in enumerate(low[sp]) if k not in q["used"] and abs(a["ilvl"] - b["ilvl"]) <= 1 and abs(a["dur"] - b["dur"]) <= .5 * a["dur"]), None)
        if k is None: continue
        q["used"].add(k); y = detail(low[sp][k]); x = detail(a) if y else None
        if x and y: q["A"].append(x); q["B"].append(y); return True
    return False
for n in range(N):                    # 전문화를 돌아가며 한 쌍씩: 중간에 멈춰도 고르게 남는다
    for sp in SPECS:
        if late(): break
        one(sp)
    for sp in SPECS: res["specs"][f"{sp[1]} {sp[0]}"] = {"top": st8[sp]["A"], "low": st8[sp]["B"], "low_pool": len(low[sp])}
    json.dump(res, open(OUT + "/compare.json", "w"), ensure_ascii=False); print("바퀴", n + 1, {sp[1]: len(st8[sp]["A"]) for sp in SPECS}, time.strftime("%H:%M"), flush=True)
    if late(): print("시간 제한으로 마감"); break
