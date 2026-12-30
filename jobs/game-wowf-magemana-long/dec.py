import sys,itertools,math;sys.path.insert(0,'/tmp')
from b import *
R='/home/claude/news-shorts/jobs/game-wowf-rotation-long/'
top=json.load(open(R+'magemath.json'))['top'];Lj=json.load(open(R+'magelow.json'));low=Lj['low'];mid=Lj['mid']
SP=['Arcane Blast','Fire Blast','Pyroblast','Arcane Wrath','Arcane Missiles','Scorch','Fireball']
def dur(e):
  if e['n']=='Arcane Missiles':return max(1.5,len(e['tk'])*.5)
  if e['n']=='Fire Blast':return 1.5
  return max(1.5,e['end']-e['t'])
def one(p):
  L=[e for e in build(p) if e['n'] in FIRE|{'Arcane Missiles'}];T=p['sec'];act=0;pt=0;gaps=[];prev=None
  for e in L:
    a=max(e['t'],pt);z=e['t']+dur(e)
    if e['n']=='Fire Blast':z=e['end']+1.5
    if e['t']>pt+.05:
      mv=prev is not None and e['x'] is not None and prev['x'] is not None and math.hypot(e['x']-prev['x'],e['y']-prev['y'])>=100
      gaps.append((pt,e['t']-pt,mv))
    act+=max(0,min(z,T)-a);pt=max(pt,z);prev=e
  if pt<T:gaps.append((pt,T-pt,False))
  return L,T,act,gaps
def grp(P):
  U=[];cnt=K.Counter();sc=K.defaultdict(K.Counter);dm=K.defaultdict(list);TA=0;TT=0;dir=0;tot=0;ga=[];apn=0
  for p in P:
    L,T,act,g=one(p);TA+=act;TT+=T;ga.append((g,T));tot+=sum(z[2] for z in p['dmg'])
    for e in L:
      if e['n'] not in SP:continue
      cnt[e['n']]+=1;sc[e['n']][e['s']]+=1;dm[e['n'],e['s']].append((e.get('d',0),e.get('ap'),e.get('ht'),e.get('hits')))
      dir+=e.get('d',0)
  r={s:cnt[s]/TA for s in SP};pk={s:{k:v/max(1,cnt[s]) for k,v in sc[s].items()} for s in SP};d={k:A([x[0] for x in v]) for k,v in dm.items()}
  return dict(u=TA/TT,r=r,pk=pk,d=d,x=tot/dir,dps=tot/TT,ga=ga,cnt=cnt,TT=TT,TA=TA,dm=dm,n=len(P))
G={'상위':grp(top),'중위':grp(mid),'하위':grp(low)}
for n,P in(('상위',top),('중위',mid),('하위',low)):
  g=G[n];print(n,g['n'],'dps 중앙',round(M([p['dps'] for p in P])),'합산',round(g['dps']),'초',round(M([p['sec'] for p in P])),'활동',round(g['u']*100,1),'활동초당딜',round(g['dps']/g['u']),'백분위',(min(p['pct'] or 100 for p in P),max(p['pct'] or 100 for p in P)),'템',M([p['ilvl'] for p in P]),'주문력',M([c[7] for p in P for c in p['casts'][:1] if c[7]]))
  print('  분당',{s:round(g['cnt'][s]/g['TT']*60,1) for s in SP},'활동분당',{s:round(g['r'][s]*60,1) for s in SP})
  print('  3중첩+%',{s:round(100*sum(v for k,v in g['pk'][s].items() if k>=3)) for s in SP},'평균딜',{s:round(sum(g['pk'][s][k]*g['d'][s,k] for k in g['pk'][s])) for s in SP})
  mg=sum(x[1] for a,T in g['ga'] for x in a if x[2])/g['TT']*100;ng=sum(x[1] for a,T in g['ga'] for x in a if not x[2])/g['TT']*100
  print('  공백%: 이동',round(mg,1),'제자리',round(ng,1),'긴공백(5초+)',round(sum(x[1] for a,T in g['ga'] for x in a if x[1]>=5)/g['TT']*100,1),'짧은(<2)',round(sum(x[1] for a,T in g['ga'] for x in a if x[1]<2)/g['TT']*100,1))
