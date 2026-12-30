"""목소리 길이로 만든 시간표 (2D 시험판과 같은 대사)"""
import numpy as np, wave, os, math
from PIL import Image, ImageDraw, ImageFont
HERE=os.path.dirname(os.path.abspath(__file__)); J=os.path.join(HERE,'..','..','hero-01-test')
W,H,FPS,SR=1920,1080,30,48000
# ───────── 목소리와 시간표
def voice(i):
    w=wave.open(f'{J}/voice/voice_{i:02d}.wav'); a=np.frombuffer(w.readframes(-1),'<i2').astype(np.float32)/32768
    n=int(SR*.01); e=np.sqrt((a[:len(a)//n*n].reshape(-1,n)**2).mean(1)); on=e>.010; k=np.where(on)[0]
    keep=[];run=0;lim=22 if i not in(9,) else 16
    for j in range(max(0,k[0]-3),min(len(on),k[-1]+8)):
        run=0 if on[j] else run+1
        if run<=lim: keep.append(j)
    seg=[a[j*n:(j+1)*n] for j in keep]; o=[seg[0]]
    for p,(x,y) in enumerate(zip(keep,keep[1:])):
        s=seg[p+1].copy()
        if y!=x+1: s[:240]*=np.linspace(0,1,240)
        o.append(s)
    v=np.concatenate(o); r=np.sqrt((v[np.abs(v)>.01]**2).mean()); return np.clip(v*(.13/r),-.97,.97)
V={i:voice(i) for i in range(1,20)}
TXT={1:'나 초능력 생겼다!',2:'그것도 우리 학교에서 딱 다섯 명만!',3:'320! 다음 학생.',4:'510! 좋아요, 다음.',5:'비켜 봐. 이런 건 내가 보여 줄게.',
6:'이, 2,400?! 현역 히어로급이에요!',7:'봤냐? 나 이제 히어로야.',8:'드디어 내 차례.',9:'제발, 제발, 제발!',10:'능력 반응, 있습니다!',11:'있대! 나 능력 있대!',
12:'출력은...',13:'...0이네요.',14:'...네?',15:'푸하하하! 0? 그럼 그냥 없는 거잖아!',16:'잠깐만요! 하아압!',17:'힘내라, 0!',18:'그땐 아무도 몰랐어. 기계가 고장 난 게 아니라,',19:'재는 방향이 틀렸다는 걸.'}
WHO={1:'P',2:'P',8:'N',9:'P',11:'P',14:'P',16:'P',18:'N',19:'N',5:'T',7:'T',15:'T',17:'T'}
# (장면, 대사, 앞 여유, 뒤 여유)
PLAN=[('hook',1,.12,.22),('line',2,.05,.2),('girl',3,.55,.12),('boy',4,.5,.12),('smug1',5,.08,.12),('taeo',6,.95,.15),('smug2',7,.08,.25),
('hope',8,.15,.2),('touch',9,.15,.35),('ok',10,.35,.12),('joy',11,.05,.15),('exam',12,.12,.1),('zero',13,1.25,.35),('blank',14,.45,.75),
('laugh',15,.05,.1),('pose',16,.1,1.35),('slap',17,.1,.45),('arm',18,.25,.12),('arm2',19,.05,.9),('title',0,1.9,0)]
S=[];t=0
for n,l,a,b in PLAN:
    d=a+(len(V[l])/SR if l else 0)+b; d=round(d*FPS)/FPS; S.append(dict(n=n,l=l,a=a,t0=t,d=d)); t+=d
TOTAL=t; NF=round(TOTAL*FPS); T0={s['n']:s['t0'] for s in S}
env=np.zeros(NF+2)
for s in S:
    if s['l']:
        v=V[s['l']]; f0=round((s['t0']+s['a'])*FPS)
        for k in range(int(len(v)/SR*FPS)+1):
            q=v[int(k*SR/FPS):int((k+1)*SR/FPS)]
            if len(q) and f0+k<len(env): env[f0+k]=min(1,np.sqrt((q**2).mean())/.16)
def st(n): return next(s for s in S if s['n']==n)
