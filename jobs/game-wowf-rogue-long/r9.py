from r6 import *
for x in T+L: x['m']=marks(x)
G=(('상위',T),('하위',L));BASE={5:2072,4:1704,3:1337,2:969,1:600}
def prep(X):
    o=[]
    for x in X:
        ms=[m for m in x['m'] if m['hit'] and m['end']>7 and m['cp'] and m['cp']>=3]
        for m in ms:
            ap=[c[7] for c in casts(x) if c[7] and m['t']<=c[0]<=m['t']+6.3];m['ap']=ap[-1] if ap else 2200;m['r']=m['hit']/(BASE[m['cp']]+.06*m['cp']*m['ap'])
        if len(ms)<5: continue
        # 상한 배수: 가장 많이 몰린 높은 값(1% 폭)
        rs=sorted(m['r'] for m in ms);best=max(rs,key=lambda v:(sum(abs(q-v)<.012*v for q in rs if q>.8*rs[-1]),v) if v>.85*rs[-1] else (0,0));x['F']=best
        for m in ms: m['cap']=m['r']>=.965*best; o.append((x,m))
    return o
if __name__=='__main__':
    for g,X in G:
        o=prep(X);print('==',g,'명',len({id(x) for x,_ in o}),'상한 배수 중앙',round(md([x['F'] for x in X if 'F' in x]),3),[round(x['F'],2) for x in X if 'F' in x])
        pc=lambda s:f"{sum(m['cap'] for _,m in s)}/{len(s)} {100*sum(m['cap'] for _,m in s)/max(1,len(s)):.0f}%"
        print(' 상한 닿음',pc(o),' 5점',pc([z for z in o if z[1]['cp']==5]),'4점',pc([z for z in o if z[1]['cp']==4]))
        for h in range(5): print('  과다',h,pc([z for z in o if z[1]['hem']==h and z[1]['gt']>=1 and z[1]['rt']>=1]))
        print('  출혈 부족',pc([z for z in o if not(z[1]['gt']>=1 and z[1]['rt']>=1)]))
        for a,b in((0,40),(40,60),(60,80),(80,120)): print('  기력',a,b,pc([z for z in o if a<=z[1]['en']<b]))
        tea=lambda x,m:any(0<=c[0]-m['t']<6 for c in casts(x,'Restore Energy'));print('  엉겅퀴 차를 징표 중에',pc([z for z in o if tea(*z)]),'터짐 평균',round(st.mean([m['hit'] for x,m in o if tea(x,m)])),'전체',round(st.mean(m['hit'] for _,m in o)))
        sk=lambda x,m:'Shank' in m['act'][:2];print('  찌르기 빨리',pc([z for z in o if sk(*z)]),' 아님',pc([z for z in o if not sk(*z)]))
        cv=[m['hit'] for x,m in o if m['cap'] and m['cp']==5];c4=[m['hit'] for x,m in o if m['cap'] and m['cp']==4];print('  상한값 5점 중앙',md(cv),'4점',md(c4),' 상한 대비 채운 비율 평균',round(st.mean(min(1,m['r']/x['F']) for x,m in o),3))
        ov=[(.12*m['cp']*(m['ph']+2*m['bl'])*1.07)-m['hit'] for x,m in o if m['cap']]
        # 상한에 닿은 것: 채우는데 든 환산 피해
        print('  닿았을 때 환산 담은 양 중앙',round(md([m['ph']+2*m['bl'] for x,m in o if m['cap'] and m['cp']==5])),' 안 닿았을 때',round(md([m['ph']+2*m['bl'] for x,m in o if not m['cap'] and m['cp']==5])))
