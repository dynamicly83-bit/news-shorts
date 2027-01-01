"""예고편 쇼츠 소리(49초, 음악 없음): 마을 바람·종소리 → 바람이 멎음 → 각성 장면 효과음 → 전투 효과음 → 제목. 해설 13줄이 이어진다.
사용: python3 trailer_sound.py 출력.wav"""
import sys,os,io,contextlib,subprocess,numpy as np
from scipy.signal import butter,sosfilt
SR=48000; D=49.0; N=int(D*SR); rng=np.random.RandomState(3); HERE=os.path.dirname(os.path.abspath(__file__)); RT=HERE+'/../../..'
TA,TV1,TC,TF2,TCORE,TDIVE,TEND=18.1667,35.7667,37.5667,37.5667,40.3667,44.1,44.9667
def bp(x,lo,hi,o=4): return sosfilt(butter(o,[lo/(SR/2),min(.999,hi/(SR/2))],'band',output='sos'),x)
def lp(x,f,o=4): return sosfilt(butter(o,f/(SR/2),'low',output='sos'),x)
def hp(x,f,o=4): return sosfilt(butter(o,f/(SR/2),'high',output='sos'),x)
def T(d): return np.arange(int(d*SR))/SR
def nz(t): return rng.randn(len(t))
sfx=np.zeros((N,2)); vo=np.zeros(N)
def put(a,t,g=1,pan=0):
    i=int(t*SR)
    if a.ndim==1: a=np.stack([a*(1-max(0,pan)),a*(1+min(0,pan))],1)
    if i<0: a=a[-i:]; i=0
    a=a[:max(0,N-i)]; sfx[i:i+len(a)]+=a*g
def load(p,af=None): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p]+(['-af',af] if af else [])+['-f','f32le','-ar',str(SR),'-ac','1','-'],capture_output=True).stdout,np.float32).astype(float)
def part(fn,cut,var):
    """다른 소리 대본을 잘라 실행해 효과음만 얻는다"""
    src=open(HERE+'/'+fn).read(); src=src[:src.index(cut)]; g={'__file__':HERE+'/'+fn,'__name__':'part'}; old=sys.argv; sys.argv=[fn,'/dev/null']
    with contextlib.redirect_stdout(io.StringIO()): exec(compile(src,fn,'exec'),g)
    sys.argv=old; return np.array(g[var])
def hitsnd(d=1.2,mid=3.4,hi_=2.6,sub=1.3,dec=1.0):
    t=T(d); ph=2*np.pi*np.cumsum(38+95*np.exp(-t*16))/SR; return np.tanh((np.sin(ph)*np.exp(-t*5*dec)*sub+lp(nz(t),600)*np.exp(-t*8*dec)*2.6+bp(nz(t),500,2200)*np.exp(-t*9*dec)*mid+bp(nz(t),2200,7000)*np.exp(-t*12*dec)*hi_+hp(nz(t),7000)*np.exp(-t*20*dec)*hi_*.45+lp(nz(t),200)*np.exp(-t*5*dec))*1.3)
def whoosh(d,f0,f1,sh=1.6):
    t=T(d); k=t/d; w=nz(t); f=f0*(f1/f0)**k; return sum(bp(w,c,c*1.5)*np.exp(-((np.log(f/c))/.45)**2) for c in (250,400,650,1050,1700,2700,4300,6500))*np.sin(np.pi*k**sh)**1.5
def bell(f0=392,d=3.2):
    t=T(d); return sum(a*np.sin(2*np.pi*f0*r*t+i)*np.exp(-t*dc) for i,(r,a,dc) in enumerate(((.5,.5,.9),(1,1,1.2),(1.19,.55,1.6),(1.5,.4,1.9),(2,.5,2.3),(2.74,.3,3.2),(3,.22,3.8),(4.07,.16,5))))*np.minimum(1,t/.004)
