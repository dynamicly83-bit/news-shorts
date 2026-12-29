"""징벌 성기사 마나와 문장 교체: 상위 10명과 한국 하위 10명의 시전·피해·중첩·마나 사건을 초 단위로 받는다. 이름은 저장하지 않는다."""
import statistics as S
s = open("pipeline/wcl_compare.py").read(); exec(s[:s.index("if AUTO:                #")])
O = OUT + "/palseal.json"; C, SP = "Paladin", "Retribution"
REG = "query($e:Int!,$c:String,$s:String,$g:String,$p:Int){worldData{encounter(id:$e){name characterRankings(className:$c,specName:$s,metric:dps,serverRegion:$g,page:$p)}}}"
Q = """query($r:String!,$f:[Int]!){reportData{report(code:$r){fights(fightIDs:$f){startTime endTime} masterData{actors(type:"Player"){id name} abilities{gameID name}} t:table(dataType:DamageDone,fightIDs:$f)}}}"""
E = """query($r:String!,$f:[Int]!,$i:Int!,$a:Float!,$b:Float!){reportData{report(code:$r){
c:events(dataType:Casts,fightIDs:$f,sourceID:$i,startTime:$a,endTime:$b,limit:5000,includeResources:true){data}
d:events(dataType:DamageDone,fightIDs:$f,sourceID:$i,startTime:$a,endTime:$b,limit:5000){data}
u:events(dataType:Buffs,fightIDs:$f,targetID:$i,startTime:$a,endTime:$b,limit:5000){data}
z:events(dataType:Resources,fightIDs:$f,targetID:$i,startTime:$a,endTime:$b,limit:5000){data}
t:table(dataType:Resources,fightIDs:$f,sourceID:$i,abilityID:100) b:table(dataType:Buffs,fightIDs:$f,sourceID:$i)}}}"""
def one(x):
    code, fid = x["report"]["code"], x["report"]["fightID"]; r = rep(gql(Q, "정보", r=code, f=[fid]))
    if not r.get("fights"): return None
    m = r["masterData"]; me = [a["id"] for a in m["actors"] if a["name"] == x["name"]]; f = r["fights"][0]; nm = {a["gameID"]: a["name"] for a in m["abilities"]}
    if not me: return None
    en = [z for z in ((r.get("t") or {}).get("data") or {}).get("entries", []) if z.get("name") == x["name"]]; T = en[0].get("targets", []) if en else []; tot = sum(z["total"] for z in T) or 1; t0, t1 = f["startTime"], f["endTime"]
    d = rep(gql(E, "사건", r=code, f=[fid], i=me[0], a=t0, b=t1)); ev = lambda k: (d.get(k) or {}).get("data") or []; tm = lambda z: round((z["timestamp"] - t0) / 1000, 2); ab = lambda z: nm.get(z.get("abilityGameID"), str(z.get("abilityGameID")))
    mana = lambda z: next(([q["amount"], q["max"]] for q in z.get("classResources") or [] if q.get("type") == 0 and q.get("max")), None)
    return {"dps": x["amount"], "ilvl": x.get("bracketData"), "sec": (t1 - t0) / 1000, "share": max([z["total"] for z in T] or [0]) / tot, "active": (en[0].get("activeTime", 0) if en else 0) / (t1 - t0),
            "casts": [[tm(z), ab(z), z.get("abilityGameID"), mana(z)] for z in ev("c") if z.get("type") == "cast"],
            "dmg": [[tm(z), ab(z), z.get("abilityGameID"), z.get("amount", 0), z.get("hitType"), 1 if z.get("tick") else 0, z.get("targetID")] for z in ev("d") if z.get("type") == "damage"],
            "buf": [[tm(z), ab(z), z["type"], z.get("stack")] for z in ev("u") if any(w in ab(z) for w in ("Seal", "Wrath", "Echo"))],
            "res": [[tm(z), ab(z), z.get("resourceChange"), z.get("waste"), z.get("resourceChangeType")] for z in ev("z")],
            "gain": {z["name"]: [z.get("gains"), z.get("wasted")] for z in ((d.get("t") or {}).get("data") or {}).get("resources") or []},
            "buffs": {z["name"]: round(min(1, z.get("totalUptime", 0) / (t1 - t0)), 2) for z in ((d.get("b") or {}).get("data") or {}).get("auras") or []}}
def rk(e, g, p): return ((gql(REG if g else RANK, "순위", **(dict(e=e, c=C, s=SP, g=g, p=p) if g else dict(e=e, c=C, s=SP))).get("worldData") or {}).get("encounter") or {})
res = {"date": time.strftime("%Y-%m-%d"), "boss": {}}; dur = {}
for e in (3337, 3338, 3345, 3346, 3344, 3339, 3340, 3341, 3342, 3343):
    r = rk(e, None, 1); L = [x for x in (r.get("characterRankings") or {}).get("rankings") or [] if not x.get("hidden")]; dur[e] = (r.get("name"), S.median([x["duration"] / 1000 for x in L[:50]]) if L else 0, L); print(e, dur[e][:2], len(L), flush=True)
def take(L, n, lab):
    o = []
    for x in L:
        d = one(x)
        if d and d["casts"]:
            o.append(d); m = [z[3] for z in d["casts"] if z[3]]; print(lab, len(o), round(d["dps"]), f"{d['sec']:.0f}초", "단일", round(d["share"], 2), "피해", len(d["dmg"]), "버프", len(d["buf"]), "마나", m[0] if m else None, m[-1] if m else None, flush=True)
        if len(o) >= n: break
    return o
longe = None
for e in sorted((e for e in dur if e != 3344), key=lambda e: -dur[e][1]):
    d = take(dur[e][2][5:7], 1, dur[e][0])
    if d and d[0]["share"] > .8 and dur[e][1] > 85: longe = e; break
print("긴 단일 보스", longe, dur.get(longe, ("", 0))[:2], flush=True)
for e in [3344] + ([longe] if longe else []):
    kr = []; p = 1
    while p <= 20:
        r = rk(e, "KR", p).get("characterRankings") or {}; kr += r.get("rankings") or []
        if not r.get("hasMorePages"): break
        p += 1
    n = len(kr); low = [x for k, x in enumerate(kr) if 5 <= 100 * (1 - (k + 1) / n) <= 40 and not x.get("hidden")]; random.Random(11).shuffle(low)
    res["boss"][e] = {"name": dur[e][0], "median_top50_sec": dur[e][1], "kr_pool": n, "top": take(dur[e][2], 10, "상위"), "low": take(low, 10, "하위")}
    json.dump(res, open(O, "w"), ensure_ascii=False)
print({a: round(sum(b) / len(b), 1) for a, b in cost.items()})
