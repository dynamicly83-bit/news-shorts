"""각성 장면 마무리: 소리(목소리·효과음·음악) + 빛 번짐·번쩍임·자막. python3 ep1_post.py 출력.mp4 [확인할 프레임…]"""
import sys,os,subprocess,numpy as np,cv2,math
from PIL import Image,ImageDraw,ImageFont
from scipy.signal import butter,sosfilt,fftconvolve
H=os.path.dirname(os.path.abspath(__file__)); J=H+'/..'; R=H+'/../../..'; SR=48000; D=23.0; NS=int(D*SR); rng=np.random.RandomState(3)
def load(p,ch=1): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac',str(ch),'-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,ch).copy()
def band(x,lo,hi,o=2): return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
def low(x,f,o=2): return sosfilt(butter(o,f,fs=SR,output='sos'),x)
T=lambda d:np.arange(int(d*SR))/SR
mix=np.zeros((NS,2))
def put(x,t,g=1,pan=0):
    i=int(t*SR); x=x[:max(0,NS-i)]; mix[i:i+len(x),0]+=x*g*min(1,1-pan); mix[i:i+len(x),1]+=x*g*min(1,1+pan)
def boom(d=1.6,f0=95,f1=34,n=.5): t=T(d); f=f1+(f0-f1)*np.exp(-t*9); s=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*3.2); c=low(rng.randn(len(t)),1400)*np.exp(-t*9)*n*2.2; k=band(rng.randn(len(t)),1800,7000)*np.exp(-t*45)*.8; return np.tanh((s+c+k)*1.6)
def whoosh(d,lo=200,hi=2600,pk=.6): t=T(d)/d; e=np.where(t<pk,(t/pk)**2.2,((1-t)/(1-pk))**1.4); n=rng.randn(len(t)); a=band(n,lo,lo*3); b=band(n,hi*.45,hi); return (a*(1-t)+b*t)*e*1.4
def shimmer(d,up=True): t=T(d); s=sum(np.sin(2*np.pi*f*(1+(.06*t/d if up else 0))*t+i)*(.5+.5*np.sin(2*np.pi*(3+i*.7)*t+i)) for i,f in enumerate((1568,1976,2349,2637,3136,3951)))/6; return s*np.sin(np.pi*np.clip(t/d,0,1))**.7*.5
def riser(d): t=T(d); f=110*2**(2.6*(t/d)**1.6); p=2*np.pi*np.cumsum(f)/SR; s=sum(np.sin(p*k)/k for k in(1,2,3,4)); return (low(s,2600)*.35+band(rng.randn(len(t)),600,5000)*.35*(t/d))*(t/d)**2
def heart(): t=T(.42); return np.sin(2*np.pi*(44+42*np.exp(-t*22))*t)*np.exp(-t*9)*1.5
def crack(d=.35): t=T(d); return band(rng.randn(len(t))*(rng.rand(len(t))>.985)*7,1500,9000)*np.exp(-t*7)+band(rng.randn(len(t)),2500,9000)*np.exp(-t*60)
def tink(f): t=T(.5); return (np.sin(2*np.pi*f*t)+.6*np.sin(2*np.pi*f*2.76*t))*np.exp(-t*14)
wind=band(rng.randn(NS),180,900)*(.5+.5*np.sin(np.arange(NS)/SR*1.1))*.05; mix+=wind[:,None]
# 효과음
hum=T(9.0); hs=(np.sin(2*np.pi*52*hum)+.6*np.sin(2*np.pi*78.5*hum+np.sin(hum*3))+.3*np.sin(2*np.pi*157*hum))*np.clip(hum/3.2,.15,1)*.13*(.8+.2*np.sin(hum*13)); hs[int(8.7*SR):]*=np.linspace(1,0,len(hs)-int(8.7*SR)); put(hs,0)
put(boom(.7,130,50,.9),1.55,.55); put(whoosh(1.9,180,2600,.85),1.55,.9)
put(boom(2.6,120,30,1.0),3.40,1.15); put(crack(.5),3.42,.8); put(low(boom(3,60,24,.2),200),3.5,.7)
for i in range(9): put(tink(rng.uniform(1900,3600)),3.8+i*.52+rng.uniform(0,.3),.045,rng.uniform(-.7,.7))
for i,t in enumerate((5.0,5.9,6.6,7.2)): put(crack(.4),t,.45,(-1)**i*.3)
put(riser(2.2),6.8,.5)
for t in(7.95,8.28,8.62,8.92): put(heart(),t,1.0)
put(whoosh(.8,300,6000,.5),8.75,.8); put(shimmer(7.0),9.3,.30)
for i in range(7): put(crack(.45),9.6+i*.36,.42+.05*i,(-1)**i*.35)
put(whoosh(1.9,250,3500,.6),11.35,.7); put(whoosh(1.6,400,5200,.65),13.4,.65); put(boom(1.2,90,42,.4),15.62,.8); put(shimmer(1.2),15.6,.6)
put(riser(1.9),15.22,.55); put(boom(3.4,140,26,1.3),17.12,1.35); put(crack(.9),17.14,1.0); put(shimmer(2.2,False),17.2,.55); put(whoosh(.75,150,1800,.95),18.35,.8); put(boom(2.6,110,28,1.2),19.02,1.2); put(whoosh(1.6,120,900,.12),19.05,.8)
aura=T(3.9); put(band(rng.randn(len(aura)),300,1500)*(.6+.4*np.sin(aura*31)*np.sin(aura*7))*.12*np.clip(aura*3,0,1),19.1)
# 울림
ir=rng.randn(int(1.4*SR),2)*np.exp(-T(1.4)*4.5)[:,None]; ir/=np.sqrt((ir**2).sum(0)); wet=np.stack([fftconvolve(mix[:,c],ir[:,c])[:NS] for c in(0,1)],1); mix=mix+wet*.22
# 목소리
VT=[.08,2.42,7.72,9.95,13.28]; TX=['저것도 결국, 한 대임.','으아아아!','셋.','팔 하나에, 다 안 들어감.','그래서, 넘쳤음.']; V=[]; vo=np.zeros(NS)
for i,t in enumerate(VT):
    a=load(f'{R}/jobs/hero-01-ep1/voice/voice_{i+1:02d}.wav')[:,0]; e=np.convolve(np.abs(a),np.ones(480)/480,'same'); q=np.where(e>.012*max(1,e.max()/.2))[0]; a=a[max(0,q[0]-900):q[-1]+2400]; a=a/np.abs(a).max()*(.62 if i==1 else .85); V.append((t,min(len(a)/SR,1.05) if i==2 else len(a)/SR)); j=int(t*SR); vo[j:j+len(a)]+=a
