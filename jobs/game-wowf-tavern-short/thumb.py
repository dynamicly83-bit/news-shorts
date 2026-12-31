"""쇼츠 썸네일: 화려한 노을 장면 + 큰 후킹 문구 (python3 thumb.py [시험])"""
import cv2, numpy as np, os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
J=os.path.dirname(os.path.abspath(__file__)); D='/mnt/user-data/uploads/와우풍경/작업2/'; W,H=1080,1920
F=lambda z:ImageFont.truetype(f'{J}/../../assets/fonts/Pretendard-ExtraBold.otf',z)
WHT,GLD=(255,255,255),(255,221,64)
def bg(k,t,x,y=0,h=1800):
    q=cv2.VideoCapture(D+f'm_{k}.mp4'); q.set(cv2.CAP_PROP_POS_MSEC,t*1000); f=q.read()[1]
    m=np.zeros(f.shape[:2],np.uint8); s=f.shape[1]/640; m[int(210*s):int(242*s),int(265*s):int(295*s)]=255; f=cv2.inpaint(f,m,9,cv2.INPAINT_TELEA)
    w=int(h*9/16); o=cv2.resize(f[y:y+h,x:x+w],(W,H),interpolation=cv2.INTER_LANCZOS4).astype(np.float32)/255
    o=o**.62; g=o.mean(2,keepdims=True); o=np.clip(g+(o-g)*1.45,0,1); o=np.clip((o-.5)*1.12+.53,0,1)
    b=cv2.GaussianBlur(np.clip(o-.62,0,1),(0,0),38); o=1-(1-o)*(1-b*.9)          # 불빛 번짐
    o=np.clip(o*1.0+(o-cv2.GaussianBlur(o,(0,0),2))*.6,0,1); return Image.fromarray((o[...,::-1]*255).astype(np.uint8)).convert('RGBA')
def text(im,rows):
    for r,k,st in ((26,1.3,10),(6,.9,4)):
        q=Image.new('L',im.size,0); d=ImageDraw.Draw(q); [d.text((540,y+4),s,font=F(z),fill=235,anchor='mm',stroke_width=st) for s,z,y,c in rows]; l=Image.new('RGBA',im.size,(24,6,40,0)); l.putalpha(q.filter(ImageFilter.GaussianBlur(r)).point(lambda v,k=k:min(240,int(v*k)))); im.alpha_composite(l)
    d=ImageDraw.Draw(im); [d.text((540,y),s,font=F(z),fill=c,anchor='mm') for s,z,y,c in rows]; return im
HOOK=[('와우 1등 명당',176,400,WHT),('지도에 없습니다',158,580,GLD)]
if __name__=='__main__': text(bg('114.8',.8,925,60,1700),HOOK).convert('RGB').save(J+'/thumb.jpg',quality=95)
