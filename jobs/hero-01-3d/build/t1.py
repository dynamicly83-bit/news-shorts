import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,time,math
bpy.ops.wm.read_factory_settings(use_empty=True)
from people import *
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.use_denoising=True; sc.render.resolution_x=1536; sc.render.resolution_y=864; sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.8,.85,.95,1); w.node_tree.nodes['Background'].inputs[1].default_value=.62
L=bpy.data.lights.new('s','SUN'); L.energy=2.2; L.angle=.2; o=bpy.data.objects.new('s',L); o.rotation_euler=(math.radians(48),0,math.radians(-35)); sc.collection.objects.link(o)
bpy.ops.mesh.primitive_plane_add(size=80); bpy.context.object.data.materials.append(mat('#c9ccd2'))
which=sys.argv[1]
if which=='pop': ps=[('pop',-4.2,0),('pop',0,35),('pop',4.2,180)]; z,cy,lens=3.8,-19,42
elif which=='all': ps=[('girl',-6.6,20),('boy',-3.9,20),('curl',-1.3,20),('tae',1.6,-15),('ins',4.5,-20)]; z,cy,lens=3.8,-20,36
elif which=='heads': ps=[('pop',-3.1,18),('tae',0,-18),('ins',3.1,-15)]; z,cy,lens=6.3,-13,50
for who,x,r in ps:
    p=Person(who); p.pose({'RA':(0,4,0),'LA':(0,-4,0)},(x,0,0),r)
    if which=='heads': p.setface(**{'pop':dict(eye='normal',brow=1,mouth='smile'),'tae':dict(eye='fierce',brow=-1,mouth='grin'),'ins':dict(eye='normal',brow=0,mouth='smile')}[who])
c=bpy.data.cameras.new('c'); c.lens=lens; co=bpy.data.objects.new('c',c); co.location=(0,cy,z); co.rotation_euler=(math.pi/2,0,0); sc.collection.objects.link(co); sc.camera=co
t=time.time(); sc.render.filepath='/home/claude/w/t_%s.png'%which; bpy.ops.render.render(write_still=True); print('TIME',time.time()-t)
