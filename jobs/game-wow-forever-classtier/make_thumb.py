from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
import subprocess
subprocess.run(["ffmpeg","-v","error","-y","-ss","466","-i","/mnt/user-data/uploads/뉴스쇼츠/클립/O5vzOHxUlOQ_00751_01828.mp4","-frames:v","1",
 "-vf","crop=iw*0.72:ih*0.72:iw*0.02:ih*0.03,scale=1280:720","/tmp/ct/thumb_bg.jpg"],check=True)
F="/usr/share/fonts/opentype/noto/NotoSansCJK-{}.ttc"
def f(w,s): return ImageFont.truetype(F.format(w),s,index=1)
im=Image.open("/tmp/ct/thumb_bg.jpg").convert("RGB")
im=ImageEnhance.Brightness(im).enhance(1.15); im=ImageEnhance.Contrast(im).enhance(1.1)
ov=Image.new("RGBA",im.size,(0,0,0,0)); d=ImageDraw.Draw(ov)
for x in range(820):  # 왼쪽 글자 뒤만 살짝 어둡게
    d.line([(x,0),(x,720)],fill=(0,0,0,int(150*(1-x/820)**1.3)))
im=Image.alpha_composite(im.convert("RGBA"),ov); d=ImageDraw.Draw(im)
def pill(x,y,t,ft,fg,bg,pad=22,outline=None):
    w=d.textlength(t,font=ft); h=ft.size+24
    d.rounded_rectangle((x,y,x+w+pad*2,y+h),radius=h//2,fill=bg,outline=outline,width=5 if outline else 0)
    d.text((x+pad,y+h/2),t,font=ft,fill=fg,anchor="lm"); return y+h
pill(48,40,"WOW FOREVER · 데이터 분석",f("Bold",30),(255,255,255),(20,24,40,220))
def big(x,y,t,ft,fill):
    d.text((x,y),t,font=ft,fill=fill,stroke_width=8,stroke_fill=(0,0,0))
big(48,120,"직업 티어",f("Black",120),(255,255,255))
big(48,262,"숫자로 보니",f("Black",96),(255,255,255))
pill(52,410,"인기 1위 직업이",f("Black",56),(20,20,20),(255,214,60),outline=(255,255,255))
big(48,520,"레이드에선 몇 등?",f("Black",84),(255,70,60))
# 오른쪽 작은 티어표
cols={"S":(255,90,80),"A":(255,170,60),"B":(90,200,120),"C":(110,150,220)}
for i,g in enumerate("SABC"):
    y=150+i*112
    d.rounded_rectangle((1010,y,1100,y+96),radius=16,fill=cols[g],outline=(0,0,0),width=4)
    d.text((1055,y+48),g,font=f("Black",64),fill=(15,15,25),anchor="mm")
    d.rounded_rectangle((1112,y,1240,y+96),radius=16,fill=(15,20,35,230),outline=cols[g],width=4)
    d.text((1176,y+48),"?",font=f("Black",64),fill=(255,255,255),anchor="mm")
im.convert("RGB").save("thumb.jpg",quality=92)
