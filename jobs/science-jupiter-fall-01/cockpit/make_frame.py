from PIL import Image, ImageDraw, ImageFilter, ImageFont
W,H=1920,1080; S=2
im=Image.new("RGBA",(W*S,H*S),(0,0,0,0)); d=ImageDraw.Draw(im)
s=lambda *a:[v*S for v in a]
metal=(28,32,40,255); edge=(70,80,95,255); dark=(12,14,18,255)
# 창문 바깥(테두리) 채우기: 창문 다각형 밖을 금속으로
win=[(250,120),(1670,120),(1800,300),(1800,700),(1600,820),(320,820),(120,700),(120,300)]
mask=Image.new("L",(W*S,H*S),255); ImageDraw.Draw(mask).polygon([(x*S,y*S) for x,y in win],fill=0)
im.paste(Image.new("RGBA",(W*S,H*S),metal),(0,0),mask)
d.line([(x*S,y*S) for x,y in win+[win[0]]],fill=edge,width=10*S)
d.line([(x*S,y*S) for x,y in win+[win[0]]],fill=(150,165,185,255),width=2*S)
# 창틀 기둥
for a,b in [((250,120),(120,300)),((1670,120),(1800,300))]: pass
d.line(s(960,120,960,138),fill=edge,width=14*S)
# 하단 콘솔
d.polygon(s(0,860,1920,860,1920,1080,0,1080),fill=dark)
d.line(s(0,860,1920,860),fill=(90,105,125,255),width=3*S)
# 계기 칸 6개
F="/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"; f=ImageFont.truetype(F,22*S)
labels=["고도","속도","기압","온도","중력","방사선"]
for i,l in enumerate(labels):
    x0=110+i*290; d.rounded_rectangle(s(x0,885,x0+260,1050),12*S,fill=(8,20,28,255),outline=(40,170,200,255),width=2*S)
    d.text((x0*S+16*S,890*S),l,font=f,fill=(90,210,240,255))
# 상단 상태 표시줄
d.rounded_rectangle(s(700,28,1220,88),10*S,fill=(8,20,28,230),outline=(40,170,200,255),width=2*S)
# 조준선
c=(120,230,255,200)
d.line(s(930,470,950,470),fill=c,width=2*S); d.line(s(970,470,990,470),fill=c,width=2*S)
d.line(s(960,440,960,460),fill=c,width=2*S); d.line(s(960,480,960,500),fill=c,width=2*S)
for x,y,dx,dy in [(300,160,1,1),(1620,160,-1,1),(300,780,1,-1),(1620,780,-1,-1)]:
    d.line(s(x,y,x+40*dx,y),fill=c,width=2*S); d.line(s(x,y,x,y+40*dy),fill=c,width=2*S)
im=im.resize((W,H),Image.LANCZOS)
# 유리 반사
g=Image.new("RGBA",(W,H),(0,0,0,0)); gd=ImageDraw.Draw(g)
gd.polygon([(420,140),(620,140),(360,800),(200,800)],fill=(255,255,255,14))
gd.polygon([(700,140),(760,140),(520,800),(470,800)],fill=(255,255,255,9))
wm=Image.new("L",(W,H),0); ImageDraw.Draw(wm).polygon(win,fill=255)
g.putalpha(Image.composite(g.getchannel("A"),Image.new("L",(W,H),0),wm))
im=Image.alpha_composite(im,g)
# 비네팅(창 안쪽 가장자리 어둡게)
v=Image.new("L",(W,H),0); vd=ImageDraw.Draw(v); vd.polygon(win,fill=255); v=v.filter(ImageFilter.GaussianBlur(60))
shade=Image.new("RGBA",(W,H),(0,0,0,0)); shade.putalpha(Image.eval(v,lambda p:int((255-p)*0.55)))
shade.putalpha(Image.composite(shade.getchannel("A"),Image.new("L",(W,H),0),wm))
im=Image.alpha_composite(shade,im) if False else Image.alpha_composite(im,shade)
im.save("frame.png")
