"""사람 동작 자료(BVH)를 우리 블록 뼈대의 관절 각도로 옮긴다. 자료 출처: mocap.cs.cmu.edu (상업 이용 가능, 자료 자체 재판매 금지)"""
import numpy as np, math
from mathutils import Matrix, Vector, Quaternion
def load(path):
    L=open(path).read().split('\n'); J=[];st=[];i=0
    while not L[i].startswith('MOTION'):
        w=L[i].split()
        if w:
            if w[0] in('ROOT','JOINT'): J.append(dict(n=w[1],p=st[-1] if st else -1,ch=[])); cur=len(J)-1
            elif w[0]=='End': J.append(dict(n='end',p=st[-1],ch=[])); cur=len(J)-1
            elif w[0]=='{': st.append(cur)
            elif w[0]=='}': st.pop()
            elif w[0]=='OFFSET': J[cur]['o']=np.array([float(x) for x in w[1:4]])
            elif w[0]=='CHANNELS': J[cur]['ch']=w[2:]
        i+=1
    n=int(L[i+1].split()[1]); dt=float(L[i+2].split()[2]); D=np.array([[float(x) for x in r.split()] for r in L[i+3:i+3+n] if r.strip()]); return J,D,1/dt
def fk(J,D):
    """세계 좌표 관절 위치 (Y가 위)"""
    F=len(D); P={}; R=[None]*len(J); X=[None]*len(J); k=0
    def rot(a,ax):
        c,s=np.cos(np.radians(a)),np.sin(np.radians(a)); o,z=np.ones(F),np.zeros(F)
        m={'X':[o,z,z,z,c,-s,z,s,c],'Y':[c,z,s,z,o,z,-s,z,c],'Z':[c,-s,z,s,c,z,z,z,o]}[ax]; return np.stack(m,1).reshape(F,3,3)
    for i,j in enumerate(J):
        t=np.zeros((F,3)); r=np.tile(np.eye(3),(F,1,1))
        for c in j['ch']:
            if c.endswith('position'): t[:,'XYZ'.index(c[0])]=D[:,k]
            else: r=r@rot(D[:,k],c[0])
            k+=1
        if j['p']<0: X[i]=t+j['o']; R[i]=r
        else: X[i]=X[j['p']]+(R[j['p']]@j['o'])+0; R[i]=R[j['p']]@r
        if j['n']!='end' or 1: P.setdefault(j['n'],X[i])
    return P
def smooth(a,s):
    if s<=0: return a
    r=int(s*3)+1; k=np.exp(-np.arange(-r,r+1)**2/(2*s*s)); k/=k.sum(); b=np.pad(a,((r,r),)+((0,0),)*(a.ndim-1),'edge'); return np.stack([np.convolve(b[:,q],k,'valid') for q in range(a.shape[1])],1)
class Clip:
    def __init__(s,path,t0=0,t1=None,sm=1.0,face=None):
        J,D,f=load(path); a=max(1,int(t0*f)); b=len(D) if t1 is None else min(len(D),int(t1*f)); P=fk(J,D[a:b]); s.fps=f; T=lambda v:np.stack([v[:,0],-v[:,2],v[:,1]],1)
        s.P={k:smooth(T(v),sm*f/120*2.0) for k,v in P.items()}; N=lambda *n: next(s.P[x] for x in n if x in s.P); s.N=N
        s.leg=np.linalg.norm(N('LeftUpLeg')-N('LeftLeg'),axis=1).mean()+np.linalg.norm(N('LeftLeg')-N('LeftFoot'),axis=1).mean(); s.k=3.12/s.leg   # 우리 다리 길이에 맞춤
        h=N('Hips'); s.len=(b-a)/f
        x=N('LeftUpLeg')-N('RightUpLeg'); fw=np.cross(x,np.array([0,0,1.])); s.yaw0=math.atan2(*(lambda v:(v[0],-v[1]))(fw[:max(2,int(.2*f))].mean(0)))   # 처음 보는 방향
        s.o=h[0].copy(); fl=np.minimum(N('LeftToeBase'),N('RightToeBase'))[:,2]; s.floor=np.percentile(np.minimum(N('LeftToeBase')[:,2],N('RightToeBase')[:,2]),8)
    def at(s,t):
        i=max(0,min(len(s.P['Hips'])-1.001,t*s.fps)); a=int(i); u=i-a; c=Matrix.Rotation(-s.yaw0,3,'Z'); return {k:c@Vector((v[a]*(1-u)+v[a+1]*u)-np.array([s.o[0],s.o[1],s.floor])) for k,v in s.P.items()}