print('목소리',[(TX[i],round(a,2),round(a+b,2)) for i,(a,b) in enumerate(V)])
m=load(R+'/music/heroic_age.mp3',2); e=np.sqrt(np.convolve((m**2).mean(1),np.ones(2400)/2400,'same')); s0,s1=int(51.0*SR),int(55.0*SR); g=np.array([e[k:k+9600].mean()/(e[k-24000:k].mean()+1e-4) for k in range(s0,s1,480)]); on=(s0+int(g.argmax())*480)/SR; print('터지는 지점',on); st=int((on-17.12)*SR); mu=m[st:st+NS].copy(); ti=np.arange(NS)/SR
le=np.sqrt(low((mu**2).mean(1),.6,1)+1e-6); gain=np.where(ti<17.05,np.clip(.085/np.maximum(le,.02),.5,2.6),1.0); gain=low(gain-gain[0],3,1)+gain[0]; gain=np.where(ti<17.05,gain,1.0); env=np.interp(ti,[0,.4,3.35,3.6,7.6,7.9,9.0,9.4,17.0,17.12,D-.9,D],[.4,1,1,.8,.75,.38,.38,.8,.95,1.15,1.15,0]); vd=np.convolve(np.abs(vo),np.ones(4800)/4800,'same'); duck=1-.42*np.clip(vd/.05,0,1); mu*=(gain*env*duck)[:,None]*.75
out=mix*.42*(1-.35*np.clip(vd/.05,0,1))[:,None]+mu+vo[:,None]*1.0; out=np.tanh(out*1.05); out[-int(.5*SR):]*=np.linspace(1,0,int(.5*SR))[:,None]
W='/home/claude/w/ep1.wav'; subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000',W],input=out.astype(np.float32).tobytes()); print('소리 크기(1초마다)',[round(20*np.log10(np.sqrt((out[i*SR:(i+1)*SR]**2).mean())+1e-6)) for i in range(23)])
if sys.argv[1]=='sound': sys.exit()
# ───────── 화면
F=lambda s:ImageFont.truetype(J+'/fonts/DoHyeon-Regular.ttf',s); cap=cv2.VideoCapture(J+'/awake_plate.mp4'); only=[int(x) for x in sys.argv[2:]]
P=None if only else subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','30','-i','-','-i',W,'-map','0:v','-map','1:a','-c:v','libx264','-crf','16','-preset','fast','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',sys.argv[1]],stdin=subprocess.PIPE)
YY,XX=np.mgrid[0:270,0:480].astype(np.float32)
def rays(im,cx,cy,k,n=14):
    """밝은 곳에서 바깥으로 뻗는 빛줄기"""
    q=cv2.resize(im,(480,270),interpolation=cv2.INTER_AREA); b=np.clip(q-215,0,None)*2.2; a=np.zeros_like(b); s=1.0
    for i in range(n): M=np.float32([[s,0,cx/4*(1-s)],[0,s,cy/4*(1-s)]]); a+=cv2.warpAffine(b,M,(480,270))*(1-i/n); s*=1.075
    return cv2.resize(a/n*k,(1920,1080))
