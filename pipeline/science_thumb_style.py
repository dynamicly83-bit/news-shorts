from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
B="/usr/share/fonts/opentype/noto/NotoSansCJK-{}.ttc"
f=lambda w,s: ImageFont.truetype(B.format(w),s,index=1)
CY=(90,210,255); AM=(255,200,61)
def shadow_text(im,xy,t,font,fill,blur=14,alpha=200,anchor="la"):
    m=Image.new("L",im.size,0); ImageDraw.Draw(m).text(xy,t,font=font,fill=alpha,anchor=anchor)
    sh=Image.new("RGBA",im.size,(0,0,0,0)); sh.putalpha(m.filter(ImageFilter.GaussianBlur(blur))); im.alpha_composite(sh,(0,6))
    ImageDraw.Draw(im).text(xy,t,font=font,fill=fill,anchor=anchor)
def grad(im,x0,x1,maxa=235,vertical=False):
    g=Image.new("L",im.size,0); d=ImageDraw.Draw(g); W,H=im.size
    n=(H if vertical else W)
    for i in range(n):
        a=int(maxa*max(0,min(1,(x1-i)/(x1-x0)))) if i>x0 else maxa
        if vertical: d.line([(0,i),(W,i)],fill=a)
        else: d.line([(i,0),(i,H)],fill=a)
    blk=Image.new("RGBA",im.size,(4,8,20,255)); blk.putalpha(g); im.alpha_composite(blk)
def pill(im,x,y,text,size=30):
    d=ImageDraw.Draw(im); ft=f("Bold",size); w=d.textlength(text,font=ft)
    d.rounded_rectangle((x,y,x+w+64,y+size+28),radius=(size+28)//2,outline=CY+(255,),width=3,fill=(10,20,40,170))
    d.ellipse((x+20,y+(size+28)//2-7,x+34,y+(size+28)//2+7),fill=CY+(255,))
    d.text((x+44,y+14),text,font=ft,fill=(235,245,255,255))
def chip(im,x,y,label,num,unit,size=96):
    d=ImageDraw.Draw(im); fl=f("Bold",int(size*.42)); fn=f("Black",size); fu=f("Bold",int(size*.5))
    wl=d.textlength(label,font=fl); wn=d.textlength(num,font=fn); wu=d.textlength(unit,font=fu)
    W=wl+wn+wu+110; H=size+44
    d.rounded_rectangle((x,y,x+W,y+H),radius=26,fill=(8,14,30,215),outline=AM+(255,),width=4)
    d.text((x+34,y+H/2),label,font=fl,fill=(220,230,245,255),anchor="lm")
    d.text((x+54+wl,y+H/2+4),num,font=fn,fill=AM+(255,),anchor="lm")
    d.text((x+64+wl+wn,y+H/2+14),unit,font=fu,fill=AM+(255,),anchor="lm")
# 롱폼 1280x720
im=Image.open("bg_l.png").convert("RGB").resize((1280,720)); im=ImageEnhance.Contrast(im).enhance(1.08).convert("RGBA")
grad(im,380,900,maxa=240)
pill(im,60,58,"SCIENCE · 과학 호기심",26)
shadow_text(im,(58,140),"지구가 1초 만에",f("Bold",74),(255,255,255,255))
shadow_text(im,(52,232),"멈춘다면",f("Black",168),(255,255,255,255))
d=ImageDraw.Draw(im); w=d.textlength("멈춘다면",font=f("Black",168))
shadow_text(im,(60+w,232),"?",f("Black",168),CY+(255,))
chip(im,58,494,"서울은 시속","1,320","km",92)
im.convert("RGB").save("thumb_long.jpg",quality=93)
# 쇼츠 1080x1920 (안전영역: x<=900, 230<y<1150)
im=Image.open("bg_s.png").convert("RGB")
w0,h0=im.size; s=1920/h0; im=im.resize((int(w0*s),1920)); L=(im.width-1080)//2; im=im.crop((L,0,L+1080,1920))
im=ImageEnhance.Contrast(im).enhance(1.08).convert("RGBA")
grad(im,700,1250,maxa=235,vertical=True)
pill(im,60,420,"SCIENCE · 과학 호기심",34)
shadow_text(im,(60,530),"지구가 1초 만에",f("Bold",100),(255,255,255,255))
shadow_text(im,(50,650),"멈춘다면",f("Black",196),(255,255,255,255))
d=ImageDraw.Draw(im); w=d.textlength("멈춘다면",font=f("Black",196))
shadow_text(im,(60+w,650),"?",f("Black",196),CY+(255,))
chip(im,56,940,"서울은 시속","1,320","km",104)
im.convert("RGB").save("thumb_short.jpg",quality=93)
