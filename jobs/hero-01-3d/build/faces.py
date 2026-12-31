"""표정 그리기: 숫자로 움직이는 눈·눈썹·입 (0~1 사이를 자연스럽게 오간다)"""
import math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
SK={'pop':'#d59a68','gold':'#d59a68','hero':'#d59a68','tae':'#dba06c','ins':'#efbf98','girl':'#e8b48a','boy':'#e0aa7c','curl':'#edb890'}
IR={'pop':('#26222a','#7b5148'),'gold':('#c24a06','#ffb01e'),'hero':('#26222a','#7b5148'),'tae':('#1d2f55','#5b9ae6'),'ins':('#4a2a1c','#b47a4c'),'girl':('#2b2140','#7c68b4'),'boy':('#33301c','#93894a'),'curl':('#1d4233','#5fb58c')}
BR={'pop':('#17151a',.050),'gold':('#5a3516',.050),'hero':('#17151a',.050),'tae':('#3a271a',.054),'ins':('#33231c',.024),'girl':('#17161c',.024),'boy':('#38251a',.036),'curl':('#8a3a18',.026)}
# o 눈 뜬 정도, s 눈꼬리(+ 올라감), gx gy 시선, i 눈동자 크기, l 윗꺼풀 덮임, c 아랫꺼풀 올라옴(웃는 눈), q 질끈, by 눈썹 높이, ba 눈썹 각도(- 화남), bc 눈썹 휨
# m 입 벌림, w 입 너비, k 입꼬리, t 윗니, u 비뚤어짐, r 둥글게, z 이 악묾, b 홍조, sw 땀, tr 눈물
D=dict(o=1,s=.0,gx=0,gy=0,i=1,l=.0,c=0,q=0,by=0,ba=0,bc=.4,m=0,w=1,k=.25,t=.5,u=0,r=0,z=0,b=0,sw=0,tr=0)
EX={'calm':{}, 'smile':dict(k=.9,c=.25,by=.2,b=.2),'joy':dict(o=0,c=1,k=1,m=1,w=1.35,t=.7,by=.75,bc=.8,b=.7),'sparkle':dict(o=1.18,i=1.28,by=.8,bc=.8,k=.9,m=.35,w=.95,b=.6),
'angry':dict(o=.82,s=.7,l=.42,ba=-1,by=-.55,bc=-.1,k=-.5,w=.8,i=.92),'shout':dict(o=.92,s=.7,l=.3,ba=-1,by=-.45,bc=-.1,m=1.15,w=1.3,t=.9,k=.1,i=.85),'grit':dict(o=.7,s=.6,l=.35,ba=-1,by=-.55,z=1,w=1.1,k=-.1,i=.85),
'smirk':dict(o=.8,s=.55,l=.4,ba=-.7,by=-.1,k=.9,u=.9,w=1.0,t=1,m=.12),'sad':dict(o=.8,s=-.6,l=.2,ba=.9,by=.35,gy=.5,k=-.8,w=.75,bc=.1),'cry':dict(o=.62,s=-.6,l=.2,ba=1,by=.3,k=-.9,m=.35,w=.95,c=.3,tr=1,bc=.1),
'shock':dict(o=1.35,i=.52,by=1.1,bc=.6,m=.75,w=.6,r=1,k=0,t=.2),'blank':dict(o=1.12,i=.40,by=.75,bc=.3,k=0,w=.45,sw=1),'worry':dict(o=1.02,s=-.35,ba=.7,by=.55,k=-.35,w=.7,sw=.0),'squeeze':dict(o=0,q=1,ba=-.7,by=-.5,z=1,w=.95,k=-.2),
'sleepy':dict(o=.42,l=.4,by=.0,k=-.05,w=.7)}
def ex(n,**k): d=dict(D); d.update(EX[n]); d.update(k); return d
def mixf(a,b,x): return {k:a[k]+(b[k]-a[k])*x for k in D}
def talk(d,e):
    """말할 때 입: e=목소리 크기"""
    if e<.12: return d
    d=dict(d); d['m']=max(d['m']*.45,min(1.05,.22+.85*e)); d['z']=0; d['w']=d['w']*(.86+.16*math.sin(e*9)); d['t']=max(.4,d['t']); return d
