from PIL import Image, ImageDraw, ImageFont, ImageEnhance
F="/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
W,H=1280,720
im=Image.open("thumb/bg.png").convert("RGB"); im=im.crop((0,int(im.height*0.08),im.width,im.height)).resize((W,H)); im=ImageEnhance.Color(im).enhance(1.3)
ov=Image.new("RGBA",(W,H),(0,0,0,0));d=ImageDraw.Draw(ov)
for x in range(W): d.line([(x,0),(x,H)],fill=(0,0,0,int(max(0,210*(1-x/(W*0.65))))))
im=Image.alpha_composite(im.convert("RGBA"),ov);d=ImageDraw.Draw(im)
y=110
for t,c,s in (("12월에",(255,255,255),96),("25도?!",(255,224,60),150),("범인은 '아기 예수'",(255,255,255),78)):
    f=ImageFont.truetype(F,s); d.text((60,y),t,font=f,fill=c,stroke_width=9,stroke_fill=(0,0,0)); y+=s+30
im.convert("RGB").save("thumb/thumb_long.jpg",quality=92)
