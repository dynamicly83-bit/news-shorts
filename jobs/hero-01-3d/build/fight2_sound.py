"""전투 핵심 3.7초 소리(음악 없음). 사용: python3 fight2_sound.py 출력.wav"""
import sys,subprocess,numpy as np
from scipy.signal import butter,sosfilt
SR=48000; D=112/30; N=int(D*SR); rng=np.random.RandomState(9); H1,H2,H3=15/30,38/30,47/30
def bp(x,lo,hi,o=4): return sosfilt(butter(o,[lo/(SR/2),min(.999,hi/(SR/2))],'band',output='sos'),x)
def lp(x,f,o=4): return sosfilt(butter(o,f/(SR/2),'low',output='sos'),x)
def hp(x,f,o=4): return sosfilt(butter(o,f/(SR/2),'high',output='sos'),x)
def T(d): return np.arange(int(d*SR))/SR
def nz(t): return rng.randn(len(t))
mix=np.zeros((N,2))
def put(a,t,g=1,pan=0):
    i=int(t*SR)
    if i<0: a=a[-i:]; i=0
    a=a[:max(0,N-i)]; mix[i:i+len(a),0]+=a*g*(1-max(0,pan)); mix[i:i+len(a),1]+=a*g*(1+min(0,pan))
def hitsnd(d=1.2,mid=3.4,hi_=2.6,sub=1.3,dec=1.0):
    t=T(d); ph=2*np.pi*np.cumsum(38+95*np.exp(-t*16))/SR; return np.tanh((np.sin(ph)*np.exp(-t*5*dec)*sub+lp(nz(t),600)*np.exp(-t*8*dec)*2.6+bp(nz(t),500,2200)*np.exp(-t*9*dec)*mid+bp(nz(t),2200,7000)*np.exp(-t*12*dec)*hi_+hp(nz(t),7000)*np.exp(-t*20*dec)*hi_*.45+lp(nz(t),200)*np.exp(-t*5*dec))*1.3)
def whoosh(d,f0,f1,sh=1.6):
    t=T(d); k=t/d; w=nz(t); f=f0*(f1/f0)**k; return sum(bp(w,c,c*1.5)*np.exp(-((np.log(f/c))/.45)**2) for c in (250,400,650,1050,1700,2700,4300,6500))*np.sin(np.pi*k**sh)**1.5
def blink(): t=T(.09); return (hp(nz(t),3000)*np.exp(-t*45)+np.sin(2*np.pi*(2400*np.exp(-t*30)+500)*t)*np.exp(-t*50)*.6)   # 사라지는 순간의 "팟"
t=T(D); au=(bp(nz(t),700,1700)+bp(nz(t),1700,4200)*.45+lp(nz(t),160)*.5)*(1+.3*lp(nz(t),9)*5); env=np.interp(t,[0,.30,.36,.40,.93,1.13,H3,D],[.5,1.0,.1,.6,.6,.3,.25,.5]); put(au*env,0,.065)
d=.33; tt=T(d); put((lp(nz(tt),150)*3+bp(nz(tt),150,420)*1.5)*(tt/d)**1.5,0,.16)            # 웅크리며 모으는 땅울림
put(blink(),10/30,.55,-.3); put(whoosh(.16,900,5200,.8),10/30,.50,-.1)                       # 사라져 달려듦
put(hitsnd(1.0,3.6,2.8,1.5),H1,.95,.1)                                                         # 한 방
put(whoosh(.55,2600,500,.6),H1+.14,.42,.3)                                                    # 날아가는 소리
put(blink(),28/30,.45,-.1); put(whoosh(.14,900,5200,.8),28/30,.36,0); put(blink(),34/30,.45,.2)
put(whoosh(.13,500,3000),H2-.12,.5,.2); put(hitsnd(1.0,3.4,3.0,1.6),H2,1.0,.2)                 # 내리찍기
put(whoosh(.14,5200,700,.5),H2+.16,.55,.25)                                                   # 떨어지는 소리
tt=T(2.0); boom=np.tanh((np.sin(2*np.pi*np.cumsum(30+70*np.exp(-tt*9))/SR)*np.exp(-tt*2.6)*2.2+lp(nz(tt),300)*np.exp(-tt*3.2)*3.4+bp(nz(tt),300,1800)*np.exp(-tt*5)*3.0+bp(nz(tt),1800,7000)*np.exp(-tt*8)*2.0+hp(nz(tt),7000)*np.exp(-tt*16))*1.2); put(boom,H3,1.15,.15)   # 땅에 박힘
for i in range(16): tq=rng.uniform(.25,1.5); c=T(.05); put(bp(nz(c),1500,6000)*np.exp(-c*70),H3+tq,rng.uniform(.10,.22),rng.uniform(-.5,.5))      # 돌 떨어지는 소리
tt=T(1.6); put(bp(nz(tt),200,1400)*np.exp(-tt*2.2)*np.minimum(1,tt/.15),H3+.15,.16)                                                               # 먼지 가라앉는 소리
out=np.tanh(mix*1.0); out[-int(.3*SR):]*=np.linspace(1,0,int(.3*SR))[:,None]
subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-15:TP=-2:LRA=11,alimiter=limit=0.75:level=false,aresample=48000',sys.argv[1]],input=out.astype(np.float32).tobytes())
print('0.2초마다 크기(dB):',[int(20*np.log10(np.sqrt((out[i:i+9600]**2).mean())+1e-6)) for i in range(0,N-9600+1,9600)])
