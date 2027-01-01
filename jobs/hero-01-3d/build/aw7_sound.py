"""7판 소리 (17.6초). aw6_sound 와 같은 원칙: 낮은 땅울림 → 잠깐 비움 → 묵직한 한 방 → 1kHz 언저리의 고른 바람 소리"""
import sys,os,subprocess,numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000; D=17.6; N=int(D*SR); TC=84/30; TP=148/30; TCH=186/30; B=276/30; rng=np.random.RandomState(11); RT=os.path.dirname(os.path.abspath(__file__))+'/../../..'
def bp(x,lo,hi,o=4): return sosfilt(butter(o,[lo/(SR/2),min(.999,hi/(SR/2))],'band',output='sos'),x)
def lp(x,f,o=4): return sosfilt(butter(o,f/(SR/2),'low',output='sos'),x)
def hp(x,f,o=4): return sosfilt(butter(o,f/(SR/2),'high',output='sos'),x)
def T(d): return np.arange(int(d*SR))/SR
def nz(t): return rng.randn(len(t))
mix=np.zeros((N,2))
def put(a,t,g=1,pan=0):
    i=int(t*SR); a=a[:max(0,N-i)]
    if i<0 or len(a)==0: return
    mix[i:i+len(a),0]+=a*g*(1-max(0,pan)); mix[i:i+len(a),1]+=a*g*(1+min(0,pan))
def load(p,ch=1,af=None): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p]+(['-af',af] if af else [])+['-f','f32le','-ar',str(SR),'-ac',str(ch),'-'],capture_output=True).stdout,np.float32).reshape(-1,ch).astype(float)
def rumble(d,shape): t=T(d); k=t/d; r=lp(nz(t),150)*3.2+np.sin(2*np.pi*(46+6*k)*t+1.5*np.sin(2*np.pi*7*t))*.7+bp(nz(t),150,420)*1.6+bp(nz(t),420,3000)*1.1; return r*(1+.35*lp(nz(t),14)*6)*shape(k)*np.minimum(1,(d-t)/.05)*np.minimum(1,t/.05)
def hitsnd(d=1.6,mid=3.4,hi=2.6,sub=1.3):
    t=T(d); ph=2*np.pi*np.cumsum(38+95*np.exp(-t*16))/SR; return np.tanh((np.sin(ph)*np.exp(-t*5)*sub+lp(nz(t),600)*np.exp(-t*8)*2.6+bp(nz(t),500,2200)*np.exp(-t*9)*mid+bp(nz(t),2200,7000)*np.exp(-t*12)*hi+hp(nz(t),7000)*np.exp(-t*20)*hi*.45+lp(nz(t),200)*np.exp(-t*5))*1.3)
def sweep(d,f_of_k,env):
    t=T(d); k=t/d; f0=f_of_k(k); w=nz(t); return sum(bp(w,f,f*1.5)*np.exp(-((np.log(f0/f))/.5)**2) for f in (300,500,800,1300,2100,3400))*env(k)
