"""예고편에서 고친 장면만 다시 그린다(마을, 보이드 등장, 보라 공격~밀려남, 전투 핵심, 내리꽂기). 사용: python3 trailer_b.py chunk k m 폴더"""
import sys; A=sys.argv[:]; sys.argv=[A[0]]
import os, trailer
from trailer import *
ONLY=('town','vdown','clash','core','dive'); FR=[f for nm,n,fn in SHOTS if nm in ONLY for f in range(START[nm],START[nm]+n)]
if __name__=='__main__':
    if A[1]=='info': print(len(FR))
    else:
        k,mm,d=int(A[2]),int(A[3]),A[4]; os.makedirs(d,exist_ok=True); sc.render.resolution_x,sc.render.resolution_y=1080,1920
        for i in range(k,len(FR),mm): trailer.frame(FR[i]); sc.render.filepath=f'{d}/{i:05d}.jpg'; bpy.ops.render.render(write_still=True); print('OK',i,FR[i],flush=True)
