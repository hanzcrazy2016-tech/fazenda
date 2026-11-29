import bpy, math
from mathutils import Euler

BLEND = r"C:\Users\maico\Documents\person_clean.blend"
GLB_OUT = r"D:\Opencode\Games\Fazenda\assets\models\person.glb"

bpy.ops.wm.open_mainfile(filepath=BLEND)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')

for pb in arm.pose.bones:
    pb.rotation_mode = 'QUATERNION'


def pbone(n):
    return arm.pose.bones.get(n)


def clear_pose():
    for pb in arm.pose.bones:
        pb.location = (0, 0, 0)
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.scale = (1, 1, 1)


def rot(name, x=0, y=0, z=0):
    pb = pbone(name)
    if not pb:
        return
    pb.rotation_quaternion = Euler((math.radians(x), math.radians(y), math.radians(z)), 'XYZ').to_quaternion()


def loc(name, x=0, y=0, z=0):
    pb = pbone(name)
    if not pb:
        return
    pb.location = (x, y, z)


def kf(frame):
    for pb in arm.pose.bones:
        pb.keyframe_insert(data_path="location", frame=frame)
        pb.keyframe_insert(data_path="rotation_quaternion", frame=frame)


def get_fcurves(act):
    if hasattr(act, 'fcurves') and len(act.fcurves):
        return list(act.fcurves)
    fcurves = []
    try:
        for layer in act.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    fcurves.extend(list(cb.fcurves))
    except Exception as e:
        print('FCURVE ERR', e)
    return fcurves


def finalize_action(act, start, end):
    for fc in get_fcurves(act):
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'
    try:
        act.frame_start = start
        act.frame_end = end
        act.use_frame_range = True
    except Exception:
        pass


def ensure_action(name):
    old = bpy.data.actions.get(name)
    if old:
        bpy.data.actions.remove(old)
    if not arm.animation_data:
        arm.animation_data_create()
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    arm.animation_data.action = act
    return act


# ---------------- RUN (16-frame cycle, 1-17 with 17==1) ----------------
act = ensure_action("Run")

def run_contact_l(frame):
    clear_pose()
    loc('root', 0, 0, -0.015)
    rot('spine', 8, 0, -3)
    rot('head', -5, 0, 2)
    rot('L_upperleg', -35, 0, 0); rot('L_lowerleg', 18, 0, 0); rot('L_foot', 12, 0, 0)
    rot('R_upperleg', 30, 0, 0);  rot('R_lowerleg', 12, 0, 0); rot('R_foot', -10, 0, 0)
    rot('L_upperarm', 35, 0, 6);  rot('L_lowerarm', -25, 0, 0)
    rot('R_upperarm', -35, 0, -6); rot('R_lowerarm', -25, 0, 0)
    kf(frame)

def run_down_l(frame):
    clear_pose()
    loc('root', 0, 0, -0.035)
    rot('spine', 10, 0, -1.5)
    rot('head', -6, 0, 1)
    rot('L_upperleg', -18, 0, 0); rot('L_lowerleg', 35, 0, 0); rot('L_foot', -4, 0, 0)
    rot('R_upperleg', 18, 0, 0);  rot('R_lowerleg', 28, 0, 0); rot('R_foot', -18, 0, 0)
    rot('L_upperarm', 20, 0, 4);  rot('L_lowerarm', -30, 0, 0)
    rot('R_upperarm', -20, 0, -4); rot('R_lowerarm', -30, 0, 0)
    kf(frame)

def run_pass_l(frame):
    clear_pose()
    loc('root', 0, 0, 0.02)
    rot('spine', 7, 0, 0)
    rot('head', -4, 0, 0)
    rot('L_upperleg', 10, 0, 0); rot('L_lowerleg', 15, 0, 0); rot('L_foot', 0, 0, 0)
    rot('R_upperleg', -15, 0, 0); rot('R_lowerleg', 45, 0, 0); rot('R_foot', -12, 0, 0)
    rot('L_upperarm', -10, 0, 0); rot('L_lowerarm', -20, 0, 0)
    rot('R_upperarm', 10, 0, 0);  rot('R_lowerarm', -20, 0, 0)
    kf(frame)

def run_up_l(frame):
    clear_pose()
    loc('root', 0, 0, 0.03)
    rot('spine', 6, 0, 2)
    rot('head', -3, 0, -1)
    rot('L_upperleg', 22, 0, 0); rot('L_lowerleg', 10, 0, 0); rot('L_foot', 5, 0, 0)
    rot('R_upperleg', -28, 0, 0); rot('R_lowerleg', 30, 0, 0); rot('R_foot', 8, 0, 0)
    rot('L_upperarm', -25, 0, -3); rot('L_lowerarm', -18, 0, 0)
    rot('R_upperarm', 25, 0, 3);   rot('R_lowerarm', -18, 0, 0)
    kf(frame)

def run_contact_r(frame):
    clear_pose()
    loc('root', 0, 0, -0.015)
    rot('spine', 8, 0, 3)
    rot('head', -5, 0, -2)
    rot('L_upperleg', 30, 0, 0); rot('L_lowerleg', 12, 0, 0); rot('L_foot', -10, 0, 0)
    rot('R_upperleg', -35, 0, 0); rot('R_lowerleg', 18, 0, 0); rot('R_foot', 12, 0, 0)
    rot('L_upperarm', -35, 0, -6); rot('L_lowerarm', -25, 0, 0)
    rot('R_upperarm', 35, 0, 6);   rot('R_lowerarm', -25, 0, 0)
    kf(frame)

