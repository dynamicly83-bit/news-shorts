from r1 import *
import bisect
E3=lambda c:next((q for q in c[4] if q[0]==3),None); CP=lambda c:next((q[1] for q in c[4] if q[0]==4),None)
BLEED=('Garrote','Rupture')
def casts(x,n=None): return [c for c in x['casts'] if c[1]=='cast' and (n is None or c[2]==n)]
GCD={'Hemorrhage','Shank','Death Mark','Rupture','Garrote','Ghostly Strike','Eviscerate','Slice and Dice','Sinister Strike'}
def ivl(x,n,du):   # 도트 유지 구간: 틱으로 확인
    t=[z[0] for z in x['dmg'] if z[1]==n and z[4]]; return t
def marks(x):
    o=[];hits=[z for z in x['dmg'] if z[1]=='Death Mark'];D=casts(x,'Death Mark')
    for i,c in enumerate(D):
        h=[z for z in hits if c[0]+5<z[0]<c[0]+7.5]
        a,b=c[0]+.02,(h[0][0] if h else c[0]+6)
        w=[z for z in x['dmg'] if a<=z[0]<b and z[1]!='Death Mark']
        bl=sum(z[2] for z in w if z[1] in BLEED);ph=sum(z[2] for z in w)-bl
        act=[k[2] for k in casts(x) if c[0]<k[0]<c[0]+6.0 and k[2] in GCD]
        o.append(dict(t=c[0],cp=CP(c),en=E3(c)[1] if E3(c) else None,hit=h[0][2] if h else None,cr=h[0][3] if h else None,bl=bl,ph=ph,hem=act.count('Hemorrhage'),act=act,gt=sum(z[1]=='Garrote' for z in w),rt=sum(z[1]=='Rupture' for z in w),i=i,end=x['sec']-c[0]))
    return o
def up(x,n,per=3.2): 
    t=sorted(z[0] for z in x['dmg'] if z[1]==n); return sum(min(b-a,per) for a,b in zip(t,t[1:]) )/x['sec']
if __name__=='__main__':
    for x in T+L: x['m']=marks(x)
    G=('상위',T),('하위',L)
    for n,X in G:
        M=[m for x in X for m in x['m']];full=[m for m in M if m['hit'] and m['end']>7]
        print(n,'징표',len(M),'터진 것',sum(bool(m['hit']) for m in M),'끝나서 날린 것',sum(not m['hit'] for m in M))
        print(' 연계점수',C.Counter(m['cp'] for m in M),' 기력 중앙',md([m['en'] for m in M if m['en'] is not None]),' 평균',st.mean([m['en'] for m in M if m['en'] is not None]))
        print(' 터진 피해 평균',st.mean(m['hit'] for m in full),' 6초 물리',st.mean(m['ph'] for m in full),' 출혈',st.mean(m['bl'] for m in full),' 과다출혈 수',st.mean(m['hem'] for m in full),'행동',st.mean(len(m['act']) for m in full))
        print(' 목조르기 틱',C.Counter(m['gt'] for m in full),'파열 틱',C.Counter(m['rt'] for m in full),' 치명',C.Counter(m['cr'] for m in full))
        for cp in(3,4,5):
            r=[m['hit']/(m['ph']+2*m['bl'])/cp for m in full if m['cp']==cp and m['cr']==1];r and print('  계수/점수',cp,len(r),[round(q,3) for q in st.quantiles(r,n=10)] if len(r)>3 else r)
        print(' 재사용 간격',[round(q,1) for q in st.quantiles([b['t']-a['t'] for x in X for a,b in zip(x['m'],x['m'][1:])],n=10)])
        print(' 첫 징표',md([x['m'][0]['t'] for x in X]),' 그 전에 누른 것',C.Counter(' > '.join(c[2] for c in casts(x) if c[0]<x['m'][0]['t'] and c[2] in GCD|{'Premeditation','Vanish'}) for x in X).most_common(6))
    for n in('Garrote','Rupture'): row(n+' 틱 유지',lambda x:up(x,n,3.2 if n=='Garrote' else 2.2))
    print('틱 간격',[md([round(b-a,2) for x in T for a,b in zip([z[0] for z in x['dmg'] if z[1]==n],[z[0] for z in x['dmg'] if z[1]==n][1:])]) for n in BLEED])
    print('파열 점수',[C.Counter(CP(c) for x in X for c in casts(x,'Rupture')) for _,X in G]);print('절개 점수',[C.Counter(CP(c) for x in X for c in casts(x,'Eviscerate')) for _,X in G])
