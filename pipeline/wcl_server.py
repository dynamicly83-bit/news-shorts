"""한 서버의 전문화별 상위 유저 딜사이클. 환경변수 WCL_SERVER(이름, 예: 하이잘) WCL_BOSS WCL_N. 결과 server_top.json. 캐릭터 이름은 저장하지 않는다."""
import os
s = open("pipeline/wcl_compare.py").read(); exec(s[:s.index("if AUTO:  ")])
WANT = [w.strip().lower() for w in os.environ["WCL_SERVER"].split(",")]
rg = gql("query{worldData{regions{id compactName}}}", "지역목록")["worldData"]["regions"]; print(rg, flush=True)
kr = next(x["id"] for x in rg if x["compactName"].upper() == "KR"); srv = []
for p in range(1, 6):
    r = gql("query($i:Int!,$p:Int){worldData{region(id:$i){servers(limit:100,page:$p){data{id name slug normalizedName} has_more_pages}}}}", "서버", i=kr, p=p)["worldData"]["region"]["servers"]; srv += r["data"]
    if not r["has_more_pages"]: break
print([(x["name"], x["slug"], x["normalizedName"]) for x in srv], flush=True)
hit = [x for x in srv if any(w in (x["name"] or "").lower() or w in (x["slug"] or "").lower() for w in WANT)]; print("찾은 서버", hit, flush=True)
if not hit: raise SystemExit("서버 없음")
SQ = "query($e:Int!,$c:String,$s:String,$g:String,$v:String){worldData{encounter(id:$e){characterRankings(className:$c,specName:$s,metric:dps,serverRegion:$g,serverSlug:$v,page:1)}}}"
Q = """query($r:String!,$f:[Int]!){reportData{report(code:$r){fights(fightIDs:$f){startTime endTime} masterData{actors(type:"Player"){id name} abilities{gameID name}}}}}"""
E = """query($r:String!,$f:[Int]!,$i:Int!,$a:Float!,$b:Float!){reportData{report(code:$r){events(dataType:Casts,fightIDs:$f,sourceID:$i,startTime:$a,endTime:$b,limit:400){data}}}}"""
res = {"server": hit[0]["name"], "encounter": ENC, "date": time.strftime("%Y-%m-%d"), "specs": {}}; L = {}
for c, sp in SPECS:
    r = ((gql(SQ, "순위", e=ENC, c=c, s=sp, g="KR", v=hit[0]["slug"]).get("worldData") or {}).get("encounter") or {}).get("characterRankings") or {}; R = r.get("rankings") or []
    L[c, sp] = [x for x in R if not x.get("hidden")]; print(sp, "서버 순위 인원", len(R), r.get("hasMorePages"), {((x.get("server") or {}).get("name")) for x in R[:20]}, flush=True)
    res["specs"][f"{sp} {c}"] = {"pool": len(R), "top": []}
used = {k: 0 for k in L}
for n in range(N):
    for c, sp in SPECS:
        q = res["specs"][f"{sp} {c}"]["top"]
        while used[c, sp] < len(L[c, sp]) and len(q) <= n:
            x = L[c, sp][used[c, sp]]; used[c, sp] += 1; code, fid = x["report"]["code"], x["report"]["fightID"]
            d = detail({"name": x["name"], "code": code, "fight": fid, "dps": x["amount"], "ilvl": x.get("bracketData") or 0, "talents": x.get("talents"), "points": x.get("talent_points")})
            if not d: continue
            d["rank"] = used[c, sp]
            if n < 5:
                a = (gql(Q, "정보", r=code, f=[fid]).get("reportData") or {}).get("report") or {}; m = a.get("masterData") or {}; me = [z["id"] for z in m.get("actors") or [] if z["name"] == x["name"]]
                if me and a.get("fights"):
                    t0 = a["fights"][0]["startTime"]; nm = {z["gameID"]: z["name"] for z in m.get("abilities") or []}; ev = (((gql(E, "순서", r=code, f=[fid], i=me[0], a=float(t0), b=t0 + 30000.0).get("reportData") or {}).get("report") or {}).get("events") or {}).get("data") or []
                    d["open"] = [[round((z["timestamp"] - t0) / 1000, 1), nm.get(z["abilityGameID"], str(z["abilityGameID"]))] for z in ev if z.get("type") == "cast"]
            q.append(d)
    json.dump(res, open(OUT + "/server_top.json", "w"), ensure_ascii=False); print("바퀴", n + 1, {k: len(v["top"]) for k, v in res["specs"].items()}, time.strftime("%H:%M"), flush=True)
print({a: round(sum(b) / len(b), 1) for a, b in cost.items()})
