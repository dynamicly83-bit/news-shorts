from p4 import *
print('@@@@@')
N5=('Holy Shield','Holy Strike','Judgement','Consecration','Swift Judgement')
for n,g in(('상',TT),('하',LL)):
    print(n,len(g),'5기술/분',round(md([sum(len(casts(x,k)) for k in N5)/x['sec']*60 for x in g]),1),'분당 전체 글쿨기술 공백', '신방 미리',sum(1 for x in g if state(x) and state(x)[0][2]!='applybuff'),'정의위주',sum(R(x) for x in g),'분노위주',sum(F(x) for x in g),'의분',sum('Righteous Fury' in x['buffs'] for x in g))
    al=[x for x in g];print('  신방 간격>12초 비율',round(st.mean(i>12 for x in g for i in iv(x,'Holy Shield'))*100),'신성화 몫',[round(md([sum((mana(c) or [0]*4)[3] or 0 for c in casts(x,'Consecration'))/sum((mana(c) or [0]*4)[3] or 0 for c in casts(x)) for x in g])*100)])
    print('  빠른심판 첫5초',sum(1 for x in g if casts(x,'Swift Judgement') and casts(x,'Swift Judgement')[0][0]<5),'천벌의망치',sum(len(casts(x,'Hammer of Wrath'))>0 for x in g),'보루',sum(len(casts(x,"Templar's Bulwark"))>0 for x in g))
    fh={True:[0,0],False:[0,0]}
    for x in g:
        I=onoff(x,'Holy Shield')
        for k in bh(x): h=inn(I,k[0]);fh[h][1]+=1;fh[h][0]+=k[6] in(1,2,15)
    print('  그대로 맞은 비율',{h:round(a/b*100) for h,(a,b) in fh.items()})
    for s in(5,10,15): print('  첫',s,'초 기술수',md([sum(c[0]<s and c[2] in N5 for c in casts(x)) for x in g]))
# 짝: 서약자만, 분노만
W=[x for x in S if F(x)];W.sort(key=th);q=len(W)//2
for n in N5: print('분노 서약자끼리',n,[round(st.mean(len(casts(x,n))/x['sec']*60 for x in g),2) for g in(W[q:],W[:q])])
print('위협',[round(st.mean(map(th,g))) for g in(W[q:],W[:q])],'피격/분',[round(st.mean(len(bh(x))/x['sec']*60 for x in g)) for g in(W[q:],W[:q])])
# 체력 낮을 때?
