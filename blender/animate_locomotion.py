"""Author the six locomotion/jump clips for the Fazenda player rig.

Headless usage:
    blender.exe --background --python blender/animate_locomotion.py

Reads  blender/work_locomotion.blend  (a copy of Documents/person_clean.blend)
Writes blender/out_locomotion.blend and blender/locomotion_report.txt

Contract (see docs/superpowers/specs/2026-11-29-animacoes-acoes-jogo-design.md):
    Idle      1.0 s  loop   frames 1..30
    Walk      0.8 s  loop   frames 1..24
    Run       0.53 s loop   frames 1..16
    JumpStart 0.2 s  one-shot frames 1..6  (quick crouch, no gameplay delay)
    Jump      0.3 s  loop   frames 1..9
    Fall      0.3 s  loop   frames 1..9

The glTF exporter writes time = frame / fps and clips to the action frame range,
so the frame ranges above produce the exact target durations. Loops are authored
with an explicit final keyframe that duplicates the first pose, which removes the
pop at the loop seam (the old clips closed one frame *after* the action range).
"""

import math
import os

import bpy
from mathutils import Euler

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, "work_locomotion.blend")
OUT = os.path.join(HERE, "out_locomotion.blend")
REPORT = os.path.join(HERE, "locomotion_report.txt")

FPS = 30
CLIP_ORDER = ["Idle", "Walk", "Run", "JumpStart", "Jump", "Fall"]
# frame_start, frame_end, loop
CLIP_RANGES = {
    "Idle":       (1, 30, True),
    "Walk":       (1, 24, True),
    "Run":        (1, 16, True),
    "JumpStart":  (1, 6,  False),
    "Jump":       (1, 9,  True),
    "Fall":       (1, 9,  True),
}

if not os.path.isfile(WORK):
    raise RuntimeError("Missing working copy: %s" % WORK)

bpy.ops.wm.open_mainfile(filepath=WORK)

arm = bpy.data.objects.get("Armature")
if arm is None or arm.type != "ARMATURE":
    arm = next((o for o in bpy.data.objects if o.type == "ARMATURE"), None)
if arm is None:
    raise RuntimeError("No Armature object in %s" % WORK)

for pb in arm.pose.bones:
    pb.rotation_mode = "QUATERNION"

if arm.animation_data is None:
    arm.animation_data_create()
arm.animation_data.action = None
for act in list(bpy.data.actions):
    bpy.data.actions.remove(act)


# ---------------------------------------------------------------- helpers

def clear_pose():
    for pb in arm.pose.bones:
        pb.location = (0.0, 0.0, 0.0)
        pb.rotation_quaternion = (1.0, 0.0, 0.0, 0.0)
        pb.scale = (1.0, 1.0, 1.0)


def quat(xyz_deg):
    x, y, z = xyz_deg
    return Euler((math.radians(x), math.radians(y), math.radians(z)), "XYZ").to_quaternion()


def apply_pose(root_z=0.0, rotations=None):
    """Set a whole-body pose. Unspecified bones stay neutral."""
    clear_pose()
    if root_z:
        arm.pose.bones["root"].location = (0.0, 0.0, root_z)
    for name, xyz in (rotations or {}).items():
        pb = arm.pose.bones.get(name)
        if pb is None:
            print("WARN missing bone %s" % name)
            continue
        pb.rotation_quaternion = quat(xyz)


def kf(frame):
    """Key every pose bone (location + quaternion) -> 147 fcurves per clip."""
    for pb in arm.pose.bones:
        pb.keyframe_insert(data_path="location", frame=frame)
        pb.keyframe_insert(data_path="rotation_quaternion", frame=frame)


def mirror(rotations):
    """Mirror a left-forward pose dict to right-forward (flip Y/Z, swap L/R)."""
    out = {}
    for name, (x, y, z) in rotations.items():
        if name.startswith("L_"):
            mname = "R_" + name[2:]
        elif name.startswith("R_"):
            mname = "L_" + name[2:]
        else:
            mname = name  # spine/head sway also flips
        out[mname] = (x, -y, -z)
    return out


