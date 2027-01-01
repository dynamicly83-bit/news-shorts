from r6 import *
for x in T+L: x['m']=marks(x)
G=(('상위',T),('하위',L))
for x in T[:5]+L[:3]:
    print(round(x['dps']),[(m['cp'],m['hit'],round(.12*m['cp']*(m['ph']+2*m['bl'])),next((c[7] for c in casts(x,'Death Mark') if c[0]==m['t']),0)) for m in x['m'] if m['hit']])
# 저항·경감 없는 계수: 작은 양에서 hit/(기대)
R=[(m['hit']/(.12*m['cp']*(m['ph']+2*m['bl'])),m,x) for x in T+L for m in x['m'] if m['hit'] and m['end']>7 and m['cp']>=4]
print('비율 분포',[round(q,2) for q in st.quantiles([a[0] for a in R],n=20)])
same=C.Counter()
for g,X in G:
    n=d=0
    for x in X:
        c=C.Counter(m['hit'] for m in x['m'] if m['hit'] and m['cp']==5);d+=sum(v for v in c.values() if v>1);n+=sum(c.values())
    print(g,'똑같은 값이 반복된 5점 징표',d,n,round(d/n,2))
