"""도적편 대본 숫자 한 번에 다시 계산 (rogue.json → 상위 30 · 하위 30, Tracker Stillwind)"""
import contextlib,io
with contextlib.redirect_stdout(io.StringIO()):
    from r10 import *
    from r5 import shap
p=lambda a,b:f"{a}/{b} = {100*a/max(1,b):.0f}%"
ag=lambda x:((x['stats'] or {}).get('Agility') or {}).get('min',0)
pr=[];U=set()
for a in sorted(T,key=lambda x:x['dps']):
    c=[(abs(ag(a)-ag(b))+20*abs(a['ilvl']-b['ilvl']),j) for j,b in enumerate(L) if j not in U and abs(a['ilvl']-b['ilvl'])<=1 and abs(ag(a)-ag(b))<=30]
    if c: j=min(c)[1];U.add(j);pr.append((a,L[j]))
PX,PY=[a for a,_ in pr],[b for _,b in pr];av=lambda X,f:st.mean(map(f,X))
bt=lambda x:sum(c[2] in GCD for c in casts(x))/x['sec']*60;mk=lambda x:len(x['m'])/x['sec']*60
print('짝',len(pr),'장비점수',[round(av(X,lambda x:x['ilvl']),1) for X in(PX,PY)],'초당딜',[round(av(X,lambda x:x['dps'])) for X in(PX,PY)],'버튼/분',[round(av(X,bt),1) for X in(PX,PY)],'징표/분',[round(av(X,mk),1) for X in(PX,PY)],'전투초',[round(av(X,lambda x:x['sec'])) for X in(PX,PY)])
print('전체 초당딜',[round(av(X,lambda x:x['dps'])) for X in(T,L)],'버튼/분',[round(av(X,bt),1) for X in(T,L)],'징표/분',[round(av(X,mk),1) for X in(T,L)])
both=lambda m:m['gt']>=1 and m['rt']>=1
for g,X,Q in(('상위',T,PX),('하위',L,PY)):
    print('==',g)
    for nm,S in(('전체30',X),('짝',Q)):
        F=[m for x in S for m in x['m'] if m['hit'] and m['end']>7];sk=sum(any(k[2]=='Shank' and 0<k[0]-m['t']<=3.2 for k in casts(x)) for x in S for m in x['m'] if m['end']>7)
        w=sum(z[2] for x in S for z in cpt(x))/sum(x['sec'] for x in S)*60
        print(' ',nm,'출혈둘',p(sum(map(both,F)),len(F)),'| 징표3초안 찌르기',p(sk,sum(m['end']>7 for x in S for m in x['m'])),'| 과다 평균',round(st.mean(m['hem'] for m in F),2),'2번이상',p(sum(m['hem']>=2 for m in F),len(F)),'| 버린점수/분',round(w,2),'| 상한',p(sum(m.get('cap2',False) for m in F),len(F)),'| 기력중앙',md([m['en'] for m in F]))
    fs=[[c[2] for c in casts(x) if c[2] in GCD] for x in X];print('  첫 기술',C.Counter(f[0] for f in fs),'첫 마무리',C.Counter(next(k for k in f if k in('Death Mark','Rupture','Eviscerate','Slice and Dice')) for f in fs))
    rc=C.Counter(CP(c) for x in X for c in casts(x,'Rupture'));print('  파열 4점이상',p(rc[4]+rc[5],sum(v for k,v in rc.items() if k)))
    last=[[c[2] for c in casts(x) if x['sec']-c[0]<6 and c[2] in('Death Mark','Eviscerate','Rupture')] for x in X];print('  끝 6초 안 마무리',C.Counter(k for l in last for k in l),' 절개 전체',sum(len(casts(x,'Eviscerate')) for x in X))
    # 목조르기가 끊겼을 때 징표 준비: 무엇 먼저
    o=C.Counter()
    for x in X:
        gt=sorted(z[0] for z in x['dmg'] if z[1]=='Garrote')
        for a,b in zip(x['m'],x['m'][1:]):
            on=any(b['t']-3.2<q<=b['t']+.1 for q in gt) or any(0<=b['t']-c[0]<3.1 for c in casts(x,'Garrote'));o[('목조르기 켜짐' if on else '끊긴 채 징표')]+=1
    print('  징표 걸 때',o)