def new_action(name):
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    arm.animation_data.action = act
    return act


def iter_fcurves(act):
    """Blender 5.x layered actions keep curves in channelbags."""
    curves = []
    if hasattr(act, "fcurves"):
        try:
            curves = list(act.fcurves)
        except Exception:
            curves = []
    if not curves and hasattr(act, "layers"):
        for layer in act.layers:
            for strip in layer.strips:
                if hasattr(strip, "channelbags"):
                    for cb in strip.channelbags:
                        curves.extend(list(cb.fcurves))
    return curves


def finalize(act, name):
    start, end, loop = CLIP_RANGES[name]
    for fc in iter_fcurves(act):
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
    act.use_frame_range = True
    act.frame_start = start
    act.frame_end = end
    return act


# ---------------------------------------------------------------- pose sets

def idle_pose(breath):
    """Neutral stance; breath in the middle, identical neutral at both ends."""
    if not breath:
        return 0.0, {}
    return 0.006, {
        "spine": (1.2, 0.0, 0.0),
        "head": (-0.8, 1.5, 0.0),
        "hat": (0.0, 0.8, 0.0),
        "L_upperarm": (0.0, 0.0, 1.5),
        "R_upperarm": (0.0, 0.0, -1.5),
        "L_lowerarm": (-1.0, 0.0, 0.0),
        "R_lowerarm": (-1.0, 0.0, 0.0),
    }


def walk_contact_l():
    return -0.008, {
        "spine": (3.0, 0.0, -2.0), "head": (-2.0, 0.0, 1.0),
        "L_hip": (0.0, 0.0, 0.5), "R_hip": (0.0, 0.0, 0.5),
        "L_upperleg": (-22.0, 0.0, 0.0), "L_lowerleg": (8.0, 0.0, 0.0),
        "L_foot": (8.0, 0.0, 0.0),
        "R_upperleg": (18.0, 0.0, 0.0), "R_lowerleg": (6.0, 0.0, 0.0),
        "R_foot": (-6.0, 0.0, 0.0),
        "L_shoulder": (0.0, 0.0, 0.5), "R_shoulder": (0.0, 0.0, 0.5),
        "L_upperarm": (18.0, 0.0, 4.0), "L_lowerarm": (-12.0, 0.0, 0.0),
        "R_upperarm": (-18.0, 0.0, -4.0), "R_lowerarm": (-12.0, 0.0, 0.0),
    }


def walk_down_l():
    return -0.020, {
        "spine": (4.0, 0.0, -1.0), "head": (-2.5, 0.0, 0.5),
        "L_upperleg": (-12.0, 0.0, 0.0), "L_lowerleg": (22.0, 0.0, 0.0),
        "L_foot": (-2.0, 0.0, 0.0),
        "R_upperleg": (10.0, 0.0, 0.0), "R_lowerleg": (16.0, 0.0, 0.0),
        "R_foot": (-10.0, 0.0, 0.0),
        "L_upperarm": (12.0, 0.0, 2.5), "L_lowerarm": (-15.0, 0.0, 0.0),
        "R_upperarm": (-12.0, 0.0, -2.5), "R_lowerarm": (-15.0, 0.0, 0.0),
    }


def walk_pass_l():
    return 0.010, {
        "spine": (2.5, 0.0, 0.0), "head": (-1.5, 0.0, 0.0),
        "L_upperleg": (4.0, 0.0, 0.0), "L_lowerleg": (6.0, 0.0, 0.0),
        "L_foot": (0.0, 0.0, 0.0),
        "R_upperleg": (-8.0, 0.0, 0.0), "R_lowerleg": (30.0, 0.0, 0.0),
        "R_foot": (-8.0, 0.0, 0.0),
        "L_upperarm": (-3.0, 0.0, 0.0), "L_lowerarm": (-8.0, 0.0, 0.0),
        "R_upperarm": (3.0, 0.0, 0.0), "R_lowerarm": (-8.0, 0.0, 0.0),
    }


