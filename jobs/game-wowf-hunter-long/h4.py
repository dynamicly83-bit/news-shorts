from h3 import *
for n,P in G.items():
  T=sum(p['sec'] for p in P);W=K.Counter();tot=0;early=ns=0;net=[];mx=[];wm=ws=0;blk=[]
  use=[];gc=0
  for p in P:
    C=[z for z in p['casts'] if z[1]=='cast' and z[2]!='Auto Shot'];_,R,cs,AU=autos(p)
    ar=[z[0] for z in C if z[2]=='Arcane Shot'];pos=sorted((z[0],z[5],z[6]) for z in p['casts'] if z[5] is not None)
    inst=[z[0] for z in C if z[2] in('Serpent Sting','Rapid Fire',"Hunter's Mark",'Summon Hawk','Multi-Shot')]
    for a,b in zip(ar,ar[1:]):
      r=a+4.5;w=b-r
      if w<=.05:continue
      tot+=w;ca=sum(max(0,min(f,b)-max(s,r)) for s,f,_ in cs);W['시전 중']+=ca
      gi=sum(max(0,min(t+1.5,b)-max(t,r)) for t in inst);W['다른 즉시기술 뒤']+=min(gi,w-ca);rest=max(0,w-ca-gi)
      m=[q for q in pos if r-1<=q[0]<=b+.01];mv=any(math.hypot(x[1]-y[1],x[2]-y[2])>=100 for x,y in zip(m,m[1:]))
      W['빈손·이동 중' if mv else '빈손·제자리']+=rest
    st=[z[0] for z in C if z[2]=='Serpent Sting'];ns+=len(st);early+=sum(b-a<13 for a,b in zip(st,st[1:]))
    m=[(z[0],z[4][0],z[4][1]) for z in p['casts'] if z[4]];sp=sum(z[4][2] or 0 for z in C if z[4]);mx.append(m[0][2]);net.append((sp/p['sec']*60,(m[0][1]-m[-1][1])/(m[-1][0]-m[0][0])*60))
    a=[z[0] for z in p['casts'] if z[1]=='cast' and z[2] in SP];
  print(n,'신비 대기 초/분',round(tot/T*60,2),{k:round(v/T*60,2) for k,v in W.items()},'쐐기 이른 재시전%',round(100*early/ns),'횟수/분',round(ns/T*60,2))
  print('  마나통',M(mx),'분당 소비',round(A([a for a,_ in net])),'순감소',round(A([b for _,b in net])))
  # 첫 30초/이후
  for lo,hi in((0,30),(30,300)):
    c=K.Counter(z[2] for p in P for z in p['casts'] if z[1]=='cast' and lo<=z[0]<hi and z[2] in SP);t=sum(max(0,min(p['sec'],hi)-lo) for p in P);print('  ',lo,hi,{s:round(c[s]/t*60,1) for s in SP})
  # 이동 중 누른 것
  c=K.Counter();mt=0
  for p in P:
    _,R,cs,AU=autos(p)
    for t,g,x,mv,_ in R:
      if mv>=6:
        mt+=g
        for z in p['casts']:
          if z[1]=='cast' and z[2] in SP and t<z[0]<=t+g:c[z[2]]+=1
  print('  6야드+ 이동 구간 분당',{s:round(v/mt*60,1) for s,v in c.items()})
  # 비치명 자동 위력 론울프/무기별
  w=K.defaultdict(list)
  for p in P:
    h=[z[2] for z in p['dmg'] if z[1]=='Auto Shot' and z[3]==1 and z[2]];w['론울프' if 'Lone Wolf' in p['buffs'] else '펫'].append(sum(z[2] for z in p['dmg'])/p['sec'])
  print('  ',{k:(len(v),round(A(v))) for k,v in w.items()})
  # 오프너
  o=K.Counter()
  for p in P:o[' > '.join([z[2] for z in p['casts'] if z[1]=='cast' and z[2] in SP+['Rapid Fire']][:5])]+=1
  print('  ',o.most_common(4));rf=[z[0] for p in P for z in p['casts'] if z[1]=='cast' and z[2]=='Rapid Fire'];pt=[z[0] for p in P for z in p['casts'] if z[1]=='cast' and z[2]=='Major Frenzy Potion'];print('   속사',q(rf,.25,.5,.75),'물약',q(pt,.25,.5,.75) if pt else 0)
  # 버프별 치명
  print('  민첩향상 인첸',sum(any(g[1]==17 and g[2] and 'Crit' in g[2] for g in p['gear']) for p in P),'급속사격 버프%',round(100*A([p['buffs'].get('Quick Shots',0) for p in P])),'평균 버프',{b:sum(b in p['buffs'] for p in P) for b in('Juju Might','Leader of the Pack','Elixir of the Mongoose','Greater Blessing of Kings')})
