from PIL import Image, ImageDraw, ImageFont, ImageFilter
F="/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
SETS={"a":("s1_l9",["흙 묻은 구두라고","비웃던 시골 사돈이","{새 건물주였다}"]),
      "b":("s12_l14",["며느리 얼굴에","물 끼얹은 시어머니","{경매 날 무릎}"]),
      "c":("s16_l5",["\"사돈이 왜","여기서…\"","{빌딩 주인의 정체}"])}
for k,(img,lines) in SETS.items():
    W,H=1280,720
    im=Image.open(f"images/{img}.png").convert("RGB").resize((W,H))
    if k=="a":
        bg=im.filter(ImageFilter.GaussianBlur(25)); bg.paste(im.crop((150,0,W,H)),(430,0)); im=bg
    ov=Image.new("RGBA",(W,H),(0,0,0,0));d=ImageDraw.Draw(ov)
    for x in range(W):
        a=int(max(0,200*(1-x/(W*0.62))));d.line([(x,0),(x,H)],fill=(0,0,0,a))
    im=Image.alpha_composite(im.convert("RGBA"),ov)
    d=ImageDraw.Draw(im);y=150
    cols=[(255,224,60),(255,255,255)]
    for i,t in enumerate(lines):
        red=t.startswith("{");t=t.strip("{}")
        size=92 if red else 78
        f=ImageFont.truetype(F,size)
        while d.textlength(t,font=f)>700: size-=4;f=ImageFont.truetype(F,size)
        c=(255,60,50) if red else cols[i%2]
        d.text((50,y),t,font=f,fill=c,stroke_width=8,stroke_fill=(0,0,0));y+=size+40
    im.convert("RGB").save(f"thumb/thumb_{k}.jpg",quality=92)
