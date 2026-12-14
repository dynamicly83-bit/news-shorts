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
im=panel([("7.6",640,0.5,0.35),("15.5",640,0.5,0.35)]); d=ImageDraw.Draw(im)
tag(d,"33년 맏며느리",30,30,(40,40,40)); tag(d,"사흘 전 뗀 서류",1280-330,30)
y=line(d,420,[("시어머니 ",WH,None),("두 달 모셨더니",Y,None)],100)
line(d,y,[("집 주인 이름",K,Y),("이 바뀌었다",WH,None)],104)
im.convert("RGB").save("thumb/thumb_a.jpg",quality=92)
# B
im=panel([("1.7",640,0.5,0.5),("1.8",640,0.5,0.35)]); d=ImageDraw.Draw(im)
tag(d,"수요일 낮 열두 시",30,30)
y=line(d,420,[("시댁 밥상에 ",WH,None),("내 그릇",Y,None)],104)
line(d,y,[("그 앞에 ",WH,None),("낯선 여자",K,Y)],110)
im.convert("RGB").save("thumb/thumb_b.jpg",quality=92)
# C
im=panel([("11.7",640,0.5,0.5),("11.3",640,0.5,0.35)]); d=ImageDraw.Draw(im)
tag(d,"혼자 사시는 시어머니",30,30,(40,40,40))
y=line(d,420,[("건조대에 ",WH,None),("수저 세 벌",Y,None)],104)
line(d,y,[("누가 ",WH,None),("살림을 차렸다",K,Y)],104)
im.convert("RGB").save("thumb/thumb_c.jpg",quality=92)
