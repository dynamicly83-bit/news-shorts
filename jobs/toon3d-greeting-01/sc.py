import bpy, math, random, sys, glob, os
from mathutils import Vector
B='/tmp/b3/'; AD=B+'Adventures/addons/kaykit_character_pack_adventures/Characters/gltf/'; SK=B+'Skeletons/addons/kaykit_character_pack_skeletons/Characters/gltf/'
FPS=24; random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
def mat(n,c,r=.9):
    m=bpy.data.materials.new(n); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=(*c,1); p.inputs['Roughness'].default_value=r; return m
def load(f,keep,scale=1):
    a0=set(bpy.data.actions); o0=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f); new=[o for o in bpy.data.objects if o not in o0]
    acts={a.name.split('.')[0]:a for a in bpy.data.actions if a not in a0}; rig=next(o for o in new if o.type=='ARMATURE')
    for o in new:
        if o.name.startswith('Icosphere'): o.hide_render=True
        n=o.name.split('.')[0]
        if o.type=='MESH' and any(k in n for k in ('Sword','Shield','Wand','Staff','Spellbook')) and n not in keep: o.hide_render=True
    rig.animation_data.action=None
    for t in list(rig.animation_data.nla_tracks): rig.animation_data.nla_tracks.remove(t)
    e=bpy.data.objects.new('ctl',None); S.collection.objects.link(e); rig.parent=e; e.scale=(scale,)*3
    return dict(rig=rig,a=acts,e=e,objs=new,tr=[rig.animation_data.nla_tracks.new() for _ in range(2)],n=0)
def play(c,name,t0,t1,speed=1,blend=.18,hold=True):   # 초 단위, 겹쳐서 부드럽게 전환
    a=c['a'][name]; f0=int(t0*FPS); L=max(1,a.frame_range[1]-a.frame_range[0]); tr=c['tr'][c['n']%2]; c['n']+=1
    s=tr.strips.new(name+str(f0),f0,a); s.scale=1/speed; n=(t1-t0)*FPS+(blend*FPS)
    if name.endswith(('Idle','Walking_A','Running_A','Spellcasting','Idle_Combat','Unarmed_Idle')) or name in('Idle',): s.repeat=max(.05,n*speed/L)
    s.extrapolation='HOLD' if hold else 'NOTHING'
    if t0>0: s.blend_in=min(blend*FPS,s.frame_end-s.frame_start-1)
    return s
def move(c,keys):    # (초, x, y, 방향도)
    e=c['e']
    for t,x,y,r in keys:
        e.location=(x,y,0); e.rotation_euler=(0,0,math.radians(r)); f=int(t*FPS); e.keyframe_insert('location',frame=f); e.keyframe_insert('rotation_euler',frame=f)
