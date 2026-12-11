from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
F="/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
SRC="/mnt/user-data/uploads/뉴스쇼츠/클립/"
def grad(im, side="left", amt=220, frac=0.65):
    W,H=im.size; ov=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
    if side=="left":
        for x in range(W): d.line([(x,0),(x,H)],fill=(0,0,0,int(max(0,amt*(1-x/(W*frac))))))
    else:
        for y in range(H): d.line([(0,y),(W,y)],fill=(0,0,0,int(max(0,amt*((y-H*0.35)/(H*0.65))))))
    return Image.alpha_composite(im.convert("RGBA"),ov)
def text(d,xy,t,size,col,anchor="la"):
    d.text(xy,t,font=ImageFont.truetype(F,size),fill=col,stroke_width=max(6,size//11),stroke_fill=(0,0,0),anchor=anchor)
def badge(d,xy,t,size,bg,anchor="la"):
    f=ImageFont.truetype(F,size); b=d.textbbox(xy,t,font=f,anchor=anchor); p=16
    d.rounded_rectangle((b[0]-p,b[1]-p//2,b[2]+p,b[3]+p//2),radius=14,fill=bg); d.text(xy,t,font=f,fill=(255,255,255),anchor=anchor)
def warm(im):
    from PIL import ImageEnhance
    o=Image.new("RGB",im.size,(255,120,30)); im=Image.blend(im,o,0.22); im=ImageEnhance.Contrast(im).enhance(1.15); return ImageEnhance.Color(im).enhance(1.2)
def thermo(d,x,y,h,s=1.0):
    w=int(46*s); d.rounded_rectangle((x-w//2,y,x+w//2,y+h),radius=w//2,fill=(255,255,255),outline=(0,0,0),width=6)
    d.rounded_rectangle((x-w//2+10,y+int(h*0.15),x+w//2-10,y+h),radius=w//2-10,fill=(235,40,30))
    r=int(52*s); d.ellipse((x-r,y+h-20,x+r,y+h-20+2*r),fill=(235,40,30),outline=(0,0,0),width=6)
def cover(path,W,H,cx=0.5,cy=0.5):
    im=Image.open(path).convert("RGB"); r=max(W/im.width,H/im.height); im=im.resize((int(im.width*r)+1,int(im.height*r)+1),Image.LANCZOS)
    x=int((im.width-W)*cx); y=int((im.height-H)*cy); return im.crop((x,y,x+W,y+H))
Y=(255,224,60); R=(255,70,50); Wh=(255,255,255)
# 롱폼 A: 제주 성산일출봉 (실제 사진)
im=warm(cover(SRC+"jeju_seongsan.jpg",1280,720,0.65,0.55))
im=grad(im); d=ImageDraw.Draw(im)
badge(d,(60,70),"관측 사상 처음",40,(220,50,40))
text(d,(56,150),"12월에",110,Wh); text(d,(50,280),"25도?!",190,Y); text(d,(60,520),"범인은 '아기 예수'",76,Wh); thermo(d,1120,120,380,1.3)
im.convert("RGB").save("long_A.jpg",quality=92)
# 롱폼 B: 붉은 태평양(NASA) + 큰 숫자
im=Image.open("/home/claude/news-shorts/jobs/science-elnino-long-01/thumb/bg.png").convert("RGB"); im=im.crop((0,int(im.height*0.08),im.width,im.height)).resize((1280,720)); im=ImageEnhance.Color(im).enhance(1.3)
im=grad(im); d=ImageDraw.Draw(im)
badge(d,(60,70),"2026 슈퍼 엘니뇨",40,(220,50,40))
text(d,(56,150),"바다가",100,Wh); text(d,(50,270),"+3.11℃",170,Y); text(d,(60,500),"12월 25도의 진짜 범인",70,Wh)
im.convert("RGB").save("long_B.jpg",quality=92)
# 쇼츠 A: 제주 사진 세로
im=warm(cover(SRC+"jeju_seongsan.jpg",1080,1920,0.62,0.5))
im=grad(im,"bottom",235); d=ImageDraw.Draw(im)
badge(d,(540,820),"제주 · 12월 5일",52,(220,50,40),"mm"); thermo(d,860,260,420,1.4)
text(d,(540,1020),"12월에",130,Wh,"mm"); text(d,(540,1220),"25도?!",230,Y,"mm"); text(d,(540,1420),"범인은 '아기 예수'",80,Wh,"mm")
im.convert("RGB").save("short_A.jpg",quality=92)
