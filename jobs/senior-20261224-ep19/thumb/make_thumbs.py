from PIL import Image, ImageDraw, ImageFont
F="/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
W,H=1280,720
def cover(p,w,h,cx=0.5,cy=0.4):
    im=Image.open(f"images/{p}.jpg").convert("RGB"); r=max(w/im.width,h/im.height)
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
def tag(d,txt,x=None,y=None,bg=(230,30,30)):
    # 시니어용: 꼬리표를 화면 가운데에 크게 (뒤 그림은 가려져도 됨)
    f=font(66); w=d.textlength(txt,font=f); x=(W-w)/2-40; y=270
    d.rounded_rectangle((x,y,x+w+80,y+104),20,fill=bg,outline=(255,255,255),width=5); d.text((W/2,y+50),txt,font=f,fill=WH,anchor="mm")
# A: 딸 + 오빠
im=panel([("s1_l9",640,0.5,0.3),("s1_l11",640,0.5,0.3)]); d=ImageDraw.Draw(im)
tag(d,"아버지 장례 한 달 뒤")
y=line(d,420,[("\"아버지 뜻이었어. ",WH,None),("넌 관여하지 마",Y,None),("\"",WH,None)],84)
line(d,y,[("12년 동안 ",WH,None),("나만 몰랐다",K,Y)],100)
im.convert("RGB").save("thumb/thumb_a.jpg",quality=92)
# B: 서류 + 아파트
im=panel([("s5_l13",640,0.5,0.4),("s5_l20",640,0.5,0.35)]); d=ImageDraw.Draw(im)
tag(d,"천 원짜리 서류 한 장",bg=(40,40,40))
y=line(d,420,[("\"이 집 주인이 ",WH,None),("왜 오빠야?",Y,None),("\"",WH,None)],92)
line(d,y,[("7억 받은 오빠, 지금은 ",WH,None),("15억",K,Y)],96)
im.convert("RGB").save("thumb/thumb_b.jpg",quality=92)
# C: 두 밥상 + 딸
im=panel([("s2_l4",640,0.5,0.35),("s6_l8",640,0.5,0.3)]); d=ImageDraw.Draw(im)
tag(d,"명절마다 밥상이 두 개")
y=line(d,420,[("\"딸은 공부시켜 봐야 ",WH,None),("남의 집 식구",Y,None),("\"",WH,None)],80)
line(d,y,[("등록금 0원 딸의 ",WH,None),("선택",K,Y)],100)
im.convert("RGB").save("thumb/thumb_c.jpg",quality=92)
