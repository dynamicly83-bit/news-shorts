"""보이드: 키 큰 인물 틀에 검은 옷, 잿빛 피부, 보라 눈, 등 뒤의 보라 고리"""
import bpy,math,random,numpy as np,faces,people2
from mathutils import Vector
def kids(o):
    for c in o.children: yield c; yield from kids(c)
def make(scale=1.14):
    faces.SK['void']='#a39fb0'; faces.IR['void']=('#2c0f5e','#b06bff'); faces.BR['void']=('#121016',.052)
    p=people2.Person('tae',scale,'hero'); p.fwho='void'; p.setexp('calm')
    RC={'m#7d5a37':(.012,.010,.018),'m#3a291d':(.010,.008,.014),'m#dba06c':(.36,.345,.42),'m#1668e0':(.32,.08,.80),'m#8d1f29':(.30,.07,.72),'m#8a5a38':(.16,.15,.20),'m#c29a4e':(.45,.42,.55),'m#4d1016':(.16,.05,.36),'m#d4d8df':(.30,.08,.72)}; done={}
    for c in kids(p.root):
        if c.type!='MESH': continue
        for sl in c.material_slots:
            m=sl.material
            if not m: continue
            k=m.name.split('.')[0]
            if k not in RC: continue
            if k=='m#dba06c' and m.name!=k: continue     # 얼굴 그림은 그대로
            if m.name not in done:
                m2=m.copy(); b=m2.node_tree.nodes.get('Principled BSDF')
                if b:
                    for l in list(b.inputs['Base Color'].links): m2.node_tree.links.remove(l)
                    b.inputs['Base Color'].default_value=(*RC[k],1)
                done[m.name]=m2
            sl.material=done[m.name]
    # 등 뒤의 보라 고리
    me=bpy.data.meshes.new('halo'); n=64; R,r=1.55,.055; V=[];F=[]
    for i in range(n):
        a=i/n*2*math.pi
        for j in range(8): b=j/8*2*math.pi; V.append(((R+r*math.cos(b))*math.cos(a),r*math.sin(b),(R+r*math.cos(b))*math.sin(a)))
    for i in range(n):
        for j in range(8): F.append((i*8+j,((i+1)%n)*8+j,((i+1)%n)*8+(j+1)%8,i*8+(j+1)%8))
    me.from_pydata(V,[],F); hm=bpy.data.materials.new('halo'); hm.use_nodes=True; nt=hm.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); e=nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(.50,.16,1,1); e.inputs[1].default_value=2.4; nt.links.new(e.outputs[0],o.inputs[0]); me.materials.append(hm)
    h=bpy.data.objects.new('halo',me); bpy.context.scene.collection.objects.link(h); h.parent=p.chest; h.location=(0,.95,2.2); h.visible_shadow=False; p.halo=h
    # 긴 코트 자락: 겉은 검정, 안은 보라
    cm=bpy.data.materials.new('vcape'); cm.use_nodes=True; nt=cm.node_tree; b=nt.nodes['Principled BSDF']; g=nt.nodes.new('ShaderNodeNewGeometry'); mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; nt.links.new(g.outputs['Backfacing'],mx.inputs[0]); mx.inputs[6].default_value=(.012,.011,.016,1); mx.inputs[7].default_value=(.22,.05,.55,1); nt.links.new(mx.outputs[2],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.75
    cme=bpy.data.meshes.new('vcape'); co=bpy.data.objects.new('vcape',cme); bpy.context.scene.collection.objects.link(co); co.parent=p.chest; cme.materials.append(cm); p.cape=co; p.capem=cme; cape(p,0,0)
    return p
NA,NZ=15,10
def cape(p,t,wind):
    """wind 0~1: 뒤로 날리는 정도"""
    V=[];F=[]
    for i in range(NA):
        a=(i/(NA-1)-.5)*math.radians(215)
        for j in range(NZ):
            u=j/(NZ-1); z=.55-3.55*u; r=.74+.42*u+.10*math.sin(a*3+u*4+t*6)*u; back=wind*1.9*u**1.5+.12*math.sin(t*9+a*2+u*5)*u*(.3+wind); V.append((math.sin(a)*r*1.12,math.cos(a)*r*.80+back,z+wind*.7*u**2))
    for i in range(NA-1):
        for j in range(NZ-1): F.append((i*NZ+j,(i+1)*NZ+j,(i+1)*NZ+j+1,i*NZ+j+1))
    p.capem.clear_geometry(); p.capem.from_pydata(V,[],F); [setattr(q,'use_smooth',True) for q in p.capem.polygons]; p.capem.update()
if __name__=='__main__':
    import sys; sys.argv=['x']; import aw6; from aw6 import *
    v=make(); po=ground(ST); P.pose(po,(60,60,0),0); v.pose(aw6.ST,(0,0,0),0); lights(0) if 0 else None; GLD.data.energy=0; [setattr(o.data,'energy',0) for o in RIMS]; bpy.context.view_layer.update()
    seen={}
    v.setexp(ex('angry',o=.72,ba=-1))
    for c in kids(v.root):
        if c.type=='MESH':
            for m in c.data.materials:
                if m and m.name not in seen:
                    b=m.node_tree.nodes.get('Principled BSDF') if m.use_nodes else None; seen[m.name]=(c.name,[round(x,2) for x in b.inputs['Base Color'].default_value[:3]] if b and not b.inputs['Base Color'].is_linked else 'tex')
    print('head',[round(x,1) for x in v.head.matrix_world.translation])
    sc.render.resolution_x,sc.render.resolution_y=540,960; C.samples=8; aura_off=[setattr(o,'hide_render',True) for o,_ in VEIL]
    for i,(pos,tgt,l) in enumerate((((2.5,-13,4.5),(0,0,4.4),30),((9,8,3.0),(0,0,4.6),34))): camset(pos,tgt,l); sc.render.filepath=f'/home/claude/w/vd_{i}.jpg'; bpy.ops.render.render(write_still=True)