def walk_up_l():
    return 0.015, {
        "spine": (2.0, 0.0, 1.0), "head": (-1.0, 0.0, -0.5),
        "L_upperleg": (12.0, 0.0, 0.0), "L_lowerleg": (5.0, 0.0, 0.0),
        "L_foot": (3.0, 0.0, 0.0),
        "R_upperleg": (-18.0, 0.0, 0.0), "R_lowerleg": (20.0, 0.0, 0.0),
        "R_foot": (3.0, 0.0, 0.0),
        "L_upperarm": (-12.0, 0.0, -1.5), "L_lowerarm": (-8.0, 0.0, 0.0),
        "R_upperarm": (12.0, 0.0, 1.5), "R_lowerarm": (-8.0, 0.0, 0.0),
    }


def run_contact_l():
    return -0.012, {
        "spine": (7.0, 0.0, -2.5), "head": (-4.0, 0.0, 1.5),
        "L_upperleg": (-30.0, 0.0, 0.0), "L_lowerleg": (15.0, 0.0, 0.0),
        "L_foot": (10.0, 0.0, 0.0),
        "R_upperleg": (26.0, 0.0, 0.0), "R_lowerleg": (10.0, 0.0, 0.0),
        "R_foot": (-8.0, 0.0, 0.0),
        "L_upperarm": (28.0, 0.0, 5.0), "L_lowerarm": (-20.0, 0.0, 0.0),
        "R_upperarm": (-28.0, 0.0, -5.0), "R_lowerarm": (-20.0, 0.0, 0.0),
    }


def run_down_l():
    return -0.030, {
        "spine": (8.0, 0.0, -1.0), "head": (-5.0, 0.0, 0.5),
        "L_upperleg": (-15.0, 0.0, 0.0), "L_lowerleg": (30.0, 0.0, 0.0),
        "L_foot": (-3.0, 0.0, 0.0),
        "R_upperleg": (15.0, 0.0, 0.0), "R_lowerleg": (24.0, 0.0, 0.0),
        "R_foot": (-14.0, 0.0, 0.0),
        "L_upperarm": (16.0, 0.0, 3.0), "L_lowerarm": (-25.0, 0.0, 0.0),
        "R_upperarm": (-16.0, 0.0, -3.0), "R_lowerarm": (-25.0, 0.0, 0.0),
    }


def run_pass_l():
    return 0.020, {
        "spine": (6.0, 0.0, 0.0), "head": (-3.5, 0.0, 0.0),
        "L_upperleg": (8.0, 0.0, 0.0), "L_lowerleg": (12.0, 0.0, 0.0),
        "L_foot": (0.0, 0.0, 0.0),
        "R_upperleg": (-12.0, 0.0, 0.0), "R_lowerleg": (38.0, 0.0, 0.0),
        "R_foot": (-10.0, 0.0, 0.0),
        "L_upperarm": (-8.0, 0.0, 0.0), "L_lowerarm": (-16.0, 0.0, 0.0),
        "R_upperarm": (8.0, 0.0, 0.0), "R_lowerarm": (-16.0, 0.0, 0.0),
    }


def run_up_l():
    return 0.028, {
        "spine": (5.0, 0.0, 1.5), "head": (-2.5, 0.0, -1.0),
        "L_upperleg": (20.0, 0.0, 0.0), "L_lowerleg": (8.0, 0.0, 0.0),
        "L_foot": (4.0, 0.0, 0.0),
        "R_upperleg": (-24.0, 0.0, 0.0), "R_lowerleg": (26.0, 0.0, 0.0),
        "R_foot": (6.0, 0.0, 0.0),
        "L_upperarm": (-22.0, 0.0, -3.0), "L_lowerarm": (-15.0, 0.0, 0.0),
        "R_upperarm": (22.0, 0.0, 3.0), "R_lowerarm": (-15.0, 0.0, 0.0),
    }


