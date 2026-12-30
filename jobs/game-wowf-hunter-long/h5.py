from h3 import *
for n,P in G.items():
  for f in('Flask of Natural Aggression','Distilled Wisdom'):
    a=[p for p in P if f in p['buffs']];print(n,f,len(a),'딜',round(A([p['dps'] for p in a])),'AP',M([M([z[7] for z in p['casts'] if z[7]]) for p in a]),'마나통',M([next(z[4][1] for z in p['casts'] if z[4]) for p in a]),'초',M([p['sec'] for p in a]),'남은 마나',M([[z[4][0] for z in p['casts'] if z[4]][-1] for p in a]),'최저',M([min(z[4][0] for z in p['casts'] if z[4]) for p in a]))
  T=sum(p['sec'] for p in P);use=lambda s:sum((p['gain'].get(s) or [0])[0] or 0 for p in P)/T*60
  L=[[z[4][0]/z[4][1]*100 for z in p['casts'] if z[4]][-1] for p in P];print(' 끝 마나% 분포',q(L,.1,.25,.5,.75,.9))
  pool=A([next(z[4][1] for z in p['casts'] if z[4]) for p in P]);net=A([([z[4][0] for z in p['casts'] if z[4]][0]-[z[4][0] for z in p['casts'] if z[4]][-1])/p['sec']*60 for p in P]);c=use('Dark Rune')+use('Demonic Rune')+use('Restore Mana');print(' 통',round(pool),'순감소',round(net),'도핑',round(c),'한계(도핑없이)초',round(pool/(net+c)*60),'같은 도핑 계속',round(pool/net*60))
  sm=[max(0,x) for p in P for t,g,x,mv,c in autos(p)[1] if 1<=mv<9];print(' 1~9야드 이동 손실',round(A(sm),2),'무손실%',round(100*sum(x<.1 for x in sm)/len(sm)),len(sm))
