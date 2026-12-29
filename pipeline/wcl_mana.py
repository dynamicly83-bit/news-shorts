"""공격대 기록에 마나 변화가 남아 있는지 확인한다. 이름은 저장하지 않는다."""
s = open("pipeline/wcl_compare.py").read(); exec(s[:s.index("seen = set()")])
R = "query($e:Int!,$c:String,$s:String,$m:CharacterRankingMetricType){worldData{encounter(id:$e){name characterRankings(className:$c,specName:$s,metric:$m,page:1)}}}"
M = """query($r:String!,$f:[Int]!){reportData{report(code:$r){fights(fightIDs:$f){startTime endTime} masterData{actors(type:"Player"){id name subType}}}}}"""
E = """query($r:String!,$f:[Int]!,$i:Int!,$a:Float!,$b:Float!){reportData{report(code:$r){casts:events(dataType:Casts,fightIDs:$f,sourceID:$i,startTime:$a,endTime:$b,limit:2000,includeResources:true){data} res:events(dataType:Resources,fightIDs:$f,sourceID:$i,startTime:$a,endTime:$b,limit:2000,includeResources:true){data} tab:table(dataType:Resources,fightIDs:$f,sourceID:$i,abilityID:100) gr:graph(dataType:Resources,fightIDs:$f,sourceID:$i,abilityID:100)}}}"""
for c, sp, m in (("Priest", "Holy", "hps"), ("Druid", "Restoration", "hps"), ("Mage", "Arcane", "dps"), ("Shaman", "Restoration", "hps"), ("Paladin", "Holy", "hps")):
    k = ((gql(R, "순위", e=3344, c=c, s=sp, m=m).get("worldData") or {}).get("encounter") or {}).get("characterRankings") or {}
    L = [x for x in k.get("rankings") or [] if not x.get("hidden")][:2]; print("==", c, sp, "순위 인원", len(k.get("rankings") or []))
    for x in L[:1]:
        code, fid = x["report"]["code"], x["report"]["fightID"]; r = (gql(M, "정보", r=code, f=[fid]).get("reportData") or {}).get("report") or {}
        me = [a["id"] for a in r["masterData"]["actors"] if a["name"] == x["name"]]; f = r["fights"][0]
        d = (gql(E, "마나", r=code, f=[fid], i=me[0], a=f["startTime"], b=f["endTime"]).get("reportData") or {}).get("report") or {}
        ev = (d.get("casts") or {}).get("data") or []; cv = [(round((z["timestamp"] - f["startTime"]) / 1000), q.get("amount"), q.get("max"), q.get("type")) for z in ev for q in z.get("classResources") or [] if q.get("type") == 0]
        print("전투", round((f["endTime"] - f["startTime"]) / 1000), "초 / 시전", len(ev), "/ 마나값 있는 시전", len(cv)); st_ = max(1, len(cv) // 14); print(" 곡선", [(a, f"{b * 100 // max(1, m_)}%") for a, b, m_, _ in cv[::st_]], cv[:1])
        rs = (d.get("res") or {}).get("data") or []; g = {}
        for z in rs: g.setdefault(z.get("abilityGameID"), [0, 0]); g[z.get("abilityGameID")][0] += 1; g[z.get("abilityGameID")][1] += z.get("resourceChange") or 0
        print(" 회복", len(rs), sorted(g.items(), key=lambda q: -q[1][1])[:8], "예", str(rs[:1])[:300]); print(" 표", str(d.get("tab"))[:350]); print(" 그래프", str(d.get("gr"))[:350])
print({a: round(sum(b) / len(b), 1) for a, b in cost.items()})
