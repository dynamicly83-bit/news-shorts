from h1 import *
def autos(p):
  C=p['casts'];QS=iv(p,'Quick Shots');RF=iv(p,'Rapid Fire');hz=[iv(p,n) for n in("Major Frenzy Potion","Elune's Light","Berserking","Blood Fury")]
  AU=[(z[0],z[5],z[6]) for z in C if z[2]=='Auto Shot' and z[1]=='cast']
  bz=lambda t:(1.3 if on(QS,t) else 1)*(1.4 if on(RF,t) else 1)*(1.3 if on(hz[2],t) else 1)
  g=sorted((b[0]-a[0])*bz(a[0]) for a,b in zip(AU,AU[1:]));base=g[int(len(g)*.12)]
  casts=[];b=None
  for z in C:
    if z[2] in('Aimed Shot','Sniper Shot','Multi-Shot') :
      if z[1]=='begincast':b=(z[0],z[2])
      elif b and b[1]==z[2]:casts.append((b[0],z[0],z[2]));b=None
  R=[]
  for a,b in zip(AU,AU[1:]):
    e=base/bz(a[0]);x=b[0]-a[0]-e;due=a[0]+e
    mv=math.hypot(b[1]-a[1],b[2]-a[2])/100 if None not in(a[1],b[1],a[2],b[2]) else 0
    cs=any(s<due+.02 and f>due-.5 for s,f,_ in casts);R.append((a[0],b[0]-a[0],x,mv,cs))
  return base,R,casts,AU
if __name__=='__main__':
  for k,P in G.items():
    T=sum(p['sec'] for p in P);tot=K.Counter();n=K.Counter();bs=[];inside=0;na=0;sm=[]
    for p in P:
      base,R,cs,AU=autos(p);bs.append(base);l=0
      for t,g,x,mv,c in R:
        if x<.1:n['제때']+=1;tot['제때']+=x;continue
        key=('이동' if mv>=1 else '제자리')+('+시전' if c else '');tot[key]+=x;n[key]+=1;l+=x
      sm.append(100*l/p['sec']);inside+=sum(any(s+.05<a[0]<f-.05 for s,f,_ in cs) for a in AU);na+=len(AU)
    print(k,'기본속도',round(A(bs),2),'시전중 자동',inside,na,'지연 %전투',M(sm),q(sm,.1,.25,.75,.9))
    print('  분당 초',{a:round(v/T*60,2) for a,v in tot.items()},'분당 횟수',{a:round(v/T*60,2) for a,v in n.items()})
    mvs=[]
  p=G['상위'][5]
  for z in p['casts'][:45]:print(z[0],z[1][:5],z[2],z[4],z[5],z[6])