E_=[]
for g,X in G:
    for x in X:
        f=[m for m in x['m'] if m['hit'] and m['end']>7 and m['i']>0];b=st.mean(m['hit'] for m in f);E_+=[(m['hit']/b,m) for m in f]
q=lambda c:boot([r for r,m in E_ if c(m)])
print('합친 본인평균 대비: 출혈 둘',q(both),'하나이하',q(lambda m:not both(m)),'| 5점',q(lambda m:m['cp']==5),'4점',q(lambda m:m['cp']==4),'| 과다1',q(lambda m:m['hem']==1 and both(m)),'2',q(lambda m:m['hem']==2 and both(m)),'3',q(lambda m:m['hem']>=3 and both(m)),'| 기력40미만',q(lambda m:m['en']<40),'80이상',q(lambda m:m['en']>=80))
te=[(x,c) for x in T for c in casts(x,'Restore Energy')];print('엉겅퀴 징표중',p(sum(any(0<=c[0]-m['t']<6 for m in x['m']) for x,c in te),len(te)),'우연 기대',round(6*len([1 for x in T for m in x['m']])/sum(x['sec'] for x in T),2))
print('난도질 안 쓴(30%미만) 상위',sum(x['buffs'].get('Slice and Dice',0)<.3 for x in T),'하위',sum(x['buffs'].get('Slice and Dice',0)<.3 for x in L))
# 난도질에 쓴 점수
print('손 몫',shap(PX,PY))
print('--- 찌르기 반박 검증')
A=[];B=[];NA=[];NB=[];WA=[0,0];WB=[0,0]
for g,X in G:
    for x in X:
        f=[m for m in x['m'] if m['hit'] and m['end']>7 and m['i']>0];b=st.mean(m['hit'] for m in f);sk=[c[0] for c in casts(x,'Shank')]
        for m in f:
            e=any(0<s-m['t']<=3.2 for s in sk);(A if e else B).append(m['hit']/b);nx=next((n['t']-m['t'] for n in x['m'] if n['t']>m['t']),None)
            if nx: (NA if e else NB).append(nx)
            s=next((s for s in sk if m['t']<s<(m['t']+(nx or 99))),None)
            if s:
                w=sum(z[2] for z in cpt(x) if z[3]=='Boot Knife' and 0<=z[0]-s<.5);q=WA if e else WB;q[0]+=w>0;q[1]+=1
print('징표 크기 바로찌름/아님',boot(A),boot(B));print('다음 징표까지 초',boot(NA),boot(NB));print('찌르기 점수 버림',WA,WB)
for g,X in G:
    o=C.Counter();
    for x in X:
        for c in casts(x,'Shank'):
            k=max([m['t'] for m in x['m'] if m['t']<c[0]],default=None)
            if k is not None: o[min(12,int(c[0]-k))]+=1
    print(g,'찌르기는 징표 몇 초 뒤',sorted(o.items()))
# 기력 모으기: 징표가 준비되고도 기다린 경우 이득
D=[(b['t']-a['t']-10,b) for x in T+L for a,b in zip(x['m'],x['m'][1:]) if b['hit'] and b['end']>7]
R_={id(m):r for r,m in E_}
for lo,hi in((-1,.6),(.6,2),(2,4),(4,9)): v=[R_[id(m)] for d,m in D if lo<=d<hi and id(m) in R_];print('준비 후',lo,hi,'초 늦음',boot(v),'평균 기력',round(st.mean(m['en'] for d,m in D if lo<=d<hi)))
dl=lambda X:[max(0,b['t']-a['t']-10) for x in X for a,b in zip(x['m'],x['m'][1:])]
print('징표 지연 평균초',boot(dl(T)),boot(dl(L)))
