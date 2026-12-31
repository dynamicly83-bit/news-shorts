"""6판 마감: 빛 번짐, 폭발 순간의 섬광과 당김, 소리. 사용: python3 aw6_post.py 그림폴더|영상 출력.mp4 [소리 없는 시험이면 0]"""
import sys,os,subprocess,numpy as np,cv2,glob
src,out=sys.argv[1],sys.argv[2]; BURST=42; W,H=1920,1080
def frames():
    if os.path.isdir(src):
        for p in sorted(glob.glob(src+'/*.jpg')): yield int(os.path.basename(p)[:-4]),cv2.imread(p)
    else:
        c=cv2.VideoCapture(src); k=0
        while 1:
            ok,im=c.read()
            if not ok: break
            yield k,im; k+=1
def bloom(x):
    b=np.clip((x.max(2)-.87)/.13,0,1)[...,None]*x; s=cv2.resize(b,(W//4,H//4),interpolation=cv2.INTER_AREA); g=sum(cv2.GaussianBlur(s,(0,0),r)*k for r,k in((2.5,.42),(8,.30),(24,.24))); g=cv2.resize(g,(W,H))*np.float32((.62,.90,1.0)); return 1-(1-x)*(1-np.clip(g,0,1))
def zoom(x,k):
    a=x.copy()
    for i in range(1,7): z=1+k*i/6; a+=cv2.warpAffine(x,np.float32([[z,0,W/2*(1-z)],[0,z,H*.55*(1-z)]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
    return a/7
snd=len(sys.argv)<4
cmd=['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-']+(['-ss','12.17','-t','4.0','-i','/home/claude/w/v9.mp4','-map','0:v','-map','1:a','-af','afade=t=in:d=0.25,afade=t=out:st=3.5:d=0.5','-c:a','aac','-b:a','192k'] if snd else [])+['-c:v','libx264','-crf','15','-preset','fast','-pix_fmt','yuv420p','-movflags','+faststart','-shortest',out]
P=subprocess.Popen(cmd,stdin=subprocess.PIPE); n=0
for k,im in frames():
    if im.shape[0]!=H: im=cv2.resize(im,(W,H),interpolation=cv2.INTER_CUBIC)
    x=im.astype(np.float32)/255; x=bloom(x); g=k-BURST
    if 0<=g<9: x=zoom(x,.16*(1-g/9)**1.6)
    if 0<=g<5: x=x+(1.0,.8,.5,.28,.12)[g]*np.float32((.80,.95,1.0))
    if -3<=g<0: x=x*(1-.0*g)   # 폭발 직전은 그대로 (어둡게 하지 않음)
    P.stdin.write((np.clip(x,0,1)*255).astype(np.uint8).tobytes()); n+=1
P.stdin.close(); print(n,P.wait())
