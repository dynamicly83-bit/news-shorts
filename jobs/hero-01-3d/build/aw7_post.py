"""7판 마감: 빛 번짐, 타격 순간의 섬광과 당김, 하얗게 바래는 전환, 자막, 소리 붙이기. 사용: python3 aw7_post.py 영상 소리.wav 출력.mp4"""
import sys,os,subprocess,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
src,wav,out=sys.argv[1:4]; src2=sys.argv[4] if len(sys.argv)>4 else None; NA=278; W,H=1920,1080; HERE=os.path.dirname(os.path.abspath(__file__)); FONT=HERE+'/../fonts/DoHyeon-Regular.ttf'
HIT,POP,B=84,148,276
SUB=[(.20,2.55,'저것도 결국, 한 대임.',92,0),(2.67,3.75,'으아아아!',120,1),(4.87,5.75,'셋.',150,1),(6.40,8.95,'팔 하나에, 다 안 들어감.',92,0),(9.23,10.25,'으아아아아!!',130,1),(12.25,14.30,'그래서, 넘쳤음.',112,0)]
def bloom(x):
    b=np.clip((x.max(2)-.87)/.13,0,1)[...,None]*x; s=cv2.resize(b,(W//4,H//4),interpolation=cv2.INTER_AREA); g=sum(cv2.GaussianBlur(s,(0,0),r)*k for r,k in((2.5,.42),(8,.30),(24,.24))); g=cv2.resize(g,(W,H))*np.float32((.62,.90,1.0)); return 1-(1-x)*(1-np.clip(g,0,1))
def zoom(x,k,cy=.55):
    a=x.copy()
    for i in range(1,7): z=1+k*i/6; a+=cv2.warpAffine(x,np.float32([[z,0,W/2*(1-z)],[0,z,H*cy*(1-z)]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
    return a/7
P=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-i',wav,'-map','0:v','-map','1:a','-c:a','aac','-b:a','192k','-c:v','libx264','-crf','15','-preset','fast','-pix_fmt','yuv420p','-movflags','+faststart','-shortest',out],stdin=subprocess.PIPE)
c=cv2.VideoCapture(src); c2=cv2.VideoCapture(src2) if src2 else None; k=0
while 1:
    ok,im=c.read()
    if c2 is not None:
        ok2,im2=c2.read()
        if ok2 and k<NA: im=im2
    if not ok: break
    if im.shape[0]!=H: im=cv2.resize(im,(W,H),interpolation=cv2.INTER_CUBIC)
    x=bloom(im.astype(np.float32)/255)
    if 50<=k<HIT: x=zoom(x,.10*((k-50)/34)**2,.25)
    g=k-HIT
    if 0<=g<3: x=zoom(x,.16,.35)
    elif 3<=g<10: x=zoom(x,.12*(1-(g-3)/7)**1.5,.35)
    g2=k-(HIT+30)
    if 0<=g2<5: x=zoom(x,.06*(1-g2/5),.45)
    if 0<=g<5: x=x+(.9,.9,.6,.3,.12)[g]*np.float32((1.0,.78,.88))
    g=k-POP
    if 0<=g<3: x=x+(.28,.16,.07)[g]*np.float32((.75,.95,1.0))
    if 170<=k<186: x=x+((k-169)/16)**2.2
    if 186<=k<196: x=x+(1-(k-186)/10)**1.6
    g=k-B
    if 0<=g<9: x=zoom(x,.16*(1-g/9)**1.6)
    if 0<=g<5: x=x+(1.0,.8,.5,.28,.12)[g]*np.float32((.80,.95,1.0))
    o=(np.clip(x,0,1)*255).astype(np.uint8); t=k/30
    for a,b,tx,sz,sc in SUB:
        if a<=t<b: p=Image.fromarray(o[...,::-1]); d=ImageDraw.Draw(p); d.text((960,960),tx,font=ImageFont.truetype(FONT,sz),fill=(255,255,255) if sc else (255,240,176),anchor='mm',stroke_width=11,stroke_fill=(18,16,26)); o=np.asarray(p)[...,::-1].copy()
    P.stdin.write(o.tobytes()); k+=1
P.stdin.close(); print(k,P.wait())
