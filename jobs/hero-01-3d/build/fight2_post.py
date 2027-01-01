"""전투 핵심 3.7초 마감(세로): 빛 번짐, 맞는 순간의 번쩍임(한 장 뒤집힘)·당김, 속도선. 사용: python3 fight2_post.py 영상 소리.wav 출력.mp4"""
import sys,subprocess,numpy as np,cv2
src,wav,out=sys.argv[1:4]; W,H=1080,1920; H1,H2,H3=15,38,47; rs=np.random.RandomState(4)
def bloom(x):
    b=np.clip((x.max(2)-.88)/.12,0,1)[...,None]*x; s=cv2.resize(b,(W//4,H//4),interpolation=cv2.INTER_AREA); g=sum(cv2.GaussianBlur(s,(0,0),r)*k for r,k in((2.5,.36),(8,.24),(24,.16))); g=cv2.resize(g,(W,H)); return 1-(1-x)*(1-np.clip(g,0,1))
def zoom(x,k,c=(.5,.45)):
    a=x.copy()
    for i in range(1,7): z=1+k*i/6; a+=cv2.warpAffine(x,np.float32([[z,0,W*c[0]*(1-z)],[0,z,H*c[1]*(1-z)]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
    return a/7
def radial(x,c,n,a,seed):
    """가운데로 모이는 속도선"""
    r=np.random.RandomState(seed); L=np.zeros((H,W),np.float32); cx,cy=W*c[0],H*c[1]
    for i in range(n):
        th=r.uniform(0,6.283); r0=r.uniform(.30,.55)*H; r1=r0+r.uniform(.25,.7)*H; p0=(int(cx+np.cos(th)*r0),int(cy+np.sin(th)*r0)); p1=(int(cx+np.cos(th)*r1),int(cy+np.sin(th)*r1)); cv2.line(L,p0,p1,float(r.uniform(.5,1)),int(r.uniform(2,7)),cv2.LINE_AA)
    return 1-(1-x)*(1-(cv2.GaussianBlur(L,(0,0),1.2)*a)[...,None])
def lines(x,ang,n,a,seed):
    """한 방향으로 그어지는 속도선"""
    r=np.random.RandomState(seed); L=np.zeros((H,W),np.float32); d=np.array([np.cos(ang),np.sin(ang)])
    for i in range(n):
        p=np.array([r.uniform(-.1,1.1)*W,r.uniform(-.1,1.1)*H]); l=r.uniform(.15,.5)*H; cv2.line(L,tuple((p-d*l/2).astype(int)),tuple((p+d*l/2).astype(int)),float(r.uniform(.4,1)),int(r.uniform(2,5)),cv2.LINE_AA)
    return 1-(1-x)*(1-(cv2.GaussianBlur(L,(0,0),1.2)*a)[...,None])
P=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-i',wav,'-map','0:v','-map','1:a','-c:a','aac','-b:a','192k','-c:v','libx264','-crf','16','-preset','fast','-pix_fmt','yuv420p','-movflags','+faststart','-shortest',out],stdin=subprocess.PIPE)
c=cv2.VideoCapture(src); k=0
while 1:
    ok,im=c.read()
    if not ok: break
    x=bloom(im.astype(np.float32)/255)
    if k in(10,11): x=lines(x,0.0,46,.75,k)                                  # 사라져 달려듦
    for h,cen in ((H1,(.55,.52)),(H2,(.55,.45))):
        g=k-h
        if g==0: y=x.mean(2,keepdims=True); x=np.clip(1.15-y*np.float32((.55,.75,.9)),0,1); x=radial(x,cen,70,1.0,k)     # 한 장: 밝기가 뒤집힌 번쩍임
        elif g==1: x=1-(1-x)*(1-.55); x=radial(x,cen,70,.9,k)
        elif 2<=g<9: x=zoom(x,.10*(1-(g-2)/7)**1.5,cen); x=radial(x,cen,40,.6*(1-(g-2)/7),k//2)
    if 19<=k<31: x=lines(x,-.95,30,.40,k//2)                                 # 날아감
    if 43<=k<47: x=lines(x,np.pi/2,44,.7,k)                                  # 떨어짐
    g=k-H3
    if g==0: x=1-(1-x)*(1-.85)
    elif 1<=g<4: x=1-(1-x)*(1-.5*(1-g/4)); x=zoom(x,.12,(.5,.6))
    elif 4<=g<12: x=zoom(x,.10*(1-(g-4)/8)**1.5,(.5,.6))
    P.stdin.write((np.clip(x,0,1)*255).astype(np.uint8).tobytes()); k+=1
P.stdin.close(); P.wait(); print('장수',k)
