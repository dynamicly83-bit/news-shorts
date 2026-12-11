from PIL import Image, ImageDraw, ImageFont, ImageFilter
F="/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
SETS={"a":("1.11",["6개월 치매 간병했는데","거실 카메라 속","{시어머니가 웃고 있었다}"]),
      "b":("1.14",["\"정신 놓고 살아야","며느리가 못 건들지\"","{칠순 잔치 큰 화면}"]),
      "c":("10.3",["치매라던 시어머니","며느리만 없으면","{드라마 보며 깔깔}"])}
for k,(img,lines) in SETS.items():
    W,H=1280,720
    im=Image.open(f"hf_out/{img}.jpg").convert("RGB").resize((W,H))
    bg=im.filter(ImageFilter.GaussianBlur(25)); bg.paste(im.crop((120,0,W,H)),(400,0)); im=bg
    ov=Image.new("RGBA",(W,H),(0,0,0,0));d=ImageDraw.Draw(ov)
    for x in range(W):
        a=int(max(0,215*(1-x/(W*0.62))));d.line([(x,0),(x,H)],fill=(0,0,0,a))
    im=Image.alpha_composite(im.convert("RGBA"),ov)
    d=ImageDraw.Draw(im);y=140
    cols=[(255,224,60),(255,255,255)]
    for i,t in enumerate(lines):
        red=t.startswith("{");t=t.strip("{}")
        size=88 if red else 74
        f=ImageFont.truetype(F,size,index=1)
        while d.textlength(t,font=f)>720: size-=4;f=ImageFont.truetype(F,size,index=1)
        c=(255,60,50) if red else cols[i%2]
        d.text((50,y),t,font=f,fill=c,stroke_width=8,stroke_fill=(0,0,0));y+=size+42
    im.convert("RGB").save(f"thumb/thumb_{k}.jpg",quality=92)
