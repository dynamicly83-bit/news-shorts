s=open('/tmp/b3/sc.py').read()
s=s.replace("tr=[rig.animation_data.nla_tracks.new() for _ in range(2)],n=0)","n=0)").replace("tr=c['tr'][c['n']%2]; c['n']+=1","tr=c['rig'].animation_data.nla_tracks.new(); c['n']+=1").replace("s.extrapolation='HOLD' if hold else 'NOTHING'","s.extrapolation='HOLD' if c['n']==1 else 'HOLD_FORWARD'").replace("if t0>0: s.blend_in","if t0>0 and blend>0: s.blend_in")
exec(s)
world(); k=load(AD+'Knight.glb',('1H_Sword','Badge_Shield')); m=load(AD+'Mage.glb',()); s=load(SK+'Skeleton_Warrior.glb',(),1.75)
b=load(AD+'Barbarian.glb',('Mug','2H_Axe')); print('BARB',[(o.name,o.parent_type,o.parent_bone,[x.type for x in o.modifiers]) for o in b['objs']])
def steal(o,c):
    o.parent=c['rig']
    for x in o.modifiers:
        if x.type=='ARMATURE': x.object=c['rig']
    o.hide_render=False; return o
for o in b['objs']:
    if o.name.startswith('2H_Axe'): axe=steal(o,s)
    elif o.name.startswith('Mug'): mug=steal(o,m)
    else: o.hide_render=True
for o in m['objs']:
    if o.name.startswith('Mage_Hat'): o.hide_render=True
def hide(o,t,v): o.hide_render=v; o.keyframe_insert('hide_render',frame=int(t*FPS))
hide(mug,0,True); hide(mug,9.2,False); hide(mug,12,True)
E=1/FPS; T=[0,4,5.6,9.2,12,14,17,18.5,21.5]
# 전사
play(k,'Walking_A',0,5.6); move(k,[(0,-3.4,-.25,90),(4-E,2.2,-.25,90),(4,6.0,0,90),(5.6-E,6,0,90),(5.6,6.0,0,90),(12-E,6.0,0,90)])
play(k,'2H_Melee_Idle',5.6,9.4,blend=0); play(k,'1H_Melee_Attack_Slice_Diagonal',5.9,6.7,1.2); play(k,'Block_Hit',7.1,7.8); play(k,'Hit_B',8.3,9.0); play(k,'2H_Melee_Idle',9.0,12); play(k,'Hit_A',10.4,11)
play(k,'Hit_A',12.0,12.5,blend=0); play(k,'Death_B',12.5,17,1.5)
play(k,'Lie_StandUp',17.0,18.5,1.6); play(k,'Cheer',18.5,20.0,blend=0); play(k,'Cheer',20.0,21.6)
move(k,[(12,6,0,90),(17-E,6,0,90),(17,6,0,90),(18.5-E,6,0,90),(18.5,.9,1.0,-40),(19.3,.9,1.0,-40),(21,.9,1.0,45),(21.5,.9,1.0,50)])
# 사제
play(m,'Cheer',0,1.7); play(m,'Cheer',1.7,3.2); play(m,'Idle',3.2,9.2); play(m,'Sit_Floor_Idle',9.2,12.5,blend=0); play(m,'Idle',12.5,14,blend=0); play(m,'Spellcast_Raise',17,18.5,1.1,blend=0); play(m,'Walking_A',18.5,21.6,blend=0)
move(m,[(0,.9,1.0,-45),(1.2,.9,1.0,-40),(2.9,.9,1.0,35),(4-E,.9,1.0,50),(4,.9,1.0,0),(9.2-E,.9,1.0,0),(9.2,1.4,.42,-52),(12-E,1.4,.42,-52),(12,.9,1.0,30),(17-E,.9,1.0,30),(17,4.0,.4,80),(18.5-E,4.0,.4,80),(18.5,-3.4,-.25,90),(21.5,1.8,-.25,90)])
# 해골
play(s,'Idle_Combat',0,5.6); play(s,'2H_Melee_Attack_Chop',6.5,7.7,1.25); play(s,'2H_Melee_Attack_Slice',7.8,8.8,1.1); play(s,'2H_Melee_Idle',8.8,9.8); play(s,'2H_Melee_Attack_Chop',9.8,11.2,1.25); play(s,'2H_Melee_Attack_Chop',11.6,12.9,1.4,blend=0); play(s,'Taunt_Longer',12.9,17,1.1); play(s,'Idle_Combat',17,21.6,blend=0)
move(s,[(0,40,30,0),(5.6-E,40,30,0),(5.6,8.3,.1,-90),(14-E,8.3,.1,-90),(14,40,30,0),(18.5-E,40,30,0),(18.5,3.2,7.0,-20),(21.5,2.1,3.6,-20)])
for c in (k,m,s):
    for x in (c['e'],):
        for fc in x.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
            for p in fc.keyframe_points: p.interpolation='LINEAR'
c=cam()
shot(c,0,(-.2,-10.2,2.0),(0,0,1.45),40); shot(c,4-E,(.3,-9.6,2.0),(.45,0,1.45),40)
shot(c,4,(.9,-5.2,1.75),(.9,1,1.55),50); shot(c,5.6-E,(.9,-4.0,1.72),(.9,1,1.6),50)
shot(c,5.6,(6.9,-12.2,2.5),(7.1,0,1.9),40); shot(c,9.2-E,(6.9,-10.8,2.2),(7.1,0,1.9),40)
shot(c,9.2,(-4.6,-1.3,1.5),(7,1.0,1.75),38); shot(c,12-E,(-4.2,-1.25,1.45),(7,1.0,1.7),38)
shot(c,12,(6.7,-11.5,2.0),(7.0,0,1.8),40); shot(c,14-E,(6.4,-9.8,1.6),(6.6,0,1.5),40)
shot(c,14,(6.75,-4.4,6.6),(6.75,0,.1),32); shot(c,17-E,(6.75,-3.9,6.0),(6.75,0,.1),32)
shot(c,17,(5.45,-12.2,2.4),(5.45,0,1.6),40); shot(c,18.5-E,(5.45,-11.4,2.2),(5.45,0,1.6),40)
shot(c,18.5,(.2,-10.2,2.0),(.3,0,1.6),40); shot(c,21.5,(.4,-9.4,2.0),(.6,0,1.6),40)
for w in (c.animation_data.action,c.data.animation_data.action):
    for fc in w.layers[0].strips[0].channelbags[0].fcurves:
        for p in fc.keyframe_points: p.interpolation='LINEAR'
setup(540,960,4); S.cycles.max_bounces=1; S.cycles.diffuse_bounces=1; S.cycles.denoising_quality='FAST'; S.cycles.denoising_prefilter='FAST'; S.cycles.use_adaptive_sampling=False
os.makedirs(B+'fr',exist_ok=True); os.makedirs(B+'pv',exist_ok=True)
if sys.argv[1]=='pv':
    S.render.resolution_percentage=45
    for t in (5,9.8,11,13.6,15,17.3,18.3,20.8): S.frame_set(int(t*FPS)); S.render.filepath=f'{B}pv/{int(t*100):05d}.jpg'; bpy.ops.render.render(write_still=True)
else:
    for f in range(int(sys.argv[2]),int(sys.argv[3])):
        p=f'{B}fr/{f:04d}.jpg'
        if os.path.exists(p): continue
        S.frame_set(f); S.render.filepath=p; bpy.ops.render.render(write_still=True)
print('FILMDONE')
