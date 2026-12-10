# FPS: 15
# 태풍 엔진 원리 (롱폼 21~27줄): 바다 위 태풍 단면(앞쪽 절반을 잘라 속을 보여 줌)
# 파란 수증기 알갱이가 바다에서 빨려 들어와 눈벽을 타고 솟으며 주황색(열)으로 바뀌고, 꼭대기에서 퍼져 나감.
import bpy, math, random, sys
from mathutils import Vector

OUT = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "/tmp/fr"
SRC = [a for a in sys.argv if a.endswith(".py")][-1]
PREVIEW = "# PREVIEW: 1" in open(SRC, encoding="utf-8").read().splitlines()[:3]
FRAMES = 90  # 15fps × 6초
random.seed(7)
ZS = 1.7   # 높이 과장 (단면도가 잘 보이게)

# ---------- 초기화 ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, FRAMES
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = 16 if PREVIEW else 20
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4
sc.cycles.volume_bounces = 1
sc.cycles.volume_step_rate = 3.0
sc.cycles.volume_max_steps = 256
sc.render.resolution_x, sc.render.resolution_y = (432, 768) if PREVIEW else (540, 960)
sc.render.image_settings.file_format = "PNG"
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - High Contrast"


def node_tree(mat):
    mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    return nt


# ---------- 하늘 ----------
w = bpy.data.worlds.new("sky"); sc.world = w
nt = node_tree(w)
sky = nt.nodes.new("ShaderNodeTexSky"); sky.sky_type = "NISHITA"
sky.sun_elevation = math.radians(9); sky.sun_rotation = math.radians(150); sky.altitude = 1000
bg = nt.nodes.new("ShaderNodeBackground"); bg.inputs[1].default_value = 0.16
o = nt.nodes.new("ShaderNodeOutputWorld")
nt.links.new(sky.outputs[0], bg.inputs[0]); nt.links.new(bg.outputs[0], o.inputs[0])

sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 6.5; sun.angle = math.radians(2)
so = bpy.data.objects.new("sun", sun); sc.collection.objects.link(so)
so.rotation_euler = (math.radians(66), 0, math.radians(-38))

# ---------- 바다 (평면 + 물결 굴곡) ----------
bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, 0))
sea = bpy.context.object
mat = bpy.data.materials.new("sea"); nt = node_tree(mat)
b = nt.nodes.new("ShaderNodeBsdfPrincipled")
b.inputs["Base Color"].default_value = (0.004, 0.02, 0.035, 1); b.inputs["Roughness"].default_value = 0.12
b.inputs["IOR"].default_value = 1.33
wv = nt.nodes.new("ShaderNodeTexNoise"); wv.inputs["Scale"].default_value = 1.2; wv.inputs["Detail"].default_value = 8
mp = nt.nodes.new("ShaderNodeMapping"); tc2 = nt.nodes.new("ShaderNodeTexCoord")
nt.links.new(tc2.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], wv.inputs["Vector"])
mp.inputs["Location"].default_value = (0, 0, 0); mp.inputs["Location"].keyframe_insert("default_value", frame=1)
mp.inputs["Location"].default_value = (0.8, 0.5, 0.6); mp.inputs["Location"].keyframe_insert("default_value", frame=FRAMES)
bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.35; bump.inputs["Distance"].default_value = 0.4
nt.links.new(wv.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs[0], b.inputs["Normal"])
o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(b.outputs[0], o.inputs[0])
sea.data.materials.append(mat)

# ---------- 구름 (메타볼: 뭉게구름 덩어리) ----------
mb = bpy.data.metaballs.new("cloud"); mb.resolution = 0.18; mb.render_resolution = 0.07; mb.threshold = 0.6
cob = bpy.data.objects.new("cloud", mb); sc.collection.objects.link(cob)
def puff(x, y, z, r):
    e = mb.elements.new(); e.co = (x, y, z * ZS); e.radius = r
