import base64,json,os,urllib.request,urllib.error
def go(u,d,h):
    try:
        with urllib.request.urlopen(urllib.request.Request(u,data=d,headers={"User-Agent":"news-shorts-analysis","Accept":"application/json",**h}),timeout=60) as r: return r.status,r.read()
    except urllib.error.HTTPError as e: return e.code,e.read()
b=base64.b64encode(f"{os.environ['WCL_CLIENT_ID'].strip()}:{os.environ['WCL_CLIENT_SECRET'].strip()}".encode()).decode()
print("빈 키?",not os.environ['WCL_CLIENT_ID'],not os.environ['WCL_CLIENT_SECRET'])
tok=None
for h in("www","forever","classic"):
    c,t=go(f"https://{h}.warcraftlogs.com/oauth/token",b"grant_type=client_credentials",{"Authorization":"Basic "+b,"Content-Type":"application/x-www-form-urlencoded"})
    ok=c==200 and b"access_token" in t; print("인증",h,c,"성공" if ok else t[:120])
    if ok and not tok: tok=json.loads(t)["access_token"]
q=json.dumps({"query":"{worldData{zone(id:3002){name encounters{id name}} expansions{id name zones{id name}}}}"}).encode()
if tok:
    for h in("www","forever","classic","fresh","vanilla"):
        c,t=go(f"https://{h}.warcraftlogs.com/api/v2/client",q,{"Authorization":"Bearer "+tok,"Content-Type":"application/json"}); print("자료",h,c,t[:900].decode("utf8","ignore") if c==200 else t[:80])
