"""3D 화면(plate.mp4)에 자막·빛번짐·타격 효과와 소리를 입힌다"""
import sys,os,subprocess; H0=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H0,'../../hero-01-test/build'))
import scene as Z, numpy as np, cv2, math
from scene import *
J3=os.path.join(H0,'..'); out=sys.argv[1]; Z.FD=os.path.join(J3,'fonts/DoHyeon-Regular.ttf'); FB=os.path.join(J3,'fonts/BlackHanSans-Regular.ttf')
only=[int(x) for x in sys.argv[2:]]
c=cv2.VideoCapture(os.path.join(J3,'plate.mp4')); P=None if only else subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','30','-i','-','-i','/home/claude/w/out/a.wav','-map','0:v','-map','1:a','-c:v','libx264','-crf','17','-preset','fast','-pix_fmt','yuv420p','-af','loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000','-c:a','aac','-b:a','192k','-movflags','+faststart',out],stdin=subprocess.PIPE)
f=0
while True:
    ok,im=c.read()
    if not ok: break
    if only and f not in only: f+=1; continue
    T=f/FPS; s=[q for q in S if q['t0']<=T+1e-6][-1]; t=T-s['t0']; n=s['n']; F=im.astype(np.float32)
    if n!='title':   # 밝은 곳만 은은하게 번지게
        q=cv2.resize(F,(480,270),interpolation=cv2.INTER_AREA); m=q.max(2,keepdims=True)-q.min(2,keepdims=True); b=np.clip(q-150,0,None)*np.clip(m/110,0,1); F+=cv2.resize(cv2.GaussianBlur(b,(0,0),9),(1920,1080))*.55
    if n=='taeo': k=t-.42; F+=110*max(0,1-abs(k)/.10) if k>-.05 else 0
    if n=='slap':
        k=t-s['a']-.12
        if 0<=k<.23:
            x,y=975,555; L=[(x+math.cos(i/18*6.283)*r,y+math.sin(i/18*6.283)*r) for i in range(18) for r in[(215 if i%2 else 100)*(.6+.4*pop(k/.1))]]; cv2.fillPoly(F,[np.array(L,np.int32)],(60,210,255),cv2.LINE_AA); cv2.polylines(F,[np.array(L,np.int32)],True,(20,20,30),7,cv2.LINE_AA); text(F,'짝!',x,y,115,FB,(255,255,255),9,rot=-8)
    if n=='pose':
        k=t-s['a']-len(V[16])/SR
        if k>.1: text(F,'...',960,190,230,FJ,(255,255,255),14,alpha=ease((k-.1)/.2))
    if n=='arm2' and t>s['d']-.16: F+=255*(t-s['d']+.16)/.16
    if n=='title': F+=255*max(0,1-t/.18)
    if s['l'] and s['a']-.03<=t<s['a']+len(V[s['l']])/SR+.18: text(F,TXT[s['l']],960,980,86,Z.FD,{'T':(150,215,255),'N':(255,236,150)}.get(WHO.get(s['l']),(255,255,255)),10)
    o=np.clip(F,0,255).astype(np.uint8)
    if only: cv2.imwrite(f'/home/claude/w/c_{f:05d}.jpg',o)
    else: P.stdin.write(o.tobytes())
    f+=1
if P: P.stdin.close(); print(f,P.wait())
