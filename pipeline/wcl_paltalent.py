"""징벌 성기사 상위 100명의 특성 분포 (보스별). 이름은 저장하지 않는다."""
import collections as C
s = open("pipeline/wcl_compare.py").read(); exec(s[:s.index("if AUTO:  ")])
R = "query($e:Int!){worldData{encounter(id:$e){name characterRankings(className:\"Paladin\",specName:\"Retribution\",metric:dps,includeCombatantInfo:true)}}}"
res = {}
for e in (3344, 3343, 3337, 3338, 3339, 3340, 3341, 3342, 3345, 3346):
    r = ((gql(R, "순위", e=e).get("worldData") or {}).get("encounter") or {}); L = (r.get("characterRankings") or {}).get("rankings") or []
    res[e] = {"name": r.get("name"), "rows": [{"dps": x.get("amount"), "ilvl": x.get("bracketData"), "talents": x.get("talents"), "points": x.get("talent_points"), "gear": [[g.get("id"), g.get("name")] for g in x.get("gear") or []]} for x in L]}
    print(e, r.get("name"), len(L), "특성 있음", sum(bool(x.get("talents")) for x in L), str((L or [{}])[0].get("talents"))[:400], flush=True)
json.dump(res, open(OUT + "/paltalent.json", "w"), ensure_ascii=False)
