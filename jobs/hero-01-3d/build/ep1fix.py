"""착지 구간(589~633)만 다시: python3 ep1fix.py chunk k n 폴더"""
import sys,os; A=sys.argv[:]; sys.argv=['ep1.py','x']; H=os.path.dirname(os.path.abspath(__file__)); __file__=os.path.join(H,'ep1.py'); exec(compile(open(__file__).read(),__file__,'exec'))
k,m,d=int(A[2]),int(A[3]),A[4]; os.makedirs(d,exist_ok=True)
for f in range(589+k,634,m): setup(f); sc.render.filepath=f'{d}/{f:05d}.jpg'; bpy.ops.render.render(write_still=True); print('OK',f,flush=True)
