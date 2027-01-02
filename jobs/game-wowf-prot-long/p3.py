from p2 import *
import sys
print('=====');ht=C.Counter((k[6]) for x in A for k in bh(x));print('hitType',ht)
def state(x,name='Holy Shield'):
    """시간별 (t,stack)"""
    ev=[e for e in x['buf'] if e[1]==name];return ev
pre=sum(1 for x in A if (e:=state(x)) and not e[0][2]=='applybuff');print('전투 전 신방 켬',pre,len(A))
for n in('Seal of Fury','Seal of Righteousness','Righteous Fury'):
    print(n,'미리', sum(1 for x in A if (e:=state(x,n)) and e[0][2]!='applybuff'), 'buf없고 uptime>.9', sum(1 for x in A if not state(x,n) and x['buffs'].get(n,0)>.9))
def onoff(x,name):
    iv=[];on=None;ev=state(x,name)
    if ev and ev[0][2]!='applybuff': on=0
    if not ev and x['buffs'].get(name,0)>.9: return [(0,x['sec'])]
    for e in ev:
        if e[2] in('applybuff',) and on is None:on=e[0]
        elif e[2]=='removebuff' and on is not None: iv.append((on,e[0]));on=None
    if on is not None: iv.append((on,x['sec']))
    return iv
inn=lambda I,t:any(a<=t<=b+.05 for a,b in I)
# 막기
tab={True:C.Counter(),False:C.Counter()};dm={True:[],False:[]};sz={True:[],False:[]}
for x in A:
    I=onoff(x,'Holy Shield')
    for k in bh(x):
        h=inn(I,k[0]);tab[h][k[6]]+=1;dm[h].append(k[2]+k[3]);
for h in tab:
    n=sum(tab[h].values());print('신방',h,n,{k:round(v/n*100,1) for k,v in tab[h].items()},'타당 피해(흡수 포함)',round(st.mean(dm[h])))
# 신방 지속 길이, 공백
for g in G:
    du=[b-a for x in g for a,b in onoff(x,'Holy Shield')];gp=[q[0]-p[1] for x in g for I in[onoff(x,'Holy Shield')] for p,q in zip(I,I[1:])]
    print('켜짐 길이 중앙',round(md(du),1),'꺼진 길이 중앙',round(md(gp),1),'꺼짐 횟수/분',round(len(gp)/sum(x['sec'] for x in g)*60,2))
# 시전 때 남은 중첩
def left(x):
    r=[];s=4 if state(x) and state(x)[0][2]!='applybuff' else 0
    evs=sorted([(e[0],1,e) for e in state(x)]+[(c[0]-.02,0,c) for c in casts(x,'Holy Shield')],key=lambda z:(z[0],z[1]))
    for t,k,e in evs:
        if k==0:r.append(s)
        elif e[2]=='removebuff':s=0
        elif e[2]=='applybuff':s=4
        elif e[2].endswith('stack'):s=e[3]
    return r
for g in G: print('재시전 때 남은 횟수',sorted(C.Counter(v for x in g for v in left(x)[1:]).items()))
# 일격이 신방 터뜨림
yes=no=0;y2=n2=0
for x in A:
    I=onoff(x,'Holy Shield')
    for c in casts(x,'Holy Strike'):
        h=any(z[1]=='Holy Shield' and abs(z[0]-c[0])<.12 for z in x['dmg'])
        if inn(I,c[0]-.03): yes+=h;no+=not h
        else: y2+=h;n2+=not h
print('일격 순간 신방 피해: 켜짐',yes,no,'꺼짐',y2,n2)
# 마나
print('--마나')
for g in G:
    fr=[];net=[];mx=[]
    for x in g:
        m=[(c[0],mana(c)) for c in casts(x) if mana(c)];mx.append(md([q[2] for _,q in m]));fr.append([next((q[1]/q[2] for t,q in m if t>=x['sec']*f),m[-1][1][1]/m[-1][1][2]) for f in(.0,.25,.5,.75,.97)])
    print('최대마나',md(mx),[round(md([f[i] for f in fr])*100) for i in range(5)],'최저 20% 밑 인원',sum(min(q[1]/q[2] for c in casts(x) if (q:=mana(c)))<.2 for x in g))
    gg=C.Counter()
    for x in g:
        for k,v in x['gain'].items(): gg[k]+=v[0]/x['sec']*60/len(g)
    print({k:round(v) for k,v in gg.most_common(9)})
    cost=C.Counter()
    for x in g:
        for c in casts(x):
            q=mana(c)
            if q and q[3]: cost[c[2]]+=q[3]/x['sec']*60/len(g)
    print('소모/분',{k:round(v) for k,v in cost.most_common(8)},round(sum(cost.values())))
# 분노 문장 흡수, 피해
print('--받은 피해/초')
for g in G:
    print(round(st.mean(sum(k[2] for k in x['taken'])/x['sec'] for x in g)),round(st.mean(sum(k[3] or 0 for k in x['taken'])/x['sec'] for x in g)))
al=C.Counter()
for x in A:
    for k in x['taken']: al[k[1]]+=k[2]+(k[3] or 0)
s=sum(al.values());print([(k,round(v/s*100)) for k,v in al.most_common(8)])
