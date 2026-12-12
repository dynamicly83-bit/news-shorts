from PIL import Image, ImageDraw, ImageFont
F="/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
W,H=1080,1920
def cover(p,w,h,cx=0.5,cy=0.4):
    im=Image.open(f"hf_out/{p}.jpg").convert("RGB"); r=max(w/im.width,h/im.height)
    im=im.resize((int(im.width*r)+1,int(im.height*r)+1)); x=int((im.width-w)*cx); y=int((im.height-h)*cy)
    return im.crop((x,y,x+w,y+h))
font=lambda s: ImageFont.truetype(F,s,index=1)
Y,WH,R,K=(255,226,40),(255,255,255),(255,52,52),(0,0,0)
def line(d,y,parts,size,maxw=820,cx=470):
    f=font(size)
    while sum(d.textlength(t,font=f) for t,_,_ in parts)>maxw: size-=4; f=font(size)
    x=cx-sum(d.textlength(t,font=f) for t,_,_ in parts)/2
    for t,c,box in parts:
        w=d.textlength(t,font=f)
        if box: d.rectangle((x-12,y+size*0.12,x+w+12,y+size*1.22),fill=box)
        d.text((x,y),t,font=f,fill=c,stroke_width=0 if box else 12,stroke_fill=K); x+=w
    return y+size*1.28
def tag(d,txt,y,bg):
    f=font(52); w=d.textlength(txt,font=f); x=470-(w+40)/2
    d.rounded_rectangle((x,y,x+w+40,y+82),14,fill=bg); d.text((x+20,y+6),txt,font=f,fill=WH)
def make(top,bot,tg,l1,l2,out):
    im=Image.new("RGB",(W,H)); im.paste(cover(top[0],W,960,0.5,top[1]),(0,0)); im.paste(cover(bot[0],W,960,0.5,bot[1]),(0,960))
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
    for y in range(640,1380): a=int(215*min(1,(1-abs(y-1010)/370)*1.6)); od.line([(0,y),(W,y)],fill=(0,0,0,a))
    im=Image.alpha_composite(im.convert("RGBA"),ov); d=ImageDraw.Draw(im)
    tag(d,tg[0],720,tg[1]); y=line(d,830,l1,120); line(d,y,l2,130)
    im.convert("RGB").save(out,quality=92)
make(("1.11",0.35),("1.14",0.35),("시어머니 칠순 잔치 그날",R),
     [("치매라던 ",WH,None),("시어머니",Y,None)],[("큰 화면 ",WH,None),("속 반전",K,Y)],"thumb/short1_thumb.jpg")
make(("5.11",0.35),("10.3",0.35),("치매 간병 다섯 달째",(40,40,40)),
     [("손자의 ",WH,None),("귓속말",Y,None)],[("\"할머니 ",WH,None),("드라마 봐\"",K,Y)],"thumb/short2_thumb.jpg")
