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
im=panel([("1.11",640,0.5,0.4),("1.14",640,0.5,0.35)]); d=ImageDraw.Draw(im)
tag(d,"6개월 치매 간병",30,30); tag(d,"칠순 잔치 그날",1280-330,30,(40,40,40))
y=line(d,420,[("치매라던 시어머니, ",WH,None),("큰 화면",Y,None)],96)
line(d,y,[("멀쩡히 ",WH,None),("웃고 있었다",K,Y)],110)
im.convert("RGB").save("thumb/thumb2_a.jpg",quality=92)
# B
im=panel([("16.9",640,0.5,0.35),("1.12",640,0.5,0.4)]); d=ImageDraw.Draw(im)
tag(d,"며느리 6개월 간병의 진실",30,30)
y=line(d,410,[("\"정신 놓고 살아야",Y,None)],100)
line(d,y,[("며느리가 ",WH,None),("못 건들지",R,None),("\"",Y,None)],110)
im.convert("RGB").save("thumb/thumb2_b.jpg",quality=92)
# C
im=panel([("4.12",640,0.5,0.4),("10.3",640,0.4,0.35)]); d=ImageDraw.Draw(im)
tag(d,"며느리는 버스에서 울고",30,30,(40,40,40)); tag(d,"시어머니는…",1280-300,30)
y=line(d,420,[("치매인 척 6개월",WH,None)],100)
line(d,y,[("며느리만 가면 ",Y,None),("드라마 보며 깔깔",K,Y)],100)
im.convert("RGB").save("thumb/thumb2_c.jpg",quality=92)
