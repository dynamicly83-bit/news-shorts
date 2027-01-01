from r2 import *
import random
pc=lambda a,b:f'{a}/{b} {100*a/max(1,b):.0f}%'
def boot(v,f=st.mean):
    r=random.Random(1);b=sorted(f([r.choice(v) for _ in v]) for _ in range(500));return f"{f(v):.3f} [{b[12]:.3f},{b[487]:.3f}] n={len(v)}"
def cpt(x):   # 연계 점수 시간표
    e=[(z[0],z[2],z[4] or 0,z[1]) for z in x['res'] if z[3]==4];return e
if __name__=='__main__':
    for x in T+L: x['m']=marks(x)
    for g,X in(('상위',T),('하위',L)):
        print('=====',g);ev=[]
        for x in X:
            f=[m for m in x['m'] if m['hit'] and m['end']>7 and m['i']>0];base=st.mean(m['hit'] for m in f)
            for m in f: ev.append((m['hit']/base,m))
        sel=lambda c:[r for r,m in ev if c(m)]
        for n,c in(('5점',lambda m:m['cp']==5),('4점',lambda m:m['cp']==4),('출혈 둘',lambda m:m['gt']>=1 and m['rt']>=1),('출혈 하나 이하',lambda m:not(m['gt']>=1 and m['rt']>=1)),('과다 0-1',lambda m:m['hem']<=1),('과다2',lambda m:m['hem']==2),('과다 3+',lambda m:m['hem']>=3),('기력<40',lambda m:m['en']<40),('40-60',lambda m:40<=m['en']<60),('60-80',lambda m:60<=m['en']<80),('80+',lambda m:m['en']>=80)): print(f" {n:12s} 본인 평균 대비",boot(sel(c)))
        o=C.Counter();w=C.Counter();sh=0;n=0;late=[];cp4=C.Counter();pr=C.Counter();pg=C.Counter()
        for x in X:
            c=casts(x)
            for m in x['m']:
                if m['end']>7: n+=1;sh+=any(k[2]=='Shank' and 0<k[0]-m['t']<=3.2 for k in c)
            for z in cpt(x):
                if z[2]>0: w[z[3]]+=z[2]
            # 징표 준비 시점 이후 마무리 순서
            fin=[k for k in c if k[2] in('Death Mark','Rupture','Eviscerate','Slice and Dice')];ld=None;rt=sorted(z[0] for z in x['dmg'] if z[1]=='Rupture')
            for k in fin:
                if k[2]=='Death Mark':
                    if ld is not None:
                        run=any(k[0]-2.3<q<=k[0]+.1 for q in rt);o[('징표',('파열있음' if run else '파열끊김'))]+=1
                    ld=k[0]
                elif ld is not None and k[0]-ld>=10: o[(k[2]+' 먼저','징표 준비됨')]+=1
                elif ld is not None and k[2]=='Rupture': pr[int(k[0]-ld)]+=1
            # 4점이고 징표 준비됨일 때
        print(' 징표 뒤 3초 안 찌르기',pc(sh,n));print(' 마무리 선택',o);print(' 파열은 징표 몇 초 뒤',sorted(pr.items()))
        mn=sum(x['sec'] for x in X)/60;print(' 넘쳐 버린 연계점수/분',round(sum(w.values())/mn,2),w.most_common(5),' 번 점수/분',round(sum(z[1] for x in X for z in cpt(x))/mn,1))
        gs=C.Counter()
        print(' 가능한 징표 대비',st.mean(len([m for m in x['m']])/(1+(x['sec']-3)//10.0) for x in X))
        print(' 사망/빈손 등 DM간격>20',sum(b['t']-a['t']>20 for x in X for a,b in zip(x['m'],x['m'][1:])))
        for n in('Hemorrhage',): print(' 과다출혈 디버프 15초 이상 빈 구간',sum(max(0,b[0]-a[0]-15) for x in X for a,b in zip(casts(x,n),casts(x,n)[1:]))/mn)
