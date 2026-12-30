import sys;sys.path.insert(0,'/tmp')
from b import *
import random
# 2) 모의 전투
PAR=dict(
 top=dict(AB=[931,978,1012,1076,1090],WR=[2590,2650,2720,2930,3180],PY=[1800,1830,1880,2000,2060],FB=[1060,1090,1110,1180,1270],AM=[2920,2980,3080,3310,3400],S0=7993,mx=8079,nat=2745/60,jow=21.5,oth=(2387-1445)/60,idle=.11,crfb=.35),
 kr=dict(AB=[798,848,900,930,960],WR=[2130,2230,2380,2440,2490],PY=[1500,1550,1700,1800,1850],FB=[930,970,1000,1040,1050],AM=[2430,2500,2700,2850,2850],S0=7369,mx=7369,nat=2183/60,jow=21,oth=(1450-956)/60,idle=.36,crfb=.27))
def sim(q,T,cap,rnd,idle=None,cons=('gem','pot'),evo=True,fill='fb1',late=None,wmin=2):
  P=PAR[q];idle=P['idle'] if idle is None else idle
  t=0;m=P['S0'];d=0;st=0;w0=-99;fb=wr=0;hu=0;hut=0;mb=False;cc=False;ap=(8,23);gem=pot=0;ev=False;dry=None;spent=0;pom=9;cnt=K.Counter()
  while t<T:
    if t-w0>=18:st=0
    if 'gem' in cons and t>=gem and P['mx']-m>1500:m+=1100;gem=t+120
    if 'pot' in cons and t>=pot and P['mx']-m>2000:m+=1700;pot=t+120
    c=cap if late is None or t<late[0] else late[1]
    k=1.3 if ap[0]<=t<ap[1] or ap[0]+180<=t<ap[1]+180 else 1
    if evo and not ev and m<700 and T-t>20:
      ev=True;t+=8;m=min(P['mx'],m+P['nat']*2*16*8*.5+0);cnt['ev']+=1;continue
    act=None
    cand=[]
    if hu>=3:cand.append(('PY',440,1.5))
    if t>=fb:cand.append(('FB',340,1.5))
    if mb:cand.append(('AM',0,2.5))
    if t>=wr and st>=min(c,wmin):cand.append(('WR',395,3.3))
    if st<c or (cc and st==4):cand.append(('AB',182*(st+1),1.5))
    if t>=wr:cand.append(('WR',395,3.3))
    cand.append(('F1',30,1.5) if fill=='fb1' else ('SC',150,1.5))
    for n,co,ct in cand:
      co=0 if cc and n not in('AM',) else co*k
      if m>=co:act=(n,co,ct);break
      elif dry is None:dry=t
    if act is None:t+=.5;m+=(P['nat']+P['oth'])*.5;continue
    n,co,ct=act;cnt[n]+=1
    if t>pom and n=='WR' and pom<999:ct=1.5;pom=t+180
    if cc and n!='AM':cc=False
    m-=co;spent+=co;hits=5 if n=='AM' else 1
    x={'F1':430 if q=='top' else 380,'SC':620}.get(n) or P[n][st if n!='AB' else min(4,st)]
    d+=x*k*1.045+(212 if n=='PY' else 0)
    if n=='AB':
      if st==0:w0=t+ct
      st=min(4,st+1);mb=mb or rnd.random()<.44
    if n in('WR','F1'):mb=mb or rnd.random()<.2
    if n=='WR':wr=t+max(6,ct)
    if n=='FB':fb=t+6;hu=min(3,hu+1+(rnd.random()<P['crfb']))
    if n=='SC' and rnd.random()<.3:hu=min(3,hu+1)
    if n=='PY':hu=0
    if n=='AM':mb=False
    if rnd.random()<.12:cc=True
    dt=ct
    if idle:
      if rnd.random()<.12:dt+=rnd.expovariate(1)*ct_avg*idle/(1-idle)/.12
    t+=dt;m=min(P['mx'],m+(P['nat']+P['oth'])*dt+P['jow']*hits)
  return d/T,m,dry,spent/T*60,cnt
ct_avg=1.85
def run(q,T,cap,n=400,**k):
  r=random.Random(7);X=[sim(q,T,cap,r,**k) for _ in range(n)];dr=[x[2] for x in X if x[2] is not None]
  return round(A([x[0] for x in X])),round(A([x[1] for x in X])),(round(M(dr)) if len(dr)>n/2 else None),round(A([x[3] for x in X])),{a:round(sum(x[4][a] for x in X)/n/T*60,1) for a in('AB','FB','PY','WR','AM','F1','ev')}
if __name__=='__main__':
  N=1500
  print('검증 top130',run('top',130,4,N,evo=False),'\n 3',run('top',130,3,N,evo=False));print('검증 kr198',run('kr',198,3,N,evo=False),run('kr',198,4,N,evo=False))
  for w in(2,3,4):print('격노 최소중첩',w,[run('top',130,4,N,wmin=w,evo=False)[:4]])
  for q in('top','kr'):
    for idle in(0,PAR[q]['idle']):
      print('##',q,'이동',idle,'물약·루비·환기')
      for T in(90,130,156,180,210,240,300):
        print(T,{c:run(q,T,c,N,idle=idle)[:4] for c in(2,3,4,9)},'3→막판40초 4',run(q,T,3,N,idle=idle,late=(T-40,4))[:2])
  print('마르는 시각(환기 없음)');
  for q in('top','kr'):
    for idle in(0,PAR[q]['idle']):
      for cn in((),('gem',),('gem','pot')):print(q,idle,cn,{c:run(q,400,c,600,idle=idle,cons=cn,evo=False)[2] for c in(3,4,9)})
