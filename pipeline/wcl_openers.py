"""상위 유저의 전투 시작 30초 시전 순서. 사용: WCL_SCRIPT=pipeline/wcl_openers.py (환경변수 WCL_BOSS=보스 번호). 캐릭터 이름은 저장하지 않는다."""
import os
s = open("pipeline/wcl_compare.py").read(); exec(s[:s.index("seen = set()")])
Q = """query($r:String!,$f:[Int]!){reportData{report(code:$r){fights(fightIDs:$f){startTime endTime} masterData{actors(type:"Player"){id name} abilities{gameID name}}}}}"""
E = """query($r:String!,$f:[Int]!,$i:Int!,$a:Float!,$b:Float!){reportData{report(code:$r){events(dataType:Casts,fightIDs:$f,sourceID:$i,startTime:$a,endTime:$b,limit:400){data}}}}"""
res = {}
for c, sp in SPECS:
    r = ((gql(RANK, "순위", e=ENC, c=c, s=sp).get("worldData") or {}).get("encounter") or {}).get("characterRankings") or {}; out = []
    for x in [x for x in r.get("rankings", []) if not x.get("hidden")][:9]:
        code, fid = x["report"]["code"], x["report"]["fightID"]; a = (gql(Q, "정보", r=code, f=[fid]).get("reportData") or {}).get("report") or {}; m = a.get("masterData") or {}; me = [z["id"] for z in m.get("actors") or [] if z["name"] == x["name"]]
        if not me or not a.get("fights"): continue
        t0 = a["fights"][0]["startTime"]; nm = {z["gameID"]: z["name"] for z in m.get("abilities") or []}; ev = (((gql(E, "순서", r=code, f=[fid], i=me[0], a=t0 - 0.0, b=t0 + 30000.0).get("reportData") or {}).get("report") or {}).get("events") or {}).get("data") or []
        out.append([[round((z["timestamp"] - t0) / 1000, 1), nm.get(z["abilityGameID"], str(z["abilityGameID"]))] for z in ev if z.get("type") == "cast"])
        if len(out) == 6: break
    res[f"{sp} {c}"] = out; print(sp, len(out), flush=True); json.dump(res, open(OUT + "/openers.json", "w"), ensure_ascii=False)
print({a: round(sum(b) / len(b), 1) for a, b in cost.items()})
