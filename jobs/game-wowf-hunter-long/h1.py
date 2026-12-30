import json,statistics as S,collections as K,math
d=json.load(open('/home/claude/news-shorts/jobs/game-wowf-rotation-long/hunter.json'));M=lambda v:round(S.median(v),2) if v else None;A=lambda v:sum(v)/len(v) if v else 0
G={'상위':[p for p in d['top'] if p['size']==20],'하위':[p for p in d['low'] if p['size']==20]}
def q(v,*ps):
    v=sorted(v)
    if not v:return None
    return [round(v[min(len(v)-1,int(len(v)*p))],2) for p in ps]
def iv(p,name):   # 버프 구간
    o=[];s=None
    for t,n,ty,_ in p['buf']:
        if n!=name: continue
        if ty=='applybuff': s=t
        elif ty=='removebuff': o.append((s if s is not None else 0,t));s=None
    if s is not None:o.append((s,p['sec']))
    return o
on=lambda I,t:any(a<=t<b for a,b in I)
if __name__=='__main__':
  for k,P in G.items():
    print('##',k,len(P))
    # 재사용 간격
    for s in('Arcane Shot','Aimed Shot','Sniper Shot','Serpent Sting','Rapid Fire'):
      g=[b-a for p in P for L in[[z[0] for z in p['casts'] if z[2]==s and z[1]=='cast']] for a,b in zip(L,L[1:])]; print(s,'간격',q(g,.02,.1,.25,.5,.75,.9),len(g))
      ct=[]
      for p in P:
        b=None
        for z in p['casts']:
          if z[2]==s:
            if z[1]=='begincast':b=z[0]
            elif b is not None:ct.append(z[0]-b);b=None
      if ct:print('   시전',q(ct,.05,.25,.5,.75,.95))
    sp=[];
    for p in P[:]:
      Q=iv(p,'Quick Shots')+iv(p,'Rapid Fire')
      L=[z[0] for z in p['casts'] if z[2]=='Auto Shot' and z[1]=='cast'];g=[b-a for a,b in zip(L,L[1:])]
      base=[b-a for a,b in zip(L,L[1:]) if not on(Q,a) and not on(Q,b)]
      sp.append(q(base,.1,.2,.4,.6)if len(base)>5 else None)
    print('평상시 자동사격 간격(하위10,20,40,60%)',sp)
    w=K.Counter(next((g[0] for g in p['gear'] if g[1]==17),None) for p in P);print(w.most_common(12))
    w=[]
    for p in P:
      b=None
      for z in p['casts']:
        if z[2]=='Auto Shot':
          if z[1]=='begincast':b=z[0]
          elif b is not None:w.append(z[0]-b);b=None
    print('자동 준비동작',q(w,.05,.5,.95))
