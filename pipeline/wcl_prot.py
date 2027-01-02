"""보호 성기사 상위·하위 비교용: 마나, 준 피해, 받은 피해, 버프, 디버프. 이름은 저장하지 않는다."""
s = open("pipeline/wcl_compare.py").read(); exec(s[:s.index("if AUTO:  ")])
N = int(os.environ.get("WCL_N", "35")); O = OUT + "/prot.json"; C, SP, B = "Paladin", "Protection", 3343
REG = "query($e:Int!,$c:String,$s:String,$g:String,$p:Int){worldData{encounter(id:$e){name characterRankings(className:$c,specName:$s,metric:dps,serverRegion:$g,page:$p)}}}"
Q = """query($r:String!,$f:[Int]!){reportData{report(code:$r){fights(fightIDs:$f){startTime endTime size} who:playerDetails(fightIDs:$f,includeCombatantInfo:true) masterData{actors{id name type subType petOwner} abilities{gameID name}} t:table(dataType:DamageDone,fightIDs:$f,viewBy:Target)}}}"""
B0 = """query($r:String!,$f:[Int]!,$i:Int!){reportData{report(code:$r){b:table(dataType:Buffs,fightIDs:$f,sourceID:$i)}}}"""
E = """query($r:String!,$f:[Int]!,$i:Int!,$a:Float!,$b:Float!){reportData{report(code:$r){
c:events(dataType:Casts,fightIDs:$f,sourceID:$i,startTime:$a,endTime:$b,limit:5000,includeResources:true){data}
d:events(dataType:DamageDone,fightIDs:$f,sourceID:$i,startTime:$a,endTime:$b,limit:5000,includeResources:true){data}
u:events(dataType:Buffs,fightIDs:$f,targetID:$i,startTime:$a,endTime:$b,limit:5000){data}
t:table(dataType:Resources,fightIDs:$f,sourceID:$i,abilityID:100)}}}"""
ET = """query($r:String!,$f:[Int]!,$i:Int!,$a:Float!,$b:Float!){reportData{report(code:$r){
k:events(dataType:DamageTaken,fightIDs:$f,targetID:$i,startTime:$a,endTime:$b,limit:5000){data}
l:events(dataType:DamageTaken,fightIDs:$f,sourceID:$i,startTime:$a,endTime:$b,limit:5000){data}}}}"""
EB = """query($r:String!,$f:[Int]!,$i:Int!,$a:Float!,$b:Float!){reportData{report(code:$r){
v:events(dataType:Debuffs,fightIDs:$f,sourceID:$i,hostilityType:Enemies,startTime:$a,endTime:$b,limit:5000){data}
g:events(dataType:Resources,fightIDs:$f,sourceID:$i,startTime:$a,endTime:$b,limit:5000){data}}}}"""
dbg = [0]
def one(x, pct):
    code, fid = x["report"]["code"], x["report"]["fightID"]; r = rep(gql(Q, "정보", r=code, f=[fid]))
    if not r.get("fights"): return None
    m = r["masterData"]; me = [a["id"] for a in m["actors"] if a["name"] == x["name"] and a["type"] == "Player"]; f = r["fights"][0]; nm = {a["gameID"]: a["name"] for a in m["abilities"]}
    if not me: return None
    t0, t1 = f["startTime"], f["endTime"]; tg = [(z.get("name"), z.get("total")) for z in ((r.get("t") or {}).get("data") or {}).get("entries", [])]
    bf = {z["name"]: round(min(1, z.get("totalUptime", 0) / (t1 - t0)), 3) for z in ((rep(gql(B0, "버프", r=code, f=[fid], i=me[0])).get("b") or {}).get("data") or {}).get("auras") or []}
    if "Innervate" in bf: return "자극"
    pd = r.get("who") or {}; pd = (pd.get("data") or pd).get("playerDetails") or {}; ci = next((z.get("combatantInfo") for g in (pd.values() if isinstance(pd, dict) else []) for z in g if z.get("name") == x["name"]), None) or {}
    if isinstance(ci, list): ci = {}
    pets = [a["id"] for a in m["actors"] if a.get("petOwner") == me[0]]; own = set(me + pets)
    d = rep(gql(E, "사건", r=code, f=[fid], i=me[0], a=t0, b=t1)); d.update(rep(gql(EB, "디버프", r=code, f=[fid], i=me[0], a=t0, b=t1))); d.update(rep(gql(ET, "받은", r=code, f=[fid], i=me[0], a=t0, b=t1))); ev = lambda k: (d.get(k) or {}).get("data") or []
    tm = lambda z: round((z["timestamp"] - t0) / 1000, 3); ab = lambda z: nm.get(z.get("abilityGameID"), str(z.get("abilityGameID")))
    if not dbg[0]:
        dbg[0] = 1; print("시전 예", json.dumps({k: v for k, v in ([z for z in ev("c") if z.get("classResources")] or [{}])[0].items() if "ID" not in k}), flush=True); print("피해 예", json.dumps({k: v for k, v in (ev("d") or [{}])[0].items() if "ID" not in k}), flush=True); print("대상", tg[:4], f.get("size"), flush=True)
    res_ = lambda z: [[q.get("type"), q.get("amount"), q.get("max"), q.get("cost")] for q in z.get("classResources") or []]
    return {"pct": pct, "start": x.get("startTime"), "dps": x["amount"], "sec": (t1 - t0) / 1000, "size": f.get("size"), "ilvl": x.get("bracketData"), "targets": tg[:6], "buffs": bf, "pets": len(pets), "talents": ci.get("talentTree") or ci.get("talents") or x.get("talents"), "stats": ci.get("stats"), "gear": [[z.get("name"), z.get("slot"), z.get("permanentEnchantName")] for z in ci.get("gear") or []],
            "casts": [[tm(z), z["type"], ab(z), z.get("abilityGameID"), res_(z), z.get("x"), z.get("y"), z.get("attackPower"), z.get("facing")] for z in ev("c")],
            "dmg": [[tm(z), ab(z), z.get("amount", 0) + (z.get("absorbed") or 0), z.get("hitType"), 1 if z.get("tick") else 0, z.get("hitPoints"), z.get("maxHitPoints"), z.get("resourceActor"), z.get("buffs")] for z in ev("d") if z.get("type") == "damage"],
            "buf": [[tm(z), ab(z), z["type"], z.get("stack")] for z in ev("u") if z.get("targetID") == me[0]],
            "deb": [[tm(z), ab(z), z["type"], z.get("stack")] for z in ev("v")], "res": [[tm(z), ab(z), z.get("resourceChange"), z.get("resourceChangeType"), z.get("waste")] for z in ev("g") if z.get("type") == "resourcechange"],
            "taken": [[tm(z), ab(z), z.get("amount", 0), z.get("absorbed") or 0, z.get("blocked") or 0, z.get("mitigated") or 0, z.get("hitType"), z.get("unmitigatedAmount")] for z in max((ev("k"), ev("l")), key=len) if z.get("type") == "damage"],
            "gain": {z["name"]: [z.get("gains"), z.get("wasted")] for z in ((d.get("t") or {}).get("data") or {}).get("resources") or []}}
