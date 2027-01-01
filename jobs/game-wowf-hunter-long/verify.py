"""대본 주장별 재계산: 전체 30:30 과 장비 짝 17:17 을 같은 잣대로"""
from h3 import *
lo=list(G['하위']);pa=[]
for p in G['상위']:
  c=[x for x in lo if abs(x['ilvl']-p['ilvl'])<=.7]
  if c:x=min(c,key=lambda x:abs(x['ilvl']-p['ilvl']));lo.remove(x);pa.append((p,x))
S2={'전체':(G['상위'],G['하위']),'장비짝':([a for a,_ in pa],[b for _,b in pa])}
def one(P):
  o={};T=sum(p['sec'] for p in P);f=lambda p:sum(z[2] for z in p['dmg'])/p['sec']
  o['초당딜']=round(A([f(p) for p in P]));o['템렙']=round(A([p['ilvl'] for p in P]),1);o['전투초중앙']=M([p['sec'] for p in P])
  mm=[[z[4] for z in p['casts'] if z[4]] for p in P]
  e=[v[-1][0]/v[-1][1]*100 for v in mm];o['끝마나%중앙']=M(e);o['끝마나%사분위']=q(e,.25,.75);o['끝마나량중앙']=M([v[-1][0] for v in mm]);o['마나10%미만 겪은 사람']=sum(min(x[0]/x[1] for x in v)<.1 for v in mm)
  t=0
  for p in P:
    m=[(z[0],z[4][0]/z[4][1]) for z in p['casts'] if z[4]];t+=sum(b[0]-a[0] for a,b in zip(m,m[1:]) if a[1]<.1)
  o['10%미만 시간%']=round(100*t/T,1)
  d=K.Counter()
  for p in P:
    for z in p['dmg']:d[z[1]]+=z[2]
  s=sum(d.values());o['딜비중']=[(k,round(100*v/s)) for k,v in d.most_common(4)]
  g=[];ea=0;n=0
  for p in P:
    L=[z[0] for z in p['casts'] if z[1]=='cast' and z[2]=='Serpent Sting'];n+=len(L);x=[b-a for a,b in zip(L,L[1:])];g+=x;ea+=sum(y<13 for y in x)
  o['쐐기간격']=q(g,.1,.25,.5,.75,.9);o['쐐기 13초전 재시전%(간격기준)']=round(100*ea/len(g));o['쐐기 공백(15.5초+) %']=round(100*sum(y>15.5 for y in g)/len(g))
  ba=0;mv=ls=0;st=0
  for p in P:
    _,R,cs,AU=autos(p);C=[z for z in p['casts'] if z[1]=='cast' and z[2]!='Auto Shot'];ar=[z[0] for z in C if z[2]=='Arcane Shot'];ins=[z[0] for z in C if z[2] not in('Arcane Shot','Aimed Shot','Sniper Shot') and z[2] in('Serpent Sting','Rapid Fire',"Hunter's Mark",'Summon Hawk','Multi-Shot')]
    for a,b in zip(ar,ar[1:]):
      r=a+4.5;w=b-r
      if w>.05:
        ca=sum(max(0,min(y,b)-max(x,r)) for x,y,_ in cs);gi=sum(max(0,min(t+1.5,b)-max(t,r)) for t in ins);ba+=max(0,w-ca-gi)
    for t,gg,x,m_,c in R:
      if m_>=1:mv+=1;ls+=max(0,x)
  o['신비 빈손 초/분']=round(ba/T*60,1);o['이동 횟수/분']=round(mv/T*60,1);o['이동당 손실초']=round(ls/mv,2);return o
for k,(a,b) in S2.items():
  x,y=one(a),one(b);print('##',k,len(a),len(b))
  for i in x:print('  ',i,'| 상위',x[i],'| 하위',y[i])
  ph=shap(grp(b),grp(a));print('   분해',{n:round(100*v/sum(ph)) for n,v in zip(KEY,ph)})
  rn=random.Random(3);B=[]
  for _ in range(200):
    if k=='장비짝':r=[rn.choice(pa) for _ in pa];v=shap(grp([z[1] for z in r]),grp([z[0] for z in r]))
    else:v=shap(grp(rn.choices(b,k=30)),grp(rn.choices(a,k=30)))
    B.append(100*(v[0]+v[2])/sum(v))
  B.sort();print('   손(멈춤+기술) 비중 90%',round(B[10]),round(B[189]))
  for n,P in(('상위',a),('하위',b)):
    c=K.Counter()
    for p in P:
      last=-99
      for z in p['casts']:
        if z[1]!='cast':continue
        if z[2]=='Serpent Sting':last=z[0]
    sg=[z[2] for p in P for z in p['casts'] if z[1]=='cast' and z[2] in SP];print('   ',n,'시전 비율',{s:round(100*sg.count(s)/len(sg)) for s in SP})