def run_down_r(frame):
    clear_pose()
    loc('root', 0, 0, -0.035)
    rot('spine', 10, 0, 1.5)
    rot('head', -6, 0, -1)
    rot('L_upperleg', 18, 0, 0); rot('L_lowerleg', 28, 0, 0); rot('L_foot', -18, 0, 0)
    rot('R_upperleg', -18, 0, 0); rot('R_lowerleg', 35, 0, 0); rot('R_foot', -4, 0, 0)
    rot('L_upperarm', -20, 0, -4); rot('L_lowerarm', -30, 0, 0)
    rot('R_upperarm', 20, 0, 4);   rot('R_lowerarm', -30, 0, 0)
    kf(frame)

def run_pass_r(frame):
    clear_pose()
    loc('root', 0, 0, 0.02)
    rot('spine', 7, 0, 0)
    rot('head', -4, 0, 0)
    rot('L_upperleg', -15, 0, 0); rot('L_lowerleg', 45, 0, 0); rot('L_foot', -12, 0, 0)
    rot('R_upperleg', 10, 0, 0); rot('R_lowerleg', 15, 0, 0); rot('R_foot', 0, 0, 0)
    rot('L_upperarm', 10, 0, 0); rot('L_lowerarm', -20, 0, 0)
    rot('R_upperarm', -10, 0, 0); rot('R_lowerarm', -20, 0, 0)
    kf(frame)

def run_up_r(frame):
    clear_pose()
    loc('root', 0, 0, 0.03)
    rot('spine', 6, 0, -2)
    rot('head', -3, 0, 1)
    rot('L_upperleg', -28, 0, 0); rot('L_lowerleg', 30, 0, 0); rot('L_foot', 8, 0, 0)
    rot('R_upperleg', 22, 0, 0); rot('R_lowerleg', 10, 0, 0); rot('R_foot', 5, 0, 0)
    rot('L_upperarm', 25, 0, 3); rot('L_lowerarm', -18, 0, 0)
    rot('R_upperarm', -25, 0, -3); rot('R_lowerarm', -18, 0, 0)
    kf(frame)

run_contact_l(1)
run_down_l(3)
run_pass_l(5)
run_up_l(7)
run_contact_r(9)
run_down_r(11)
run_pass_r(13)
run_up_r(15)
run_contact_l(17)
finalize_action(act, 1, 16)

# ---------------- JUMP (air loop, 1-12) ----------------
act = ensure_action("Jump")
clear_pose()
# air pose - compact, legs slightly tucked, arms up/back a bit
loc('root', 0, 0, 0.02)
rot('spine', 2, 0, 0)
rot('head', -2, 0, 0)
rot('L_upperleg', -12, 0, 2); rot('L_lowerleg', 30, 0, 0); rot('L_foot', -10, 0, 0)
rot('R_upperleg', -6, 0, -2);  rot('R_lowerleg', 22, 0, 0); rot('R_foot', -8, 0, 0)
rot('L_upperarm', -20, 0, 10); rot('L_lowerarm', -15, 0, 0)
rot('R_upperarm', -20, 0, -10); rot('R_lowerarm', -15, 0, 0)
kf(1)
# slight bob
clear_pose()
loc('root', 0, 0, 0.03)
rot('spine', 1, 0, 0)
rot('head', -1, 0, 0)
rot('L_upperleg', -10, 0, 2); rot('L_lowerleg', 26, 0, 0); rot('L_foot', -8, 0, 0)
rot('R_upperleg', -8, 0, -2);  rot('R_lowerleg', 24, 0, 0); rot('R_foot', -10, 0, 0)
rot('L_upperarm', -18, 0, 8); rot('L_lowerarm', -12, 0, 0)
rot('R_upperarm', -18, 0, -8); rot('R_lowerarm', -12, 0, 0)
kf(6)
clear_pose()
loc('root', 0, 0, 0.02)
rot('spine', 2, 0, 0)
rot('head', -2, 0, 0)
rot('L_upperleg', -12, 0, 2); rot('L_lowerleg', 30, 0, 0); rot('L_foot', -10, 0, 0)
rot('R_upperleg', -6, 0, -2);  rot('R_lowerleg', 22, 0, 0); rot('R_foot', -8, 0, 0)
rot('L_upperarm', -20, 0, 10); rot('L_lowerarm', -15, 0, 0)
rot('R_upperarm', -20, 0, -10); rot('R_lowerarm', -15, 0, 0)
kf(12)
finalize_action(act, 1, 12)

# Restore Idle active
idle = bpy.data.actions.get('Idle')
if idle:
    arm.animation_data.action = idle

bpy.ops.wm.save_as_mainfile(filepath=BLEND)
bpy.ops.export_scene.gltf(filepath=GLB_OUT, export_format='GLB', export_animations=True, export_skins=True)
print('EXPORTED actions', [a.name for a in bpy.data.actions])
print('DONE')
