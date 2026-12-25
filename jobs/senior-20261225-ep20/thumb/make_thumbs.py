from PIL import Image, ImageDraw, ImageFont, ImageEnhance
F="/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
W,H=1280,720
Y,WH,R,K=(255,226,40),(255,255,255),(230,30,30),(0,0,0)
font=lambda s: ImageFont.truetype(F,s,index=1)
def cover(p,w,h,zoom=1.0,cx=0.5,cy=0.4,b=1.12):
    im=Image.open(p if "/" in p else f"images/{p}.jpg").convert("RGB"); r=max(w/im.width,h/im.height)*zoom
    im=im.resize((int(im.width*r)+1,int(im.height*r)+1),Image.LANCZOS); x=int((im.width-w)*cx); y=int((im.height-h)*cy)
    im=im.crop((x,y,x+w,y+h)); return ImageEnhance.Color(ImageEnhance.Brightness(im).enhance(b)).enhance(1.1)
def up(im,n):   # 얼굴이 글자에 가리지 않게 그림을 위로
    o=Image.new("RGB",im.size); o.paste(im,(0,-n)); return o
def panel(ps,ups):
    im=Image.new("RGB",(W,H)); x=0; cuts=[]
    for a,u in zip(ps,ups):
        im.paste(up(cover(a[0],a[1],H,*a[2:]),u),(x,0)); x+=a[1]; cuts.append(x)
    d=ImageDraw.Draw(im)
    for c in cuts[:-1]: d.rectangle((c-4,0,c+4,H),fill=WH)
    ov=Image.new("RGBA",(W,H)); od=ImageDraw.Draw(ov)
    for y in range(330,H): od.line([(0,y),(W,y)],fill=(0,0,0,int(225*min(1,(y-330)/190))))
    return Image.alpha_composite(im.convert("RGBA"),ov)
def tag(d,t,bg=R,y=318):
    f=font(66); w=d.textlength(t,font=f); d.rounded_rectangle(((W-w)/2-38,y,(W+w)/2+38,y+100),20,fill=bg,outline=WH,width=5); d.text((W/2,y+48),t,font=f,fill=WH,anchor="mm")
def line(d,y,parts,size,maxw=1230):
    f=font(size)
    while sum(d.textlength(t,font=f) for t,_,_ in parts)>maxw: size-=2; f=font(size)
    x=(W-sum(d.textlength(t,font=f) for t,_,_ in parts))/2
    for t,c,box in parts:
        w=d.textlength(t,font=f)
        if box: d.rectangle((x-10,y+size*.22,x+w+10,y+size*1.36),fill=box)
        d.text((x,y),t,font=f,fill=c,stroke_width=0 if box else 9,stroke_fill=K); x+=w
    return y+size*1.26
def make(n,ps,t,bg,l1,l2,s1=92,s2=112,ups=(0,0)):
    im=panel(ps,ups); d=ImageDraw.Draw(im); tag(d,t,bg); y=line(d,414,l1,s1); line(d,y+4,l2,s2); im.convert("RGB").save(f"thumb/thumb_{n}.jpg",quality=93)
make("a",[("thumb/src_a.jpg",640,1.0,.5,0,1.25),("s7_l8",640,1.0,.5,0)],"남편이 보낸 이혼 소장",R,
     [("벌써 ",WH,None),("여섯 번째",K,Y)],[("아내가 꺼낸 ",WH,None),("보자기 하나",Y,None)],108,104,(70,110))
make("b",[("s11_l2",640,1.0,.5,0),("s11_l7",640,1.0,.55,0,1.2)],"법정에 선 그 여자",R,
     [("\"한 번도 ",WH,None),("만난 적 없어요",Y,None),("\"",WH,None)],[("접힌 ",WH,None),("종이 한 장",K,Y),("을 펴자",WH,None)],96,104,(110,40))
make("c",[("s6_l9",640,1.0,.25,0),("hf_out/6.14.jpg",640,1.0,.12,0)],"딸의 상견례 날",R,
     [("\"이 사람이 ",WH,None),("좀 아픕니다",Y,None),("\"",WH,None)],[("사돈 앞 ",WH,None),("남편의 거짓말",K,Y)],96,104,(90,110))
# 쇼츠 표지: 위쪽 글자, 아래쪽 얼굴
SW,SH=1080,1920
im=Image.new("RGB",(SW,SH)); im.paste(cover("s11_l2",SW,1180,1.0,.52,0),(0,740)); im=im.convert("RGBA")
ov=Image.new("RGBA",(SW,SH)); od=ImageDraw.Draw(ov)
for y in range(740,900): od.line([(0,y),(SW,y)],fill=(0,0,0,int(255*(1-(y-740)/160))))
im=Image.alpha_composite(im,ov); d=ImageDraw.Draw(im)
f=font(84); t="법정에 선 그 여자"; w=d.textlength(t,font=f)
d.rounded_rectangle(((SW-w)/2-42,210,(SW+w)/2+42,342),24,fill=R,outline=WH,width=6); d.text((SW/2,274),t,font=f,fill=WH,anchor="mm")
d.text((SW/2,450),"\"한 번도",font=font(140),fill=WH,anchor="mm",stroke_width=9,stroke_fill=K)
f=font(142); t="만난 적 없어요\""; w=d.textlength(t,font=f)
d.rectangle(((SW-w)/2-22,550,(SW+w)/2+22,730),fill=Y); d.text((SW/2,640),t,font=f,fill=K,anchor="mm")
im.convert("RGB").save("thumb/short1_thumb.jpg",quality=93)
