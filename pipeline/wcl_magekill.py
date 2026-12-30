"""마법사 넴드별 딜과 처치 순간 잔여 마나. 세계 상위와 한국 백분위 고른 표본. 이름은 저장하지 않는다."""
s = open("pipeline/wcl_compare.py").read(); exec(s[:s.index("if AUTO:  ")])
O = OUT + "/magekill.json"; C = "Mage"
REG = "query($e:Int!,$c:String,$s:String,$g:String,$p:Int){worldData{encounter(id:$e){name characterRankings(className:$c,specName:$s,metric:dps,serverRegion:$g,page:$p)}}}"
Q = """query($r:String!,$f:[Int]!){reportData{report(code:$r){fights(fightIDs:$f){startTime endTime kill} masterData{actors(type:"Player"){id name} abilities{gameID name}}}}}"""
E = """query($r:String!,$f:[Int]!,$i:Int!,$a:Float!,$b:Float!){reportData{report(code:$r){c:events(dataType:Casts,fightIDs:$f,sourceID:$i,startTime:$a,endTime:$b,limit:5000,includeResources:true){data}}}}"""
KEY = ("Replenish Mana", "Restore Mana", "Evocation", "Major Spellblasting Potion", "Dark Rune", "Demonic Rune")
def one(x, pct):
    code, fid = x["report"]["code"], x["report"]["fightID"]; r = rep(gql(Q, "정보", r=code, f=[fid]))
    if not r.get("fights"): return None
    m = r["masterData"]; me = [a["id"] for a in m["actors"] if a["name"] == x["name"]]; f = r["fights"][0]; nm = {a["gameID"]: a["name"] for a in m["abilities"]}
    if not me: return None
    t0, t1 = f["startTime"], f["endTime"]; d = rep(gql(E, "마나", r=code, f=[fid], i=me[0], a=t0, b=t1)); L = []; use = []; n = 0
    for z in (d.get("c") or {}).get("data") or []:
        if z.get("type") != "cast": continue
        n += 1; t = round((z["timestamp"] - t0) / 1000, 1); q = next((q for q in z.get("classResources") or [] if q.get("type") == 0 and q.get("max")), None); k = nm.get(z.get("abilityGameID"), "")
        if q: L.append([t, q["amount"], q["max"]])
        if k in KEY: use.append([t, k])
    if not L: return None
    return {"pct": pct, "dps": x["amount"], "ilvl": x.get("bracketData"), "sec": (t1 - t0) / 1000, "kill": f.get("kill"), "end": L[-1], "min": min(a for _, a, _ in L), "n": n, "use": use, "track": L[::4]}
def rk(e, sp, g, p): return ((gql(REG if g else RANK, "순위", **(dict(e=e, c=C, s=sp, g=g, p=p) if g else dict(e=e, c=C, s=sp))).get("worldData") or {}).get("encounter") or {})
def many(L, lab):
    o = []
    for x, p in L:
        try: d = one(x, p)
        except Exception as z: print(lab, "건너뜀", type(z).__name__, flush=True); continue
        if d: o.append(d)
    print(lab, len(o), flush=True); return o
res = {"date": time.strftime("%Y-%m-%d"), "boss": {}}
def go(e, sp, nt, nk):
    r = rk(e, sp, None, 1); top = [x for x in (r.get("characterRankings") or {}).get("rankings") or [] if not x.get("hidden")]; kr = []; p = 1
    while nk and p <= 20:
        q = rk(e, sp, "KR", p).get("characterRankings") or {}; kr += q.get("rankings") or []
        if not q.get("hasMorePages"): break
        p += 1
    n = len(kr); V = [(x, round(100 * (1 - (k + 1) / n), 1)) for k, x in enumerate(kr) if not x.get("hidden")]; pick = [V[int((i + .5) * len(V) / nk)] for i in range(nk)] if len(V) >= nk > 0 else V
    res["boss"][f"{e}/{sp}"] = {"name": r.get("name"), "spec": sp, "kr_pool": n, "top": many([(x, None) for x in top[:nt]], f"{r.get('name')} {sp} 상위"), "kr": many(pick, f"{r.get('name')} {sp} 한국")}
    json.dump(res, open(O, "w"), ensure_ascii=False)
for e in (3344, 3343): go(e, "Arcane", 30, 40)
for e in (3337, 3338, 3345, 3346, 3339, 3340, 3341, 3342): go(e, "Arcane", 15, 15)
for e in (3344, 3343):
    for sp in ("Fire", "Frost"): go(e, sp, 15, 0)
print({a: round(sum(b) / len(b), 1) for a, b in cost.items()})
