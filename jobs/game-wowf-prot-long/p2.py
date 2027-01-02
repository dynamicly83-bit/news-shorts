from p1 import *
import math
A=[x for x in T+L if len(bh(x))/x['sec']*60>=30]; A.sort(key=lambda x:-x['dps'])
TT=[x for x in T if len(bh(x))/x['sec']*60>=30];LL=[x for x in L if len(bh(x))/x['sec']*60>=30]
G=(TT,LL);print('실제 탱',len(TT),len(LL))
for k in('dps','sec','ilvl','size'): row(k,lambda x:x[k] or 0,G)
def near(ts,t,lo,hi): return any(t+lo<=u<=t+hi for u in ts)
def seq(x,n=10):
    o=[c for c in x['casts'] if c[1]=='cast' and c[0]<14];return ' > '.join(f"{c[2][:14]}{c[0]:.1f}" for c in o[:n])
print('--오프너');
for x in TT[:10]+LL[:8]: print(round(x['dps']),seq(x))
print('--전투 시작 순서(첫 사용 시각 중앙)')
for n in('Holy Shield','Judgement','Holy Strike','Consecration','Swift Judgement'):
    row(n,lambda x:(casts(x,n) or [[99]])[0][0],G)
print('시작 때 켜진 문장/축복: 첫 피해 기준')
def iv(x,n):
    ts=[c[0] for c in casts(x,n)];return [b-a for a,b in zip(ts,ts[1:])]
print('--간격')
for n in('Holy Shield','Judgement','Holy Strike','Consecration','Swift Judgement'):
    for g in G:
        v=[i for x in g for i in iv(x,n)];q=sorted(v);print(n,len(v),'최소',round(q[len(q)//50],1),'25%',round(q[len(q)//4],1),'중앙',round(md(v),1),'75%',round(q[3*len(q)//4],1))
# 신성한 방패 1회당 막기, 일격
print('--신방 1회당')
def hs(x):
    r=[]
    for c in casts(x,'Holy Shield'):
        t=c[0];k=[z for z in x['dmg'] if z[1]=='Holy Shield' and t<=z[0]<=t+10.2];s=[z for z in casts(x,'Holy Strike') if t<=z[0]<=t+10];r.append((len(k),len(s)))
    return r
for g in G:
    r=[v for x in g for v in hs(x)];print('신성피해 횟수',round(st.mean(a for a,b in r),2),'일격 수',C.Counter(b for a,b in r))
# 받은 피해: 막기율 방패 켠 동안/아닌 동안
print('--막기율'); 
bufs=A[0]['buf'];print(str(bufs)[:600])
