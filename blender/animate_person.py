import bpy
import math
from mathutils import Quaternion, Euler

BLEND_IN  = r"C:\Users\maico\Documents\person_rig_only.blend"
BLEND_OUT = r"C:\Users\maico\Documents\person_animated.blend"
GLB_OUT   = r"D:\Opencode\Games\Fazenda\assets\models\person.glb"

bpy.ops.wm.open_mainfile(filepath=BLEND_IN)

# ---- inspect
arm = None
mesh = None
for ob in bpy.data.objects:
    if ob.type == 'ARMATURE' and arm is None:
        arm = ob
    if ob.type == 'MESH' and mesh is None:
        mesh = ob

print("=== INSPECT ===")
for ob in bpy.data.objects:
    print(f"OBJ {ob.name} type={ob.type} parent={ob.parent.name if ob.parent else None}")
    for m in ob.modifiers:
        if m.type == 'ARMATURE':
            print(f"  ARM MOD -> {m.object.name if m.object else None} vg={m.use_vertex_groups} env={m.use_bone_envelopes}")
if mesh:
    print(f"MESH vgroups={[vg.name for vg in mesh.vertex_groups]}")
if arm:
    print(f"ARM bones={[b.name for b in arm.data.bones]}")
    print(f"POSE bones={[b.name for b in arm.pose.bones]}")

if arm is None:
    raise SystemExit("Sem armature")

# ensure pose mode quaternion rotation
for pb in arm.pose.bones:
    pb.rotation_mode = 'QUATERNION'

scene = bpy.context.scene
scene.frame_start = 1
scene.frame_end = 60
scene.render.fps = 30

# ---- helper: set action (Blender 4+ layered actions compatible-ish)
def ensure_action(name):
    act = bpy.data.actions.get(name)
    if act is None:
        act = bpy.data.actions.new(name)
    act.use_fake_user = True
    if not arm.animation_data:
        arm.animation_data_create()
    arm.animation_data.action = act
    return act

def pbone(name):
    return arm.pose.bones.get(name)

def clear_pose():
    for pb in arm.pose.bones:
        pb.location = (0,0,0)
        pb.rotation_quaternion = (1,0,0,0)
        pb.scale = (1,1,1)

def kf_loc(name, frame, loc):
    pb = pbone(name)
    if not pb: 
        print(f"MISS {name}")
        return
    pb.location = loc
    pb.keyframe_insert(data_path="location", frame=frame)

def kf_rot(name, frame, euler_xyz_deg):
    pb = pbone(name)
    if not pb:
        print(f"MISS {name}")
        return
    e = Euler((math.radians(euler_xyz_deg[0]), math.radians(euler_xyz_deg[1]), math.radians(euler_xyz_deg[2])), 'XYZ')
    pb.rotation_quaternion = e.to_quaternion()
    pb.keyframe_insert(data_path="rotation_quaternion", frame=frame)

# ---- IDLE 1-30
clear_pose()
act_idle = ensure_action("Idle")
# neutral
for f in [1,30]:
    kf_loc("root", f, (0,0,0))
    kf_rot("spine", f, (0,0,0))
    kf_rot("head", f, (0,0,0))
    for side in ["L","R"]:
        kf_rot(f"{side}_upperarm", f, (0,0,0))
        kf_rot(f"{side}_lowerarm", f, (0,0,0))
        kf_rot(f"{side}_upperleg", f, (0,0,0))
        kf_rot(f"{side}_lowerleg", f, (0,0,0))
        kf_rot(f"{side}_foot", f, (0,0,0))
# breathe
kf_loc("root", 15, (0,0,0.01))
kf_rot("spine", 15, (1.5,0,0))
kf_rot("head", 15, (-1.0,2.0,0))
kf_rot("L_upperarm", 15, (0,0,2))
kf_rot("R_upperarm", 15, (0,0,-2))

# ---- WALK 31-60 (cycle 24f, 31,43,55)
clear_pose()
act_walk = ensure_action("Walk")

def walk_pose(frame, l_leg, r_leg, l_knee, r_knee, l_arm, r_arm, spine_x, root_z, root_y=0):
    kf_loc("root", frame, (0, root_y, root_z))
    kf_rot("spine", frame, (spine_x, 0, 0))
    kf_rot("head", frame, (-spine_x*0.5, 0, 0))
    kf_rot("L_upperleg", frame, (l_leg,0,0))
    kf_rot("R_upperleg", frame, (r_leg,0,0))
    kf_rot("L_lowerleg", frame, (l_knee,0,0))
    kf_rot("R_lowerleg", frame, (r_knee,0,0))
    kf_rot("L_foot", frame, (-l_knee*0.3,0,0))
    kf_rot("R_foot", frame, (-r_knee*0.3,0,0))
    kf_rot("L_upperarm", frame, (l_arm,0,0))
    kf_rot("R_upperarm", frame, (r_arm,0,0))
    kf_rot("L_lowerarm", frame, (-8,0,0))
    kf_rot("R_lowerarm", frame, (-8,0,0))

# frame 31: L forward, R back
walk_pose(31, -25, 20, 35, 5, 20, -20, 3, 0.0)
# frame 37: passing
walk_pose(37, 0, 0, 5, 5, 0, 0, 2, 0.015)
# frame 43: R forward, L back
walk_pose(43, 20, -25, 5, 35, -20, 20, 3, 0.0)
# frame 49: passing
walk_pose(49, 0, 0, 5, 5, 0, 0, 2, 0.015)
# frame 55: loop to 31
walk_pose(55, -25, 20, 35, 5, 20, -20, 3, 0.0)

# set interpolation linear for walk
for act in [act_idle, act_walk]:
    # Blender 4.x+ layered actions: fcurves may be in layers/strips/channelbags; handle both
    fcurves = []
    if hasattr(act, 'fcurves'):
        fcurves = list(act.fcurves)
    else:
        # try layered API
        try:
            for layer in act.layers:
                for strip in layer.strips:
                    for cb in strip.channelbags:
                        fcurves.extend(list(cb.fcurves))
        except Exception as e:
            print("FCURVE ITER ERR", e)
    for fc in fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'

# make sure both actions are present (push to NLA for export visibility is not required with export_all_actions usually, but keep fake user)
# set active action to idle
arm.animation_data.action = act_idle

# ---- save & export
bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
print("SAVED", BLEND_OUT)

try:
    bpy.ops.export_scene.gltf(
        filepath=GLB_OUT,
        export_format='GLB',
        export_animations=True,
        export_skins=True,
    )
    print("EXPORTED", GLB_OUT)
except Exception as e:
    print("EXPORT ERR", e)
    # fallback minimal
    bpy.ops.export_scene.gltf(filepath=GLB_OUT, export_format='GLB')
    print("EXPORTED FALLBACK", GLB_OUT)

print("DONE")