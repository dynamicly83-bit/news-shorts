from r9 import *
import numpy as np
K=[('근접',('Melee',)),('질풍',('Windfury Totem',)),('버튼',('Hemorrhage','Ghostly Strike','Shank','Eviscerate')),('출혈',BLEED),('독',('Deadly Poison IV','Instant Poison VI')),]
def parts(x,m):
    h=[z for z in x['dmg'] if z[1]=='Death Mark' and m['t']+5<z[0]<m['t']+7.5][0][0];w=[z for z in x['dmg'] if m['t']+.02<=z[0]<h and z[1]!='Death Mark']
    o=[sum(z[2] for z in w if z[1] in n) for _,n in K];o.append(sum(z[2] for z in w)-sum(o));return o
rows=[]
for g,X in G:
    for x,m in prep(X): m['g']=g;m['p']=parts(x,m);rows.append((x,m))
def fit(R):
    A=np.array([[v*m['cp'] for v in m['p']] for _,m in R],float);y=np.array([m['hit'] for _,m in R],float);return np.linalg.lstsq(A,y,rcond=None)[0]
R=[r for r in rows if not r[1]['cap']]
for _ in range(6):
    c=fit(R);
    R=[r for r in rows if r[1]['hit']>.97*np.dot(c,[v*r[1]['cp'] for v in r[1]['p']]) and r[1]['r']<.95*r[0]['F']]
print('점수당 저장률(상한 전)',{k:round(float(v),3) for k,v in zip([n for n,_ in K]+['기타'],c)},'표본',len(R))
er=[m['hit']/np.dot(c,[v*m['cp'] for v in m['p']]) for _,m in R];print('예측/실제 오차',[round(q,2) for q in st.quantiles(er,n=10)])
W=dict(근접=.125,질풍=.125,버튼=.125,출혈=.25,독=0,기타=.125)
def exp_(m): return sum(a*b for a,b in zip(c,m['p']))*m['cp']
for g,_ in G:
    o=[(x,m) for x,m in rows if m['g']==g]
    for x,m in o: m['cap2']=exp_(m)>=1.03*m['hit'] and m['r']>=.95*x['F']
    q=lambda s:f"{sum(m['cap2'] for _,m in s)}/{len(s)} {100*sum(m['cap2'] for _,m in s)/max(1,len(s)):.0f}%"
    print('==',g,'상한',q(o),'5점',q([z for z in o if z[1]['cp']==5]),'4점',q([z for z in o if z[1]['cp']==4]));both=lambda m:m['gt']>=1 and m['rt']>=1
    print('  과다 0-1',q([z for z in o if z[1]['hem']<=1 and both(z[1])]),'2',q([z for z in o if z[1]['hem']==2 and both(z[1])]),'3+',q([z for z in o if z[1]['hem']>=3 and both(z[1])]),' 출혈 부족',q([z for z in o if not both(z[1])]))
    print('  기력',[(a,q([z for z in o if a<=z[1]['en']<b])) for a,b in((0,40),(40,60),(60,80),(80,120))])
    print('  넘쳐 버린 비율(기대 대비)',round(1-sum(m['hit'] for _,m in o)/sum(max(m['hit'],exp_(m)) for _,m in o),3),' 닿은 것만 평균 넘침',round(st.mean(exp_(m)/m['hit']-1 for _,m in o if m['cap2']),2))
    s=np.array([m['p'] for _,m in o],float).mean(0)*c;print('  저장된 것의 구성',{k:f"{100*v/s.sum():.0f}%" for k,v in zip([n for n,_ in K]+['기타'],s)})
    cv=[m['hit'] for _,m in o if m['cap2'] and m['cp']==5];c4=[m['hit'] for _,m in o if m['cap2'] and m['cp']==4];print('  상한값',md(cv),md(c4))
    un=lambda f:round(st.mean(f(m) for _,m in o),2);print('  징표당 저장 피해 평균',un(lambda m:m['hit']))
    f5=[(x,m) for x,m in o if m['cp']==5];print('   과다 횟수별 터짐(5점·출혈 둘)',[(h,len(k),round(st.mean(k))) for h in range(5) for k in [[m['hit'] for _,m in f5 if m['hem']==h and both(m)]] if k])
    pp=C.Counter();[pp.update({id(x):1}) for x,m in o if m['cap2']];print('  한 번이라도 닿은 사람',len(pp))
