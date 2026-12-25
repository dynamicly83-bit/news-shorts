import subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W,H=1080,1920; C="/mnt/user-data/uploads/뉴스쇼츠/클립/"
def fr(src,ss,crop=None):
    subprocess.run(["ffmpeg","-y","-v","error","-ss",str(ss),"-i",C+src,"-frames:v","1","/tmp/tv.png"],check=True)
    im=Image.open("/tmp/tv.png").convert("RGB")
    if crop: w,h=im.size; im=im.crop((0,int(h*crop[0]),w,int(h*crop[1])))
    return im
def cover(im,w,h,cx=0.5):
    r=max(w/im.width,h/im.height); im=im.resize((int(im.width*r)+1,int(im.height*r)+1)); x=int((im.width-w)*cx); y=(im.height-h)//2
    return im.crop((x,y,x+w,y+h))
top=cover(fr("c2vm-QjK2xQ_00000_00300.mp4",62),W,1100,0.40); bot=cover(fr("vlVSJ0AvZe0_00000_00257.mp4",129,(0.0944,0.905)),W,900,0.55)
im=Image.new("RGB",(W,H)); im.paste(top,(0,0)); im.paste(bot,(0,1020))
im=ImageEnhance.Color(im).enhance(0.85)
ov=Image.new("RGBA",(W,H)); od=ImageDraw.Draw(ov)
for y in range(H):
    a=int(210*max(0,1-abs(y-980)/520)); od.line([(0,y),(W,y)],fill=(6,8,14,a))
im=Image.alpha_composite(im.convert("RGBA"),ov); d=ImageDraw.Draw(im)
S=lambda w,s: ImageFont.truetype(f"/usr/share/fonts/opentype/noto/NotoSerifCJK-{w}.ttc",s,index=1)
def ct(y,t,f,fill,stroke=6):
    d.text((W/2,y),t,font=f,fill=fill,anchor="mm",stroke_width=stroke,stroke_fill=(0,0,0))
f=S("Bold",58); t="와우 연대기 1 · 스톰윈드 함락"; w=d.textlength(t,font=f)
d.rounded_rectangle(((W-w)/2-40,700,(W+w)/2+40,800),46,fill=(90,14,14),outline=(235,90,70),width=4)
d.text((W/2,750),t,font=f,fill="white",anchor="mm")
ct(900,"왕을 죽인 건",S("Black",130),"white")
ct(1060,"왕이 품어 준 사람",S("Black",118),(232,199,122))
im.convert("RGB").save(sys.argv[1],quality=92)
