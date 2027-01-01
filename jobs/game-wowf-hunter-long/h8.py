from h3 import *
INS={'Arcane Shot','Serpent Sting'}
for n,P in G.items():
  T=sum(p['sec'] for p in P);r=K.defaultdict(list);d=K.defaultdict(list);iv_=[];busy=0
  for p in P:
    base,R,cs,AU=autos(p);C=[z for z in p['casts'] if z[1]=='cast' and z[2] in INS];iv_.append(M([g for _,g,x,_,_ in R if x<.1]))
    for t,g,x,mv,c in R:
      if mv<1:continue
      i=[z[0]-t for z in C if t-.1<z[0]<t+g];k='직후 0.7초 안 즉시기술' if i and min(i)<.7 else '나중에 즉시기술' if i else '즉시기술 없음'
      r[k].append(max(0,x));d[k].append(mv)
    # 글쿨/시전으로 차 있는 시간
    seg=sorted([(z[0],z[0]+1.5) for z in p['casts'] if z[1]=='cast' and z[2] in INS|{'Rapid Fire',"Hunter's Mark",'Multi-Shot'}]+[(a,max(b,a+1.5)) for a,b,_ in cs]);e=0
    for a,b in seg:
      if b>e:busy+=b-max(a,e);e=b
  N=sum(map(len,r.values()));print('##',n,'평타 간격',M(iv_),'글쿨·시전 중 비율',round(100*busy/T),'빈 시간 초/분',round(60*(1-busy/T),1),'이동',N)
  for k in r:print('  ',k,f'{100*len(r[k])/N:.0f}%','손실',round(A(r[k]),2),'무손실',f'{100*sum(x<.1 for x in r[k])/len(r[k]):.0f}%','거리 중앙',M(d[k]))