def zoomblur(im,k,cx=960,cy=540):
    a=im.copy()
    for i in range(1,7): s=1+k*i/6; a+=cv2.warpAffine(im,np.float32([[s,0,cx*(1-s)],[0,s,cy*(1-s)]]),(1920,1080),borderMode=cv2.BORDER_REPLICATE)
    return a/7
f=0
while True:
    ok,im=cap.read()
    if not ok: break
    if only and f not in only: f+=1; continue
    t=f/30; x=im.astype(np.float32); q=cv2.resize(x,(480,270),interpolation=cv2.INTER_AREA); mx=q.max(2,keepdims=True); sat=mx-q.min(2,keepdims=True); hot=np.clip((mx-246)/9,0,1)*np.clip((sat-25)/110,0,1); b=np.clip(q-120,0,None)*hot
    k=.75 if not 9<=t<16.7 else .30; x+=cv2.resize(cv2.GaussianBlur(b,(0,0),5)+.6*cv2.GaussianBlur(b,(0,0),20),(1920,1080))*k
    for t0,d,z,fl in((1.55,.22,.05,0),(3.40,.26,.12,150),(17.12,.34,.14,170),(19.02,.24,.10,120),(15.62,.16,.05,60)):
        u=(t-t0)/d
        if 0<=u<1: x=zoomblur(x,z*(1-u)**1.5)+fl*(1-u)**2
    if 17.10<=t<18.4: x+=rays(x,930 if 1 else 0,300,1.7*max(0,1-(t-17.1)/1.0))
    if 8.55<=t<9.0: x+=255*((t-8.55)/.45)**2
    if 9.35<=t<9.75: x+=255*(1-(t-9.35)/.4)**1.5
    for c0 in(11.1,13.2,15.0):   # 장면이 바뀔 때 짧은 금빛
        u=(t-c0)/.12
        if 0<=u<1: x+=np.float32([60,120,150])*(1-u)
    o=np.clip(x,0,255).astype(np.uint8)
    for i,(a,l) in enumerate(V):
        if a-.03<=t<a+l+.22:
            p=Image.fromarray(o[...,::-1]); d=ImageDraw.Draw(p); s=(92,120,150,92,104)[i]; d.text((960,960),TX[i],font=F(s),fill=(255,255,255) if i in(1,2) else (255,240,176),anchor='mm',stroke_width=11,stroke_fill=(18,16,26)); o=np.asarray(p)[...,::-1].copy()
    if only: cv2.imwrite(f'/home/claude/w/p_{f:04d}.jpg',o)
    else: P.stdin.write(o.tobytes())
    f+=1
if P: P.stdin.close(); print(f,P.wait())
