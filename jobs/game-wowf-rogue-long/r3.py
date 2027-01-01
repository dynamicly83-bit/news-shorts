from r2 import *
H=lambda z:z[3]
if __name__=='__main__':
    for n in ('Melee','Hemorrhage','Windfury Totem','Rupture','Garrote','Deadly Poison IV','Death Mark'):
        for g,X in(('상',T),('하',L)):
            hm=[z for x in X for z in x['dmg'] if z[1]==n];mn=sum(x['sec'] for x in X)/60
            ht=C.Counter(H(z) for z in hm);N=len(hm);nc=[z[2] for z in hm if H(z)==1];cr=[z[2] for z in hm if H(z)==2]
            print(f"{n:16s}{g} 분당 {N/mn:6.1f} 맞힘유형 { {k:round(v/N,2) for k,v in ht.items()} } 보통 {st.mean(nc) if nc else 0:6.0f} 치명 {st.mean(cr) if cr else 0:6.0f} 평균 {st.mean([z[2] for z in hm]):6.0f}")
    for k in('Agility','Strength','Crit','Hit','Item Level'): row(k,lambda x:((x['stats'] or {}).get(k) or {}).get('min') or 0)
    row('투사 AP 중앙',lambda x:md([c[7] for c in casts(x) if c[7]]))
    row('버튼/분',lambda x:sum(c[2] in GCD for c in casts(x))/x['sec']*60)
    # 무기
    w=lambda x,s:next((g[0] for g in x['gear'] if g[1]==s),None)
    for s in(15,16): print(s,[C.Counter(w(x,s) for x in X).most_common(9) for X in(T,L)])
    # 기력 넘침: 105 최대에서 머문 시간
    def cap(x):
        o=0;c=[k for k in casts(x) if k[2] in GCD and E3(k)];lost=0
        for a,b in zip(c,c[1:]):
            e=E3(a);f=E3(b)
            left=e[1]-(e[3] or 0)+(25 if a[2]=='Shank' else 0);need=(e[2]-left)/10.;dt=b[0]-a[0]
            if f[1]>=f[2]: lost+=max(0,dt-max(0,need))
        return lost
    row('기력 가득 차 놀린 초/분',lambda x:cap(x)/x['sec']*60)
    row('버튼 누른 때 기력',lambda x:st.mean(E3(c)[1] for c in casts(x) if c[2] in GCD and E3(c)))
    def gaps(x,th=2.5):
        c=[k[0] for k in casts(x) if k[2] in GCD];return sum(max(0,b-a-1) for a,b in zip(c,c[1:]))
    row('버튼 사이 쉰 시간 초/분',lambda x:gaps(x)/x['sec']*60)
    def mel(x):
        t=sorted({z[0] for z in x['dmg'] if z[1]=='Melee'});return sum(max(0,b-a-3) for a,b in zip(t,t[1:]))/x['sec']*60
    row('평타 끊긴 시간 초/분',mel)
    row('첫 평타',lambda x:min(z[0] for z in x['dmg'] if z[1]=='Melee'))
    row('첫 피해~',lambda x:casts(x)[0][0])