def jumpstart_pre():
    return 0.0, {
        "spine": (1.0, 0.0, 0.0), "head": (-0.5, 0.0, 0.0),
        "L_upperleg": (-3.0, 0.0, 0.0), "L_lowerleg": (6.0, 0.0, 0.0),
        "L_foot": (-3.0, 0.0, 0.0),
        "R_upperleg": (-3.0, 0.0, 0.0), "R_lowerleg": (6.0, 0.0, 0.0),
        "R_foot": (-3.0, 0.0, 0.0),
        "L_upperarm": (4.0, 0.0, 1.0), "L_lowerarm": (-5.0, 0.0, 0.0),
        "R_upperarm": (4.0, 0.0, -1.0), "R_lowerarm": (-5.0, 0.0, 0.0),
    }


def jumpstart_crouch():
    return -0.070, {
        "spine": (14.0, 0.0, 0.0), "head": (-6.0, 0.0, 0.0),
        "L_upperleg": (-38.0, 0.0, 3.0), "L_lowerleg": (60.0, 0.0, 0.0),
        "L_foot": (-18.0, 0.0, 0.0),
        "R_upperleg": (-38.0, 0.0, -3.0), "R_lowerleg": (60.0, 0.0, 0.0),
        "R_foot": (-18.0, 0.0, 0.0),
        "L_upperarm": (20.0, 0.0, 7.0), "L_lowerarm": (-28.0, 0.0, 0.0),
        "R_upperarm": (20.0, 0.0, -7.0), "R_lowerarm": (-28.0, 0.0, 0.0),
    }


def jumpstart_launch():
    return 0.030, {
        "spine": (-6.0, 0.0, 0.0), "head": (3.0, 0.0, 0.0),
        "L_upperleg": (-16.0, 0.0, 2.0), "L_lowerleg": (16.0, 0.0, 0.0),
        "L_foot": (12.0, 0.0, 0.0),
        "R_upperleg": (-12.0, 0.0, -2.0), "R_lowerleg": (14.0, 0.0, 0.0),
        "R_foot": (12.0, 0.0, 0.0),
        "L_upperarm": (-55.0, 0.0, 14.0), "L_lowerarm": (-12.0, 0.0, 0.0),
        "R_upperarm": (-50.0, 0.0, -14.0), "R_lowerarm": (-12.0, 0.0, 0.0),
    }


def jump_rise():
    return 0.020, {
        "spine": (-2.0, 0.0, 0.0), "head": (1.5, 0.0, 0.0),
        "L_upperleg": (-28.0, 0.0, 3.0), "L_lowerleg": (50.0, 0.0, 0.0),
        "L_foot": (-14.0, 0.0, 0.0),
        "R_upperleg": (-12.0, 0.0, -3.0), "R_lowerleg": (32.0, 0.0, 0.0),
        "R_foot": (-10.0, 0.0, 0.0),
        "L_upperarm": (-55.0, 0.0, 12.0), "L_lowerarm": (-18.0, 0.0, 0.0),
        "R_upperarm": (-50.0, 0.0, -12.0), "R_lowerarm": (-18.0, 0.0, 0.0),
    }


def jump_peak():
    return 0.035, {
        "spine": (0.0, 0.0, 0.0), "head": (-1.0, 0.0, 0.0),
        "L_upperleg": (-32.0, 0.0, 4.0), "L_lowerleg": (58.0, 0.0, 0.0),
        "L_foot": (-16.0, 0.0, 0.0),
        "R_upperleg": (-8.0, 0.0, -4.0), "R_lowerleg": (26.0, 0.0, 0.0),
        "R_foot": (-6.0, 0.0, 0.0),
        "L_upperarm": (-62.0, 0.0, 14.0), "L_lowerarm": (-18.0, 0.0, 0.0),
        "R_upperarm": (-55.0, 0.0, -14.0), "R_lowerarm": (-18.0, 0.0, 0.0),
    }


