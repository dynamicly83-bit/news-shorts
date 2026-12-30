"""비전 마법사 마나 관리: 상위 10명과 한국 하위 10명의 시전·피해·중첩·마나 사건을 초 단위로 받는다. 이름은 저장하지 않는다."""
import statistics as S
s = open("pipeline/wcl_compare.py").read(); exec(s[:s.index("if AUTO:  ")])
O = OUT + "/magemana2.json"; C, SP = "Mage", "Arcane"
REG = "query($e:Int!,$c:String,$s:String,$g:String,$p:Int){worldData{encounter(id:$e){name characterRankings(className:$c,specName:$s,metric:dps,serverRegion:$g,page:$p)}}}"
Q = """query($r:String!,$f:[Int]!){reportData{report(code:$r){fights(fightIDs:$f){startTime endTime} masterData{actors(type:"Player"){id name} abilities{gameID name}} t:table(dataType:DamageDone,fightIDs:$f)}}}"""
E = """query($r:String!,$f:[Int]!,$i:Int!,$a:Float!,$b:Float!){reportData{report(code:$r){
c:events(dataType:Casts,fightIDs:$f,sourceID:$i,startTime:$a,endTime:$b,limit:5000,includeResources:true){data}
u:events(dataType:Buffs,fightIDs:$f,targetID:$i,startTime:$a,endTime:$b,limit:5000){data}
t:table(dataType:Resources,fightIDs:$f,sourceID:$i,abilityID:100) b:table(dataType:Buffs,fightIDs:$f,sourceID:$i)}}}"""
def one(x):
    code, fid = x["report"]["code"], x["report"]["fightID"]; r = rep(gql(Q, "정보", r=code, f=[fid]))
    if not r.get("fights"): return None
    m = r["masterData"]; me = [a["id"] for a in m["actors"] if a["name"] == x["name"]]; f = r["fights"][0]; nm = {a["gameID"]: a["name"] for a in m["abilities"]}
    if not me: return None
    en = [z for z in ((r.get("t") or {}).get("data") or {}).get("entries", []) if z.get("name") == x["name"]]; T = en[0].get("targets", []) if en else []; tot = sum(z["total"] for z in T) or 1; t0, t1 = f["startTime"], f["endTime"]
    d = rep(gql(E, "사건", r=code, f=[fid], i=me[0], a=t0, b=t1)); ev = lambda k: (d.get(k) or {}).get("data") or []; tm = lambda z: round((z["timestamp"] - t0) / 1000, 2); ab = lambda z: nm.get(z.get("abilityGameID"), str(z.get("abilityGameID")))
    mana = lambda z: next(([q["amount"], q["max"]] for q in z.get("classResources") or [] if q.get("type") == 0 and q.get("max")), None)
    return {"start": x.get("startTime"), "dps": x["amount"], "ilvl": x.get("bracketData"), "sec": (t1 - t0) / 1000, "share": max([z["total"] for z in T] or [0]) / tot, "active": (en[0].get("activeTime", 0) if en else 0) / (t1 - t0),
            "casts": [[tm(z), ab(z), z.get("abilityGameID"), mana(z)] for z in ev("c") if z.get("type") == "cast"],
            "dmg": [[tm(z), ab(z), z.get("amount", 0)] for z in ev("d") if z.get("type") == "damage"],
            "buf": [[tm(z), ab(z), z["type"], z.get("stack")] for z in ev("u") if any(w in ab(z) for w in ("Arcane", "Evocation", "Clearcasting", "Presence", "Rune", "Missile", "Power", "Mana", "Potion"))],
            "res": [[tm(z), ab(z), z.get("resourceChange"), z.get("waste"), z.get("resourceChangeType")] for z in ev("z")],
            "gain": {z["name"]: [z.get("gains"), z.get("wasted")] for z in ((d.get("t") or {}).get("data") or {}).get("resources") or []},
            "buffs": {z["name"]: round(min(1, z.get("totalUptime", 0) / (t1 - t0)), 2) for z in ((d.get("b") or {}).get("data") or {}).get("auras") or []}}
def rk(e, g, p): return ((gql(REG if g else RANK, "순위", **(dict(e=e, c=C, s=SP, g=g, p=p) if g else dict(e=e, c=C, s=SP))).get("worldData") or {}).get("encounter") or {})
res = {"date": time.strftime("%Y-%m-%d"), "boss": {}}
def take(L, lab):
    o = []
    for x, p in L:
        try: d = one(x)
        except Exception as z: print("건너뜀", type(z).__name__, flush=True); continue
        if d and d["casts"]: d["pct"] = p; d["dmg"] = []; d["res"] = []; o.append(d)
    print(lab, len(o), "정신 자극", sum("Innervate" in d["buffs"] for d in o), flush=True); return o
for e, nt, nk in ((3343, 60, 60), (3346, 30, 0)):
    r = rk(e, None, 1); T = [(x, None) for x in (r.get("characterRankings") or {}).get("rankings") or [] if not x.get("hidden")][:nt]; kr = []; p = 1
    while nk and p <= 20:
        q = rk(e, "KR", p).get("characterRankings") or {}; kr += q.get("rankings") or []
        if not q.get("hasMorePages"): break
        p += 1
    n = len(kr); V = [(x, round(100 * (1 - (k + 1) / n), 1)) for k, x in enumerate(kr) if not x.get("hidden")]
    res["boss"][e] = {"name": r.get("name"), "top": take(T, "상위"), "kr": take([V[int((i + .5) * len(V) / nk)] for i in range(nk)] if nk else [], "한국")}
    json.dump(res, open(O, "w"), ensure_ascii=False)
print({a: round(sum(b) / len(b), 1) for a, b in cost.items()})
