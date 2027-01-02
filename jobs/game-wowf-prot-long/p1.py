import json,statistics as st,collections as C
d=json.load(open('../game-wowf-rotation-long/prot.json'));T,L=d['top'],d['low'];md=lambda x:st.median(x) if x else 0
casts=lambda x,n=None:[c for c in x['casts'] if c[1]=='cast' and (n is None or c[2]==n)]
mana=lambda c:next((q for q in c[4] if q[0]==0),None)
bh=lambda x:[k for k in x['taken'] if k[1]=='Melee']
def row(n,f,G=None):
    G=G or (T,L);print(f"{n:30s}"+''.join(f"{md([f(x) for x in g]):9.2f}({st.mean([f(x) for x in g]):.2f})" for g in G))
if __name__=='__main__':
    print(d['date'],d['total'],len(T),len(L))
    for k in('dps','sec','ilvl','pct'): row(k,lambda x:x[k] or 0)
    for g in(T,L): print('근접 피격/분',sorted(round(len(bh(x))/x['sec']*60,1) for x in g))
    x=T[0];print(x['taken'][:4]);print(x['casts'][:14]);print(x['targets'],x['gain'])
    nm=C.Counter();[nm.update(z[2] for z in casts(x)) for x in T+L];print('--분당 시전')
    for n,_ in nm.most_common(40):
        f=lambda x:len(casts(x,n))/x['sec']*60
        print(f"{n:28s} {md(list(map(f,T))):6.2f} {md(list(map(f,L))):6.2f} 쓴사람 {sum(f(x)>0 for x in T)} {sum(f(x)>0 for x in L)}")
    al=C.Counter()
    for x in T+L:
        for z in x['dmg']: al[z[1]]+=z[2]
    print('--초당 딜')
    for n,_ in al.most_common(20):
        f=lambda x:sum(z[2] for z in x['dmg'] if z[1]==n)/x['sec'];print(f"{n:28s} {st.mean(map(f,T)):7.1f} {st.mean(map(f,L)):7.1f}")
    bf=C.Counter();[bf.update(x['buffs'].keys()) for x in T+L];print('--버프')
    for n,_ in bf.most_common(110):
        a=st.mean([x['buffs'].get(n,0) for x in T]);b=st.mean([x['buffs'].get(n,0) for x in L])
        if any(k in n for k in('Seal','Fury','Holy Shield','Iron','Redoubt','Aura','Bulwark','Shield','Judg','Swift','Conse','Vengeance','Devotion','Wisdom')): print(f"{n:34s} {sum(n in x['buffs'] for x in T)} {sum(n in x['buffs'] for x in L)}  {a:.2f} {b:.2f}")
