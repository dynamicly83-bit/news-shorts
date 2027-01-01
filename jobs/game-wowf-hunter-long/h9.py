from h3 import *
CD={'Aimed Shot':6.0,'Arcane Shot':4.5,'Sniper Shot':15.0}
for n,P in G.items():
  ph=K.defaultdict(list);first=K.Counter();pairs=K.Counter();wait=K.defaultdict(list);non=[]
  for p in P:
    base,R,cs,AU=autos(p)
    ins=[z[0] for z in p['casts'] if z[1]=='cast' and z[2] in('Arcane Shot','Serpent Sting')]
    for t,g,x,mv,c in R:          # 제자리 구간만: 예정 시각 기준 시전 시작 시점별 밀림
      if mv>=1:continue
      due=t+g-x;s=[a-due for a,b,_ in cs if t<a<due+.05]
      i=[a-due for a in ins if t<a<due+.05]
      if s:
        k=max(s);ph['시전 시작 '+('직전0.5초' if k>-.5 else '0.5~1초전' if k>-1 else '1초+전')].append(x)
      elif i:
        k=max(i);ph['즉시기술 '+('직전0.5초' if k>-.5 else '그전')].append(x)
      else:ph['기술없음'].append(x)
    # 우선순위: 누르는 순간 준비된 기술 집합
    S0=[];b=None
    for z in p['casts']:
      if z[2] in CD:
        if z[1]=='begincast':b=(z[0],z[2])
        else:
          S0.append((b[0] if b and b[1]==z[2] and z[0]-b[0]<4 else z[0],z[0],z[2]));b=None
      elif z[2]=='Serpent Sting' and z[1]=='cast':S0.append((z[0],z[0],'Serpent Sting'))
    S0.sort();rd={k:0 for k in CD};sting=-99
    for a,e,s in S0:
      if a>8:
        av=[k for k in CD if rd[k]<=a+.05]+(['Serpent Sting'] if a-sting>=14.5 else [])
        if s in av:
          for o in av:
            if o!=s:pairs[s,o]+=1
      if s in CD:rd[s]=e+CD[s]
      else:sting=e
  print('##',n);[print('  ',k,len(v),'밀림 평균',round(A([max(0,x) for x in v]),2),'0.1초이상',f'{100*sum(x>=.1 for x in v)/len(v):.0f}%') for k,v in sorted(ph.items())]
  L=['Aimed Shot','Sniper Shot','Arcane Shot','Serpent Sting']
  for i,a in enumerate(L):
    for b in L[i+1:]:
      x,y=pairs[a,b],pairs[b,a];print('   둘다 준비:',a,x,'vs',b,y,f'{100*x/max(1,x+y):.0f}%')
