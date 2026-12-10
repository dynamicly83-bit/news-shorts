# PREVIEW: 1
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
sc.cycles.samples = 12 if PREVIEW else 20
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

# ---------- 구름 (부피) ----------
bpy.ops.mesh.primitive_cube_add(location=(0, 0, 4.8 * ZS))
dom = bpy.context.object; dom.scale = (12.5, 12.5, 5.0 * ZS)
mat = bpy.data.materials.new("cloud"); nt = node_tree(mat); N = nt.nodes; L = nt.links
X = 0
def math_(op, a, b=None, c=None):
    global X
    n = N.new("ShaderNodeMath"); n.operation = op; n.location = (X, 0); X += 160
    for i, v in enumerate((a, b, c)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: L.new(v, n.inputs[i])
    return n.outputs[0]
def rng(v, a, b, c=0.0, d=1.0):
    n = N.new("ShaderNodeMapRange"); n.interpolation_type = "SMOOTHSTEP"; n.clamp = True
    L.new(v, n.inputs[0])
    n.inputs[1].default_value, n.inputs[2].default_value, n.inputs[3].default_value, n.inputs[4].default_value = a, b, c, d
    return n.outputs[0]
tc = N.new("ShaderNodeTexCoord")
sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
# 객체 좌표(-1..1)를 실제 크기로
x = math_("MULTIPLY", sep.outputs[0], 12.5); y = math_("MULTIPLY", sep.outputs[1], 12.5)
z = math_("MULTIPLY_ADD", sep.outputs[2], 5.0, 4.8)
r = math_("SQRT", math_("ADD", math_("MULTIPLY", x, x), math_("MULTIPLY", y, y)))
# 눈벽: 위로 갈수록 바깥으로 벌어지는 벽
rw = math_("MULTIPLY_ADD", z, 0.26, 2.9)
d = math_("DIVIDE", math_("SUBTRACT", r, rw), 1.1)
wall = math_("EXPONENT", math_("MULTIPLY", math_("MULTIPLY", d, d), -1.0))
wall = math_("MULTIPLY", wall, math_("MULTIPLY", rng(z, 0.4, 1.3), rng(z, 8.0, 8.9, 1, 0)))
# 위쪽 모루구름
anv = math_("MULTIPLY", math_("MULTIPLY", rng(z, 7.3, 8.0), rng(z, 8.7, 9.5, 1, 0)), math_("MULTIPLY", rng(r, 9.0, 11.8, 1, 0), rng(r, 3.4, 4.6)))
# 바깥 나선 비구름 띠
ang = math_("ARCTAN2", y, x)
spiral = math_("MULTIPLY_ADD", math_("SINE", math_("ADD", math_("MULTIPLY", ang, 2.0), math_("MULTIPLY", r, 0.85))), 0.5, 0.5)
bands = math_("MULTIPLY", math_("MULTIPLY", rng(r, 4.5, 5.6), rng(r, 8.5, 11.0, 1, 0)), math_("MULTIPLY", rng(z, 0.5, 1.0), rng(z, 2.8, 5.0, 1, 0)))
bands = math_("MULTIPLY", bands, math_("MULTIPLY", spiral, 0.75))
tot = math_("MAXIMUM", math_("MAXIMUM", wall, anv), bands)
# 구름 결
nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.32; nz.inputs["Detail"].default_value = 14; nz.inputs["Roughness"].default_value = 0.58
vec = N.new("ShaderNodeCombineXYZ"); L.new(x, vec.inputs[0]); L.new(y, vec.inputs[1]); L.new(z, vec.inputs[2])
L.new(vec.outputs[0], nz.inputs["Vector"])
nz2 = N.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = 0.07; nz2.inputs["Detail"].default_value = 3
L.new(vec.outputs[0], nz2.inputs["Vector"])
fb = math_("MULTIPLY_ADD", nz2.outputs["Fac"], 0.5, math_("MULTIPLY", nz.outputs["Fac"], 0.75))
grain = rng(fb, 0.5, 0.66)
dens = math_("MULTIPLY", math_("MULTIPLY", tot, grain), 32.0)
# 가운데 얇은 판만 남기기 — 단면도처럼 눈과 눈벽이 보이게
dens = math_("MULTIPLY", dens, rng(math_("MULTIPLY_ADD", nz.outputs["Fac"], 1.4, math_("ABSOLUTE", y)), 1.6, 2.9, 1, 0))
vol = N.new("ShaderNodeVolumePrincipled")
vol.inputs["Color"].default_value = (0.92, 0.93, 0.95, 1); vol.inputs["Anisotropy"].default_value = 0.35
vol.inputs["Absorption Color"].default_value = (0.55, 0.56, 0.6, 1)
L.new(dens, vol.inputs["Density"])
o = N.new("ShaderNodeOutputMaterial"); L.new(vol.outputs[0], o.inputs["Volume"])
dom.data.materials.append(mat)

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
        k = u / 0.4; rr = r0 + (3.4 - r0) * (k ** 1.4); th = th0; zz = 0.25 + 0.4 * k
    elif u < 0.8:
        k = (u - 0.4) / 0.4; zz = 0.65 + 7.7 * k; rr = 2.9 + 0.26 * zz + 0.1; th = th0
    else:
        k = (u - 0.8) / 0.2; zz = 8.35 + 0.3 * k; rr = 3.0 + 0.26 * 8.35 + 5.5 * k; th = th0
    return Vector((rr * math.cos(th), 0, zz * ZS))

def color(u):
    if u < 0.45: return BLUE
    k = min(1, (u - 0.45) / 0.15)
    if u < 0.75: return tuple(BLUE[i] + (ORANGE[i] - BLUE[i]) * k for i in range(4))
    k = min(1, (u - 0.75) / 0.2)
    return tuple(ORANGE[i] + (WHITE[i] - ORANGE[i]) * k for i in range(4))

for i in range(170):
    ob = bpy.data.objects.new(f"p{i}", proto.data); sc.collection.objects.link(ob)
    r0 = random.uniform(6.5, 11.5); th0 = random.choice((0.0, math.pi)); yo = random.uniform(-1.3, 1.3); start = random.randint(-LIFE, FRAMES - 5)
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
        pl = bpy.data.lights.new("heat", "POINT"); pl.color = (1.0, 0.45, 0.12); pl.energy = 250; pl.shadow_soft_size = 1.5
        po = bpy.data.objects.new("heat", pl); sc.collection.objects.link(po)
        po.location = (3.8 * math.cos(ang), 0.0, zz * ZS)

# ---------- 카메라 ----------
tgt = bpy.data.objects.new("tgt", None); sc.collection.objects.link(tgt); tgt.location = (0, 0, 7.6)
cam = bpy.data.cameras.new("cam"); cam.lens = 20
co = bpy.data.objects.new("cam", cam); sc.collection.objects.link(co); sc.camera = co
tr = co.constraints.new("TRACK_TO"); tr.target = tgt; tr.track_axis = "TRACK_NEGATIVE_Z"; tr.up_axis = "UP_Y"
co.location = (-2.0, -25, 8.5); co.keyframe_insert("location", frame=1)
co.location = (1.5, -22, 8.0); co.keyframe_insert("location", frame=FRAMES)

# ---------- 렌더 ----------
if PREVIEW:
    for f in (1, FRAMES // 2, FRAMES):
        sc.frame_set(f); sc.render.filepath = f"{OUT}/{f:04d}.png"
        bpy.ops.render.render(write_still=True)
else:
    sc.render.filepath = f"{OUT}/"
    bpy.ops.render.render(animation=True)
