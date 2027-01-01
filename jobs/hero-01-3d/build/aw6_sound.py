"""6판 소리: 참고 영상의 소리 구성을 재서 새로 합성한다.
 모으기=땅이 울리는 낮은 소리 / 폭발 직전=잠깐 빨려 들어가듯 비움 / 폭발=낮고 묵직한 한 방 / 각성=1kHz 언저리의 고른 바람 소리"""
import sys,os,subprocess,numpy as np
from scipy.signal import butter,sosfilt
SR=48000; D=4.0; N=int(D*SR); B=1.40; rng=np.random.RandomState(7); RT=os.path.dirname(os.path.abspath(__file__))+'/../../..'
def bp(x,lo,hi,o=4): return sosfilt(butter(o,[lo/(SR/2),min(.999,hi/(SR/2))],'band',output='sos'),x)
def lp(x,f,o=4): return sosfilt(butter(o,f/(SR/2),'low',output='sos'),x)
def hp(x,f,o=4): return sosfilt(butter(o,f/(SR/2),'high',output='sos'),x)
def T(d): return np.arange(int(d*SR))/SR
mix=np.zeros((N,2))
def put(a,t,g=1,pan=0):
    i=int(t*SR); a=a[:max(0,N-i)]
    if i<0 or len(a)==0: return
    mix[i:i+len(a),0]+=a*g*(1-max(0,pan)); mix[i:i+len(a),1]+=a*g*(1+min(0,pan))
