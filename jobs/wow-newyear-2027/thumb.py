import sys,runpy; sys.argv=['render.py','x']
s=open(__file__.replace('thumb.py','render.py')).read().split("if __name__=='__main__':")[0].replace('J=os.path.dirname(os.path.abspath(__file__))',"J='/home/claude/news-shorts/jobs/wow-newyear-2027'"); exec(s)
_t=text
def text(im,g): return im
im=frame(14.05); d=ImageDraw.Draw(im,'RGBA')
tx(d,540,1290,'2027년',FN(170),WHT,18,(120,10,0)); tx(d,540,1480,'첫 해가…',FN(190),YEL,20,(120,10,0)); d.rounded_rectangle((210,1600,870,1750),50,fill=(205,30,30,245)); d.text((540,1671),'이상하다?!',font=FN(104),fill=WHT,anchor='mm'); im.save(J+'/thumb.jpg',quality=93)
LS.clear(); im=frame(25.9); d=ImageDraw.Draw(im,'RGBA'); tx(d,540,140,'2027',FN(190),YEL,18,(150,30,10)); d.rounded_rectangle((50,1640,1030,1800),46,fill=(205,30,30,240),outline=YEL+(255,),width=7); d.text((540,1716),'새해 복 많이 받으세요!',font=fit('새해 복 많이 받으세요!',92,900),fill=WHT,anchor='mm'); im.save(J+'/card.jpg',quality=94)