def world():
    w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.45,.72,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.95
    l=bpy.data.lights.new('sun','SUN'); l.energy=4.2; l.angle=.06; l.color=(1,.93,.8); o=bpy.data.objects.new('sun',l); o.rotation_euler=(math.radians(48),0,math.radians(-35)); S.collection.objects.link(o)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=90,y_subdivisions=90,size=70); g=bpy.context.object
    for v in g.data.vertices:
        d=math.hypot(v.co.x,v.co.y); v.co.z=(random.random()*.05 if d<9 else (d-9)*.10+random.random()*.35)
    m=mat('grass',(.17,.42,.07)); nt=m.node_tree; nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=.55; cr=nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color=(.13,.36,.05,1); cr.color_ramp.elements[0].position=.35; cr.color_ramp.elements[1].color=(.40,.58,.13,1); cr.color_ramp.elements[1].position=.68
    tc=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'],nz.inputs['Vector']); nt.links.new(nz.outputs[0],cr.inputs[0]); nt.links.new(cr.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color']); g.data.materials.append(m)
    # 흙길
    vs=[];fs=[]
    for i in range(41): x=-14+i*.7; y=.35*math.sin(x*.5); w0=.95+.18*math.sin(x*2.1); vs+=[(x,y-w0,.062),(x,y+w0,.062)]
    for i in range(40): fs.append((2*i,2*i+2,2*i+3,2*i+1))
    me=bpy.data.meshes.new('path'); me.from_pydata(vs,[],fs); p=bpy.data.objects.new('path',me); S.collection.objects.link(p); me.materials.append(mat('dirt',(.50,.34,.18)))
    # 풀
    vs=[];fs=[]
    for _ in range(5200):
        x,y=random.uniform(-13,13),random.uniform(-8,13)
        if abs(y-.35*math.sin(x*.5))<1.15: continue
        h=random.uniform(.10,.30); a=random.random()*6.28; z=max(0,(math.hypot(x,y)-9)*.10); i=len(vs); vs+=[(x-.035*math.cos(a),y-.035*math.sin(a),z),(x+.035*math.cos(a),y+.035*math.sin(a),z),(x+random.uniform(-.07,.07),y+random.uniform(-.07,.07),z+h)]; fs.append((i,i+1,i+2))
    me=bpy.data.meshes.new('gr'); me.from_pydata(vs,[],fs); p=bpy.data.objects.new('gr',me); S.collection.objects.link(p); me.materials.append(mat('blade',(.36,.62,.12)))
    # 나무
    bark=mat('bark',(.28,.15,.07)); lv=[mat('l%d'%i,c) for i,c in enumerate(((.11,.36,.08),(.20,.47,.10),(.33,.55,.12),(.55,.42,.07)))]
    def tree(x,y,s,kind):
        z=max(0,(math.hypot(x,y)-9)*.10); bpy.ops.mesh.primitive_cone_add(vertices=7,radius1=.30*s,radius2=.17*s,depth=2.4*s,location=(x,y,z+1.1*s)); bpy.context.object.data.materials.append(bark); m=random.choice(lv)
        if kind:
            for k in range(4): bpy.ops.mesh.primitive_cone_add(vertices=8,radius1=(1.5-.3*k)*s,radius2=.05,depth=1.5*s,location=(x,y,z+(2.0+.85*k)*s),rotation=(0,0,random.random()*3)); bpy.context.object.data.materials.append(m)
        else:
            for k in range(5):
                bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=random.uniform(.8,1.2)*s,location=(x+random.uniform(-.8,.8)*s,y+random.uniform(-.8,.8)*s,z+random.uniform(2.6,3.8)*s)); o=bpy.context.object
                for v in o.data.vertices: v.co*=random.uniform(.88,1.1)
                o.data.materials.append(m)
    for _ in range(46):
        a=random.uniform(0,6.28); d=random.uniform(8,19); x,y=d*math.cos(a),d*math.sin(a)
        if y<-3 or abs(y)<1.8: continue
        tree(x,y,random.uniform(.9,1.6),random.random()<.45)
    st=mat('stone',(.45,.45,.47))
    for _ in range(26):
        x,y=random.uniform(-9,9),random.choice((random.uniform(1.8,8),random.uniform(-4,-1.8))); s=random.uniform(.12,.5); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=s,location=(x,y,s*.3)); o=bpy.context.object; o.scale=(1.2,1,.8); o.rotation_euler=(random.random()*3,)*3; o.data.materials.append(st)
    fl=[mat('f1',(.95,.25,.2)),mat('f2',(1,.85,.15)),mat('f3',(.75,.4,.95))]
    for _ in range(60):
        x,y=random.uniform(-8,8),random.uniform(1.4,7); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=.055,location=(x,y,.26)); bpy.context.object.data.materials.append(random.choice(fl))
def cam():
    c=bpy.data.cameras.new('c'); c.sensor_fit='VERTICAL'; o=bpy.data.objects.new('c',c); S.collection.objects.link(o); S.camera=o; return o
def shot(o,t,loc,look,lens,interp=True):
    f=int(t*FPS); o.location=loc; o.rotation_mode='QUATERNION'; o.rotation_quaternion=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y'); o.data.lens=lens
    o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_quaternion',frame=f); o.data.keyframe_insert('lens',frame=f)
def setup(w=720,h=1280,spp=12):
    S.render.engine='CYCLES'; S.cycles.device='CPU'; S.cycles.samples=spp; S.cycles.use_denoising=True; S.cycles.max_bounces=3; S.cycles.diffuse_bounces=2; S.cycles.glossy_bounces=1; S.render.use_persistent_data=True; S.render.resolution_x=w; S.render.resolution_y=h; S.render.fps=FPS; S.view_settings.view_transform='Standard'; S.view_settings.exposure=-.15; S.render.image_settings.file_format='JPEG'; S.render.image_settings.quality=93