for side in (-1, 1):
    # 눈벽: 위로 갈수록 바깥으로 벌어지는 구름 기둥
    zz = 0.5
    while zz < 8.6:
        rw = 3.2 + 0.30 * zz
        for _ in range(4):
            puff(side * (rw + random.uniform(-0.2, 1.2)), random.uniform(-1.6, 1.6), zz + random.uniform(-0.25, 0.25), random.uniform(1.6, 2.3))
        zz += 0.55
    # 꼭대기 모루구름 (바깥으로 퍼짐)
    xx = 4.6
    while xx < 11.5:
        for _ in range(3):
            puff(side * xx, random.uniform(-1.6, 1.6), 8.5 + random.uniform(-0.3, 0.3) - 0.06 * (xx - 4.6), random.uniform(1.5, 2.1) * (1.1 - 0.035 * (xx - 4.6)))
        xx += 0.8
    # 바깥 나선 비구름 (띄엄띄엄 솟은 탑)
    for cx, top in ((7.4, 4.2), (10.2, 3.0), (12.6, 2.2)):
        zz = 0.6
        while zz < top:
            for _ in range(2):
                puff(side * (cx + random.uniform(-0.5, 0.5)), random.uniform(-1.4, 1.4), zz, random.uniform(1.3, 1.8))
            zz += 0.6
# 메타볼 → 메시 → 부피(구름)로 변환하고, 구름 결 노이즈로 가장자리를 부풀림
bpy.context.view_layer.objects.active = cob; cob.select_set(True)
bpy.ops.object.convert(target="MESH")
src = bpy.context.view_layer.objects.active; src.hide_render = True
vdata = bpy.data.volumes.new("cloudvol"); cob = bpy.data.objects.new("cloudvol", vdata); sc.collection.objects.link(cob)
m2v = cob.modifiers.new("vol", "MESH_TO_VOLUME"); m2v.object = src; m2v.resolution_mode = "VOXEL_SIZE"; m2v.voxel_size = 0.12; m2v.interior_band_width = 0.3
m2v.density = 1.0
tex = bpy.data.textures.new("cl", "CLOUDS"); tex.noise_scale = 0.9; tex.noise_depth = 4; tex.noise_basis = "BLENDER_ORIGINAL"
vd = cob.modifiers.new("disp", "VOLUME_DISPLACE"); vd.texture = tex; vd.strength = 0.9; vd.texture_mid_level = (0.5, 0.5, 0.5)
mat = bpy.data.materials.new("cloud"); nt = node_tree(mat)
vol = nt.nodes.new("ShaderNodeVolumePrincipled")
vol.inputs["Color"].default_value = (0.95, 0.95, 0.97, 1); vol.inputs["Anisotropy"].default_value = 0.4
vol.inputs["Absorption Color"].default_value = (0.5, 0.52, 0.56, 1)
att = nt.nodes.new("ShaderNodeAttribute"); att.attribute_name = "density"
mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = 7.0
nt.links.new(att.outputs["Fac"], mul.inputs[0]); nt.links.new(mul.outputs[0], vol.inputs["Density"])
o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(vol.outputs[0], o.inputs["Volume"])
vdata.materials.append(mat)

# ---------- 수증기 → 열 알갱이 ----------
pm = bpy.data.materials.new("vapor"); nt = node_tree(pm)
oi = nt.nodes.new("ShaderNodeObjectInfo"); em = nt.nodes.new("ShaderNodeEmission"); em.inputs[1].default_value = 6.0
o = nt.nodes.new("ShaderNodeOutputMaterial")
nt.links.new(oi.outputs["Color"], em.inputs[0]); nt.links.new(em.outputs[0], o.inputs[0])
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.17, segments=12, ring_count=8)
proto = bpy.context.object; proto.data.materials.append(pm); proto.hide_render = True; proto.hide_viewport = True
BLUE, ORANGE, WHITE = (0.05, 0.45, 1.0, 1), (1.0, 0.25, 0.02, 1), (1.0, 0.75, 0.45, 1)
LIFE = 75

