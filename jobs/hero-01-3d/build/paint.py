"""그림 AI가 칠한 네 방향 그림에서 주름·재봉선만 뽑아 3D 옷과 머리에 입힌다 (모양과 색은 우리 것 그대로)"""
import bpy, numpy as np, math, cv2, os
from mathutils import Vector
VW='FBLR'; S=1024; PX=S/8.8
def atlas(who,d):
    R=np.ones((2*S,2*S,4),np.float32); O=np.ones_like(R)
    for i,v in enumerate(VW):
        p=cv2.imread(f'{d}/{who}_{v}.png').astype(np.float32); p=cv2.resize(p,(S,S),interpolation=cv2.INTER_AREA); o=cv2.imread(f'{d}/../refs/{who}_{v}.png').astype(np.float32)
        lin=lambda a:(a/255.)**2.2; ob=cv2.medianBlur(o.astype(np.uint8),5).astype(np.float32); os_=cv2.GaussianBlur(ob,(0,0),2)
        lp=lin(p).mean(2)+.004; lo=lin(os_).mean(2)+.004; r=lp/lo; pc=cv2.GaussianBlur(p,(0,0),.6)
        # 색이 달라진 곳(칸이 어긋난 곳)은 버린다
        ink=cv2.dilate((lin(o).mean(2)<.0035).astype(np.uint8),np.ones((5,5)))>0; r=np.where(ink,1,r); bg=o.min(2)>250; r=np.where(cv2.dilate(bg.astype(np.uint8),np.ones((7,7)))>0,1,r); med=np.median(r[(~bg)&(~ink)]); r=np.clip(r/med,.28,1.45); y,x=(i//2)*S,(i%2)*S
        R[y:y+S,x:x+S,:3]=(r*.5)[...,None]; O[y:y+S,x:x+S,:3]=ob[...,::-1]/255
    def im(n,a,cs): I=bpy.data.images.new(n,2*S,2*S); I.colorspace_settings.name=cs; I.pixels.foreach_set(a[::-1].ravel()); I.update(); I.pack(); return I
    return im('detail_'+who,R,'Non-Color'),im('orig_'+who,O,'sRGB')
def apply(p,who,d,k=1.0):
    RI,OI=atlas(who,d); sc=p.root.scale.copy(); p.root.scale=(1,1,1); p.pose({'RA':(0,7,0),'LA':(0,-7,0)},(0,0,0),0); bpy.context.view_layer.update(); n=0; cache={}
    for o in p.root.children_recursive:
        if o.type!='MESH' or o.name.startswith(('skull0','Torus','Cylinder','Sphere')): continue
        me=o.data; M=o.matrix_world; N=M.to_3x3(); uv=me.uv_layers.new(name='paint')
        for f in me.polygons:
            nn=(N@f.normal).normalized(); v=('F' if nn.y<0 else 'B') if abs(nn.y)>=abs(nn.x)*.9 else ('L' if nn.x>0 else 'R'); i=VW.index(v)
            for li in f.loop_indices:
                w=M@me.vertices[me.loops[li].vertex_index].co; h={'F':w.x,'B':-w.x,'L':w.y,'R':-w.y}[v]; x=.5+h/8.8; y=.5+(w.z-4.05)/8.8; uv.data[li].uv=((x+(i%2))/2,(y+(1-i//2))/2)
        for si,m in enumerate(me.materials):
            if m is None or m.name.startswith('ink') or not m.use_nodes: continue
            b=m.node_tree.nodes.get('Principled BSDF')
            if not b: continue
            if m.name not in cache:
                c=m.copy(); t=c.node_tree; b=t.nodes['Principled BSDF']; bc=b.inputs['Base Color']; u=t.nodes.new('ShaderNodeUVMap'); u.uv_map='paint'; a=t.nodes.new('ShaderNodeTexImage'); a.image=RI; g=t.nodes.new('ShaderNodeTexImage'); g.image=OI
                for q in(a,g): t.links.new(u.outputs[0],q.inputs[0])
                rgb=t.nodes.new('ShaderNodeRGB'); rgb.outputs[0].default_value=bc.default_value; src=bc.links[0].from_socket if bc.is_linked else rgb.outputs[0]
                di=t.nodes.new('ShaderNodeVectorMath'); di.operation='DISTANCE'; t.links.new(src,di.inputs[0]); t.links.new(g.outputs[0],di.inputs[1]); mr=t.nodes.new('ShaderNodeMapRange'); mr.interpolation_type='SMOOTHSTEP'; mr.inputs[1].default_value=.12; mr.inputs[2].default_value=.30; mr.inputs[3].default_value=k; mr.inputs[4].default_value=0; t.links.new(di.outputs['Value'],mr.inputs[0])
                sl=t.nodes.new('ShaderNodeVectorMath'); sl.operation='SCALE'; sl.inputs[3].default_value=2; t.links.new(a.outputs[0],sl.inputs[0]); mx=t.nodes.new('ShaderNodeMix'); mx.data_type='VECTOR'; mx.inputs[4].default_value=(1,1,1); t.links.new(mr.outputs[0],mx.inputs[0]); t.links.new(sl.outputs[0],mx.inputs[5])
                mu=t.nodes.new('ShaderNodeVectorMath'); mu.operation='MULTIPLY'; t.links.new(src,mu.inputs[0]); t.links.new(mx.outputs[1],mu.inputs[1]); t.links.new(mu.outputs[0],bc); cache[m.name]=c
            me.materials[si]=cache[m.name]
        n+=1
    p.root.scale=sc; return n
