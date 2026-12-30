"""비전 마법사 마나·딜 계산용: 시전 비용, 피해, 중첩, 위치, 보스 체력. 이름은 저장하지 않는다."""
s = open("pipeline/wcl_compare.py").read(); exec(s[:s.index("if AUTO:  ")])
N = int(os.environ.get("WCL_N", "35")); O = OUT + "/magemath.json"; C, SP, B = "Mage", "Arcane", 3343
REG = "query($e:Int!,$c:String,$s:String,$g:String,$p:Int){worldData{encounter(id:$e){name characterRankings(className:$c,specName:$s,metric:dps,serverRegion:$g,page:$p)}}}"
Q = """query($r:String!,$f:[Int]!){reportData{report(code:$r){fights(fightIDs:$f){startTime endTime size} masterData{actors{id name type subType} abilities{gameID name}} t:table(dataType:DamageDone,fightIDs:$f,viewBy:Target)}}}"""
B0 = """query($r:String!,$f:[Int]!,$i:Int!){reportData{report(code:$r){b:table(dataType:Buffs,fightIDs:$f,sourceID:$i)}}}"""
E = """query($r:String!,$f:[Int]!,$i:Int!,$a:Float!,$b:Float!){reportData{report(code:$r){
c:events(dataType:Casts,fightIDs:$f,sourceID:$i,startTime:$a,endTime:$b,limit:5000,includeResources:true){data}
d:events(dataType:DamageDone,fightIDs:$f,sourceID:$i,startTime:$a,endTime:$b,limit:5000,includeResources:true){data}
u:events(dataType:Buffs,fightIDs:$f,targetID:$i,startTime:$a,endTime:$b,limit:5000){data}
t:table(dataType:Resources,fightIDs:$f,sourceID:$i,abilityID:100)}}}"""
dbg = [0]
def one(x, pct):
    code, fid = x["report"]["code"], x["report"]["fightID"]; r = rep(gql(Q, "정보", r=code, f=[fid]))
    if not r.get("fights"): return None
    m = r["masterData"]; me = [a["id"] for a in m["actors"] if a["name"] == x["name"] and a["type"] == "Player"]; f = r["fights"][0]; nm = {a["gameID"]: a["name"] for a in m["abilities"]}
    if not me: return None
    t0, t1 = f["startTime"], f["endTime"]; tg = [(z.get("name"), z.get("total")) for z in ((r.get("t") or {}).get("data") or {}).get("entries", [])]
    bf = {z["name"]: round(min(1, z.get("totalUptime", 0) / (t1 - t0)), 3) for z in ((rep(gql(B0, "버프", r=code, f=[fid], i=me[0])).get("b") or {}).get("data") or {}).get("auras") or []}
    if "Innervate" in bf: return "자극"
    d = rep(gql(E, "사건", r=code, f=[fid], i=me[0], a=t0, b=t1)); ev = lambda k: (d.get(k) or {}).get("data") or []
    tm = lambda z: round((z["timestamp"] - t0) / 1000, 3); ab = lambda z: nm.get(z.get("abilityGameID"), str(z.get("abilityGameID")))
    if not dbg[0]:
        dbg[0] = 1; print("시전 예", json.dumps({k: v for k, v in ([z for z in ev("c") if z.get("classResources")] or [{}])[0].items() if "ID" not in k}), flush=True); print("피해 예", json.dumps({k: v for k, v in (ev("d") or [{}])[0].items() if "ID" not in k}), flush=True); print("대상", tg[:4], f.get("size"), flush=True)
    res_ = lambda z: next(([q.get("amount"), q.get("max"), q.get("cost")] for q in z.get("classResources") or [] if q.get("type") == 0 and q.get("max")), None)
    return {"pct": pct, "start": x.get("startTime"), "dps": x["amount"], "sec": (t1 - t0) / 1000, "size": f.get("size"), "ilvl": x.get("bracketData"), "targets": tg[:6], "buffs": bf,
            "casts": [[tm(z), z["type"], ab(z), z.get("abilityGameID"), res_(z), z.get("x"), z.get("y"), z.get("spellPower")] for z in ev("c")],
            "dmg": [[tm(z), ab(z), z.get("amount", 0) + (z.get("absorbed") or 0), z.get("hitType"), 1 if z.get("tick") else 0, z.get("hitPoints"), z.get("maxHitPoints"), z.get("resourceActor"), z.get("buffs")] for z in ev("d") if z.get("type") == "damage"],
            "buf": [[tm(z), ab(z), z["type"], z.get("stack")] for z in ev("u") if z.get("targetID") == me[0]],
            "gain": {z["name"]: [z.get("gains"), z.get("wasted")] for z in ((d.get("t") or {}).get("data") or {}).get("resources") or []}}
def rk(g, p): return ((gql(REG if g else RANK, "순위", **(dict(e=B, c=C, s=SP, g=g, p=p) if g else dict(e=B, c=C, s=SP))).get("worldData") or {}).get("encounter") or {})
out = {"date": time.strftime("%Y-%m-%d"), "top": [], "kr": [], "skip": 0}
def add(k, L, n):
    for x, p in L:
        if len(out[k]) >= n: break
        try: d = one(x, p)
        except Exception as z: print("건너뜀", type(z).__name__, str(z)[:80], flush=True); continue
        if d == "자극": out["skip"] += 1; continue
        if d: out[k].append(d)
    print(k, len(out[k]), "자극 제외", out["skip"], flush=True); json.dump(out, open(O, "w"), ensure_ascii=False)
add("top", [(x, None) for x in (rk(None, 1).get("characterRankings") or {}).get("rankings") or [] if not x.get("hidden")], N)
if N > 5:
    kr = []; p = 1
    while p <= 20:
        q = rk("KR", p).get("characterRankings") or {}; kr += q.get("rankings") or []
        if not q.get("hasMorePages"): break
        p += 1
    V = [(x, round(100 * (1 - (k + 1) / len(kr)), 1)) for k, x in enumerate(kr) if not x.get("hidden")]; add("kr", [V[int((i + .5) * len(V) / 36)] for i in range(36)], 36)
print({a: round(sum(b) / len(b), 1) for a, b in cost.items()})
