from h3 import *
for n,P in G.items():
  f=K.Counter();rf=[];nrf=K.Counter();hm=0;th=K.Counter();pre=K.Counter();after=K.Counter();seq=K.Counter()
  for p in P:
    C=[z for z in p['casts'] if z[2] in SP+['Multi-Shot'] and (z[1]=='cast')]
    b=[z for z in p['casts'] if z[1]=='begincast' and z[2] in('Sniper Shot','Aimed Shot')]
    f[C[0][2]]+=1;seq[' > '.join(z[2].split()[0] for z in C[:4])]+=1
    r=[z[0] for z in p['casts'] if z[1]=='cast' and z[2]=='Rapid Fire'];nrf[len(r)]+=1
    if r:rf.append(r[0]);nx=[z[2] for z in C if z[0]>=r[0]][:1];after.update(nx)
    hm+=any(z[2]=="Hunter's Mark" for z in p['casts'])
    for k in('Aspect of the Hawk','Trueshot Aura','Rapid Fire'):pre[k]+=k in p['buffs']
  print('##',n,'첫 기술',f.most_common(4),'속사 첫 사용',q(rf,.1,.25,.5,.75,.9),'횟수',dict(nrf),'속사 다음',after.most_common(4),'전투중 징표',hm,dict(pre));print('  ',seq.most_common(4))
