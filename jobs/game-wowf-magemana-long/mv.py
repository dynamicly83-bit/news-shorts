import sys,math;sys.path.insert(0,'/tmp')
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
  exec(open('/tmp/dec.py').read())
KR=json.load(open(R+'magemath.json'))['kr'];ok=lambda p:p['sec']-[c[0] for c in p['casts'] if c[1]=='cast'][-1]<=12;bot=[p for p in KR if ok(p) and p['dps']<550]
for n,P in(('상위',top),('하위',low),('최하위',bot)):
  W=[(55,75),(85,105)]
  c=K.Counter();oth=K.Counter();tm=0;to=0;dist=[];gl=[];nx=K.Counter();pv=K.Counter();lost=[];dw=[];dn=[];bl=0;mvg=[]
  for p in P:
    L,T,act,g=one(p);inw=lambda t:any(a<=t<b for a,b in W)
    for e in L:
      (c if inw(e['end']) else oth)[e['n']]+=1
    tm+=sum(max(0,min(b,T)-a) for a,b in W);to+=T-sum(max(0,min(b,T)-a) for a,b in W)
    b=[x[0] for x in p['casts'] if x[1]=='cast' and x[2]=='Blink'];bl+=len(b);c['점멸']+=sum(inw(t) for t in b);oth['점멸']+=sum(not inw(t) for t in b)
    dm=[(z[0],z[2]) for z in p['dmg']];dw.append(sum(a for t,a in dm if inw(t))/max(1,sum(max(0,min(b,T)-a) for a,b in W)));dn.append(sum(a for t,a in dm if not inw(t))/(T-sum(max(0,min(b,T)-a) for a,b in W)))
    for i,(a,z) in enumerate(zip(L,L[1:])):
      if a['x'] is None or z['x'] is None:continue
      q=math.hypot(z['x']-a['x'],z['y']-a['y'])/100
      if q>=3:
        gp=max(0,z['t']-(a['t']+dur(a)));mvg.append((q,gp));nx[z['n']]+=1
  print('==',n,'창 딜',round(A(dw)),'평소',round(A(dn)),'창 분당',{k:round(v/tm*60,1) for k,v in c.most_common(8)},'\n 평소',{k:round(v/to*60,1) for k,v in oth.most_common(8)})
  print(' 이동건수/분',round(len(mvg)/(tm+to)*60,1),'거리m중앙',round(M([x[0] for x in mvg]),1),'이동당 공백 평균',round(A([x[1] for x in mvg]),2),'공백0.3초미만%',round(100*sum(x[1]<.3 for x in mvg)/len(mvg)),'이동 뒤 첫 주문',{k:round(100*v/sum(nx.values())) for k,v in nx.most_common(5)},'점멸/분',round(bl/(tm+to)*60,2))
