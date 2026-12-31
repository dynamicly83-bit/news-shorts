"""착지를 넓게 다시. (ep1b.py 와 같은 틀): 얼굴(60) 폭발(27) 훑어 올리기(126) 뒷모습(72). 사용법은 ep1.py 와 같다"""
import sys; A_=sys.argv[:]; sys.argv=[A_[0]]
from ep1 import *
import ep1
NB=[('land',138)]; NFB=sum(b for _,b in NB)
FCE={**CU,'body':(4,0,0),'chest':(10,0,2),'head':(-6,0,-4),'RA':(-20,26,0),'RE':(-70,0,0),'LA':(-10,-26,0),'LE':(-70,0,0)}
RS={'body':(-4,0,-10),'chest':(-6,0,-6),'head':(4,0,8),'RA':(10,34,0),'RE':(-52,0,0),'LA':(14,-34,0),'LE':(-58,0,0),'RL':(-20,15,0),'RK':(34,0,0),'LL':(14,-16,0),'LK':(30,0,0),'RF':(26,0,0),'LF':(30,0,0)}
def setb(f):
    a=0
    for n,b in NB:
        if f<a+b: break
        a+=b
    t=(f-a)/FPS; T=f/FPS+19.0; fl=math.sin(T*19)*.5+math.sin(T*31)*.5
    if n=='land':
        setup(570+f); k=t-.62; a=eio((k-.45)/1.9); c=lerp((2.2,-9.6,.8),(4.6,-24.5,2.6),a); m=lerp((0,0,2.0),(.5,0,6.6),a); q=eio((k-1.9)/2.2); c=Vector(c)+Vector((-1.4*q,1.6*q,0)); cam(c,m,lerp((22,),(27.5,),a)[0],roll=-5+5*a,sh=.55*math.exp(-k*6) if k>0 else .04,t=T)
    elif n=='face':
        setup(round(11.6*FPS)); warm(1,.9,.75); tr=.02+.03*eio(t/1.8); hero.hairup(P,.10+.10*math.sin(T*27)*.5+.22*eio((t-.9)/.9)); G.set(0,0,0,1,2.5+math.sin(T*31)); put(FCE,(math.sin(T*73)*tr,0,math.cos(T*61)*tr),0,(.05*fl,.05,.05+.06*math.sin(T*25)),(.1*fl,.1),(60,10*fl)); P.fwho='pop'
        e=mixf(ex('grit'),ex('shout',o=1,l=.12),eio((t-1.05)/.16)); P.setexp(e); m=P.head.matrix_world@Vector((0,-.58,.60)); k=eio(t/2); cam(m+Vector((-.55+.35*k,-(4.15-1.0*k),-.75)),m+Vector((0,0,.02)),54,roll=-7+5*k,sh=.014+.045*eio((t-.8)/1),t=T); GLD.location=m+Vector((-1.5,-2.2,-2)); GLD.data.energy=260+140*math.sin(T*33)
    elif n=='boom':
        setup(round((12.8+t)*FPS)); G.set(0,0,0,1,3); hero.hairup(P,.25+.1*math.sin(T*30)); P.fwho='pop'; P.setexp(ex('shout',l=.1)); put(keys(t,[(0,CU,1,eo),(0,BX,.16,eo)]),(0,0,.25*eo(t/.3)),0,(.04*fl,.05,.2),(.1*fl,.1),(120,10)); 
        k=eo(t/.4); cam(lerp((-5.5,-8.2,2.6),(-2.2,-17.5,3.6),k),(0,0,4.7),30,roll=5*math.exp(-t*3),sh=.5*math.exp(-t*4),t=T)
    elif n=='pan':
        setup(round(14.6*FPS)); h=t-3.02; hu=0 if h<0 else 1+.22*math.exp(-h*5)*math.cos(h*20); base=.10+.05*math.sin(T*23); hero.hairup(P,base if h<0 else cl(h/.10)*hu); G.set(1.06,1.06*eo(h/.14) if h>0 else 0,0,1,2.0); P.fwho='gold' if h>.03 else 'pop'; tr=.010
        put(RS,(math.sin(T*71)*tr,0,.25+.08*math.sin(t*2)+math.cos(T*59)*tr),0,(.05*fl,.04,.10+.07*math.sin(T*23)),(.12*fl,.12),(130+18*fl,14*fl)); e=ex('grit',o=.62) if h<0 else ex('angry',o=.72,ba=-1); P.setexp(e)
        K=[(0,(2.6,-5.2,.55),(-.45,0,.55),34),(.85,(2.4,-5.0,1.3),(-.15,0,1.7),31),(1.75,(-3.0,-5.0,3.0),(-1.95,-.6,3.75),20),(2.55,(-1.5,-5.6,4.2),(.05,0,5.35),6),(3.15,(-.9,-6.3,5.7),(0,-.3,7.0),-4),(4.2,(-.55,-5.6,6.1),(0,-.3,7.15),-7)]
        import bisect; i=min(len(K)-2,max(0,bisect.bisect([q[0] for q in K],t)-1)); f3=lambda j:np.array([*K[j][1],*K[j][2],K[j][3]],float); p0,p1,p2,p3=f3(max(0,i-1)),f3(i),f3(i+1),f3(min(len(K)-1,i+2)); u=(t-K[i][0])/(K[i+1][0]-K[i][0]); D0=K[i+1][0]-K[i][0]; tm=lambda a,b,ta,tb:(b-a)/max(1e-3,tb-ta)*D0; m1=tm(p0,p2,K[max(0,i-1)][0],K[i+1][0]); m2=tm(p1,p3,K[i][0],K[min(len(K)-1,i+2)][0]); v=(2*u**3-3*u*u+1)*p1+(u**3-2*u*u+u)*m1+(-2*u**3+3*u*u)*p2+(u**3-u*u)*m2
        cam(v[:3],v[3:6],40,roll=v[6],sh=.02+(.12*math.exp(-h*7) if h>0 else 0),t=T); GLD.data.energy=300; F=fist(); GLD.location=F+Vector((0,-1,0))
    else:
        setup(round((19.0+3.4+t)*FPS)); P.setexp(ex('angry')); g=ground(ST); put(g,(0,0,0),10,(.035*fl,.02,.02+.035*math.sin(T*23)),(.06*fl,.08),(55+14*fl,10*fl)); k=t/2.4; cam((.9-.5*k,10.8-.8*k,4.4),(-3.1,-14,9.4),30,roll=-1.5,sh=.015,t=T)
    return n
ep1.setup_old=setup
if __name__=='__main__':
    m=A_[1]; import types
    sys.argv=A_; src=open(HERE+'/ep1.py').read(); i=src.index("if __name__=='__main__':"); body=src[i:].replace('NF','NFB').replace('setup(','setb(')
    exec(compile(body,'ep1c-main','exec'))
