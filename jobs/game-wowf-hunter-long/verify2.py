from h3 import *
CD={'Aimed Shot':6.0,'Arcane Shot':4.5,'Sniper Shot':15.0}
for n,P in G.items():
  for th in(14.5,15.1,16):
    pr=K.Counter()
    for p in P:
      S0=[];b=None
      for z in p['casts']:
        if z[2] in CD:
          if z[1]=='begincast':b=(z[0],z[2])
          else:S0.append((b[0] if b and b[1]==z[2] and z[0]-b[0]<4 else z[0],z[0],z[2]));b=None
        elif z[2]=='Serpent Sting' and z[1]=='cast':S0.append((z[0],z[0],z[2]))
      S0.sort();rd={k:0 for k in CD};st=-99
      for a,e,s in S0:
        if a>8:
          av=[k for k in CD if rd[k]<=a+.05]+(['Serpent Sting'] if a-st>=th else [])
          for o in av:
            if s in av and o!=s:pr[s,o]+=1
        if s in CD:rd[s]=e+CD[s]
        else:st=e
    print(n,'독 경과',th,{k.split()[0]:(pr['Serpent Sting',k],pr[k,'Serpent Sting']) for k in CD})
  # 독 남았을 때 선택
  for lo,hi in((1,4),(4,8),(8,14),(14,40)):
    v=[(max(0,x),m,g) for p in P for t,g,x,m,c in autos(p)[1] if lo<=m<hi]
    if v:print('  이동',lo,hi,'야드',len(v),'손실',round(A([x[0] for x in v]),2),'야드당',round(sum(x[0] for x in v)/sum(x[1] for x in v),3),'무손실%',round(100*sum(x[0]<.1 for x in v)/len(v)))
  rf=[next(z[0] for z in p['casts'] if z[1]=='cast' and z[2]=='Rapid Fire') for p in P];print('  속사 5초안',sum(x<5 for x in rf),'8초안',sum(x<8 for x in rf),'끝마나 20%초과',sum([z[4][0]/z[4][1] for z in p['casts'] if z[4]][-1]>.2 for p in P))
