import sys;sys.path.insert(0,'/tmp')
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
  exec(open('/tmp/dec.py').read())
# 1 마나 내역
T=sum(p['sec'] for p in top)/60;sp=K.Counter();inc=K.Counter();n=len(top)
X0=G0=net=0
for p in top:
  L=build(p)
  for e in L:sp[e['n']]+=e['cost']
  for k,(a,w) in p['gain'].items():inc[k]+=a or 0
  C=[e for e in L if e['mana'] is not None];net+=C[0]['mana']-(C[-1]['mana']-C[-1]['cost'])
print('지출/분',{k:round(v/T) for k,v in sp.most_common() if v},round(sum(sp.values())/T));print('회복/분',{k:round(v/T) for k,v in inc.most_common()});print('자연',round((sum(sp.values())-net-sum(inc.values()))/T),'줄어듦(소모품 포함)',round(net/T))
# 2 3회 대 4회 내역
W=K.defaultdict(list)
for p in top:
  L=build(p);dm=[(z[0],z[1],z[2]) for z in p['dmg']]
  for a in [e for e in L if e['n']=='Arcane Blast' and e['s']==0]:
    s=a['end'];E=[e for e in L if s-.01<=e['end']<s+18]
    if s+18>p['sec']-1 or any(e.get('ap') for e in E):continue
    nb=sum(e['n']=='Arcane Blast' for e in E);d=K.Counter()
    for t,nn,x in dm:
      if s<=t<s+18:d[nn]+=x
    W[nb].append((d,K.Counter(e['n'] for e in E),sum(e['cost'] for e in E)))
for k in(3,4):
  Q=W[k];print(k,len(Q),'총',round(A([sum(d.values()) for d,_,_ in Q])),{s:(round(A([c[s] for _,c,_ in Q]),2),round(A([d[s] for d,_,_ in Q]))) for s in SP+['Ignite']})
# 3 한방 분해
def info(P):
  o=K.defaultdict(list);
  for p in P:
    for e in build(p):
      if e['n'] in SP[:5] and 'd' in e:
        if e['n']=='Arcane Missiles':
          for a,t in e['hits']:o[e['n']].append((a,t,bool(e.get('ap')),bool(e.get('pot')),e['s'],e['sp']))
        else:o[e['n']].append((e['d'],e['ht'],bool(e.get('ap')),bool(e.get('pot')),e['s'],e['sp']))
  return o
a,b=info(top),info(low)
# 물약 효과
for s in SP[:5]:
  y=[x for x in a[s]+b[s] if x[1]==1 and not x[2]];q=A([x[0] for x in y if x[3]]);w=A([x[0] for x in y if not x[3]]);print(s,'물약 비치명',round(q),round(w),'n',sum(x[3] for x in y),'주문력(평시) 상/하',round(A([x[5] for x in a[s] if x[5]])),round(A([x[5] for x in b[s] if x[5]])))
def par(o,s):
  v=o[s];nc=A([x[0] for x in v if x[1]==1 and not x[2] and not x[3]]);cr=sum(x[1]==2 for x in v)/len(v);cm=A([x[0] for x in v if x[1]==2 and not x[2] and not x[3]])/nc
  return dict(nc=nc,cr=cr,cm=cm,ap=sum(x[2] for x in v)/len(v),po=sum(x[3] for x in v)/len(v))
PB=1.1
share={s:G['상위']['r'][s]*sum(G['상위']['pk'][s][k]*G['상위']['d'][s,k] for k in G['상위']['pk'][s]) for s in SP[:5]};Z=sum(share.values())
f=lambda p:p['nc']*(1+p['cr']*(p['cm']-1))*(1+.3*p['ap'])*(1+(PB-1)*p['po'])
tot=K.Counter()
for s in SP[:5]:
  t,l=par(a,s),par(b,s);w=share[s]/Z
  for nm,ks in(('기본위력',['nc']),('치명',['cr','cm']),('마법강화',['ap']),('물약',['po'])):
    q=1
    for k in ks:
      pass
    A1=dict(l);A1.update({k:t[k] for k in ks});q=math.log(f(A1)/f(l));tot[nm]+=w*q
  print(s,{k:(round(t[k],3),round(l[k],3)) for k in t})
S_=sum(tot.values());print({k:(round(v/S_*100),round(v/S_*38,1),round(v/S_*67)) for k,v in tot.items()},'총비율',round(math.exp(S_),3))
# 도핑 유무
for nm in('Fire Power','Greater Arcane Elixir','Supreme Power','Elixir of the Mongoose','Major Spellblasting Potion','Greater Blessing of Kings','Moonkin Aura','Draconic Infused Emblem','Rumsey Rum Black Label','Infallible Mind',"Headmaster's Charge",'Elixir of the Phalanx'):
  print(nm,[round(100*sum(nm in p['buffs'] for p in P)/len(P)) for P in(top,low)],end=' ')
