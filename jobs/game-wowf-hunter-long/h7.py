from h3 import *
R={}
for n,P in G.items():
  il=[];wp=K.Counter();en=[];cr=[];exp=[];bf=K.Counter();st=K.defaultdict(list);ap=[]
  for p in P:
    il.append(p['ilvl']);g=[x for x in p['gear'] if x[0]];wp.update(x[0] for x in g if x[1]==17);en.append(sum(1 for x in g if x[2]))
    h=[z for z in p['dmg'] if z[1]=='Auto Shot' and z[2]>0];cr.append(100*sum(z[3]==2 for z in h)/len(h))
    for k,v in (p.get('stats') or {}).items():
      if isinstance(v,dict) and v.get('max') is not None:st[k].append(v['max'])
    a=[z[7] for z in p['casts'] if z[7]];ap.append(M(a) if a else None)
    for b in p['buffs']:bf[b]+=1
  R[n]=bf;nn=len(P)
  print('##',n,nn,'템렙',q(il,0,.25,.5,.75,1),'마부수',M(en),'평타치명',q(cr,.1,.25,.5,.75,.9),'AP',M([x for x in ap if x]))
  print('  무기',wp.most_common(8));print('  스탯',{k:(M(v),len(v)) for k,v in st.items()})
  own=[sum(z[2] for z in p['dmg'])/p['sec'] for p in P];print('  그룹안 상관 딜-템렙',round(S.correlation(il,own),2) if len(set(il))>1 else None,'딜-치명',round(S.correlation(cr,own),2))
  # 치명 표본오차: 한사람 평타 발수
  nh=M([sum(1 for z in p['dmg'] if z[1]=='Auto Shot') for p in P]);print('  한사람 평타수',nh,'치명 1표준편차',round(100*math.sqrt(.3*.7/nh),1))
d=sorted(((R['상위'][b]-R['하위'][b],b,R['상위'][b],R['하위'][b]) for b in set(R['상위'])|set(R['하위'])),key=lambda x:-abs(x[0]))[:26];print('버프차(30명중)',[(b,x,y) for _,b,x,y in d])
al=G['상위']+G['하위'];print('템렙 겹침: 하위 중 상위 중앙값 이상',sum(p['ilvl']>=M([x['ilvl'] for x in G['상위']]) for p in G['하위']),'상위 중 하위 중앙값 이하',sum(p['ilvl']<=M([x['ilvl'] for x in G['하위']]) for p in G['상위']))
# 템렙 맞춘 비교
pa=[];lo=list(G['하위'])
for p in G['상위']:
  c=[x for x in lo if abs(x['ilvl']-p['ilvl'])<=.7]
  if c:
    x=min(c,key=lambda x:abs(x['ilvl']-p['ilvl']));lo.remove(x);pa.append((p,x))
f=lambda p:sum(z[2] for z in p['dmg'])/p['sec'];print('템렙 짝',len(pa),'딜',round(A([f(a) for a,_ in pa])),round(A([f(b) for _,b in pa])))
if len(pa)>5:
  ph=shap(grp([b for _,b in pa]),grp([a for a,_ in pa]));print({k:(round(x),round(100*x/sum(ph))) for k,x in zip(KEY,ph)})
