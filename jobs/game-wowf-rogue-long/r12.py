from r6 import *
for x in T+L: x['m']=marks(x)
N={'Hemorrhage':'과다','Shank':'찌르기','Rupture':'파열','Ghostly Strike':'그림자','Garrote':'목조','Death Mark':'징표','Eviscerate':'절개','Slice and Dice':'난도','Premeditation':'사전','Vanish':'소멸','Preparation':'마음'}
for g,X in(('상위',T),('하위',L)):
    print('==',g,'첫 징표 점수',C.Counter(x['m'][0]['cp'] for x in X),'시각 중앙',md([x['m'][0]['t'] for x in X]))
    print(' 첫 징표까지',C.Counter(' '.join(N.get(c[2],'') for c in casts(x) if c[0]<x['m'][0]['t'] and c[2] in N) for x in X).most_common(8))
    print(' 첫 징표까지 점수 획득(전투 전 제외)',C.Counter(tuple((z[3],z[1]) for z in cpt(x) if z[0]<=x['m'][0]['t']) for x in X).most_common(5))
    d=[];b=[]
    for x in X:
        for m in x['m']:
            r=next((c[0] for c in casts(x,'Rupture') if 0<c[0]-m['t']<10),None)
            if r: d.append(r-m['t'])
    print(' 징표 뒤 파열',[round(q,1) for q in st.quantiles(d,n=10)],'6초 전',sum(q<6 for q in d),'/',len(d))
    f=[m for x in X for m in x['m'] if m['hit'] and m['end']>7];print(' 기력별 본인 평균 대비',end=' ')
    for lo,hi in((25,45),(45,65),(65,85),(85,120)):
        v=[]
        for x in X:
            q=[m for m in x['m'] if m['hit'] and m['end']>7 and m['i']>0];bb=st.mean(m['hit'] for m in q);v+=[m['hit']/bb for m in q if lo<=m['en']<hi]
        print(lo,hi,len(v),round(st.mean(v),3),end=' | ')
    print()
