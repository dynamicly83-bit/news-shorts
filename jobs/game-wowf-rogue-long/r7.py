from r6 import *
from r5 import shap
for x in T+L: x['m']=marks(x)
G=(('상위',T),('하위',L))
ag=lambda x:((x['stats'] or {}).get('Agility') or {}).get('min',0)
# 저장 계수와 특성 130445 (절개 강화로 추정)
for rk in(1,2,3,None):
    X=[x for x in T+L if next((t['rank'] for t in (x['talents'] or []) if t['id']==130445),None)==rk]
    r=[m['hit']/(m['ph']+2*m['bl'])/m['cp'] for x in X for m in x['m'] if m['hit'] and m['end']>7 and m['cp']>=4];print('130445',rk,len(X),round(st.median(r),3) if r else '')
al=[(m['ph']+2*m['bl'],m['hit']/(m['ph']+2*m['bl'])/m['cp'],m['hit']) for x in T+L for m in x['m'] if m['hit'] and m['end']>7 and m['cp']==5];al.sort();k=len(al)//6
for i in range(6): s=al[i*k:(i+1)*k];print(' 담은 양',round(st.mean(a[0] for a in s)),'계수',round(st.mean(a[1] for a in s),4),'최대 터짐',round(max(a[2] for a in s)))
# 징표 자체 저장이 시전 틱 포함인지: 회귀로 출혈 배수
import numpy as np
A=np.array([[m['ph']*m['cp'],m['bl']*m['cp']] for x in T+L for m in x['m'] if m['hit'] and m['end']>7 and m['cp']>=4]);y=np.array([m['hit'] for x in T+L for m in x['m'] if m['hit'] and m['end']>7 and m['cp']>=4]);print('회귀 물리/출혈 점수당',np.linalg.lstsq(A,y,rcond=None)[0])
for g,X in G:
    F=[m for x in X for m in x['m'] if m['hit'] and m['end']>7]
    print(g,'출혈 둘 비율',pc(sum(m['gt']>=1 and m['rt']>=1 for m in F),len(F)),'5점',pc(sum(m['cp']==5 for x in X for m in x['m']),sum(len(x['m']) for x in X)),'과다3+',pc(sum(m['hem']>=3 for m in F),len(F)),'0-1',pc(sum(m['hem']<=1 for m in F),len(F)),'과다평균',round(st.mean(m['hem'] for m in F),2))
    iv=[b['t']-a['t'] for x in X for a,b in zip(x['m'],x['m'][1:])];print('  징표 간격 중앙/평균',round(md(iv),1),round(st.mean(iv),1),' 분당',round(sum(len(x['m']) for x in X)/sum(x['sec'] for x in X)*60,2))
    dm=sum(z[2] for x in X for z in x['dmg'] if z[1]=='Death Mark');t=sum(z[2] for x in X for z in x['dmg']);hr=C.Counter()
    for x in X:
        for z in x['dmg']: hr[z[1]]+=z[2]
    print('  비중',{k:round(100*v/t,1) for k,v in hr.most_common(7)})
    gi=[b[0]-a[0] for x in X for a,b in zip(casts(x,'Garrote'),casts(x,'Garrote')[1:])];print('  목조르기 24초 전 재시전',pc(sum(q<24 for q in gi),len(gi)),'30초 뒤',pc(sum(q>30 for q in gi),len(gi)))
    ri=[b[0]-a[0] for x in X for a,b in zip(casts(x,'Rupture'),casts(x,'Rupture')[1:])];print('  파열 간격 중앙',round(md(ri),1),'25초 넘게',pc(sum(q>25 for q in ri),len(ri)))
    wb=[sum(z[2] for z in cpt(x))/x["sec"]*60 for x in X];print('  버린 점수/분 중앙',round(md(wb),2),'평균',boot(wb));
    sk=[sum(any(k[2]=='Shank' and 0<k[0]-m['t']<=3.2 for k in casts(x)) for m in x['m'])/len(x['m']) for x in X];print('  찌르기 연결 개인평균',boot(sk))
    print('  찌르기 바로 다음 버튼',pc(sum(bool(m['act']) and m['act'][0]=='Shank' for m in F),len(F)),' 두 번째까지',pc(sum('Shank' in m['act'][:2] for m in F),len(F)))
    print('  찌르기 분당',round(sum(len(casts(x,'Shank')) for x in X)/sum(x['sec'] for x in X)*60,2),' 난도질 없는 사람',sum(x['buffs'].get('Slice and Dice',0)<.3 for x in X))
    # 징표 후 20초 흐름
    o=C.Counter()
    for x in X:
        for a,b in zip(x['m'],x['m'][1:]): o[' '.join({'Hemorrhage':'과','Shank':'찌','Rupture':'파','Ghostly Strike':'그','Garrote':'목','Eviscerate':'절','Slice and Dice':'난'}.get(c[2],'?') for c in casts(x) if a['t']<c[0]<b['t'] and c[2] in GCD)]+=1
    print('  징표와 징표 사이',o.most_common(8))
    print('  사전계획 쓴 사람',sum(bool(casts(x,'Premeditation')) for x in X),'엉겅퀴',sum(bool(casts(x,'Restore Energy')) for x in X),'물약',sum(bool(casts(x,'Major Frenzy Potion')) for x in X))
    te=[(x,c) for x in X for c in casts(x,'Restore Energy')];print('  엉겅퀴 징표 걸린 6초 안',pc(sum(any(0<=c[0]-m['t']<6 for m in x['m']) for x,c in te),len(te)))
# 짝지은 표본에서도 같은 방향?
pr=[];U=set()
for a in sorted(T,key=lambda x:x['dps']):
    c=[(abs(ag(a)-ag(b))+20*abs(a['ilvl']-b['ilvl']),j) for j,b in enumerate(L) if j not in U and abs(a['ilvl']-b['ilvl'])<=1 and abs(ag(a)-ag(b))<=30]
    if c: j=min(c)[1];U.add(j);pr.append((a,L[j]))
f=lambda X:(round(st.mean(sum(any(k[2]=='Shank' and 0<k[0]-m['t']<=3.2 for k in casts(x)) for m in x['m'])/len(x['m']) for x in X),2),round(st.mean(sum(z[2] for z in cpt(x))/x["sec"]*60 for x in X),2),round(st.mean(m['hem'] for x in X for m in x['m'] if m['hit'] and m['end']>7),2),round(st.mean((m['gt']>=1 and m['rt']>=1) for x in X for m in x['m'] if m['hit'] and m['end']>7),2))
print('짝 표본 찌르기·버린점수·과다·출혈둘',f([a for a,_ in pr]),f([b for _,b in pr]))
r=random.Random(3);q=[]
for _ in range(200):
    p=[r.choice(pr) for _ in pr];a,b,o=shap([z for z,_ in p],[z for _,z in p],25);q.append((o['button']+o['tick'])/(a-b))
q.sort();print('손(버튼+출혈) 몫',round(q[5],2),round(q[100],2),round(q[194],2))
