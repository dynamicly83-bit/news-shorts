"""최근 올라온 기록에 던전 전투가 있는지 센다. 이름은 저장하지 않는다."""
import collections
s = open("pipeline/wcl_compare.py").read(); exec(s[:s.index("seen = set()")])
print([(z["id"], z["name"]) for z in gql("query{worldData{zones{id name}}}", "z")["worldData"]["zones"]], flush=True)
now = time.time() * 1000; C = collections.Counter(); R = collections.Counter(); B = collections.defaultdict(collections.Counter); ex = {}; tot = 0
Q = "query($p:Int,$a:Float,$b:Float){reportData{reports(limit:50,page:$p,startTime:$a,endTime:$b){data{code zone{id name} region{compactName} fights{name encounterID kill size averageItemLevel gameZone{id name}}}}}}"
for h in (6, 14, 24, 40, 60, 90):
    for p in (1, 2):
        d = ((gql(Q, "기록", p=p, a=now - h * 3600e3 - 3600e3 * 2, b=now - h * 3600e3).get("reportData") or {}).get("reports") or {}).get("data") or []
        for r in d:
            tot += 1; zs = set()
            for f in r.get("fights") or []:
                g = (f.get("gameZone") or {}).get("name") or "?"; zs.add(g); C[g] += 1
                if f.get("encounterID"): B[g][(f["name"], f["encounterID"])] += 1; ex.setdefault(g, (f.get("size"), f.get("averageItemLevel")))
            for g in zs: R[g] += 1
    print(h, "기록", tot, flush=True)
for g, n in R.most_common(40): print(g, "| 기록", n, "| 전투", C[g], "| 예", ex.get(g), "| 보스", B[g].most_common(6))
print({a: round(sum(b) / len(b), 1) for a, b in cost.items()})