def zap(big): d=.11 if big else .07; t=T(d); z=hp(nz(t),2600)*(.55+.45*np.sign(np.sin(2*np.pi*rng.uniform(90,150)*t)))*np.exp(-t*(26 if big else 40)); z[:int(.003*SR)]*=3; return z
# 1) 구체가 내려온다: 낮게 웅웅대며 다가옴
t=T(TC); k=t/TC; hum=(np.sin(2*np.pi*55*t+2*np.sin(2*np.pi*3*t))*.8+bp(nz(t),180,520)*(1+.5*np.sin(2*np.pi*27*t))*1.2+lp(nz(t),120)*2.0)*(.12+.88*k**1.8); put(hum,0,.42); put(sweep(2.2,lambda k:3400*np.exp(-k*2.6)+200,lambda k:(.08+.92*k**2.4)*(1+.25*np.sin(2*np.pi*13*k))),TC-2.2,.62); t=T(1.3); put(bp(nz(t),1800,5200)*(t/1.3)**3*(1+.5*np.sin(2*np.pi*23*t)),TC-1.3,.16)
# 2) 받아냄: 둔중한 한 방 + 버티는 동안의 울림
put(hitsnd(2.2,2.6,1.6,1.9),TC,1.0); t=T(1.8); put(lp(nz(t),90)*np.exp(-t*2.0)*3.0+np.sin(2*np.pi*34*t)*np.exp(-t*2.6)*1.2,TC+.02,.55); t=T(.5); put(bp(nz(t)*(rng.rand(len(t))>.93),600,3800)*np.exp(-t*5)*4,TC+.06,.35); put(hitsnd(1.2,1.6,.9,1.6),TC+1.0,.55); t=T(.35); put(bp(nz(t)*(rng.rand(len(t))>.94),500,3000)*np.exp(-t*7)*4,TC+1.03,.28); put(sweep(.6,lambda k:1800*np.exp(-k*2.2)+240,lambda k:np.sin(np.pi*k)**.7),TC+.03,.30)
d=TCH-.25-TC; t=T(d); put(rumble(d,lambda k:.55+.25*k)+(bp(nz(t),180,520)*(1+.6*np.sin(2*np.pi*31*t)))*1.0,TC+.05,.36)
# 3) "셋": 칸이 차는 맑은 소리
t=T(.5); put((np.sin(2*np.pi*1318*t)+.6*np.sin(2*np.pi*1976*t)+.3*np.sin(2*np.pi*2637*t))*np.exp(-t*9),TP,.16); put(zap(1),TP,.22); put(np.sin(2*np.pi*np.cumsum(50+60*np.exp(-T(.4)*18))/SR)*np.exp(-T(.4)*10),TP,.5)
# 하얗게 바래며 솟는 소리
put(sweep(.9,lambda k:300*np.exp(k*2.6),lambda k:k**2),TCH-.95,.45)
# 4) 웅크려 모으기
d=B-.10-TCH; put(rumble(d,lambda k:.25+.75*k**1.5),TCH,.55); t=T(d); k=t/d; fl=lp(np.array([(1 if ((int(q*30)//3)%4!=3 or q/d>.7) else .3) for q in t]),30,2); put((bp(nz(t),750,1900)+bp(nz(t),350,700)*.4)*fl*(.25+.6*k)*np.minimum(1,(d-t)/.06),TCH,.22)
for j in (8,22,36,48,58,66,72,78,83): put(zap(0),TCH+j/30,.13,rng.uniform(-.6,.6))
put(sweep(.30,lambda k:300*np.exp(k*2.6),lambda k:k**2.2),B-.40,.55)
# 5) 폭발과 각성
put(hitsnd(),B,.95); put(sweep(.7,lambda k:2200*np.exp(-k*2.2)+260,lambda k:np.sin(np.pi*k)**.7),B+.03,.38)
for i in range(16): c=bp(rng.randn(int(.05*SR)),700,3200)*np.exp(-T(.05)*90); put(c,B+.1+rng.rand()*1.6,.10*rng.rand()+.03,rng.uniform(-.7,.7))
d=D-B; t=T(d); au=bp(nz(t),780,1850)+bp(nz(t),380,720)*.42+bp(nz(t),1850,3000)*.30+bp(nz(t),3000,4600)*.22+hp(nz(t),4600)*.03+lp(nz(t),200)*.10; am=1+.09*np.sin(2*np.pi*9.3*t)+.5*lp(nz(t),16); env=1+.7*np.exp(-t*5); PU=[g/30 for g in range(18,250,18)]
for p in PU: env+=.40*np.exp(-np.maximum(0,t-p)*7)*(t>=p)
lvl=np.interp(t,[0,2.4,2.7,5.2,5.6,d],[1,1,.62,.62,.85,.85])   # 대사 구간은 조금 낮춘다
put(au*am*env*lvl*np.minimum(1,t/.02)*np.minimum(1,(d-t)/.6),B,.62)
for p in PU: tt=T(.5); put(np.sin(2*np.pi*np.cumsum(48+50*np.exp(-tt*20))/SR)*np.exp(-tt*14),B+p,.10)
for g in [0,1,6,18,19,36,54,55,70]+[90+18*i+(i%3==1) for i in range(10)]: put(zap(1),B+g/30,.30,rng.uniform(-.6,.6))
ir=rng.randn(int(1.1*SR),2)*np.exp(-T(1.1)*5.5)[:,None]; ir/=np.sqrt((ir**2).sum(0)); mix=mix+np.stack([fftconvolve(mix[:,c],ir[:,c])[:N] for c in (0,1)],1)*.16; sfx=mix.copy()
# 목소리
VD=RT+'/jobs/hero-01-ep1/voice/voice_%02d.wav'
def voice(i,af=None): v=load(VD%i,1,af)[:,0]; e=np.convolve(np.abs(v),np.ones(480)/480,'same'); q=np.where(e>.03*e.max())[0]; v=v[max(0,q[0]-600):q[-1]+2400]; return v/np.abs(v).max()
vo=np.zeros(N)
for tm,i,g,af in((.20,1,.85,None),(2.67,2,.60,None),(4.87,3,.85,None),(6.40,4,.85,'atempo=1.08'),(9.23,2,.62,'atempo=0.8'),(12.25,5,.85,None)):
    v=voice(i,af)
    if i==3: v=v[:int(1.05*SR)].copy(); v[-4800:]*=np.linspace(1,0,4800)
    j=int(tm*SR); L=min(len(v),N-j); vo[j:j+L]+=v[:L]*g; print('대사',i,round(tm,2),'~',round(tm+len(v)/SR,2))
# 음악: 끊기지 않게 처음부터 끝까지
mu=load(RT+'/music/heroic_age.mp3',2); s0=int((52.65-B)*SR); mu=mu[s0:s0+N]; ti=np.arange(N)/SR; le=np.sqrt(lp((mu**2).mean(1),.6,1)+1e-6); gain=np.where(ti<B-.04,np.clip(.085/np.maximum(le,.02),.5,2.6),1.0); gain=lp(gain-gain[0],3,1)+gain[0]; gain=np.where(ti<B-.04,gain,1.0)
vd=np.convolve(np.abs(vo),np.ones(4800)/4800,'same'); mu=mu*(gain*np.interp(ti,[0,.4,B-.12,B-.02,B+.05,D-.8,D],[.3,.9,.9,.35,1.1,1.1,0])*(1-.42*np.clip(vd/.05,0,1)))[:,None]*.70
out=np.tanh((sfx*.9*(1-.30*np.clip(vd/.05,0,1))[:,None]+vo[:,None]+mu)*1.05); out[-int(.4*SR):]*=np.linspace(1,0,int(.4*SR))[:,None]
subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-14:TP=-2:LRA=11,alimiter=limit=0.75:level=false,aresample=48000',sys.argv[1]],input=out.astype(np.float32).tobytes())
print('0.4초마다 크기(dB):',[int(20*np.log10(np.sqrt((out[i:i+19200]**2).mean())+1e-6)) for i in range(0,N-19200+1,19200)])
