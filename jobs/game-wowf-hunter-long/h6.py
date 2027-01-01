from h3 import *
SK={'Aimed Shot','Arcane Shot','Sniper Shot','Serpent Sting'}
allr=[]
for n,P in G.items():
  T=sum(p['sec'] for p in P);B=K.Counter();BT=K.Counter();seg=K.Counter();sT=K.Counter();lows=[];gaps=K.defaultdict(list);cost=[]
  for p in P:
    m=[(z[0],z[4][0]/z[4][1],z[4][0]) for z in p['casts'] if z[4]]
    c=[z for z in p['casts'] if z[1]=='cast' and z[2] in SK]
    for a,b in zip(m,m[1:]):
      k='<10%' if a[1]<.1 else '10-20%' if a[1]<.2 else '20-40%' if a[1]<.4 else '40%+';BT[k]+=b[0]-a[0]
    for z in c:
      if z[4]:
        f=[x for x in m if x[0]<=z[0]][-1][1];B['<10%' if f<.1 else '10-20%' if f<.2 else '20-40%' if f<.4 else '40%+']+=1
      s=int(3*z[0]/p['sec']);seg[min(s,2)]+=1
    for i in range(3):sT[i]+=p['sec']/3
    ar=[z for z in c if z[2]=='Arcane Shot']
    for a,b in zip(ar,ar[1:]):
      f=[x for x in m if x[0]<=b[0]][-1][1];gaps['<15%' if f<.15 else '15%+'].append(b[0]-a[0])
    lo=min(x[1] for x in m);own=sum(z[2] for z in p['dmg'])/p['sec']
    use=sum(1 for z in p['casts'] if z[1]=='cast' and z[2] in('Dark Rune','Demonic Rune','Restore Mana','Major Mana Potion'))
    r=dict(g=n,rate=len(c)/p['sec']*60,lo=lo,end=m[-1][1],pool=m[0][2],own=own,sec=p['sec'],use=use/p['sec']*60,t10=sum(b[0]-a[0] for a,b in zip(m,m[1:]) if a[1]<.1)/p['sec']);allr.append(r);lows.append(r)
  print('##',n,'기술/분',round(sum(r['rate']*r['sec'] for r in lows)/T,2))
  print(' 마나 구간별 기술/분',{k:(round(B[k]/BT[k]*60,1),f'{BT[k]:.0f}초',f'{100*BT[k]/sum(BT.values()):.0f}%') for k in BT if BT[k]>5})
  print(' 전투 3등분 기술/분',[round(seg[i]/sT[i]*60,1) for i in range(3)])
  print(' 신비 간격 중앙',{k:(M(v),len(v)) for k,v in gaps.items()})
  for t in(.03,.05,.1,.2):
    a=[r for r in lows if r['lo']<t];b=[r for r in lows if r['lo']>=t];print(f'  최저마나 {t:.0%}미만 {len(a)}명 기술/분 {A([r["rate"] for r in a]):.1f} 딜 {A([r["own"] for r in a]):.0f} | 이상 {len(b)}명 {A([r["rate"] for r in b]):.1f} 딜 {A([r["own"] for r in b]):.0f}')
  print(' 끝마나 중앙',M([r['end'] for r in lows]),'회복템/분',round(A([r['use'] for r in lows]),2),'통',M([r['pool'] for r in lows]),'전투초',M([r['sec'] for r in lows]))
  for k in('lo','end','use','pool'):print('  상관 기술/분-',k,round(S.correlation([r[k] for r in lows],[r['rate'] for r in lows]),2),end='')
  print()
  c=K.defaultdict(list)
  for p in P:
    for z in p['casts']:
      if z[1]=='cast' and z[4] and z[4][2] and z[2] in SK:c[z[2]].append(z[4][2])
  dm=K.defaultdict(list)
  for p in P:
    for z in p['dmg']:dm[z[1]].append(z[2])
  print(' 비용·피해·마나당',{s:(M(c[s]),round(A(dm[s])),round(len(c[s])/T*60,2),round(sum(dm[s])/sum(c[s]),2)) for s in SK})
