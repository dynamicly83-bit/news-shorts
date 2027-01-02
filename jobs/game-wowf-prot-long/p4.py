from p3 import *
print('#####')
SW=lambda x:x['buffs'].get('Shieldsworn',0)>0
F=lambda x:x['buffs'].get('Seal of Fury',0)>.5
R=lambda x:x['buffs'].get('Seal of Righteousness',0)>.5
print('방패서약자/분노/정의',C.Counter((n,SW(x),'분노' if F(x) else '정의' if R(x) else '섞음',x['buffs'].get('Holy Shock',0)>0 or len(casts(x,'Holy Shock'))>0) for n,g in(('상',TT),('하',LL)) for x in g))
# 일격 발동: 서약자별
for s in(True,False):
    y=n=0
    for x in A:
        if SW(x)!=s: continue
        I=onoff(x,'Holy Shield')
        for c in casts(x,'Holy Strike'):
            if inn(I,c[0]-.03):
                h=any(z[1]=='Holy Shield' and abs(z[0]-c[0])<.15 for z in x['dmg']);y+=h;n+=not h
    print('서약자',s,'일격→방패 피해',y,n)
S=[x for x in A if SW(x)];NS=[x for x in A if not SW(x)]
print('딜 서약자',round(md([x['dps'] for x in S])),len(S),'없음',round(md([x['dps'] for x in NS])),len(NS))
# 위협(추정)
HOLY=('Holy Shield','Holy Strike','Consecration','Seal of Righteousness','Judgement of Righteousness','Seal of Fury','Judgement of Fury','Holy Shock','Retribution Aura','Hammer of Wrath')
def thr(x,a=0,b=1e9):
    r=C.Counter()
    for z in x['dmg']:
        if a<=z[0]<b: r[z[1]]+=z[2]*(3.42 if z[1] in HOLY else 1.8)*(1.2 if z[1]=='Holy Shield' else 1.3 if z[1]=='Holy Strike' else 1)
    return r
for nm,g in(('상위',TT),('하위',LL),('서약자+분노',[x for x in S if F(x)]),('서약자+정의',[x for x in S if R(x)])):
    t=C.Counter()
    for x in g:
        for k,v in thr(x).items(): t[k]+=v/x['sec']/len(g)
    s=sum(t.values());print(nm,len(g),'초당위협추정',round(s),[(k,round(v/s*100)) for k,v in t.most_common(9)],'딜',round(st.mean(x['dps'] for x in g)),'ilvl',round(st.mean(x['ilvl'] for x in g),1),'받피',round(st.mean(sum(k[2] for k in x['taken'])/x['sec'] for x in g)))
# 위협이 첫 15초
for g in G: print('첫10초 초당위협',round(md([sum(thr(x,0,10).values())/10 for x in g])))
# 서약자 집단 안에서 상관
import math
def cor(f,g,key=lambda x:x['dps']):
    a=[f(x) for x in g];b=[key(x) for x in g];ma,mb=st.mean(a),st.mean(b);return round(sum((p-ma)*(q-mb) for p,q in zip(a,b))/math.sqrt(sum((p-ma)**2 for p in a)*sum((q-mb)**2 for q in b)+1e-9),2)
th=lambda x:sum(thr(x).values())/x['sec']
S.sort(key=th);h=len(S)//3
for n in('Holy Shield','Judgement','Holy Strike','Consecration','Swift Judgement'):
    f=lambda x:len(casts(x,n))/x['sec']*60;print(n,'위협과 상관',cor(f,S,th),'상위1/3',round(st.mean(map(f,S[-h:])),2),'하위1/3',round(st.mean(map(f,S[:h])),2))
print('신방 uptime',cor(lambda x:x['buffs'].get('Holy Shield',0),S,th),'격돌/분',cor(lambda x:len(bh(x))/x['sec'],S,th),'ilvl',cor(lambda x:x['ilvl'],S,th),'오라',cor(lambda x:sum(z[2] for z in x['dmg'] if z[1]=='Retribution Aura'),S,th))
# 주문 막기
for nm in('Burning Blade','Chilling Blade'):
    for s in(True,False):
        for on in(True,False):
            c=C.Counter();dmn=[]
            for x in A:
                if SW(x)!=s: continue
                hs_=[q[0] for q in casts(x,'Holy Strike')]
                for k in x['taken']:
                    if k[1]==nm:
                        o=near(hs_,k[0],-6,0)
                        if o==on:c[k[6]]+=1;dmn.append(k[2]+(k[3] or 0))
            if sum(c.values()): print(nm,'서약자',s,'일격6초안',on,dict(c),round(md(dmn)))
for x in (S[-1],S[0]): print(round(th(x)),[k for k in x['taken'] if 'Blade' in k[1]][:6])
t15=[k[2]+k[3] for x in A for k in bh(x) if k[6]==15];t1=[k[2]+k[3] for x in A for k in bh(x) if k[6]==1];t4=[k[2]+k[3] for x in A for k in bh(x) if k[6]==4];print('15형',md(t15),'1형',md(t1),'막음',md(t4),'0형',md([k[2]+k[3] for x in A for k in bh(x) if k[6]==0]))
# 강철의 신념 켠 때와 받은피해는 생략 / 신의 가호
# 신방 4회 소모까지
def spent(x):
    r=[];ev=state(x);
    for c in casts(x,'Holy Shield'):
        e=next((z for z in ev if z[0]>c[0]+.1 and z[2]=='removebuff'),None)
        if e: r.append(e[0]-c[0])
    return r
v=sorted(min(q,10) for x in A for q in spent(x));print('신방 눌러 꺼질 때까지: 10초 전에 꺼짐',round(sum(q<9.8 for q in v)/len(v)*100),'중앙(꺼진 것)',round(md([q for q in v if q<9.8]),1))
# 문장 갱신
for g in G:
    u=[]
    for x in g:
        I=sorted(onoff(x,'Seal of Fury')+onoff(x,'Seal of Righteousness')+onoff(x,'Seal of Wisdom'));cov=0;e=0
        for a,b in I: cov+=max(0,b-max(a,e));e=max(e,b)
        u.append(cov/x['sec'])
    print('문장 켜진 비율',round(md(u),2),round(min(u),2))
# 신성화 없이? 마나 바닥
for x in A:
    m=[(c[0],mana(c)) for c in casts(x) if mana(c)];lo=min(m,key=lambda z:z[1][1]/z[1][2])
    if lo[1][1]/lo[1][2]<.2: print('마나 바닥',round(x['dps']),round(lo[0]),'/',round(x['sec']),round(lo[1][1]/lo[1][2]*100),'%','신성화',len(casts(x,'Consecration')),'충격',len(casts(x,'Holy Shock')),round(sum(v[0] for k,v in x['gain'].items() if k=='Judgement of Wisdom')/x['sec']*60))
