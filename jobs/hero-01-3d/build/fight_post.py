"""전투 장면 마감(세로): 빛 번짐, 맞는 순간의 섬광과 당김, 자막, 소리. 사용: python3 fight_post.py 영상 소리.wav 출력.mp4 맞는때…"""
import sys,os,subprocess,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
src,wav,out=sys.argv[1:4]; HF=[int(round(float(x)*30)) for x in sys.argv[4].split(',')]; SUBS=eval(sys.argv[5]) if len(sys.argv)>5 else []; W,H=1080,1920; FONT=os.path.dirname(os.path.abspath(__file__))+'/../fonts/DoHyeon-Regular.ttf'; BIG={1,5,6}
def bloom(x):
    b=np.clip((x.max(2)-.87)/.13,0,1)[...,None]*x; s=cv2.resize(b,(W//4,H//4),interpolation=cv2.INTER_AREA); g=sum(cv2.GaussianBlur(s,(0,0),r)*k for r,k in((2.5,.40),(8,.28),(24,.20))); g=cv2.resize(g,(W,H)); return 1-(1-x)*(1-np.clip(g,0,1))
def zoom(x,k,cy=.45):
    a=x.copy()
    for i in range(1,7): z=1+k*i/6; a+=cv2.warpAffine(x,np.float32([[z,0,W/2*(1-z)],[0,z,H*cy*(1-z)]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
    return a/7
def sub(txt):
    f=ImageFont.truetype(FONT,78); im=Image.new('RGBA',(W,200),(0,0,0,0)); d=ImageDraw.Draw(im); d.text((W//2,100),txt,font=f,fill=(255,255,255,255),anchor='mm',stroke_width=9,stroke_fill=(17,17,24,255)); a=np.asarray(im).astype(np.float32)/255; return a[...,2::-1].copy(),a[...,3:]
SI=[(a,b)+sub(t) for a,b,t in SUBS]
P=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-i',wav,'-map','0:v','-map','1:a','-c:a','aac','-b:a','192k','-c:v','libx264','-crf','16','-preset','fast','-pix_fmt','yuv420p','-movflags','+faststart','-shortest',out],stdin=subprocess.PIPE)
c=cv2.VideoCapture(src); k=0
while 1:
    ok,im=c.read()
    if not ok: break
    x=bloom(im.astype(np.float32)/255)
    for i,h in enumerate(HF):
        g=k-h; big=i in BIG
        if 0<=g<2: x=zoom(x,.10 if big else .05); x=1-(1-x)*(1-(.30 if big else .14))
        elif 2<=g<8: x=zoom(x,(.09 if big else .04)*(1-(g-2)/6)**1.5)
    t=k/30
    for a,b,rgb,al in SI:
        if a<=t<b: y0=1385; e=min(1,(t-a)/.10,(b-t)/.12+.001); x[y0:y0+200]=x[y0:y0+200]*(1-al*e)+rgb*al*e
    P.stdin.write((np.clip(x,0,1)*255).astype(np.uint8).tobytes()); k+=1
P.stdin.close(); P.wait(); print('장수',k)
