import heapq
from math import dist
from meas import K
def graph(chains):
    G={}
    for ch in chains:
        for a,b in zip(ch,ch[1:]):
            w=dist(a,b)*K;G.setdefault(a,{})[b]=w;G.setdefault(b,{})[a]=w
    return G
def sp(G,s,t):
    q=[(0,s,None)];pr={}
    while q:
        d,n,p=heapq.heappop(q)
        if n in pr: continue
        pr[n]=p
        if n==t:
            path=[n]
            while pr[path[-1]]: path.append(pr[path[-1]])
            return d,path[::-1]
        for m,w in G[n].items():
            if m not in pr: heapq.heappush(q,(d+w,m,n))
r=lambda p:(round(p[0],2),round(p[1],2))
ab=lambda x,y:r(((2133.33333-y)/K-560,(2133.33333-x)/K-560))
di=lambda x,y:r(((3200-y)/K-700,(1066.66667-x)/K-640))
AB=dict(ST=ab(1166.785,1200.132),BS=ab(977.0156,1046.616),FA=ab(806.1821,874.2723),LM=ab(856.1419,1148.902),GM=ab(1146.923,848.1782),
 gST=ab(1201.87,1163.13),gBS=ab(1016.59,955.185),gFA=ab(834.726,784.979),gLM=ab(772.756,1213.11),gGM=ab(1211.52,781.557),gA=ab(1354.7,1270.27),gH=ab(713.71,638.364),GA=ab(1284.597,1281.167),GH=ab(708.09,708.448))
r1,J4,J5,J2,J3,J6,J7=(310,298),(412,344),(527,380),(342,530),(540,665),(710,572),(757,758)
g=AB
GAB=graph([[g['gA'],(262,205),g['GA'],r1,(355,315),(390,338),J4,(470,362),(500,369),J5,(527,430),(522,460),(515,497),(497,512),(490,530),g['BS']],
[r1,(312,330),(311,372),(311,428),(320,460),(338,490),J2,(318,545),(308,565),(310,590),(325,610),(335,640),(345,660),(372,680),(390,700),(405,725),(440,731),(480,734),(510,732),(530,705),J3],
[J2,(360,560),(395,600),(430,630),(465,650),(500,668),J3],
[J5,(560,390),(590,415),(625,455),(645,480),(660,520),(685,555),J6],
[J4,(440,330),(480,320),(520,318),(560,330),(600,360),(640,395),(655,415),(690,445),(698,470),(698,510),(705,545),J6],
[J6,(735,600),(741,625),(741,655),(757,690),(760,720),J7,g['GH'],g['gH']],
[J7,(720,756),(690,752),(650,735),(600,705),(565,683),J3,(535,640),(530,620),(526,590),(505,568),(495,555),g['BS']],
[g['GM'],(668,390),(655,415)],[(668,390),(640,395)],[g['GM'],(700,372),g['gGM']],
[g['ST'],(385,352),J4],[g['ST'],(312,372)],[g['ST'],g['gST'],J4],[g['gST'],(355,315)],
[g['FA'],(600,705)],[g['FA'],(650,735)],[g['FA'],g['gFA'],(757,690)],
[g['LM'],(372,680)],[g['LM'],(335,640)],[g['LM'],g['gLM']],
[g['gBS'],(530,502),(515,497)],[g['gBS'],(562,550),(526,590)]])
DI=dict(CO=di(-109.47,2128.69),TO=di(-111.77,1746.61),CA=di(-353.79,2119.96),RU=di(-349.66,1739.70),FL=di(-224.74,1935.58),
 gCO=di(-16.509,2045.49),gTO=di(-12.466,1785.07),gCA=di(-456.285,2076.62),gRU=di(-456.48,1819.62),gA=di(144.106,1952.8),gH=di(-606.217,1896.32))
if __name__=='__main__':
    w=lambda a,b:round(sp(GAB,AB[a],AB[b])[0]);s=lambda a,b:round(dist(AB[a],AB[b])*K)
    print({k:tuple(map(round,v)) for k,v in AB.items()});print({k:tuple(map(round,v)) for k,v in DI.items()})
    print('AB 깃발끼리');[print(a,b,w(a,b),'직선',s(a,b)) for a,b in('ST BS','FA BS','ST LM','FA LM','ST GM','FA GM','BS LM','BS GM','ST FA') for a,b in [(a,b)]] if 0 else None
    for p in 'ST-BS FA-BS ST-LM FA-LM ST-GM FA-GM BS-LM BS-GM ST-FA GA-ST GH-FA GA-BS GH-BS GA-LM GH-LM GA-GM GH-GM gST-ST gFA-FA gST-BS gFA-BS gST-LM gFA-LM gST-GM gFA-GM gA-BS gH-BS gA-ST gH-FA gBS-BS gBS-ST gBS-FA gBS-LM gBS-GM gLM-BS gGM-BS gLM-LM gGM-GM'.split():
        a,b=p.split('-');print(f'{p:8s} 길 {w(a,b):4d} 직선 {s(a,b):4d}')
    print('DI 직선')
    for p in 'CO-FL TO-FL CA-FL RU-FL CO-CA TO-RU CO-TO CA-RU gCO-CO gTO-TO gCA-CA gRU-RU gCO-FL gTO-FL gCA-FL gRU-FL gA-FL gH-FL gA-CO gA-TO gH-CA gH-RU gCO-CA gCA-CO gTO-RU gRU-TO'.split():
        a,b=p.split('-');print(p,round(dist(DI[a],DI[b])*K))