def path(u, r0, th0):
    """u: 0..1 — 0~0.4 빨려 들어옴, 0.4~0.8 눈벽 타고 상승, 0.8~1 꼭대기에서 퍼짐"""
    if u < 0.4:
        k = u / 0.4; rr = r0 + (2.6 - r0) * (k ** 1.4); th = th0; zz = 0.25 + 0.4 * k
    elif u < 0.8:
        k = (u - 0.4) / 0.4; zz = 0.65 + 7.7 * k; rr = 2.6 + 0.30 * zz; th = th0
    else:
        k = (u - 0.8) / 0.2; zz = 8.35 + 0.3 * k; rr = 2.6 + 0.30 * 8.35 + 7.0 * k; th = th0
    return Vector((rr * math.cos(th), 0, zz * ZS))

def color(u):
    if u < 0.45: return BLUE
    k = min(1, (u - 0.45) / 0.15)
    if u < 0.75: return tuple(BLUE[i] + (ORANGE[i] - BLUE[i]) * k for i in range(4))
    k = min(1, (u - 0.75) / 0.2)
    return tuple(ORANGE[i] + (WHITE[i] - ORANGE[i]) * k for i in range(4))

for i in range(170):
    ob = bpy.data.objects.new(f"p{i}", proto.data); sc.collection.objects.link(ob)
    r0 = random.uniform(6.5, 11.5); th0 = random.choice((0.0, math.pi)); yo = random.uniform(-4.4, -3.8); start = random.randint(-LIFE, FRAMES - 5)
    for f in range(1, FRAMES + 1, 3):
        u = (f - start) / LIFE
        alive = 0 <= u <= 1
        uu = min(max(u, 0), 1)
        ob.location = path(uu, r0, th0) + Vector((0, yo, 0)); ob.keyframe_insert("location", frame=f)
        s = 1.0 if alive else 0.0
        ob.scale = (s, s, s); ob.keyframe_insert("scale", frame=f)
        ob.color = color(uu); ob.keyframe_insert("color", frame=f)
    for fc in ob.animation_data.action.fcurves:
        if fc.data_path == "scale":
            for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"

# 눈벽 속 열기 (주황 빛)
for zz in (2.5, 4.5, 6.5):
    for ang in (0.0, math.pi):
        pl = bpy.data.lights.new("heat", "POINT"); pl.color = (1.0, 0.45, 0.12); pl.energy = 120; pl.shadow_soft_size = 1.5
        po = bpy.data.objects.new("heat", pl); sc.collection.objects.link(po)
        po.location = (4.2 * math.cos(ang), -5.0, zz * ZS)

# ---------- 카메라 ----------
tgt = bpy.data.objects.new("tgt", None); sc.collection.objects.link(tgt); tgt.location = (0, 0, 7.6)
cam = bpy.data.cameras.new("cam"); cam.lens = 25
co = bpy.data.objects.new("cam", cam); sc.collection.objects.link(co); sc.camera = co
tr = co.constraints.new("TRACK_TO"); tr.target = tgt; tr.track_axis = "TRACK_NEGATIVE_Z"; tr.up_axis = "UP_Y"
co.location = (-2.5, -31, 8.2); co.keyframe_insert("location", frame=1)
co.location = (1.5, -27.5, 7.8); co.keyframe_insert("location", frame=FRAMES)

# ---------- 렌더 (여러 대에 나눠서) ----------
import os
C, NC = int(os.environ.get("CHUNK", 0)), int(os.environ.get("NCHUNK", 1))
frames = (1, FRAMES // 2, FRAMES) if PREVIEW else range(1, FRAMES + 1)
for i, f in enumerate(frames):
    if i % NC != C: continue
    sc.frame_set(f); sc.render.filepath = f"{OUT}/{f:04d}.png"
    bpy.ops.render.render(write_still=True)
