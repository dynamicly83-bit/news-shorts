from r2 import *
pc=lambda a,b:f"{a}/{b} {100*a/max(1,b):.0f}%"
def act(x,n,t,dur): return any(t-dur<z[0]<=t+.05 for z in x['dmg'] if z[1]==n)
if __name__=='__main__':
    for x in T+L: x['m']=marks(x); x['bt']={n:[z[0] for z in x['dmg'] if z[1]==n] for n in BLEED}
    for g,X in(('상위',T),('하위',L)):
        print('=====',g)
        M=[(x,m) for x in X for m in x['m'] if m['hit'] and m['end']>7]
        on=lambda x,n,t,p:any(t-p-.1<q<=t+p+.1 for q in x['bt'][n])
        s=C.Counter()
        for x,m in M:
            ga=m['gt']>=1;ru=m['rt']>=1;s[('둘다' if ga and ru else '목만' if ga else '파만' if ru else '없음')]+=1
        print('징표 안 출혈',s)
        full=[m for x,m in M];two=[m['hit'] for m in full if m['gt']>=2 and m['rt']>=3];le=[m['hit'] for m in full if not(m['gt']>=2 and m['rt']>=3)];print(' 출혈 꽉',len(two),st.mean(two),' 아님',len(le),st.mean(le))
        for lo,hi in((0,40),(40,60),(60,80),(80,111)):
            r=[m for m in full if m['en'] is not None and lo<=m['en']<hi and m['cp']==5];r and print(f'  징표때 기력 {lo}-{hi}: {len(r)} 터짐 {st.mean(q["hit"] for q in r):.0f} 안의 과다출혈 {st.mean(q["hem"] for q in r):.2f}')
        for h in range(5): 
            r=[m['hit'] for m in full if m['hem']==h and m['cp']==5];r and print('  과다출혈',h,len(r),round(st.mean(r)))
        for cp in(4,5): r=[m['hit'] for m in full if m['cp']==cp];print('  점수',cp,len(r),round(st.mean(r)))
        print(' 징표 뒤 첫/둘/셋 버튼',[C.Counter(m['act'][k] for m in full if len(m['act'])>k).most_common(4) for k in range(3)])
        # 파열이 징표와 겹칠 때
        o=C.Counter()
        for x in X:
            c=[k for k in casts(x) if k[2] in GCD]
            for a,b in zip(c,c[1:]):
                if {a[2],b[2]}=={'Death Mark','Rupture'} and b[0]-a[0]<4: o[a[2]]+=1
            
        print(' 마무리 둘이 이어질 때 먼저',o)
        # 그림자 일격 → 목조르기
        gs=[(x,c) for x in X for c in casts(x,'Ghostly Strike')];f=sum(any(0<k[0]-c[0]<8 for k in casts(x,'Garrote')) for x,c in gs);print(' 그림자 일격 뒤 목조르기',pc(f,len(gs)),' GS/분',len(gs)/sum(x['sec'] for x in X)*60)
        gg=[(x,c) for x in X for c in casts(x,'Garrote') if c[0]>6];v=sum(any(-.1<c[0]-k[0]<8 for k in casts(x,'Vanish')) for x,c in gg);q=sum(any(0<c[0]-k[0]<8 for k in casts(x,'Ghostly Strike')) for x,c in gg);print(' 6초 뒤 목조르기',len(gg),'소멸로',v,'그림자로',q)
        iv=[b[0]-a[0] for x in X for a,b in zip(casts(x,'Garrote'),casts(x,'Garrote')[1:])];print(' 목조르기 간격',[round(q,1) for q in st.quantiles(iv,n=10)]);iv=[b[0]-a[0] for x in X for a,b in zip(casts(x,'Rupture'),casts(x,'Rupture')[1:])];print(' 파열 간격',[round(q,1) for q in st.quantiles(iv,n=10)])
        gl=[]
        for x in X:
            for n in BLEED:
                c=casts(x,n);
                for a,b in zip(c,c[1:]):
                    t=[q for q in x['bt'][n] if a[0]<q<=b[0]+.05]
                    if t: gl.append((n,b[0]-t[-1]))
        for n in BLEED: print(' ',n,'마지막 틱 뒤 재시전까지',[round(q,1) for q in st.quantiles([z for k,z in gl if k==n],n=10)])
        te=[(x,c) for x in X for c in casts(x,'Restore Energy')];print(' 엉겅퀴 차',len(te),'징표 중',sum(any(0<c[0]-m['t']<6 for m in x['m']) for x,c in te),' 시점 중앙',md([c[0] for x,c in te]),' 마실때 기력',[round(md([b[4][0][1] for x,c in te for b in [max((k for k in casts(x) if k[0]<c[0] and E3(k)),key=lambda k:k[0])]]))])
        po=[(x,c) for x in X for c in casts(x,'Major Frenzy Potion')];print(' 물약 시점',[round(q) for q in st.quantiles([c[0] for x,c in po],n=4)],'  차 시점',[round(q) for q in st.quantiles([c[0] for x,c in te],n=4)])
        for n in('Slice and Dice',):
            u=[x for x in X if x['buffs'].get(n,0)>.3];print(' 난도질 30%↑ 유지',len(u),[round(x['dps']) for x in u],[x['buffs'][n] for x in u],' 한번이라도',sum(n in x['buffs'] for x in X),'그 외 dps',round(st.mean(x['dps'] for x in X if x not in u)))
        r=C.Counter(tuple(c[2] for c in casts(x) if c[2] in GCD|{'Premeditation','Vanish','Preparation'})[:7] for x in X);[print('  ',b,a) for a,b in r.most_common(7)]
        # 분신: 준비되고 지연 이유
        dl=C.Counter();
        for x in X:
            for a,b in zip(x['m'],x['m'][1:]):
                if b['t']-a['t']>11.5:
                    w=[c for c in casts(x) if a['t']+9.5<c[0]<b['t'] and c[2] in GCD];dl[w[0][2] if w else '빈손']+=1;
        print(' 1.5초 넘게 늦은 징표',sum(dl.values()),'/',sum(len(x['m'])-1 for x in X),dl)
