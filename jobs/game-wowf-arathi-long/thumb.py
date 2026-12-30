from render import *
from PIL import ImageFilter
def cov(p,w,h,cx,z=1):
    m=Image.open(p).convert('RGB');k=max(w/m.width,h/m.height)*z;m=m.resize((int(m.width*k),int(m.height*k)),Image.LANCZOS);x=int(min(m.width-w,max(0,m.width*cx-w/2)));m=m.crop((x,0,x+w,h));return ImageEnhance.Color(ImageEnhance.Brightness(m).enhance(1.22)).enhance(1.15)
def out(im,x,y,s,f,c='white',o=(18,18,26),w=16):
    sh=Image.new('RGBA',im.size,(0,0,0,0));ImageDraw.Draw(sh).text((x+6,y+10),s,font=F(f),fill=(0,0,0,170),anchor='mm',stroke_width=w,stroke_fill=(0,0,0,170));im.paste(sh.filter(ImageFilter.GaussianBlur(9)),(0,0),sh.filter(ImageFilter.GaussianBlur(9)));ImageDraw.Draw(im).text((x,y),s,font=F(f),fill=c,anchor='mm',stroke_width=w,stroke_fill=o)
def ypill(im,x,y,parts,f):
    d=ImageDraw.Draw(im);g=F(f);w=sum(g.getlength(p) for p,_ in parts);h=f*1.2;d.rounded_rectangle((x-w/2-60,y-h/2-10,x+w/2+60,y+h/2+10),46,fill=(18,18,26),outline=(255,210,40),width=10);q=x-w/2
    for p,c in parts: d.text((q,y),p,font=g,fill=c,anchor='lm');q+=g.getlength(p)
N78=[('호드 78',(255,96,80)),(' : ','white'),('22 얼라',(120,180,255))]
W,HH=1920,1080
im=cov('horde.png',W,HH,.62);a=cov('ally.png',W,HH,.62)
m=Image.new('L',(W,HH),0);ImageDraw.Draw(m).polygon([(0,0),(1040,0),(880,HH),(0,HH)],fill=255)
a2=Image.new('RGB',(W,HH));q=cov('ally.png',1100,HH,.51);a2.paste(q,(0,0));h2=Image.new('RGB',(W,HH));h2.paste(cov('horde.png',1100,HH,.43),(820,0));im=Image.composite(a2,h2,m);ImageDraw.Draw(im).line((1040,0,880,HH),fill='white',width=14)
d=ImageDraw.Draw(im);pill(d,960,475,'WOW FOREVER · 아라시 분석',46,(24,30,52),px=40,py=14)
out(im,960,640,'실력은 똑같은데?',215);ypill(im,960,835,N78,112);out(im,960,985,'왜 얼라만 질까',92,(255,70,55),'white',10)
im.save('thumb.jpg',quality=93)
m=base().copy();d=ImageDraw.Draw(m)
r=random.Random(2)
b=base(0).copy();k=1920/1080;im=b.resize((1920,1920),Image.LANCZOS).crop((430,0,1510,1920));d=ImageDraw.Draw(im)
def dots(x,y,c,n,sx,sy):
    for _ in range(n): a,bb=x+r.gauss(0,sx),y+r.gauss(0,sy);d.ellipse((a-34,bb-34,a+34,bb+34),fill=c,outline='white',width=8)
dots(400,430,B,14,150,85);dots(560,1500,H,14,150,75)
for y0,y1,c in((560,690,B),(1390,1260,H)):
    s=1 if y1>y0 else -1;d.polygon([(470,y0),(550,y0),(550,y1),(600,y1),(510,y1+75*s),(420,y1),(470,y1)],fill=c,outline='white',width=8)
pill(d,510,300,'WOW FOREVER · 아라시',48,(24,30,52));out(im,510,900,'2.6초 차이?',172);ypill(im,510,1070,[('78',(255,96,80)),(' : ','white'),('22',(120,180,255))],100)
im.save('thumb_short.jpg',quality=93)