def rk(g, p): return ((gql(REG if g else RANK, "순위", **(dict(e=B, c=C, s=SP, g=g, p=p) if g else dict(e=B, c=C, s=SP))).get("worldData") or {}).get("encounter") or {})
WP = "query($e:Int!,$c:String,$s:String,$p:Int){worldData{encounter(id:$e){name characterRankings(className:$c,specName:$s,metric:dps,page:$p)}}}"
def pg(p): return (((gql(WP, "순위", e=B, c=C, s=SP, p=p).get("worldData") or {}).get("encounter") or {}).get("characterRankings") or {})
a, b = 1, 2
while b < 4096 and (pg(b).get("rankings") or []): a, b = b, b * 2
while b - a > 1:
    m = (a + b) // 2
    if pg(m).get("rankings"): a = m
    else: b = m
lpg = a; tot = (lpg - 1) * 100 + len(pg(lpg).get("rankings") or []); print("전 세계", lpg, "쪽", tot, "명", flush=True)
out = {"date": time.strftime("%Y-%m-%d"), "total": tot, "top": [], "low": [], "mid": [], "skip": 0}; rnd = random.Random(5)
for j, x in enumerate(pg(1).get("rankings") or []):
    if len(out["top"]) >= N: break
    if x.get("hidden"): continue
    try: d = one(x, round(100 * (1 - (j + 1) / tot), 1))
    except Exception as z: print("건너뜀", type(z).__name__, str(z)[:80], flush=True); continue
    if d == "자극": out["skip"] += 1; continue
    if d: out["top"].append(d)
print("top", len(out["top"]), flush=True); json.dump(out, open(O, "w"), ensure_ascii=False)
for k, lo, hi in (("low", 10, 35),):
    pages = sorted({max(1, int((1 - q / 100) * tot / 100) + 1) for q in [lo + (hi - lo) * (i + .5) / 6 for i in range(6)]}); 
    for p in pages:
        L = [(j, x) for j, x in enumerate(pg(p).get("rankings") or []) if not x.get("hidden")]; rnd.shuffle(L); n = 0
        for j, x in L[:14]:
            if n >= 6: break
            try: d = one(x, round(100 * (1 - ((p - 1) * 100 + j + 1) / tot), 1))
            except Exception as z: print("건너뜀", type(z).__name__, flush=True); continue
            if d == "자극": out["skip"] += 1; continue
            if not d or d["size"] != 20: continue
            c = [z[0] for z in d["casts"] if z[1] == "cast"]
            if not c or d["sec"] - c[-1] > 12: print("사망 추정 제외", flush=True); continue
            out[k].append(d); n += 1
    print(k, len(out[k]), flush=True); json.dump(out, open(O, "w"), ensure_ascii=False)
print({a: round(sum(b) / len(b), 1) for a, b in cost.items()})