def val(a,b,f):
  o={k:(b if f>>i&1 else a) for i,k in enumerate(('u','r','pk','d'))}
  t=0
  for s in SP:
    pk=o['pk']['pk'][s]
    for k,v in pk.items():
      d=o['d']['d'];q=d.get((s,k))
      if q is None:q=next((d[s,j] for j in(k-1,k+1,k-2,k+2,0) if (s,j) in d),0)
      t+=o['r']['r'][s]*v*q
  return o['u']['u']*t*o['d']['x']
for nm in('하위','중위'):
  a,b=G[nm],G['상위'];n=4;ph=[0]*4
  for i in range(4):
    for f in range(16):
      if f>>i&1:continue
      c=bin(f).count('1');ph[i]+=math.factorial(c)*math.factorial(3-c)/24*(val(a,b,f|1<<i)-val(a,b,f))
  D0=val(a,b,15)-val(a,b,0);print(nm,'차이',round(D0),dict(zip(('활동','구성/횟수','중첩','한방'),[(round(x),round(100*x/D0)) for x in ph])))
# 부트스트랩
import random;rn=random.Random(3);bs=[]
for _ in range(150):
  a,b=grp(rn.choices(low,k=len(low))),grp(rn.choices(top,k=len(top)));ph=[0]*4
  for i in range(4):
    for f in range(16):
      if f>>i&1:continue
      c=bin(f).count('1');ph[i]+=math.factorial(c)*math.factorial(3-c)/24*(val(a,b,f|1<<i)-val(a,b,f))
  s=sum(ph);bs.append([100*x/s for x in ph])
print('90%구간',[ (round(sorted(x[i] for x in bs)[7]),round(sorted(x[i] for x in bs)[142])) for i in range(4)])
# 한방 분해: 비치명·치명·신마강
for n in('상위','하위'):
  g=G[n]
  for s in SP[:5]:
    X=[x for (q,k),v in g['dm'].items() if q==s for x in v if x[0]]
    if s=='Arcane Missiles':h=[y for x in X for y in x[3]];print(n,s,'비치명',round(A([a for a,t in h if t==1])),'치명',round(100*sum(t==2 for a,t in h)/len(h)),'신마강%',round(100*sum(bool(x[1]) for x in X)/len(X)))
    else:print(n,s,'비치명(평시)',round(A([x[0] for x in X if x[2]==1 and not x[1]])),'치명',round(100*sum(x[2]==2 for x in X)/len(X)),'신마강%',round(100*sum(bool(x[1]) for x in X)/len(X)))
  # 무딜(저항/빗나감)
  print(n,'피해없음%',{s:round(100*sum(x[0]==0 for (q,k),v in g['dm'].items() if q==s for x in v)/max(1,g['cnt'][s]),1) for s in SP[:5]})
# 시간대별 활동
for n,P in(('상위',top),('하위',low)):
  o=[]
  for b in range(0,18):
    v=[]
    for a,T in G[n]['ga']:
      if T<b*10+10:continue
      v.append(1-sum(max(0,min(s+d,b*10+10)-max(s,b*10)) for s,d,m in a)/10)
    if len(v)>8:o.append((b*10,round(A(v)*100)))
  print(n,'활동%',o)
print('버프보유',{n:{k:round(100*sum(k in p['buffs'] for p in P)/len(P)) for k in('Fire Power','Greater Arcane Elixir','Supreme Power','Arcane Brilliance','Elixir of the Mongoose','Mage Armor','Prayer of Spirit','Major Spellblasting Potion','Arcane Power','Heating Up','Well Fed','Moonkin Aura','Analyzing Weaknesses')} for n,P in(('상위',top),('하위',low))})
