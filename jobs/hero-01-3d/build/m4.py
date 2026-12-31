import sys; B='/home/claude/news-shorts/jobs/hero-01-3d/build'; sys.path.insert(0,B)
import bpy,math; bpy.ops.wm.read_factory_settings(use_empty=True)
from people2 import *; import paint2
who,of,e=sys.argv[1:4]; AN=[float(x) for x in sys.argv[4].split(',')]
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=32; sc.cycles.use_denoising=True; sc.render.resolution_x=620; sc.render.resolution_y=960; sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.55
for E_,r in((2.0,(48,0,-38)),(.5,(60,0,60))): L=bpy.data.lights.new('s','SUN'); L.energy=E_; L.angle=.3; o=bpy.data.objects.new('s',L); o.rotation_euler=[math.radians(q) for q in r]; sc.collection.objects.link(o)
p=Person(who,1,of); paint2.apply(p,who+('_hero' if of=='hero' else ''),B+'/../paint'); p.setexp(e)
c=bpy.data.cameras.new('c'); c.lens=78; co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co; sc.render.film_transparent=True
for i,a in enumerate(AN):
    p.pose({'RA':(0,7,0),'LA':(0,-7,0),'RL':(0,4,0),'LL':(0,-4,0)},(0,0,0),a); t=Vector((0,0,4.0)); co.location=(0,-22,6.4); co.rotation_euler=(t-co.location).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=f'/home/claude/w/m4_{i}.png'; bpy.ops.render.render(write_still=True)
