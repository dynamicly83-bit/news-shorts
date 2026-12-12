import numpy as np, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H=1920,1080
# 1) 조종석 키잉
im=np.array(Image.open("../hf_out/cockpit_a.jpg").convert("RGB").resize((W,H),Image.LANCZOS)).astype(np.float32)
r,g,b=im[...,0],im[...,1],im[...,2]
d=g-np.maximum(r,b)
a=np.clip(255-(d-25)*255/50,0,255).astype(np.uint8)       # 초록 우세할수록 투명
g2=np.where(d>0,np.maximum(r,b)+0,g)                         # 초록 번짐 제거
rgba=np.dstack([r,g2,b,a]).astype(np.uint8)
ck=Image.fromarray(rgba,"RGBA")
ck.putalpha(ck.getchannel("A").filter(ImageFilter.GaussianBlur(1.2)))
ck.save("cockpit_keyed.png")
F="/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"; FB="/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
fn=lambda s,f=F: ImageFont.truetype(f,s,index=0)
# 2) 왼쪽 정보 패널
p=Image.new("RGBA",(W,H),(0,0,0,0)); dr=ImageDraw.Draw(p)
x,y=150,250
dr.rounded_rectangle((x,y,x+330,y+64),10,fill=(170,20,30,235))
dr.text((x+22,y+6),"1층 구름",font=fn(40),fill="white")
rows=[("성분","암모니아 얼음"),("기압","0.5 기압"),("온도","영하 145도")]
for i,(k,v) in enumerate(rows):
    dr.text((x+10,y+92+i*58),k,font=fn(34,FB),fill=(255,226,120),stroke_width=4,stroke_fill=(0,0,0))
    dr.text((x+110,y+92+i*58),v,font=fn(34,FB),fill="white",stroke_width=4,stroke_fill=(0,0,0))
p.save("panel.png")
# 감각 카드(오른쪽)
s=Image.new("RGBA",(W,H),(0,0,0,0)); ds=ImageDraw.Draw(s)
x,y=1400,280
ds.rounded_rectangle((x,y,x+380,y+170),18,fill=(10,14,20,200),outline=(255,200,60,255),width=3)
ds.text((x+24,y+14),"냄새",font=fn(34),fill=(255,200,60))
ds.text((x+24,y+66),"코를 찌르는 지린내",font=fn(36,FB),fill="white")
ds.text((x+24,y+112),"독한 세제 냄새",font=fn(30,FB),fill=(220,220,220))
s.save("sense.png")
# 3) 붓터치 자막 띠
random.seed(3)
bw,bh=1300,110; band=Image.new("L",(bw+80,bh+60),0); db=ImageDraw.Draw(band)
pts=[(40+i,30+random.randint(-10,8)) for i in range(0,bw+1,18)]+[(40+bw-i,30+bh+random.randint(-8,10)) for i in range(0,bw+1,18)]
db.polygon(pts,fill=235)
for _ in range(40):
    xx=random.choice([random.randint(20,70),random.randint(bw,bw+60)]); yy=random.randint(30,30+bh)
    db.line((xx,yy,xx+random.randint(-40,40),yy+random.randint(-3,3)),fill=235,width=random.randint(3,9))
band=band.filter(ImageFilter.GaussianBlur(1.5))
B=Image.new("RGBA",(W,H),(0,0,0,0)); B.paste(Image.new("RGBA",band.size,(8,8,8,255)),((W-band.width)//2,860),band)
B.save("brush.png")
