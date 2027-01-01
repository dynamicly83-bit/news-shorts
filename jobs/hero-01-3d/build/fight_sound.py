"""전투 장면 소리(음악 없음): 휘두르는 바람 소리 → 타격 → 기운이 타는 소리. 해설 10~12번. 사용: python3 fight_sound.py 출력.wav 길이(초)"""
import sys,os,subprocess,numpy as np
from scipy.signal import butter,sosfilt
SR=48000; D=float(sys.argv[2]); N=int(D*SR); rng=np.random.RandomState(5); RT=os.path.dirname(os.path.abspath(__file__))+'/../../..'
HT=[1.3,2.52,3.69,4.4,4.96,5.93,7.35]; KIND=['block','kick','hit','hit','hit','skid','launch']; HF=[]; t=0.0; hi=0; hold=0
for F in range(int(D*30)+5):
    if hold>0: hold-=1; continue
    if hi<len(HT) and t+1/30>HT[hi]: hold=2; HF.append(F/30); hi+=1
    t+=1/30
def bp(x,lo,hi_,o=4): return sosfilt(butter(o,[lo/(SR/2),min(.999,hi_/(SR/2))],'band',output='sos'),x)
def lp(x,f,o=4): return sosfilt(butter(o,f/(SR/2),'low',output='sos'),x)
def hp(x,f,o=4): return sosfilt(butter(o,f/(SR/2),'high',output='sos'),x)
def T(d): return np.arange(int(d*SR))/SR
def nz(t): return rng.randn(len(t))
sfx=np.zeros((N,2)); vo=np.zeros(N)
def put(a,t,g=1,pan=0):
    i=int(t*SR)
    if i<0: a=a[-i:]; i=0
    a=a[:max(0,N-i)]; sfx[i:i+len(a),0]+=a*g*(1-max(0,pan)); sfx[i:i+len(a),1]+=a*g*(1+min(0,pan))
def load(p,af=None): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p]+(['-af',af] if af else [])+['-f','f32le','-ar',str(SR),'-ac','1','-'],capture_output=True).stdout,np.float32).astype(float)
def hitsnd(d=1.2,mid=3.4,hi_=2.6,sub=1.3,dec=1.0):
    t=T(d); ph=2*np.pi*np.cumsum(38+95*np.exp(-t*16))/SR; return np.tanh((np.sin(ph)*np.exp(-t*5*dec)*sub+lp(nz(t),600)*np.exp(-t*8*dec)*2.6+bp(nz(t),500,2200)*np.exp(-t*9*dec)*mid+bp(nz(t),2200,7000)*np.exp(-t*12*dec)*hi_+hp(nz(t),7000)*np.exp(-t*20*dec)*hi_*.45+lp(nz(t),200)*np.exp(-t*5*dec))*1.3)
def whoosh(d,f0,f1):
    t=T(d); k=t/d; w=nz(t); f=f0*(f1/f0)**k; return sum(bp(w,c,c*1.5)*np.exp(-((np.log(f/c))/.45)**2) for c in (250,400,650,1050,1700,2700,4300))*np.sin(np.pi*k**1.6)**1.5
# 기운이 타는 소리: 1kHz 언저리의 고른 바람 소리(각성 장면과 같은 결), 낮게 깔림
t=T(D); au=(bp(nz(t),700,1700)*1.0+bp(nz(t),1700,4200)*.45+lp(nz(t),160)*.5)*(1+.3*lp(nz(t),9)*5); put(au,0,.060)
for i,(h,k) in enumerate(zip(HF,KIND)):
    pan=(-.25 if k in('kick','skid') else .25)
    sw={'block':(.34,300,2600),'kick':(.40,260,3200),'hit':(.16,700,3000),'skid':(.36,260,3000),'launch':(.42,220,3600)}[k]; put(whoosh(*sw[:1],sw[1],sw[2]),h-sw[0]+.02,.5 if k!='hit' else .32,pan)
    if k=='block': put(hitsnd(.9,2.6,1.6,1.0,1.5),h,.62,pan); put(bp(nz(T(.12)),1500,5200)*np.exp(-T(.12)*40),h,.5,pan)
    elif k=='hit': put(hitsnd(.5,3.6,2.8,.7,2.2),h,.50+.08*(i-2),pan)
    elif k=='kick': put(hitsnd(1.1,3.4,2.4,1.4),h,.80,pan)
    elif k=='skid': put(hitsnd(1.2,3.4,2.4,1.5),h,.84,pan); d=.75; tt=T(d); put((bp(nz(tt),1200,4200)*1.0+bp(nz(tt),300,900)*.8)*(1+.6*np.sign(np.sin(2*np.pi*34*tt)))*np.exp(-tt*4.2)*np.minimum(1,tt/.03),h+.10,.26,-pan)   # 발이 끌리는 소리
    else: put(hitsnd(1.8,3.6,2.8,1.7,.8),h,1.0,pan); put(whoosh(1.0,500,4200),h+.08,.40,.2)
# 해설
VD=RT+'/jobs/hero-01-trailer/voice/voice_%02d.wav'
for n,tm in ((10,.08),(11,2.85),(12,HF[5]+.42)):
    v=load(VD%n,'atempo=1.15'); e=np.convolve(np.abs(v),np.ones(480)/480,'same'); q=np.where(e>.03*e.max())[0]; v=v[max(0,q[0]-600):q[-1]+2400]; v=v/np.abs(v).max()*.80; j=int(tm*SR); L=min(len(v),N-j); vo[j:j+L]+=v[:L]; print('해설',n,round(tm,2),'~',round(tm+len(v)/SR,2))
vd=np.convolve(np.abs(vo),np.ones(4800)/4800,'same'); out=np.tanh((sfx*.95*(1-.30*np.clip(vd/.05,0,1))[:,None]+vo[:,None])*1.05); out[-int(.25*SR):]*=np.linspace(1,0,int(.25*SR))[:,None]
subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-15:TP=-2:LRA=11,alimiter=limit=0.75:level=false,aresample=48000',sys.argv[1]],input=out.astype(np.float32).tobytes())
print('맞는 때(영상 기준)',[round(h,2) for h in HF]); print('0.4초마다 크기(dB):',[int(20*np.log10(np.sqrt((out[i:i+19200]**2).mean())+1e-6)) for i in range(0,N-19200+1,19200)])