hx=lambda h:tuple(int(h[i:i+2],16) for i in(1,3,5))
def mul(c,k): return tuple(int(max(0,min(255,x*k))) for x in c)
def draw(who,p,N=1024,Z=2):
    W=N*Z; sk=hx(SK[who]); im=Image.new('RGB',(W,W),sk); d=ImageDraw.Draw(im); BL=(16,14,20); fem=who in('ins','girl','curl'); sh=mul((sk[0],sk[1]*.965,sk[2]*.93),.86); PX=lambda P:[(x*W,y*W) for x,y in P]
    def poly(P,c,img=None): (ImageDraw.Draw(img) if img else d).polygon(PX(P),fill=c)
    def stroke(P,w,c=BL,taper=(.15,.15),dr=None):
        """굵기가 변하는 먹선"""
        P=np.array(P); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9; n=np.stack([-T[:,1],T[:,0]],1); s=np.linspace(0,1,len(P)); ww=(np.asarray(w) if np.ndim(w) else np.full(len(P),w))*np.minimum(1,np.minimum(.12+s/max(taper[0],1e-3),.12+(1-s)/max(taper[1],1e-3)))/2; Q=np.concatenate([P+n*ww[:,None],(P-n*ww[:,None])[::-1]]); (dr or d).polygon(PX(Q),fill=c)
        for e in(0,-1): r=ww[e]; (dr or d).ellipse([(P[e][0]-r)*W,(P[e][1]-r)*W,(P[e][0]+r)*W,(P[e][1]+r)*W],fill=c)
    ey=.602; HW=.128 if not fem else .122; HH=.086 if not fem else .108; u=np.linspace(-1,1,41)
    if p['b']>.02:
        g=Image.new('L',(W//8,W//8),0); gd=ImageDraw.Draw(g)
        for cx in(.17,.83): gd.ellipse([(cx-.085)*W/8,.70*W/8,(cx+.085)*W/8,.775*W/8],fill=int(120*p['b']))
        im.paste(Image.new('RGB',im.size,(232,104,92)),(0,0),g.filter(ImageFilter.GaussianBlur(5)).resize((W,W))); d=ImageDraw.Draw(im)
    # 코
    poly([(.497,.665),(.532,.722),(.500,.735),(.486,.728)],sh); stroke([(.488,.730),(.503,.738),(.520,.731)],.007,mul(sk,.55))
    for sg,cx in((-1,.255),(1,.745)):
        X=lambda t:cx+sg*t*HW; o=max(0,p['o']); q=p['q']; sl=p['s']*.026
        up=ey+.012-HH*o*np.power(np.clip(1-np.abs(u*.97-.08)**2.5,0,1),.62)*(1-.42*p['l']*np.clip(.9-.5*u*np.sign(p['s'] or 1),0,1.3))-sl*u; lo=ey+.020+HH*.78*min(1,o+.15)*np.power(np.clip(1-np.abs(u)**3.2,0,1),.7)*(1-.62*p['c'])-sl*u*.6
        cl=ey+.030-(.085*p['c']-.030)*(1-u**2)-sl*u; a=min(1,o/.35); up=up*a+cl*(1-a); lo=np.maximum(lo*a+cl*(1-a),up+.0005)
        xs=np.array([X(t) for t in u])
        if q>.5:
            for y0,y1 in((-.050,.004),(.052,.004)): stroke([(X(1.0-2*.88*t),ey+.01+y0+(y1-y0)*t+(-.010*math.sin(t*3.1)*np.sign(y0)*-1)) for t in np.linspace(0,1,14)],.024,taper=(.1,.3))
        else:
            if o>.12:
                M=Image.new('L',(W,W),0); ImageDraw.Draw(M).polygon(PX(list(zip(xs,up))+list(zip(xs,lo))[::-1]),fill=255); L=Image.new('RGB',(W,W),(250,250,252)); e=ImageDraw.Draw(L); poly(list(zip(xs,up-.02))+list(zip(xs,up+.026))[::-1],(205,210,226),L)
                k0,k1=hx(IR[who][0]),hx(IR[who][1]); r=.053*p['i']*(1.0 if not fem else 1.08); rx,ry=r,r*1.32; ix,iy=cx+p['gx']*.042-sg*.004,ey+.006+p['gy']*.030; B=lambda x,y,a,b:[(x-a)*W,(y-b)*W,(x+a)*W,(y+b)*W]
                e.ellipse(B(ix,iy,rx,ry),fill=BL); e.ellipse(B(ix,iy,rx*.88,ry*.90),fill=k0)
                if p['i']>.62:
                    I=Image.new('L',(W,W),0); ImageDraw.Draw(I).ellipse(B(ix,iy,rx*.88,ry*.90),fill=255); G=Image.new('L',(W,W),0); ImageDraw.Draw(G).ellipse(B(ix,iy+ry*.55,rx*.80,ry*.52),fill=255); from PIL import ImageChops; L.paste(Image.new('RGB',(W,W),k1),(0,0),ImageChops.multiply(I,G)); e=ImageDraw.Draw(L); e.ellipse(B(ix,iy+ry*.02,rx*.42,ry*.44),fill=(12,10,14))
                    e.ellipse(B(ix-rx*.36,iy-ry*.42,rx*.30,ry*.26),fill=(255,255,255)); e.ellipse(B(ix+rx*.42,iy+ry*.40,rx*.15,ry*.13),fill=(255,255,255))
                    if p['i']>1.12: e.ellipse(B(ix+rx*.12,iy+ry*.60,rx*.12,ry*.10),fill=(255,255,255)); e.ellipse(B(ix-rx*.46,iy+ry*.18,rx*.12,ry*.10),fill=(255,255,255))
                else: e.ellipse(B(ix-rx*.25,iy-ry*.3,rx*.26,ry*.24),fill=(255,255,255))
                im.paste(L,(0,0),M); d=ImageDraw.Draw(im); stroke(list(zip(xs[6:36],lo[6:36]+.002)),.0075,mul(sk,.42),(.3,.3))
            wd=(.013+.017*np.clip((u+1.05)/1.3,0,1)*np.clip((1.35-u)/.5,0,1))*(1 if not fem else 1.05)*(1 if o>.12 else .85); stroke(list(zip(xs,up-.003)),wd,BL,(.18,.06))
            if o>.3: stroke([(X(.90),up[-5]),(X(1.03),up[-1]+.002),(X(1.07),up[-1]+.018)],.012,BL,(.1,.5)); stroke(list(zip(xs[8:34],up[8:34]-.030)),.0055,mul(sk,.62),(.4,.4))
            if fem and o>.12: stroke([(X(.80),up[34]),(X(1.02),up[34]-.012),(X(1.18),up[34]-.040)],.011,BL,(.1,.6))
            if fem and o<=.12: stroke([(X(.95),cl[-2]),(X(1.18),cl[-2]-.012)],.012,BL,(.1,.6))
        bc=hx(BR[who][0]); bw=BR[who][1]; t=np.linspace(-1,1,25); x0=np.array([X(a*1.02+.02) for a in t]); ymid=ey-.142-.040*p['by']; yb=ymid+(-p['ba']*.050)*(-t)*1.0-(.020*p['bc'])*(1-t**2)+(.012 if p['ba']<0 else 0); wb=bw*np.interp(t,[-1,-.75,.1,1],[.72,1,.82,.14]); stroke(list(zip(x0,yb)),wb,bc,(.04,.02))
        if p['ba']<-.5: stroke([(X(-1.10),yb[0]-.004),(X(-1.18),yb[0]+.032)],.006,mul(sk,.6),(.3,.4))
        if p['tr']>.1: poly([(cx-.03,ey+.09),(cx+.03,ey+.09),(cx+.024,ey+.09+.22*p['tr']),(cx,ey+.09+.25*p['tr']),(cx-.024,ey+.09+.22*p['tr'])],(196,228,252)); 
    # 입
    mx=.485 if who in('pop','hero','gold') else .5; my=.838; w=.098*p['w']; v=np.linspace(-1,1,33); cn=p['k']*.030; uu=p['u']*.026; R=p['r']; m=p['m']; x=mx+w*v; base=my-cn*v**2+cn*.45-uu*v
    if p['z']>.5:
        up=base-.030*np.clip(1-v**6,0,1); lo=base+.030*np.clip(1-v**6,0,1); P=list(zip(x,up))+list(zip(x,lo))[::-1]; poly(P,(248,248,246)); stroke(list(zip(x,(up+lo)/2)),.005,(120,116,124),(.02,.02))
        for a in(-.6,-.2,.2,.6): stroke([(mx+w*a,np.interp(a,v,up)),(mx+w*a,np.interp(a,v,lo))],.0035,(160,156,164),(.02,.02))
        stroke(P+[P[0]],.011,BL,(.01,.01))
    elif m<.06: stroke(list(zip(x,base)),.0105,(46,24,24),(.25,.25)); stroke([(mx-.028,my+.036),(mx,my+.040),(mx+.028,my+.036)],.0055,mul(sk,.72),(.4,.4))
    else:
        up=base-(.012+.045*R)*m*np.power(1-v**2,.6); lo=base+(.010+.115*m*(1-.25*R))*np.power(np.clip(1-np.abs(v)**2.6,0,1),.62); P=list(zip(x,up))+list(zip(x,lo))[::-1]; M=Image.new('L',(W,W),0); ImageDraw.Draw(M).polygon(PX(P),fill=255); L=Image.new('RGB',(W,W),(104,24,34)); e=ImageDraw.Draw(L); yb=lo.max(); e.ellipse([(mx-w*.62)*W,(yb-.045*m-.012)*W,(mx+w*.62)*W,(yb+.07)*W],fill=(226,98,100))
        if p['t']>.05: th=.010+.026*p['t']*min(1,m*1.6); poly(list(zip(x,up-.02))+list(zip(x,up+th))[::-1],(250,250,248),L)
        im.paste(L,(0,0),M); d=ImageDraw.Draw(im); stroke(P+[P[0]],.0115,BL,(.01,.01))
    if who in('pop','hero','gold'):
        c=(.775,.772); a=math.radians(-28); f=lambda x,y:(c[0]+x*math.cos(a)-y*math.sin(a),c[1]+x*math.sin(a)+y*math.cos(a)); poly([f(-.105,-.042),f(.105,-.042),f(.105,.042),f(-.105,.042)],(238,234,227)); Q=[f(-.105,-.042),f(.105,-.042),f(.105,.042),f(-.105,.042),f(-.105,-.042)]
        for a_,b_ in zip(Q,Q[1:]): stroke([a_,b_],.0055,(96,84,78),(.01,.01))
        poly([f(-.034,-.040),f(.034,-.040),f(.034,.040),f(-.034,.040)],(222,214,203)); [d.ellipse([(q[0]-.0035)*W,(q[1]-.0035)*W,(q[0]+.0035)*W,(q[1]+.0035)*W],fill=(168,156,146)) for q in[f(i*.02-.02,j*.02) for i in range(3) for j in(-1,0,1)]]
    if who=='curl':
        for a,b in((.15,.735),(.20,.752),(.25,.735),(.75,.735),(.80,.752),(.85,.735)): d.ellipse([(a-.008)*W,(b-.008)*W,(a+.008)*W,(b+.008)*W],fill=(190,122,84))
    if p['sw']>.3: x0,y0=.93,.52; poly([(x0,y0-.075),(x0+.036,y0+.012),(x0+.026,y0+.045),(x0,y0+.055),(x0-.026,y0+.045),(x0-.036,y0+.012)],(200,232,252)); stroke([(x0,y0-.075),(x0+.036,y0+.012),(x0+.026,y0+.045),(x0,y0+.055),(x0-.026,y0+.045),(x0-.036,y0+.012),(x0,y0-.075)],.006,(50,70,100),(.01,.01))
    return im.resize((N,N),Image.LANCZOS)
# 예전 이름과 이어 주기
OLD={'normal':'calm','sparkle':'sparkle','fierce':'angry','happy':'joy','dot':'blank','wide':'shock','shut':'squeeze','closed':'calm','wink':'calm'}
def old(eye='normal',brow=0,mouth='smile',look=0):
    d=ex(OLD[eye]); d['gx']=look
    if eye=='closed': d['o']=0
    M={'smile':dict(m=0,k=.8,z=0,u=0,r=0,w=1),'flat':dict(m=0,k=0,w=.55,z=0,u=0),'smirk':dict(m=0,k=.8,u=.8,w=1,z=0),'grin':dict(m=.14,t=1,k=.9,u=.9,w=1.1,z=0),'clench':dict(z=1,w=1,k=0),'o1':dict(m=.35,w=.75,k=.1,t=.4,z=0,r=0),'o2':dict(m=.62,w=.9,k=.5,t=.6,z=0,r=0),'big':dict(m=1.05,w=1.3,k=.9,t=.7,z=0,r=0),'gasp':dict(m=.75,w=.6,r=1,k=0,t=.2,z=0)}[mouth]; d.update(M)
    if eye not in('fierce','happy','shut'): d['ba']=brow*.7; d['by']=max(d['by'],abs(brow)*.4)
    return d
if __name__=='__main__':
    import sys; n=list(EX); S=300; W=Image.new('RGB',(S*8,S*((len(n)+7)//8)*2))
    for r,w_ in enumerate(('pop','tae')):
        for i,e in enumerate(n): W.paste(draw(w_,ex(e),S,3),((i%8)*S,(i//8)*S+r*S*2))
    W.save(sys.argv[1])
