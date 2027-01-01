from r6 import *
for x in T+L: x['m']=marks(x)
# 목조르기 실제 지속: 한 번 걸어 끝까지 간 경우 틱 수
n=C.Counter()
for g,X in(('상위',T),('하위',L)):
    gap=[];rel=[];garR=[];miss=0;tot=0;btw=C.Counter();en=[];cp=[];inm=0;lost=[]
    for x in X:
        ga=casts(x,'Garrote');gs=casts(x,'Ghostly Strike');tk=sorted(z[0] for z in x['dmg'] if z[1]=='Garrote')
        for a,b in zip(ga,ga[1:]):
            t=[q for q in tk if a[0]<q<=b[0]+.05]
            if b[0]-a[0]>28: n[len(t)]+=1; n['마지막틱 %.0f'%(t[-1]-a[0]) if t else '-']+=1
        for c in gs:
            tot+=1;nx=next((k for k in ga if k[0]>c[0]),None);pv=max((k for k in ga if k[0]<c[0]),default=None,key=lambda k:k[0])
            if not any(c[0]-.2<=z[0]<=c[0]+.6 and z[1]=='Ghostly Strike' and z[2]>0 for z in x['dmg']): miss+=1
            if nx and nx[0]-c[0]<8:
                gap.append(nx[0]-c[0]);en.append(E3(c)[1]);
                btw[' '.join(k[2] for k in casts(x) if c[0]<k[0]<nx[0] and k[2] in GCD) or '바로']+=1
                if pv: rel.append(c[0]-pv[0]);garR.append(nx[0]-pv[0])
    print('==',g,'그림자→목조르기 초',[round(q,1) for q in st.quantiles(gap,n=10)],'사이에 낀 기술',btw.most_common(5),'빗나감',miss,tot)
    print('  그림자 일격 누른 때(앞 목조르기 후 초)',[round(q,1) for q in st.quantiles(rel,n=10)],' 새 목조르기',[round(q,1) for q in st.quantiles(garR,n=10)],'그림자때 기력',md(en))
    k=len(garR);print('  27초 전 그림자',sum(q<27 for q in rel),'/',k,' 새 목조르기: 24초 전',sum(q<24 for q in garR),'24~27',sum(24<=q<27 for q in garR),'27~29',sum(27<=q<29 for q in garR),'29+',sum(q>=29 for q in garR))
print(n)
