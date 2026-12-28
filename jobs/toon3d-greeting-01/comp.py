import subprocess,numpy as np,math,glob
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H=1080,1920; FPS=24; N=len(glob.glob('fr/*.jpg')); D=N/FPS
F=lambda s:ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc',s,index=1)
f38,f44,f52,f120=F(38),F(44),F(52),F(120)
def lerp(t,ks):
    for (a,x),(b,y) in zip(ks,ks[1:]):
        if t<=b: return x+(y-x)*max(0,(t-a)/(b-a))
    return ks[-1][1]
KH=[(0,1),(7.0,1),(7.15,.72),(8.25,.72),(8.4,.45),(10.35,.45),(10.5,.2),(12.1,.2),(12.3,0),(17.1,0),(17.4,.35),(30,.35)]
MP=[(0,.3),(9.4,.3),(11.8,1),(17,1),(17.3,.55),(30,.55)]
SH=[(0,1),(6.2,1),(6.35,.97),(30,.97)]
def bar(d,x,y,w,name,hp,mp,col):
    d.rounded_rectangle((x,y,x+w,y+124),20,fill=(18,20,34,225),outline=col+(255,),width=5); d.text((x+22,y+4),name,font=f38,fill=(255,255,255))
    d.rounded_rectangle((x+18,y+58,x+w-18,y+90),9,fill=(60,20,20,255)); c=(70,215,80) if hp>.5 else (250,190,40) if hp>.25 else (240,60,50)
    if hp>.01: d.rounded_rectangle((x+18,y+58,x+18+(w-36)*hp,y+90),9,fill=c)
    d.rounded_rectangle((x+18,y+96,x+w-18,y+112),6,fill=(20,26,60,255))
    if mp>.01: d.rounded_rectangle((x+18,y+96,x+18+(w-36)*mp,y+112),6,fill=(70,130,255))
def ctext(d,x,y,t,f,c,s=8): d.text((x,y),t,font=f,fill=c,anchor='mm',stroke_width=s,stroke_fill=(10,10,20))
def bubble(d,x,y,t,f,k=1):
    w=d.textlength(t,font=f)/2+44; d.rounded_rectangle((x-w,y-62,x+w,y+62),44,fill=(255,255,255,245),outline=(25,25,40),width=6); d.polygon([(x-20,y+58),(x+26,y+58),(x+4,y+100)],fill=(255,255,255,245)); d.text((x,y-4),t,font=f,fill=(25,25,40),anchor='mm')
def ui(t):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); top=250
    bar(d,60,top,460,'전사',lerp(t,KH),0.0 if t>12.2 and t<17 else .6,(200,155,110)); bar(d,560,top,460,'사제',1,lerp(t,MP),(255,255,255))
    if 5.6<=t<9.2 or 12<=t<14:
        d.rounded_rectangle((230,396,850,502),18,fill=(18,20,34,225),outline=(220,60,50,255),width=5); d.text((540,426),'해골 대장  ??',font=f38,fill=(255,120,100),anchor='mm'); d.rounded_rectangle((250,456,830,486),9,fill=(60,20,20)); d.rounded_rectangle((250,456,250+580*lerp(t,SH),486),9,fill=(225,50,45))
    if .5<t<1.6 or 1.9<t<3.0: bubble(d,700,640,'안녕하세요!',f52)
    if 4.3<t<5.5: bubble(d,760,480,'…'if t<4.9 else '… …',F(80))
    for a,v in ((7.05,'-1,284'),(8.3,'-1,310'),(10.4,'-1,207'),(12.1,'-1,496')):
        if a<t<a+.8:
            u=(t-a)/.8; x={7.05:380,8.3:380,10.4:640,12.1:400}[a]; ctext(d,x,(800 if a!=10.4 else 700)-130*u,v,f120 if u>.12 else F(150),(255,70,50),10)
    if 9.4<t<11.9:
        u=(t-9.4)/2.5; d.rounded_rectangle((190,1370,890,1450),18,fill=(18,20,34,235),outline=(240,205,110),width=5); d.rounded_rectangle((202,1382,202+676*u,1438),12,fill=(70,140,255)); ctext(d,540,1408,'물 마시는 중…',f44,(255,255,255),5)
    if 13.0<t<14: ctext(d,540,640,'전사 님이 죽었습니다',F(76),(255,80,60),9)
    if 14.5<t<17:
        y=1010; d.rounded_rectangle((110,y,970,y+330),30,fill=(18,20,34,240),outline=(240,205,110),width=7); d.text((540,y+90),'사제 님이 당신을',font=f52,fill=(255,255,255),anchor='mm'); d.text((540,y+155),'부활시키려고 합니다',font=f52,fill=(255,215,90),anchor='mm')
        pr=16.55<t<16.8
        d.rounded_rectangle((160,y+215,520,y+300),16,fill=(235,70,55) if pr else (170,35,30),outline=(250,215,120),width=4); d.text((340,y+256),'수락',font=f44,fill=(255,235,190),anchor='mm'); d.rounded_rectangle((560,y+215,920,y+300),16,fill=(70,72,86),outline=(150,150,165),width=4); d.text((740,y+256),'거절',font=f44,fill=(215,215,225),anchor='mm')
        e=lambda q:1-(1-min(1,max(0,q)))**3; q=e((t-15.4)/1.0); cx,cy=960-560*q,1700-430*q; d.polygon([(cx,cy),(cx,cy+78),(cx+20,cy+60),(cx+36,cy+92),(cx+52,cy+84),(cx+36,cy+54),(cx+62,cy+54)],fill=(255,255,255),outline=(10,10,20),width=5)
    if 18.8<t<20.6: bubble(d,560,560,'안녕하세요!!!',f52)
    return im
A=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','snd.wav','-r','24','-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart','out.mp4'],stdin=subprocess.PIPE)
import os
HIT=(7.05,8.3,10.4,12.1)
for i in range(N):
    t=i/FPS; b=Image.open(f'fr/{i:04d}.jpg').resize((W,H),Image.LANCZOS)
    for h in HIT:
        if h<=t<h+.22: k=int(16*(1-(t-h)/.22)); b=b.transform((W,H),Image.AFFINE,(1,0,k*(-1)**i,0,1,k*.6*(-1)**(i//2)),fillcolor=(120,170,90))
    if 14<=t<17: g=b.convert('L').convert('RGB'); b=Image.blend(b,g,.45)
    if 17<=t<17.6: b=Image.blend(b,Image.new('RGB',(W,H),(255,248,205)),.85*(1-(t-17)/.6))
    o=ui(t); b.paste(o,(0,0),o); A.stdin.write(b.tobytes())
A.stdin.close(); A.wait()