def frame(z,x):
    z=z.normalized(); x=(x-z*x.dot(z)).normalized(); y=z.cross(x); return Matrix((x,y,z)).transposed()
def angles(M): return tuple(math.degrees(a) for a in M.to_euler('XYZ'))
def pose(c,t,spread=6,loc=True):
    """시각 t 의 자세 → (자세 사전, (x,y) 이동)"""
    p=c.at(t); g=lambda *n: next(p[x] for x in n if x in p); up=Vector((0,0,1))
    hx=g('LeftUpLeg')-g('RightUpLeg'); H=frame(((g('LowerBack','Spine')-g('Hips')).normalized()*.55+up*.45),hx)
    cx=g('LeftArm')-g('RightArm'); K=frame(g('Neck','Neck1')-g('LowerBack','Spine'),cx); hd=g('Head')-g('Neck','Neck1'); 
    tip=p.get('end'); HD=frame((hd.normalized()*.6+K.col[2]*.4),cx*.6+K.col[0]*.4*cx.length)
    P={'body':angles(H)}; Kl=H.transposed()@K; P['chest']=angles(Kl); P['head']=angles(K.transposed()@HD)
    for S,sd,sg in(('Right','R',-1),('Left','L',1)):
        a,b,d=g(S+'Arm'),g(S+'ForeArm'),g(S+'Hand'); u=(b-a).normalized(); v=(d-b).normalized(); ax=u.cross(v)   # 팔꿈치 접히는 축
        bend=ax.length; ref=K.col[0]; hx_=(-ax.normalized() if bend>1e-3 else ref); 
        w=min(1,max(0,(bend-.15)/.35)); hx_=(hx_*w+ref*(1-w)) if hx_.dot(ref)>-.9 or w>.9 else ref
        A=frame(-u,hx_); A=Matrix.Rotation(math.radians(-sg*0),3,K.col[1])@A; Al=K.transposed()@A; q=Matrix.Rotation(math.radians(-sg*spread*max(0,Al.col[2].z)),3,'Y'); Al=q@Al; P[sd+'A']=angles(Al); an=math.degrees(u.angle(v)); P[sd+'E']=(-min(an,128),0,0)
        a,b,d,to=g(S+'UpLeg'),g(S+'Leg'),g(S+'Foot'),g(S+'ToeBase'); u=(b-a).normalized(); v=(d-b).normalized(); ax=u.cross(v); w=min(1,max(0,(ax.length-.2)/.4)); hx_=(ax.normalized()*w if ax.length>1e-3 else Vector((0,0,0)))+H.col[0]*(1-w)
        if hx_.dot(H.col[0])<0: hx_=H.col[0]
        A=frame(-u,hx_); P[sd+'L']=angles(H.transposed()@A); an=math.degrees(u.angle(v)); P[sd+'K']=(an,0,0); B=A@Matrix.Rotation(math.radians(an),3,'X'); ft=(to-d); fo=frame(up if ft.length<1e-3 else (up*1.0-ft.normalized()*(up.dot(ft.normalized())+.35)).normalized(),B.col[0]); P[sd+'F']=tuple(max(-45,min(45,q)) for q in angles(B.transposed()@fo))
    h=p['Hips']*c.k; P['z']=h.z-3.22*1.0; return P,(h.x,h.y)
