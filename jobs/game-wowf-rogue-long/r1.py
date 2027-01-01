import json,statistics as st,collections as C
d=json.load(open('../game-wowf-rotation-long/rogue.json'));T,L=d['top'],d['low'];print(d['date'],d['total'],d['skip'],len(T),len(L))
md=lambda x:st.median(x) if x else 0
def row(n,f): a=[f(x) for x in T];b=[f(x) for x in L];print(f"{n:34s} {md(a):9.2f} {md(b):9.2f}  평균 {st.mean(a):8.2f} {st.mean(b):8.2f}")
if __name__=='__main__':
    for k in('dps','sec','ilvl','pct'): row(k,lambda x:x[k] or 0)
    print('sizes',C.Counter(x['size'] for x in T+L), 'start', min(x['start'] for x in T+L),max(x['start'] for x in T+L))
    x=T[0];print({k:(len(v) if isinstance(v,(list,dict)) else v) for k,v in x.items()});print(x['casts'][:25]);print(x['dmg'][:4]);print(x['deb'][:10]);print(x['res'][:8]);print(x['gain'],x['stats'],str(x['talents'])[:200])
    nm=C.Counter();[nm.update(z[2] for z in x['casts'] if z[1]=='cast') for x in T+L]
    print('--분당 시전')
    for n,_ in nm.most_common(45): 
        f=lambda x:sum(z[2]==n and z[1]=='cast' for z in x['casts'])/x['sec']*60
        print(f"{n:30s} {md([f(x) for x in T]):6.2f} {md([f(x) for x in L]):6.2f} 쓴사람 {sum(f(x)>0 for x in T)} {sum(f(x)>0 for x in L)}")
    dm=C.Counter();[dm.update({z[1]:z[2] for z in x['dmg']}) for x in T+L];al=C.Counter()
    for x in T+L:
        for z in x['dmg']: al[z[1]]+=z[2]
    print('--초당 딜 기여')
    for n,_ in al.most_common(28):
        f=lambda x:sum(z[2] for z in x['dmg'] if z[1]==n)/x['sec']
        print(f"{n:30s} {st.mean(map(f,T)):7.1f} {st.mean(map(f,L)):7.1f} 차이 {st.mean(map(f,T))-st.mean(map(f,L)):6.1f}")
    bf=C.Counter();[bf.update(x['buffs'].keys()) for x in T+L]
    print('--버프')
    for n,_ in bf.most_common(90): 
        a=sum(n in x['buffs'] for x in T);b=sum(n in x['buffs'] for x in L)
        ua=st.mean([x['buffs'].get(n,0) for x in T]);ub=st.mean([x['buffs'].get(n,0) for x in L])
        if abs(a-b)>=5 or n in('Slice and Dice',) or 'Slice' in n: print(f"{n:38s} {a} {b}  {ua:.2f} {ub:.2f}")
    print(C.Counter(str(x['talents'])[:120] for x in T).most_common(5));print(C.Counter(str(x['talents'])[:120] for x in L).most_common(8))
