import numpy as np,subprocess,wave
R=48000; D=21.5; n=int(D*R); x=np.zeros(n); rng=np.random.default_rng(2)
def add(t,s,g=1):
    i=int(t*R); s=s[:max(0,n-i)]; x[i:i+len(s)]+=s*g
def env(d,a=.005,p=4): t=np.arange(int(d*R))/R; return t,np.minimum(1,t/a)*np.exp(-p*t/d)
def noise(d,lo,hi,p=5): t,e=env(d,.003,p); f=np.fft.rfft(rng.normal(size=len(t))); q=np.fft.rfftfreq(len(t),1/R); f[(q<lo)|(q>hi)]=0; z=np.fft.irfft(f,len(t)); return z/np.abs(z).max()*e
def tone(fs,d,p=4): t,e=env(d,.006,p); return sum(np.sin(6.283*f*t)/(i+1) for i,f in enumerate(fs))*e/1.6
def sweep(a,b,d,p=2): t,e=env(d,.01,p); return np.sin(6.283*np.cumsum(a*(b/a)**(t/d))/R)*e
for i in range(8): add(.25+i*.48,noise(.09,150,1400),.16)
for t in (.5,1.9): add(t,sweep(520,880,.14),.22); add(t+.12,sweep(700,1050,.14),.2)
add(4.35,tone([180],.25),.3); add(4.95,tone([150],.35),.3)
add(5.6,sweep(70,48,.8),.55); add(5.62,noise(.6,40,400),.4)
add(6.1,noise(.25,900,6000),.3); add(6.25,tone([1900,2870,4100],.35,6),.18)
for t in (7.05,8.3,10.4,12.1): add(t-.18,noise(.22,500,5000,2),.22); add(t,sweep(160,45,.35,4),.8); add(t,noise(.18,200,3500),.5)
for i in range(5): add(9.55+i*.46,sweep(260,480,.12,2),.32); add(9.65+i*.46,sweep(300,190,.10,2),.24)
add(12.75,noise(.5,50,900),.6); 
for i,f in enumerate((392,370,349,330)): add(13.05+i*.24,tone([f,f*2,f*3],.34 if i<3 else .9,3),.24)
add(14.5,tone([880,1320],.5),.22); add(16.55,noise(.05,1500,7000),.45)
for i,f in enumerate((523,659,784,1047,1319)): add(17+i*.07,tone([f,f*2],1.1,4),.17)
add(17,noise(1.0,3000,9000,3),.12)
for t in (18.9,19.7): add(t,sweep(520,880,.14),.22); add(t+.12,sweep(700,1050,.14),.2)
for i in range(6): add(18.7+i*.46,noise(.09,150,1400),.15)
add(20.6,sweep(75,42,.9,2),.6)
# 가벼운 배경 가락(직접 만든 것): 통통 튀는 짧은 음
bpm=112; b=60/bpm/2; mel=[392,0,494,0,587,494,392,0,440,0,523,0,659,523,440,0]; bas=[98,147,98,147,110,165,110,165]
i=0; t=0
while t<D-.2:
    m=1 if not(12.1<t<17) else 0
    if m:
        f=mel[i%16]; 
        if f: add(t,tone([f,f*2.01,f*3],.22,6),.075)
        if i%2==0: add(t,tone([bas[(i//2)%8],bas[(i//2)%8]*2],.25,5),.12)
    else:
        if i%4==0: add(t,tone([bas[(i//4)%8]*.94,bas[(i//4)%8]*1.12],.8,3),.10)
    i+=1; t=i*b
x=np.tanh(x*1.1)*.8
w=wave.open('snd.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((x*32000).astype('<i2').tobytes()); w.close()
