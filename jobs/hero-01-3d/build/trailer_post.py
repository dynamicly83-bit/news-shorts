"""예고편 쇼츠 마감(세로): 빛 번짐, 타격 순간의 번쩍임·당김·속도선, 자막, 제목 화면, 소리. 사용: python3 trailer_post.py 화면.mp4 소리.wav 출력.mp4 [title 그림.png]"""
import sys,os,subprocess,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920; HERE=os.path.dirname(os.path.abspath(__file__)); DH=HERE+'/../fonts/DoHyeon-Regular.ttf'; BH=HERE+'/../fonts/BlackHanSans-Regular.ttf'
A0,CL0,CO0,DV0,NPL=545,1127,1211,1323,1349; NT=121; KJ=46
SUBS=[(.30,3.33,'이 마을에는 하루에 한 번,\n악당이 쳐들어옴.'),(4.5,6.3,'근데 오늘은 좀 다름.'),(6.3,8.2,'바람이 먼저 멈췄음.'),(8.5,11.08,'종탑 위에,\n처음 보는 놈이 서 있음.'),(11.8,13.3,'다들 문을 닫음.'),(13.3,14.4,'그게 맞음.'),(14.4,15.82,'나가는 건, 내 일임.'),(16.0,17.86,'나는, 이 마을의 히어로임.'),(18.5,20.43,'인사 대신, 저게 날아옴.'),(21.0,22.6,'피하면 마을이 맞음.'),(22.6,24.03,'그래서 안 피함.'),(24.5,26.97,'무거움. 진짜 무거움.'),(29.0,30.3,'힘이 모이면, 터짐.'),(30.3,31.3,'팝콘처럼.'),(31.3,33.21,'그래서 내 이름이, 팝콘임.'),(36.0,37.2,'이제, 내 차례임.'),(39.25,40.98,'저놈도 셈. 인정함.'),(42.55,44.2,'근데 여긴, 우리 마을임.')]
def bloom(x,s_=1.0):
    b=np.clip((x.max(2)-.88)/.12,0,1)[...,None]*x; s=cv2.resize(b,(W//4,H//4),interpolation=cv2.INTER_AREA); g=sum(cv2.GaussianBlur(s,(0,0),r)*k for r,k in((2.5,.36),(8,.24),(24,.16))); g=cv2.resize(g,(W,H))*s_; return 1-(1-x)*(1-np.clip(g,0,1))
def zoom(x,k,c=(.5,.45)):
    a=x.copy()
    for i in range(1,7): z=1+k*i/6; a+=cv2.warpAffine(x,np.float32([[z,0,W*c[0]*(1-z)],[0,z,H*c[1]*(1-z)]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
    return a/7
def radial(x,c,n,a,seed,col=(1,1,1)):
    r=np.random.RandomState(seed); L=np.zeros((H,W),np.float32); cx,cy=W*c[0],H*c[1]
    for i in range(n):
        th=r.uniform(0,6.283); r0=r.uniform(.30,.55)*H; r1=r0+r.uniform(.25,.7)*H; cv2.line(L,(int(cx+np.cos(th)*r0),int(cy+np.sin(th)*r0)),(int(cx+np.cos(th)*r1),int(cy+np.sin(th)*r1)),float(r.uniform(.5,1)),int(r.uniform(2,7)),cv2.LINE_AA)
    return 1-(1-x)*(1-(cv2.GaussianBlur(L,(0,0),1.2)*a)[...,None]*np.float32(col))
def lines(x,ang,n,a,seed):
    r=np.random.RandomState(seed); L=np.zeros((H,W),np.float32); d=np.array([np.cos(ang),np.sin(ang)])
    for i in range(n):
        p=np.array([r.uniform(-.1,1.1)*W,r.uniform(-.1,1.1)*H]); l=r.uniform(.15,.5)*H; cv2.line(L,tuple((p-d*l/2).astype(int)),tuple((p+d*l/2).astype(int)),float(r.uniform(.4,1)),int(r.uniform(2,5)),cv2.LINE_AA)
    return 1-(1-x)*(1-(cv2.GaussianBlur(L,(0,0),1.2)*a)[...,None])
def invflash(x,cen,k): y=x.mean(2,keepdims=True); return radial(np.clip(1.15-y*np.float32((.55,.75,.9)),0,1),cen,70,1.0,k)
_sub={}
def sub(txt):
    if txt not in _sub:
        f=ImageFont.truetype(DH,104); im=Image.new('RGBA',(W,340),(0,0,0,0)); d=ImageDraw.Draw(im); d.multiline_text((W//2,170),txt,font=f,fill=(255,255,255,255),anchor='mm',align='center',spacing=16,stroke_width=12,stroke_fill=(17,17,24,255)); a=np.asarray(im).astype(np.float32)/255; _sub[txt]=(a[...,2::-1].copy(),a[...,3:])
    return _sub[txt]
def title(g):
    """제목 화면: 밝은 바탕, 노란 빛살, 큰 제목. g = 제목이 시작되고 지난 장수"""
    k=min(1,g/9); e=1-(1-k)**3; im=Image.new('RGB',(W,H),(255,251,240)); d=ImageDraw.Draw(im,'RGBA'); cx,cy=W//2,860; r=np.random.RandomState(7)
    for i in range(26): th=i/26*6.283+.06+g*.0016; w=.050+.03*r.rand(); R=2400; d.polygon([(cx,cy),(cx+R*np.cos(th-w),cy+R*np.sin(th-w)),(cx+R*np.cos(th+w),cy+R*np.sin(th+w))],fill=(255,205,64,int(70*e)))
    d.ellipse([cx-620,cy-620,cx+620,cy+620],fill=(255,251,240,235))
    sc=1.28-.28*e; f=ImageFont.truetype(BH,int(236*sc)); f2=ImageFont.truetype(BH,int(236*sc))
    for dy,txt in ((-140,'팝콘'),(120,'히어로')):
        y=cy+int(dy*sc); d.text((cx+12,y+14),txt,font=f,fill=(255,196,40,255),anchor='mm'); d.text((cx,y),txt,font=f,fill=(24,22,30,255),anchor='mm')
    if g>=16: a=min(1,(g-16)/8); d.text((cx,cy+430),'매일, 이 마을에서.',font=ImageFont.truetype(DH,86),fill=(24,22,30,int(255*a)),anchor='mm')
    return np.asarray(im)[...,::-1].astype(np.float32)/255
if len(sys.argv)>1 and sys.argv[1]=='title': cv2.imwrite(sys.argv[2],(title(60)*255).astype(np.uint8)); sys.exit()
src,wav,out=sys.argv[1:4]; FIX=sys.argv[4] if len(sys.argv)>4 else None; FXR=set(list(range(0,205))+list(range(1127,1349))); c2=cv2.VideoCapture(FIX) if FIX else None
P=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-i',wav,'-map','0:v','-map','1:a','-c:a','aac','-b:a','192k','-c:v','libx264','-crf','17','-preset','fast','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=subprocess.PIPE)
c=cv2.VideoCapture(src); k=0
while k<NPL+NT:
    if k<NPL:
        ok,im=c.read()
        if c2 is not None and k in FXR: ok2,im2=c2.read(); im=im2 if ok2 else im
        if not ok: print('화면이 모자람',k); break
        if im.shape[0]!=H: im=cv2.resize(im,(W,H),interpolation=cv2.INTER_CUBIC)
        x=bloom(im.astype(np.float32)/255,.8 if CL0<=k else 1.0)
        a=k-A0
        if 0<=a<528:      # 각성 장면
            if 50<=a<84: x=zoom(x,.10*((a-50)/34)**2,(.5,.30))
            g=a-84
            if 0<=g<3: x=zoom(x,.16,(.5,.38))
            elif 3<=g<10: x=zoom(x,.12*(1-(g-3)/7)**1.5,(.5,.38))
            if 0<=g<5: x=x+(.9,.9,.6,.3,.12)[g]*np.float32((1.0,.78,.88))
            g=a-148
            if 0<=g<3: x=x+(.28,.16,.07)[g]*np.float32((.75,.95,1.0))
            if 170<=a<186: x=x+((a-169)/16)**2.2
            if 186<=a<196: x=x+(1-(a-186)/10)**1.6
            g=a-276
            if 0<=g<9: x=zoom(x,.16*(1-g/9)**1.6,(.5,.5))
            if 0<=g<5: x=x+(1.0,.8,.5,.28,.12)[g]*np.float32((.80,.95,1.0))
        g=k-(CL0+KJ)      # 보이드의 발차기
        if g==0: x=invflash(x,(.5,.5),k)
        elif g==1: x=radial(1-(1-x)*(1-.5),(.5,.5),60,.9,k)
        elif 2<=g<9: x=zoom(x,.09*(1-(g-2)/7)**1.5,(.5,.5))
        if CL0+16<=k<CL0+KJ-3: x=lines(x,0.0,26,.35,k//2)
        if CL0+KJ+4<=k<CL0+KJ+22: x=lines(x,0.0,22,.30*(1-(k-CL0-KJ-4)/18),k//2)
        f=k-CO0          # 전투 핵심
        if 0<=f<112:
            if f in(10,11): x=lines(x,0.0,46,.75,f)
            for h,cen in ((15,(.55,.52)),(38,(.55,.45))):
                g=f-h
                if g==0: x=invflash(x,cen,f)
                elif g==1: x=radial(1-(1-x)*(1-.55),cen,70,.9,f)
                elif 2<=g<9: x=zoom(x,.10*(1-(g-2)/7)**1.5,cen); x=radial(x,cen,40,.6*(1-(g-2)/7),f//2)
            if 19<=f<31: x=lines(x,-.95,30,.40,f//2)
            if 43<=f<47: x=lines(x,np.pi/2,44,.7,f)
            g=f-47
            if g==0: x=1-(1-x)*(1-.85)
            elif 1<=g<4: x=1-(1-x)*(1-.5*(1-g/4)); x=zoom(x,.12,(.5,.6))
            elif 4<=g<12: x=zoom(x,.10*(1-(g-4)/8)**1.5,(.5,.6))
        f=k-DV0          # 내리꽂기: 속도선이 모이다 하얗게
        if 0<=f: x=radial(x,(.5,.42),30+2*f,.25+.02*f,f//2); x=zoom(x,.03+.006*f,(.5,.42)); x=x+max(0,(f-14)/11)**1.8
    else:
        g=k-NPL; x=title(g); x=x+(1-g/7)**1.5 if g<7 else x
    x=np.clip(x,0,1); t=k/30
    for a,b,tx in SUBS:
        if a<=t<b: rgb,al=sub(tx); y0=1270; e=min(1,(t-a)/.08,(b-t)/.10+.001); x[y0:y0+340]=x[y0:y0+340]*(1-al*e)+rgb*al*e
    P.stdin.write((x*255).astype(np.uint8).tobytes()); k+=1
P.stdin.close(); P.wait(); print('장수',k)