def fall_pose(prepare=False):
    if prepare:
        return -0.008, {
            "spine": (6.0, 0.0, 0.0), "head": (-4.0, 0.0, 0.0),
            "L_upperleg": (-9.0, 0.0, 3.0), "L_lowerleg": (22.0, 0.0, 0.0),
            "L_foot": (10.0, 0.0, 0.0),
            "R_upperleg": (-5.0, 0.0, -3.0), "R_lowerleg": (16.0, 0.0, 0.0),
            "R_foot": (8.0, 0.0, 0.0),
            "L_upperarm": (-4.0, 0.0, 32.0), "L_lowerarm": (-14.0, 0.0, 0.0),
            "R_upperarm": (-4.0, 0.0, -32.0), "R_lowerarm": (-14.0, 0.0, 0.0),
        }
    return 0.0, {
        "spine": (5.0, 0.0, 0.0), "head": (-3.0, 0.0, 0.0),
        "L_upperleg": (-12.0, 0.0, 3.0), "L_lowerleg": (25.0, 0.0, 0.0),
        "L_foot": (8.0, 0.0, 0.0),
        "R_upperleg": (-6.0, 0.0, -3.0), "R_lowerleg": (18.0, 0.0, 0.0),
        "R_foot": (6.0, 0.0, 0.0),
        "L_upperarm": (-8.0, 0.0, 28.0), "L_lowerarm": (-12.0, 0.0, 0.0),
        "R_upperarm": (-8.0, 0.0, -28.0), "R_lowerarm": (-12.0, 0.0, 0.0),
    }


def key_pose(frame, pose):
    root_z, rotations = pose
    apply_pose(root_z, rotations)
    kf(frame)


# ---------------------------------------------------------------- authoring

# Idle: 30 frames, neutral at 1 and 30, small breath at 15.
idle = new_action("Idle")
key_pose(1, idle_pose(False))
key_pose(15, idle_pose(True))
key_pose(30, idle_pose(False))
finalize(idle, "Idle")

# Walk: 24-frame cycle, 8 evenly spaced phases over frames 1..24.
# The final keyframe lands exactly on frame 24 and duplicates frame 1.
walk = new_action("Walk")
walk_l = [walk_contact_l, walk_down_l, walk_pass_l, walk_up_l]
for i, phase in enumerate(walk_l):
    key_pose(1 + i * 23.0 / 8.0, phase())
for i, phase in enumerate(walk_l):
    key_pose(1 + (i + 4) * 23.0 / 8.0, (lambda p: (p[0], mirror(p[1])))(phase()))
key_pose(24.0, walk_contact_l())
finalize(walk, "Walk")

# Run: 16-frame cycle, 8 evenly spaced phases over frames 1..16.
run = new_action("Run")
run_l = [run_contact_l, run_down_l, run_pass_l, run_up_l]
for i, phase in enumerate(run_l):
    key_pose(1 + i * 15.0 / 8.0, phase())
for i, phase in enumerate(run_l):
    key_pose(1 + (i + 4) * 15.0 / 8.0, (lambda p: (p[0], mirror(p[1])))(phase()))
key_pose(16.0, run_contact_l())
finalize(run, "Run")

# JumpStart: 6 frames (0.2 s), quick crouch by frame 3 then launch extension.
js = new_action("JumpStart")
key_pose(1, jumpstart_pre())
key_pose(3, jumpstart_crouch())
key_pose(6, jumpstart_launch())
finalize(js, "JumpStart")

# Jump: 9-frame air loop, rise -> peak -> identical rise at frame 9.
jump = new_action("Jump")
key_pose(1, jump_rise())
key_pose(5, jump_peak())
key_pose(9, jump_rise())
finalize(jump, "Jump")

