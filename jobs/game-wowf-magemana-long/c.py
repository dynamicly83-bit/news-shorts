import sys;sys.path.insert(0,'/tmp')
from b import *
for g in('top','kr'):
  P=D[g];print('=====',g)
  W=[];binD=K.defaultdict(list);pk=K.defaultdict(list);apd=[];napd=[];fbcd=[];wcd=[];mb=K.Counter();n_=K.Counter();cc=0;tot=0;hu=[];pyct=K.Counter();apT=[];bossT=[];binM=K.defaultdict(list);mis=[0,0]
  for p in P:
    L=build(p);T=p['sec'];dm=[(z[0],z[2]) for z in p['dmg']]
    for b in range(0,int(T)//10):
      binD[b].append(sum(a for t,a in dm if b*10<=t<b*10+10)/10)
      m=[e['mana']/p['casts'][0][4][1]*100 for e in L if e['mana'] is not None and b*10<=e['end']<b*10+10] if p['casts'][0][4] else []
      if m:binM[b].append(S.mean(m))
    for w in(5,10,15,20):
      ts=[t for t,_ in dm];pk[w].append(max(sum(a for t,a in dm if s<=t<s+w)/w for s in ts))
    # AP
    on=None
    for t,n,ty,k in p['buf']:
      if n=='Arcane Power':
        if ty=='applybuff':on=t;apT.append(t)
        elif ty=='removebuff' and on is not None:
          apd.append(sum(a for q,a in dm if on<=q<t+.3)/(t-on));napd.append(sum(a for q,a in dm if not(on<=q<t+.3))/(T-(t-on)));on=None
    f=[e['end'] for e in L if e['n']=='Fire Blast'];fbcd+=[b-a for a,b in zip(f,f[1:])]
    f=[e['end'] for e in L if e['n']=='Arcane Wrath'];wcd+=[b-a for a,b in zip(f,f[1:])]
    mbt=[c[0] for c in p['casts'] if c[2]=='Missile Barrage']
    for e in L:
      if e['n'] in('Arcane Blast','Arcane Wrath','Fireball'):
        n_[e['n']]+=1;mb[e['n']]+=any(abs(t-e['end'])<.12 for t in mbt)
      if e['n']=='Arcane Missiles':
        n_['tick']+=len(e['tk']);mb['tick']+=sum(any(abs(t-k-.0)<.06 for t in mbt) for k in e['tk'])
      if e['n'] in('Arcane Blast','Arcane Wrath','Pyroblast','Fire Blast','Scorch'):tot+=1;cc+=e['free']
      if e['n']=='Pyroblast':pyct[round(e['end']-e['t'],1)]+=1
    # 18초 묶음
    st=[e for e in L if e['n']=='Arcane Blast' and e['s']==0]
    for a in st:
      s=a['end']
      if s+18>T-1:continue
      E=[e for e in L if s-.01<=e['end']<s+18]
      nb=sum(e['n']=='Arcane Blast' for e in E);W.append(dict(n=min(nb,5),d=sum(x for t,x in dm if s<=t<s+18)/18,m=sum(e['cost'] for e in E),ap=any(e.get('ap') for e in E),dps=p['dps'],o={k:sum(e['n']==k for e in E) for k in('Fire Blast','Pyroblast','Arcane Wrath','Arcane Missiles')},t=s))
  for ap in(False,True):
    for n in range(1,6):
      Q=[w for w in W if w['n']==n and w['ap']==ap]
      if len(Q)>3:print('신마강' if ap else '평시',f"비작 {n}회 n{len(Q)} 초당 {A([w['d'] for w in Q]):.0f} (본인평균 대비 {A([w['d']/w['dps'] for w in Q])*100:.0f}%) 마나 {A([w['m'] for w in Q]):.0f} 마나당 {sum(w['d']*18 for w in Q)/sum(w['m'] for w in Q):.1f}",{k:round(A([w['o'][k] for w in Q]),1) for k in Q[0]['o']})
  print('10초칸 dps',{b*10:(round(A(v)),len(v)) for b,v in binD.items() if len(v)>=len(P)*.4});print('마나%',{b*10:round(A(v)) for b,v in binM.items() if len(v)>=len(P)*.4})
  print('순간최고',{w:(round(M(v)),round(max(v))) for w,v in pk.items()});print('신마강 중',round(A(apd)),'밖',round(A(napd)),'시작',round(M(apT)))
  print('화작간격',[round(x,1) for x in S.quantiles(fbcd,n=10)],'최소',min(fbcd),'격노',[round(x,1) for x in S.quantiles(wcd,n=10)],min(wcd))
  print('탄막확률',{k:(round(mb[k]/n_[k]*100,1),n_[k]) for k in n_},'공짜',round(cc/tot*100,1),tot,'불덩이시전',pyct.most_common(8))
