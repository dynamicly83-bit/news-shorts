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
# A: 이불 던지는 시어머니 + 솜 속 통장
im=panel([("9.8",640,0.5,0.35),("12.10",640,0.5,0.5)]); d=ImageDraw.Draw(im)
tag(d,"동서는 금반지, 나는…",30,30,(40,40,40)); tag(d,"솜 속에서 나온 것",1280-380,30)
y=line(d,420,[("\"이거나 가져가라\" ",WH,None),("낡은 솜이불",Y,None)],96)
line(d,y,[("뜯어 보니 ",WH,None),("1,500만 원",K,Y)],110)
im.convert("RGB").save("thumb/thumb_a.jpg",quality=92)
# B: 동서 웃음 + 우는 며느리
im=panel([("9.10",640,0.5,0.35),("13.10",640,0.5,0.4)]); d=ImageDraw.Draw(im)
tag(d,"12년 맏며느리",30,30)
y=line(d,410,[("\"형님은 ",WH,None),("이불이네요",Y,None),("\"",WH,None)],100)
line(d,y,[("그 이불 속 ",WH,None),("시어머니 편지",R,None)],110)
im.convert("RGB").save("thumb/thumb_b.jpg",quality=92)
# C: 반지 끼워주는 시어머니 + 동서
im=panel([("21.11",640,0.5,0.4),("21.10",640,0.5,0.35)]); d=ImageDraw.Draw(im)
tag(d,"가족회의 그날",30,30,(40,40,40)); tag(d,"금반지의 행방",1280-310,30)
y=line(d,420,[("\"그 돈, ",WH,None),("내가 줬다",Y,None),("\"",WH,None)],100)
line(d,y,[("동서가 판 반지는 ",WH,None),("며느리 손에",K,Y)],100)
im.convert("RGB").save("thumb/thumb_c.jpg",quality=92)