# Fall: 9-frame descent loop, descent -> brace -> identical descent at frame 9.
fall = new_action("Fall")
key_pose(1, fall_pose(False))
key_pose(5, fall_pose(True))
key_pose(9, fall_pose(False))
finalize(fall, "Fall")

# Open the file on a neutral idle pose.
arm.animation_data.action = bpy.data.actions.get("Idle")
apply_pose(0.0, {})

bpy.ops.wm.save_as_mainfile(filepath=OUT)


# ---------------------------------------------------------------- report

def action_summary(act):
    curves = iter_fcurves(act)
    times = set()
    for fc in curves:
        for kp in fc.keyframe_points:
            times.add(round(float(kp.co.x), 4))
    return {
        "name": act.name,
        "start": int(act.frame_start),
        "end": int(act.frame_end),
        "frames": int(act.frame_end - act.frame_start + 1),
        "duration": (act.frame_end - act.frame_start + 1) / float(FPS),
        "keys": sorted(times),
        "keyframe_count": len(times),
        "fcurves": len(curves),
        "loop": CLIP_RANGES[act.name][2],
    }

summaries = [action_summary(bpy.data.actions[name]) for name in CLIP_ORDER]
actual_names = sorted(a.name for a in bpy.data.actions)
expected_names = sorted(CLIP_ORDER)
bone_names = [pb.name for pb in arm.pose.bones]

lines = []
lines.append("Locomotion / jump clip report - Fazenda player rig")
lines.append("=" * 56)
lines.append("Blender: %s" % bpy.app.version_string)
lines.append("Source:  C:\\Users\\maico\\Documents\\person_clean.blend (read only)")
lines.append("Work:    %s" % WORK)
lines.append("Output:  %s" % OUT)
lines.append("FPS: %d" % FPS)
lines.append("")
lines.append("Armature: %s" % arm.name)
lines.append("Root bone: Osso(s)")
lines.append("Bone count: %d" % len(bone_names))
lines.append("Bones: %s" % ", ".join(bone_names))
lines.append("Mesh: %s" % ", ".join(o.name for o in bpy.data.objects if o.type == "MESH"))
lines.append("")
lines.append("Actions (exact names, count=%d):" % len(summaries))
lines.append("-" * 56)
for s in summaries:
    lines.append(
        "%-10s frames %2d..%2d  %2d frames  %.3f s  keys=%2d  "
        "fcurves=%3d  loop=%s"
        % (s["name"], s["start"], s["end"], s["frames"], s["duration"],
           s["keyframe_count"], s["fcurves"], "yes" if s["loop"] else "no")
    )
    lines.append("           keyframes: %s" % ", ".join("%g" % t for t in s["keys"]))
lines.append("-" * 56)
lines.append("Exact clip names: %s" % ", ".join(CLIP_ORDER))
lines.append("Unexpected actions: %s" % (
    ", ".join(n for n in actual_names if n not in CLIP_ORDER) or "none"))
lines.append("All %d bones keyed in every clip: %s" % (
    len(bone_names),
    "yes" if all(s["fcurves"] == len(bone_names) * 7 for s in summaries) else "NO"))
lines.append("Loops close on their last keyframe: %s" % (
    "yes" if all(
        s["keys"][-1] == s["end"] and s["keys"][0] == s["start"]
        for s in summaries if s["loop"]
    ) else "NO"))
lines.append("VERIFICATION: %s" % (
    "PASS" if actual_names == expected_names
    and len(bone_names) == 21
    and all(s["fcurves"] == len(bone_names) * 7 for s in summaries)
    else "FAIL"))
lines.append("")

with open(REPORT, "w", encoding="utf-8", newline="\n") as fh:
    fh.write("\n".join(lines))

print("WROTE", OUT)
print("REPORT", REPORT)
print("ACTIONS", actual_names)
print("BONES", len(bone_names))
print("VERIFICATION", "PASS" if actual_names == expected_names and len(bone_names) == 21 else "FAIL")
