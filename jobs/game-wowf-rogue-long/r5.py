from r2 import *
import random
NM=('Melee','Hemorrhage','Windfury Totem','Rupture','Garrote','Deadly Poison IV','Instant Poison VI','Ghostly Strike','Eviscerate','Shank')
def prof(X):
    o={};mn=sum(x['sec'] for x in X)
    for n in NM:
        h=[z for x in X for z in x['dmg'] if z[1]==n];N=len(h)
        cr=[z[2] for z in h if z[3]==2];nc=[z[2] for z in h if z[3]!=2]
        o[n]=(N/mn,len(cr)/max(1,N),st.mean(nc) if nc else 0,(st.mean(cr)/max(1,st.mean(nc))) if cr and nc else 1)
    dm=sum(z[2] for x in X for z in x['dmg'] if z[1]=='Death Mark');ba=sum(z[2] for x in X for z in x['dmg'] if z[1] in NM)
    o['DM']=(dm/ba,);o['etc']=(sum(z[2] for x in X for z in x['dmg'] if z[1] not in NM and z[1]!='Death Mark')/mn,);return o
def tot(p): return sum(a*(c*(1-b)+c*d*b) for a,b,c,d in (p[n] for n in NM))*(1+p['DM'][0])+p['etc'][0]
F=['button','swing','tick','crit','size','dm','etc']
BTN=('Hemorrhage','Ghostly Strike','Eviscerate','Shank')
def mixp(A,B,S):   # S에 든 요인만 A 값
    o={}
    for n in NM:
        a,b=A[n],B[n];k='button' if n in BTN else 'tick' if n in('Rupture','Garrote') else 'swing'
        sz=a if 'size' in S else b
        o[n]=(a[0] if k in S else b[0],a[1] if 'crit' in S else b[1],sz[2],sz[3])
    o['DM']=A['DM'] if 'dm' in S else B['DM'];o['etc']=A['etc'] if 'etc' in S else B['etc'];return o
def shap(X,Y,R=300,sd=1):
    A,B=prof(X),prof(Y);r=random.Random(sd);o=C.Counter()
    for _ in range(R):
        f=F[:];r.shuffle(f);S=set();v=tot(mixp(A,B,S))
        for k in f: S.add(k);w=tot(mixp(A,B,S));o[k]+=(w-v)/R;v=w
    return tot(A),tot(B),{k:round(v,1) for k,v in o.items()}
if __name__=='__main__':
    print('전체',shap(T,L))
    ag=lambda x:((x['stats'] or {}).get('Agility') or {}).get('min',0);apx=lambda x:md([c[7] for c in casts(x) if c[7]])
    # 짝: 장비점수 1 이하, 민첩 30 이하
    pr=[];U=set()
    for a in sorted(T,key=lambda x:x['dps']):
        c=[(abs(ag(a)-ag(b))+20*abs(a['ilvl']-b['ilvl']),j) for j,b in enumerate(L) if j not in U and abs(a['ilvl']-b['ilvl'])<=1 and abs(ag(a)-ag(b))<=30]
        if c: j=min(c)[1];U.add(j);pr.append((a,L[j]))
    X=[a for a,_ in pr];Y=[b for _,b in pr];print('짝',len(pr),'템렙',st.mean(x['ilvl'] for x in X),st.mean(x['ilvl'] for x in Y),'민첩',st.mean(map(ag,X)),st.mean(map(ag,Y)),'AP',st.mean(map(apx,X)),st.mean(map(apx,Y)),'dps',st.mean(x['dps'] for x in X),st.mean(x['dps'] for x in Y),'길이',st.mean(x['sec'] for x in X),st.mean(x['sec'] for x in Y));print(shap(X,Y))
    r=random.Random(2);bs=[]
    for _ in range(200):
        p=[r.choice(pr) for _ in pr];a,b,o=shap([q for q,_ in p],[q for _,q in p],30);bs.append({k:v/(a-b) for k,v in o.items()})
    for k in F: q=sorted(z[k] for z in bs);print(k,round(q[10],2),round(q[100],2),round(q[190],2))
    tid=lambda X:C.Counter((t['id'],t['rank']) for x in X for t in (x['talents'] or []))
    a,b=tid(T),tid(L);print('특성 차이',[(k,a[k],b[k]) for k in set(a)|set(b) if abs(a[k]-b[k])>=5])
    print('무료 WF: 질풍 분당 상위10',[round(sum(z[1]=='Windfury Totem' for z in x['dmg'])/x['sec']*60,1) for x in T],[round(sum(z[1]=='Windfury Totem' for z in x['dmg'])/x['sec']*60,1) for x in L])