def thud(d=.7): t=T(d); return np.tanh((np.sin(2*np.pi*np.cumsum(40+60*np.exp(-t*18))/SR)*np.exp(-t*7)*1.6+lp(nz(t),400)*np.exp(-t*10)*2.2+bp(nz(t),400,2500)*np.exp(-t*16)*1.2))
# ── 1. 마을: 바람과 바다, 종소리. "바람이 먼저 멈췄음"에서 바람이 꺼진다
t=T(18.3); wind=(bp(nz(t),250,900)*(1+.6*lp(nz(t),.5,2)*25)+lp(nz(t),220)*.8+bp(nz(t),900,3000)*.25*(1+.5*np.sin(2*np.pi*.23*t))); env=np.interp(t,[0,.5,6.2,6.9,11.3,12.5,17.8,18.3],[0,1,1,.06,.06,.45,.45,.1]); put(wind*env,0,.050)
put(bell(392),.55,.16,-.2); put(bell(392),2.75,.13,-.2)
# ── 2. 보이드: 낮게 깔리는 울림, 종탑에 내려서는 소리, 눈, 구체
t=T(6.9); k=t/6.9; dr=(np.sin(2*np.pi*49*t+2.5*np.sin(2*np.pi*1.7*t))*.8+np.sin(2*np.pi*73.5*t)*.35+bp(nz(t),140,380)*(1+.5*np.sin(2*np.pi*23*t))*1.0)*np.interp(k,[0,.15,.8,1],[0,.7,1,.0]); put(dr,4.4,.11)
put(thud(.8),4.3333+52/30,.42,.1); put(whoosh(.5,300,1800),4.3333+30/30,.16,.1)
t=T(.9); put((np.sin(2*np.pi*1480*t)+np.sin(2*np.pi*2217*t)*.6+hp(nz(t),5000)*.15)*np.exp(-t*4.5)*np.minimum(1,t/.01),8.8333,.07,.1)
t=T(1.25); k=t/1.25; put((np.sin(2*np.pi*np.cumsum(60+160*k**2)/SR)*.8+bp(nz(t),300,1200)*(1+.6*np.sign(np.sin(2*np.pi*31*t)))*.8)*k**1.4,10.1667,.20,.1); put(whoosh(.45,400,3600,.8),11.2,.34,.1)
# ── 3. 팝콘: 주먹 쥐는 소리, 낮은 박동
t=T(.28); put(bp(nz(t),700,3500)*np.exp(-t*14)*(1+.8*np.sign(np.sin(2*np.pi*46*t))),13.45,.13,-.1)
for tm in (13.4,14.85,16.2,17.3): t=T(.5); put(np.sin(2*np.pi*np.cumsum(46+34*np.exp(-t*22))/SR)*np.exp(-t*9),tm,.28)
# ── 4. 각성 장면(17.6초)과 전투 핵심(3.7초): 이미 만든 효과음
put(part('aw7_sound.py','# 목소리','sfx'),TA,.66)
put(part('fight2_sound.py','out=np.tanh(mix','mix'),TCORE,.52)
# ── 5. 보이드가 광장에 내려섬, 팝콘의 기운
put(whoosh(.3,2400,400,.6),TV1,.3,.2); put(thud(.9),TV1+9/30,.75,.2)
t=T(TCORE-TV1); au=(bp(nz(t),700,1700)+bp(nz(t),1700,4200)*.45+lp(nz(t),160)*.5)*(1+.3*lp(nz(t),9)*5); put(au*np.minimum(1,t/.1),TV1,.050)
# ── 6. 보라 공격 → 달려듦 → 발차기 → 미끄러짐
for g,pn in ((3,.3),(9,.1),(15,.25),(24,0)): t=T(.32); put((np.sin(2*np.pi*np.cumsum(1500*np.exp(-t*7)+220)/SR)*.6+whoosh(.32,3200,500,.5)[:len(t)])*np.exp(-t*5),TF2+g/30,.30,pn)
for i in range(9): t=T(.07); put(lp(nz(t),500)*np.exp(-t*50),TF2+(9+i*3.3)/30,.22,-.3+.06*i)
put(whoosh(.14,500,3200),TF2+46/30-.13,.5,.1); put(hitsnd(1.0,3.4,2.6,1.5),TF2+46/30,.80,.1)
t=T(.75); put((bp(nz(t),1200,4200)+bp(nz(t),300,900)*.8)*(1+.6*np.sign(np.sin(2*np.pi*34*t)))*np.exp(-t*4.2)*np.minimum(1,t/.03),TF2+50/30,.24,-.2)
# ── 7. 내리꽂는 마지막 한 방 → 흰 화면 → 제목
put(whoosh(.85,300,5200,2.4),TDIVE,.62); t=T(2.6); put(np.tanh((np.sin(2*np.pi*np.cumsum(30+70*np.exp(-t*9))/SR)*np.exp(-t*2.2)*2.2+lp(nz(t),300)*np.exp(-t*3)*3+bp(nz(t),300,1800)*np.exp(-t*5)*2.4+hp(nz(t),4000)*np.exp(-t*9))*1.1),TEND,.95)
put(bell(392,3.6),TEND+.45,.15)
# ── 해설
VD=RT+'/jobs/hero-01-trailer/voice/voice_%02d.wav'; VT=[.30,4.5,8.5,11.8,16.0,18.5,21.0,24.5,29.0,36.0,39.25,42.55,45.3]; SPAN=[]
for n,tm in enumerate(VT,1):
    v=load(VD%n,'atempo=1.15'); e=np.convolve(np.abs(v),np.ones(480)/480,'same'); q=np.where(e>.03*e.max())[0]; v=v[max(0,q[0]-600):q[-1]+2400]; v=v/np.abs(v).max()*.80; j=int(tm*SR); L=min(len(v),N-j); vo[j:j+L]+=v[:L]; SPAN.append((round(tm,2),round(tm+len(v)/SR,2)))
print('해설',SPAN)
vd=np.convolve(np.abs(vo),np.ones(4800)/4800,'same'); out=np.tanh((sfx*(1-.38*np.clip(vd/.05,0,1))[:,None]+vo[:,None])*1.05); out[-int(.5*SR):]*=np.linspace(1,0,int(.5*SR))[:,None]
subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-15:TP=-2.5:LRA=13,alimiter=limit=0.70:level=false,aresample=48000',sys.argv[1]],input=out.astype(np.float32).tobytes())
print('1초마다 크기(dB):',[int(20*np.log10(np.sqrt((out[i:i+SR]**2).mean())+1e-6)) for i in range(0,N-SR+1,SR)])
