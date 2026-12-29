"""모든 딜 전문화의 상위 100명 평균과 한국 기록 수 (보스별). 이름은 저장하지 않는다."""
import statistics as S
s = open("pipeline/wcl_compare.py").read(); exec(s[:s.index("if AUTO:  ")])
A = [("Druid", "Balance"), ("Druid", "Feral"), ("Warrior", "Arms"), ("Warrior", "Fury"), ("Paladin", "Retribution"), ("Hunter", "BeastMastery"), ("Hunter", "Marksmanship"), ("Hunter", "Survival"), ("Rogue", "Assassination"), ("Rogue", "Combat"), ("Rogue", "Subtlety"), ("Priest", "Shadow"), ("Shaman", "Elemental"), ("Shaman", "Enhancement"), ("Mage", "Arcane"), ("Mage", "Fire"), ("Mage", "Frost"), ("Warlock", "Affliction"), ("Warlock", "Demonology"), ("Warlock", "Destruction")]
REG = "query($e:Int!,$c:String,$s:String,$p:Int){worldData{encounter(id:$e){characterRankings(className:$c,specName:$s,metric:dps,serverRegion:\"KR\",page:$p)}}}"
def rk(q, **v): return ((gql(q, "순위", **v).get("worldData") or {}).get("encounter") or {}).get("characterRankings") or {}
res = {}
for e, nm in ((3344, "부패의 고대정령"), (3343, "Tracker"), (3337, "반달라르")):
    for c, sp in A:
        L = [x["amount"] for x in rk(RANK, e=e, c=c, s=sp).get("rankings") or []]; n = 0
        if e == 3344:
            p = 1
            while p <= 20:
                r = rk(REG, e=e, c=c, s=sp, p=p); n += len(r.get("rankings") or [])
                if not r.get("hasMorePages"): break
                p += 1
        res[f"{e} {c} {sp}"] = [L, n]; print(nm, c, sp, "명", len(L), "1위", round(L[0]) if L else 0, "상위10", round(S.mean(L[:10])) if L else 0, "상위100", round(S.mean(L)) if L else 0, "한국", n, flush=True)
json.dump(res, open(OUT + "/specs.json", "w"))