def load(p,ch=1): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ar',str(SR),'-ac',str(ch),'-'],capture_output=True).stdout,np.float32).reshape(-1,ch).astype(float)
# 1) 모으기: 낮게 깔리는 땅울림이 점점 커진다
t=T(B-.10); k=t/(B-.10); rum=lp(rng.randn(len(t)),150)*3.2+np.sin(2*np.pi*(46+6*k)*t+1.5*np.sin(2*np.pi*7*t))*.7+bp(rng.randn(len(t)),150,420)*1.6+bp(rng.randn(len(t)),420,3000)*1.1; trem=1+.35*lp(rng.randn(len(t)),14)*6
put(rum*trem*(.25+.75*k**1.5)*np.minimum(1,(B-.10-t)/.05),0,.55)
# 기운이 깜박이며 붙는 소리
fl=np.array([(1 if ((int(q*30)//3)%4!=3 or q/1.4>.7) else .3) for q in t]); fl=lp(fl,30,2); put((bp(rng.randn(len(t)),750,1900)+bp(rng.randn(len(t)),350,700)*.4)*fl*(.25+.6*k)*np.minimum(1,(B-.10-t)/.06),0,.22)
# 2) 빨려 들어가는 소리 뒤 아주 짧은 정적
t=T(.30); k=t/.30; su=rng.randn(len(t)); su=sum(bp(su,f,f*1.6)*np.exp(-((k-c)/.22)**2) for f,c in((300,.1),(600,.35),(1200,.6),(2400,.85),(4000,1.0))); put(su*k**2.2,B-.40,.55)
# 3) 폭발: 낮고 묵직하게, 짧은 날카로움만 얹는다
t=T(1.6); ph=2*np.pi*np.cumsum(38+95*np.exp(-t*16))/SR; th=np.sin(ph)*np.exp(-t*5)*1.3+lp(rng.randn(len(t)),600)*np.exp(-t*8)*2.6+bp(rng.randn(len(t)),500,2200)*np.exp(-t*9)*3.4+bp(rng.randn(len(t)),2200,7000)*np.exp(-t*12)*2.6+hp(rng.randn(len(t)),7000)*np.exp(-t*20)*1.2+lp(rng.randn(len(t)),200)*np.exp(-t*5)*1.0
put(np.tanh(th*1.3),B,.95)
t=T(.7); k=t/.7; f0=2200*np.exp(-k*2.2)+260; w=rng.randn(len(t)); ws=sum(bp(w,f,f*1.5)*np.exp(-((np.log(f0/f))/.5)**2) for f in (300,500,800,1300,2100)); put(ws*np.sin(np.pi*k)**.7,B+.03,.38)
# 돌이 떠오르고 부딪히는 잔소리
for i in range(16): q=B+.1+rng.rand()*1.6; c=bp(rng.randn(int(.05*SR)),700,3200)*np.exp(-T(.05)*90); put(c,q,.10*rng.rand()+.03,rng.uniform(-.7,.7))
# 4) 각성: 1kHz 언저리의 고른 바람 소리 + 박동
t=T(D-B); au=bp(rng.randn(len(t)),780,1850)*1.0+bp(rng.randn(len(t)),380,720)*.42+bp(rng.randn(len(t)),1850,3000)*.30+bp(rng.randn(len(t)),3000,4600)*.22+hp(rng.randn(len(t)),4600)*.03+lp(rng.randn(len(t)),200)*.10
am=1+.09*np.sin(2*np.pi*9.3*t)+.5*lp(rng.randn(len(t)),16); env=1+.7*np.exp(-t*5)
PU=[18/30,36/30,54/30,70/30]
for p in PU: env+=.40*np.exp(-np.maximum(0,t-p)*7)*(t>=p)
put(au*am*env*np.minimum(1,t/.02)*np.minimum(1,(D-B-t)/.35),B,.62)
for p in PU: tt=T(.5); put(np.sin(2*np.pi*np.cumsum(48+50*np.exp(-tt*20))/SR)*np.exp(-tt*14),B+p,.10)
# 번개: 아주 짧고 밝게
EV=[(4,0),(13,0),(21,0),(27,0),(32,0),(35,0),(42,1),(43,1),(48,1),(60,1),(61,1),(78,1),(96,1),(97,1),(112,1)]
for f,big in EV:
    d=.11 if big else .07; t=T(d); z=hp(rng.randn(len(t)),2600)*(.55+.45*np.sign(np.sin(2*np.pi*rng.uniform(90,150)*t)))*np.exp(-t*(26 if big else 40)); z[:int(.003*SR)]*=3; put(z,f/30,.30 if big else .13,rng.uniform(-.6,.6))
# 잔향
ir=rng.randn(int(1.1*SR),2)*np.exp(-T(1.1)*5.5)[:,None]; ir/=np.sqrt((ir**2).sum(0)); from scipy.signal import fftconvolve
mix=mix+np.stack([fftconvolve(mix[:,c],ir[:,c])[:N] for c in (0,1)],1)*.16
sfx=mix.copy()
# 목소리와 음악
v=load(RT+'/jobs/hero-01-ep1/voice/voice_02.wav')[:,0]; e=np.convolve(np.abs(v),np.ones(480)/480,'same'); q=np.where(e>.03*e.max())[0]; v=v[q[0]:q[-1]+2400]; v=v/np.abs(v).max(); vo=np.zeros(N); i=int((B+.03)*SR); L=min(len(v),N-i); vo[i:i+L]=v[:L]*.55
mu=load(RT+'/music/heroic_age.mp3',2); s0=int((52.65-B)*SR); mu=mu[s0:s0+N]; ti=np.arange(N)/SR; mu=mu*np.interp(ti,[0,.3,B-.12,B-.02,B+.05,D-.5,D],[0,.30,.30,.05,.55,.55,0])[:,None]
out=np.tanh((sfx*.9+vo[:,None]+mu)*1.05); out[-int(.3*SR):]*=np.linspace(1,0,int(.3*SR))[:,None]
W=sys.argv[1]; subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-14:TP=-2:LRA=11,volume=1dB,alimiter=limit=0.75:level=false,aresample=48000',W],input=out.astype(np.float32).tobytes())
# 점검: 참고 영상에서 잰 것과 같은 방식(50Hz~16kHz를 14칸)으로 효과음만 잰다
ed=[50*(320)**(i/14) for i in range(15)]
def bands(x,a,b):
    s=x[int(a*SR):int(b*SR),0]; F=np.abs(np.fft.rfft(s*np.hanning(len(s))))**2; fr=np.fft.rfftfreq(len(s),1/SR); v=[10*np.log10(F[(fr>=lo)&(fr<hi)].mean()+1e-12) for lo,hi in zip(ed,ed[1:])]; v=np.array(v)-max(v); return ' '.join(f'{int(q):3d}' for q in v)
print('칸(Hz 시작):',' '.join(f'{int(e):5d}' for e in ed[:-1])); print('모으기  ',bands(sfx,.5,1.2)); print('폭발    ',bands(sfx,B,B+.25)); print('각성    ',bands(sfx,2.3,3.7))
