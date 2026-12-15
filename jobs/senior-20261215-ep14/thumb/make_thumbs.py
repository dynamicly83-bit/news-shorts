from PIL import Image, ImageDraw, ImageFont
F="/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
W,H=1280,720
def cover(p,w,h,cx=0.5,cy=0.4):
    im=Image.open(f"hf_out/{p}.jpg").convert("RGB"); r=max(w/im.width,h/im.height)
    im=im.resize((int(im.width*r)+1,int(im.height*r)+1)); x=int((im.width-w)*cx); y=int((im.height-h)*cy)
    return im.crop((x,y,x+w,y+h))
def font(s): return ImageFont.truetype(F,s,index=1)
def line(d,y,parts,size,maxw=1220):
    # parts: [(text, color, box)] box=배경색 or None
    f=font(size)
    while sum(d.textlength(t,font=f) for t,_,_ in parts)>maxw: size-=4; f=font(size)
    x=(W-sum(d.textlength(t,font=f) for t,_,_ in parts))/2
    for t,c,box in parts:
        w=d.textlength(t,font=f)
        if box: d.rectangle((x-10,y+size*0.12,x+w+10,y+size*1.22),fill=box)
        d.text((x,y),t,font=f,fill=c,stroke_width=0 if box else 10,stroke_fill=(0,0,0)); x+=w
    return y+size*1.25
def panel(pairs):
    im=Image.new("RGB",(W,H)); x=0
    for p,w,cx,cy in pairs:
        im.paste(cover(p,w,H,cx,cy),(x,0)); x+=w
    d=ImageDraw.Draw(im)
    xx=0
    for p,w,_,_ in pairs[:-1]: xx+=w; d.rectangle((xx-3,0,xx+3,H),fill=(255,255,255))
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
    for y in range(H//2,H): od.line([(0,y),(W,y)],fill=(0,0,0,int(230*(y-H//2)/(H//2))))
    return Image.alpha_composite(im.convert("RGBA"),ov)
Y,WH,R,K=(255,226,40),(255,255,255),(255,52,52),(0,0,0)
def tag(d,txt,x,y,bg=(255,52,52)):
    f=font(40); w=d.textlength(txt,font=f); d.rounded_rectangle((x,y,x+w+36,y+64),12,fill=bg); d.text((x+18,y+4),txt,font=f,fill=WH)
# A
im=panel([("1.1",640,0.5,0.35),("17.5",640,0.5,0.5)]); d=ImageDraw.Draw(im)
tag(d,"남편 사십구재 날",30,30,(40,40,40))
y=line(d,420,[("\"엄마, ",WH,None),("도장만 찍으세요",Y,None),("\"",WH,None)],96)
line(d,y,[("엄마가 꺼낸 ",WH,None),("녹음기",K,Y)],110)
im.convert("RGB").save("thumb/thumb_a.jpg",quality=92)
# B
im=panel([("1.10",640,0.5,0.35),("1.15",640,0.5,0.5)]); d=ImageDraw.Draw(im)
tag(d,"재생 버튼을 누르자",30,30)
y=line(d,420,[("녹음기 속 ",WH,None),("아버지 목소리",Y,None)],100)
line(d,y,[("큰아들이 ",WH,None),("얼어붙었다",K,Y)],108)
im.convert("RGB").save("thumb/thumb_b.jpg",quality=92)
# C
im=panel([("8.4",640,0.5,0.35),("7.8",640,0.5,0.35)]); d=ImageDraw.Draw(im)
tag(d,"삼우제 날 밤",30,30,(40,40,40))
y=line(d,420,[("엄마 몰래 ",WH,None),("요양원 예약",Y,None)],104)
line(d,y,[("식탁 위엔 ",WH,None),("집 시세표",K,Y)],104)
im.convert("RGB").save("thumb/thumb_c.jpg",quality=92)
