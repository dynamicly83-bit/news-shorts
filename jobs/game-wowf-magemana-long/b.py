import json,statistics as S,collections as K
D=json.load(open('/home/claude/news-shorts/jobs/game-wowf-rotation-long/magemath.json'));HP=1613704
M=lambda v:S.median(v) if v else float('nan')
A=lambda v:S.mean(v) if v else float('nan')
FIRE={'Arcane Blast','Fire Blast','Pyroblast','Arcane Wrath','Scorch','Fireball','Frostbolt','Frostfire Bolt','Arcane Explosion'}
CT={'Fire Blast':1.5}
def build(p):
  L=[];st=0;t0=-99;bg={};lm=None
  ap=[];on=None
  for t,n,ty,k in p['buf']:
    if n=='Arcane Power':
      if ty=='applybuff':on=t
      elif ty=='removebuff' and on is not None:ap.append((on,t));on=None
  for c in p['casts']:
    t,ty,n=c[:3]
    if ty=='begincast':bg[n]=t;continue
    if n=='Arcane Missiles':
      if lm and t-lm['last']<1.2 and len(lm['tk'])<8:lm['last']=t;lm['tk'].append(t);lm['end']=t+.0;continue
      if t-t0>=18:st=0
      lm=dict(t=t-.5,end=t,last=t,tk=[t],n=n,s=st,cost=0,mana=c[4][0] if c[4] else None,x=c[5],y=c[6],sp=c[7]);L.append(lm);continue
    if t-t0>=18:st=0
    base=(c[4] or [0,0,None])[2]
    inap=any(a-.01<=t<=b+.01 for a,b in ap)
    co=0 if base is None else base*(1+(st if n=='Arcane Blast' else 0))*(1.3 if inap and n in FIRE else 1)
    b=bg.pop(n,None);s0=b if b is not None and t-b<4.5 else t
    e=dict(t=s0,end=t,n=n,s=st,cost=co,free=base is None,mana=c[4][0] if c[4] else None,x=c[5],y=c[6],ap=inap,sp=c[7]);L.append(e)
    if n=='Arcane Blast':
      if st==0:t0=t
      st=min(4,st+1);e['after']=st;e['w']=t0
  # 피해 연결
  use=set()
  for z in p['dmg']:
    t,n,am,ht,tick=z[:5]
    if tick or n not in FIRE|{'Arcane Missiles'}:continue
    best=None
    for i,e in enumerate(L):
      if e['n']!=n:continue
      if n=='Arcane Missiles':
        if e['tk'][0]-.1<=t<=e['tk'][-1]+1.8:best=e
      elif e['end']-.05<=t<=e['end']+2.5 and 'd' not in e:best=e;break
    if best is None:continue
    ids=z[8] or ''
    if n=='Arcane Missiles':best.setdefault('hits',[]).append((am,ht));best['d']=best.get('d',0)+am
    else:best['d']=am;best['ht']=ht
    best['ap']='.12042.' in ids;best['pot']='1251932' in ids
  return L
if __name__=='__main__':
 for g in('top','kr'):
  P=D[g];print('=======',g,len(P));R=[]
  ALL=[]
  for i,p in enumerate(P):
    L=build(p);ALL.append(L)
    X=sum(e['cost'] for e in L);C=[e for e in L if e['mana'] is not None and e['n']!='Missile Barrage']
    s0=C[0]['mana'];mx=[c[4][1] for c in p['casts'] if c[4]][0];en=C[-1]['mana']-C[-1]['cost'];G=sum((a or 0) for a,w in p['gain'].values())
    act=0;pt=0;mv=0;prev=None;idle=0
    for e in L:
      if e['n'] not in FIRE|{'Arcane Missiles'}:continue
      a=e['t'];z=e['end'] if e['n']!='Fire Blast' else e['end']+1.5
      if e['n'] not in('Fire Blast','Arcane Missiles') and z-a<1.5:z=a+1.5
      a=max(a,pt)
      if a>pt:idle+=a-pt if pt else 0
      act+=max(0,z-a);pt=max(pt,z)
      if prev and (abs(e['x']-prev[0])+abs(e['y']-prev[1]))>150 if e['x'] is not None and prev else False:mv+=1
      if e['x'] is not None:prev=(e['x'],e['y'])
    T=p['sec'];gg=p['gain'];con=sum((gg.get(k) or [0])[0] or 0 for k in('Replenish Mana','Restore Mana','Dark Rune','Demonic Rune'));evo=any(e['n']=='Evocation' for e in L)
    pas=X+en-s0-G
    R.append(dict(T=T,mx=mx,s0=s0,en=en,X=X/T*60,act=act/T*100,Xact=X/act*60 if act else 0,rec=(G-con)/T*60,con=con,pas=pas/T*60,evo=evo,dps=p['dps'],mv=mv/T*60,dmg=sum(z[2] for z in p['dmg']),X0=X))
  for k in('T','mx','s0','en','X0','X','act','Xact','rec','pas','con','dps','mv','dmg'):
    Q=[r for r in R if not r['evo']];print(' ',k,'중앙',round(M([r[k] for r in Q])),'평균',round(A([r[k] for r in Q])))
  print('  기여%',round(A([r['dmg'] for r in R])/HP*100,2),'마나당 피해',round(A([r['dmg']/r['X0'] for r in R]),2))
  # 스펠별 중첩별
  print('  주문별(신마강·물약 제외) 중첩: n, 평균피해, 비치명 평균, 치명률, 비용, 마나당, 시전시간, 초당')
  for n in('Arcane Blast','Arcane Wrath','Pyroblast','Fire Blast','Arcane Missiles'):
    for s in range(5):
      E=[e for L in ALL for e in L if e['n']==n and e['s']==s and 'd' in e and not e.get('ap') and not e.get('pot')]
      if len(E)<5:continue
      if n=='Arcane Missiles':
        E=[e for e in E if len(e['hits'])>=4];h=[x for e in E for x in e['hits']];nc=A([a for a,t in h if t==1]);cr=sum(t==2 for a,t in h)/len(h);ct=A([len(e['tk'])*.5 for e in E]);d=A([e['d'] for e in E])
      else:nc=A([e['d'] for e in E if e['ht']==1]);cr=sum(e['ht']==2 for e in E)/len(E);ct=max(1.5,M([e['end']-e['t'] for e in E]));d=A([e['d'] for e in E])
      co={'Arcane Blast':182*(s+1),'Arcane Wrath':395,'Pyroblast':440,'Fire Blast':340,'Arcane Missiles':0}[n]
      print(f"   {n} {s}중첩 n{len(E)} 평균{d:.0f} 비치명{nc:.0f} 치명{cr*100:.0f}% 비용{co} 마나당{d/co if co else 0:.1f} {ct:.1f}초 초당{d/ct:.0f}")
