from h2 import *
import random
SP=['Aimed Shot','Arcane Shot','Sniper Shot','Serpent Sting']
def feat(p):
  T=p['sec'];base,R,cs,AU=autos(p);lost=sum(x for _,_,x,_,_ in R if x>=.1)
  D=K.defaultdict(list)
  for z in p['dmg']:D[z[1]].append((z[2],z[3]==2))
  o=dict(T=T,lost=lost,D=D,cast=K.Counter(z[2] for z in p['casts'] if z[1]=='cast'),base=base,R=R,cs=cs,AU=AU);return o
def grp(P):
  F=[feat(p) for p in P];T=sum(f['T'] for f in F);g=dict(T=T,F=F)
  g['u']=1-sum(f['lost'] for f in F)/T                      # 자동사격 가동
  na=sum(len(f['D']['Auto Shot']) for f in F);g['ar']=na/T/g['u']   # 가동 1초당 발수(무기속도·가속)
  g['cr']={};g['nh']={};g['cm']={};g['r']={}
  for s in SP+['Auto Shot']:
    L=[x for f in F for x in f['D'][s] if x[0]>0];c=[a for a,b in L if b];h=[a for a,b in L if not b];al=sum(len(f['D'][s]) for f in F)
    g['cr'][s]=len(c)/len(L);g['nh'][s]=A(h);g['cm'][s]=A(c)/A(h);g['r'][s]=al/T;g.setdefault('hit',{})[s]=len(L)/al
  g['oth']=sum(a for f in F for s in f['D'] if s not in SP+['Auto Shot'] for a,_ in f['D'][s])/T
  g['dps']=sum(a for f in F for s in f['D'] for a,_ in f['D'][s])/T;return g
KEY=['자동 멈춤','무기속도·가속','기술 횟수','치명타','한 발 위력','펫·기타']
def val(a,b,f):
  c=[b if f>>i&1 else a for i in range(6)];t=0
  for s in SP+['Auto Shot']:
    r=c[0]['u']*c[1]['ar'] if s=='Auto Shot' else c[2]['r'][s]
    cr=c[3]['cr'][s];cm=c[3]['cm'][s]; t+=r*c[4]['hit'][s]*c[4]['nh'][s]*(1-cr+cr*cm)
  return t+c[5]['oth']
def shap(a,b):
  ph=[0]*6
  for i in range(6):
    for f in range(64):
      if f>>i&1:continue
      c=bin(f).count('1');ph[i]+=math.factorial(c)*math.factorial(5-c)/720*(val(a,b,f|1<<i)-val(a,b,f))
  return ph
if __name__=='__main__':
  a,b=grp(G['하위']),grp(G['상위']);ph=shap(a,b);D=sum(ph);print('차이',round(b['dps'],1),round(a['dps'],1),round(D),{k:(round(x),round(100*x/D)) for k,x in zip(KEY,ph)})
  for n,g in(('상위',b),('하위',a)):print(n,'가동',round(g['u'],3),'가동초당발',round(g['ar'],3),'분당',{s:round(v*60,1) for s,v in g['r'].items()},'치명',{s:round(100*v) for s,v in g['cr'].items()},'비치명',{s:round(v) for s,v in g['nh'].items()},'기타',round(g['oth']))
  rn=random.Random(1);bs=[]
  for _ in range(200):
    x=shap(grp(rn.choices(G['하위'],k=30)),grp(rn.choices(G['상위'],k=30)));bs.append([100*v/sum(x) for v in x])
  print('90%',[(k,round(sorted(x[i] for x in bs)[10]),round(sorted(x[i] for x in bs)[189])) for i,k in enumerate(KEY)])
  for n,g in(('상위',b),('하위',a)):
    mvN=free=0;ls=[];dist=[];free_d=[];slow=[]
    first=[]
    for f in g['F']:
      for t,gg,x,mv,c in f['R']:
        if mv>=1:
          mvN+=1;dist.append(mv);ls.append(max(0,x))
          if x<.1:free+=1;free_d.append(mv)
    T=g['T'];print(n,'이동한 자동간격/분',round(mvN/T*60,2),'손실없는 비율',round(100*free/mvN),'이동당 손실',round(A(ls),2),'중앙',M(ls),'거리',q(dist,.25,.5,.75,.9),'공짜이동 거리',q(free_d,.5,.9),'총거리/분',round(sum(dist)/T*60,1))
    for lo,hi in((1,3),(3,6),(6,10),(10,20),(20,99)):
      v=[(max(0,x)) for f in g['F'] for t,gg,x,mv,c in f['R'] if lo<=mv<hi]
      if v:print('   ',lo,hi,'야드',len(v),round(len(v)/T*60,2),'/분 손실',round(A(v),2),'무손실%',round(100*sum(x<.1 for x in v)/len(v)))
  # 상관 (전체 60명 / 집단 내)
  for n,g in(('상위',b),('하위',a)):
    X=[1-f['lost']/f['T'] for f in g['F']];Y=[sum(z[2] for z in p['dmg'])/p['sec'] for p in G[n]];print(n,'가동-딜 상관',round(S.correlation(X,Y),2),'가동범위',q(X,.1,.5,.9))
  for n in G:
    P=G[n];print(n,'론울프',sum('Lone Wolf' in p['buffs'] for p in P),'2셋',sum(any('2P Bonus - Haste' in k for k in p['buffs']) for p in P),'광기물약',sum('Major Frenzy Potion' in p['buffs'] for p in P),'영약',sum('Flask of Natural Aggression' in p['buffs'] for p in P),'매 소환',sum(any(z[2]=='Summon Hawk' for z in p['casts']) for p in P),'민첩',M([p['stats']['Agility']['max'] for p in P if p.get('stats')]),'치명',M([p['stats']['Crit']['max'] for p in P if p.get('stats')]))
    # 마나
    e=[[z[4][0]/z[4][1] for z in p['casts'] if z[4]] for p in P];print('  끝마나 5%미만',sum(v[-1]<.05 for v in e),'10%미만 경험',sum(min(v)<.1 for v in e),'최하등급 조준',sum(z[4][2]<300 for p in P for z in p['casts'] if z[4] and z[4][2] and z[2]=='Aimed Shot'))
