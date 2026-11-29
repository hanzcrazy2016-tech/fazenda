"""Author the three farm/action one-shot clips for the existing 21-bone rig.

Run headless:
    blender --background --python blender/animate_actions.py

Reads  blender/work_actions.blend  (a private copy of person_clean.blend)
Writes blender/out_actions.blend   (only Plant, Harvest and Land are added)
       blender/actions_report.txt

Conventions (same as the locomotion clips in person_clean.blend):
  * 30 fps; the character faces Blender -Y (spine +X leans forward,
    upperleg/upperarm -X swings a limb forward, +X swings it back).
  * The root bone is vertical: local +Y == world +Z (up) and
    local +Z == world -Y (fore/aft). Vertical offsets MUST use channel 1;
    channel 2 slides the whole character away from the plot.
  * Actions use a frame range 1..N so the glTF export gives exactly
    N/30 s: Plant 18f = 0.6 s, Harvest 21f = 0.7 s, Land 6f = 0.2 s.
  * All three are one-shots: no CYCLES modifier, and the last keyframe
    returns to the neutral pose so a fast re-trigger does not snap.
"""

import math
import os

import bpy
from mathutils import Euler

BASE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(BASE, "work_actions.blend")
OUT = os.path.join(BASE, "out_actions.blend")
REPORT = os.path.join(BASE, "actions_report.txt")
FPS = 30

CLIPS = (("Plant", 18), ("Harvest", 21), ("Land", 6))

bpy.ops.wm.open_mainfile(filepath=WORK)

arm = bpy.data.objects.get("Armature")
if arm is None or arm.type != "ARMATURE":
    raise SystemExit("Armature not found in " + WORK)

BONE_NAMES = [b.name for b in arm.pose.bones]
EXPECTED = {
    "Osso(s)", "root", "spine", "head", "hat",
    "L_shoulder", "L_upperarm", "L_lowerarm", "L_hand",
    "R_shoulder", "R_upperarm", "R_lowerarm", "R_hand",
    "L_hip", "L_upperleg", "L_lowerleg", "L_foot",
    "R_hip", "R_upperleg", "R_lowerleg", "R_foot",
}
if len(BONE_NAMES) != 21 or set(BONE_NAMES) != EXPECTED:
    raise SystemExit("Unexpected rig bones: " + repr(BONE_NAMES))

for pb in arm.pose.bones:
    pb.rotation_mode = "QUATERNION"


def clear_pose():
    for pb in arm.pose.bones:
        pb.location = (0.0, 0.0, 0.0)
        pb.rotation_quaternion = (1.0, 0.0, 0.0, 0.0)
        pb.scale = (1.0, 1.0, 1.0)


def rot(name, x=0.0, y=0.0, z=0.0):
    pb = arm.pose.bones.get(name)
    if pb is not None:
        pb.rotation_quaternion = Euler(
            (math.radians(x), math.radians(y), math.radians(z)), "XYZ"
        ).to_quaternion()


def loc(name, x=0.0, y=0.0, z=0.0):
    pb = arm.pose.bones.get(name)
    if pb is not None:
        pb.location = (x, y, z)


def drop(amount):
    """Lower the pelvis in world space (root local +Y is world up)."""
    loc("root", 0, -amount, 0)


def kf(frame):
    # Same channel set as the six existing actions (21 bones x 7 curves).
    for pb in arm.pose.bones:
        pb.keyframe_insert(data_path="location", frame=frame)
        pb.keyframe_insert(data_path="rotation_quaternion", frame=frame)


def fcurves_of(action):
    """Works with legacy fcurves and Blender 4.4+/5.x layered actions."""
    curves = list(getattr(action, "fcurves", ()) or ())
    if not curves:
        for layer in getattr(action, "layers", ()):
            for strip in layer.strips:
                for cb in getattr(strip, "channelbags", ()):
                    curves.extend(list(cb.fcurves))
    return curves


def finalize(action, start, end):
    for fc in fcurves_of(action):
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
        # One-shots must never cycle back to frame 1 on their own.
        for mod in list(fc.modifiers):
            if mod.type == "CYCLES":
                fc.modifiers.remove(mod)
    action.frame_start = start
    action.frame_end = end
    action.use_frame_range = True


def ensure_action(name):
    old = bpy.data.actions.get(name)
    if old is not None:
        bpy.data.actions.remove(old)
    if arm.animation_data is None:
        arm.animation_data_create()
    action = bpy.data.actions.new(name)
    action.use_fake_user = True
    arm.animation_data.action = action
    return action


def neutral(frame):
    clear_pose()
    kf(frame)


# ---------------------------------------------------------------- Plant
# 0.6 s / 18 frames: lean over the plot, one hand drops the seed, recover.
act = ensure_action("Plant")

neutral(1)

clear_pose()                                    # small anticipation
drop(0.012)
rot("spine", 8, 0, -1.5); rot("head", -4, 0, 1)
rot("L_upperleg", -8, 0, 1); rot("L_lowerleg", 14)
rot("R_upperleg", -8, 0, -1); rot("R_lowerleg", 14)
rot("L_upperarm", 8, 0, 3); rot("L_lowerarm", -12)
rot("R_upperarm", 8, 0, -3); rot("R_lowerarm", -12)
kf(4)

clear_pose()                                    # bend over, both hands reach
drop(0.015)
rot("spine", 28, 0, -2); rot("head", -12, 0, 1)
rot("L_upperleg", -12, 0, 2); rot("L_lowerleg", 22); rot("L_foot", -6)
rot("R_upperleg", -12, 0, -2); rot("R_lowerleg", 22); rot("R_foot", -6)
rot("L_upperarm", -58, 0, 10); rot("L_lowerarm", -14); rot("L_hand", -8)
rot("R_upperarm", -46, 0, -10); rot("R_lowerarm", -24); rot("R_hand", -6)
kf(9)

clear_pose()                                    # seed released / pat the soil
drop(0.020)
rot("spine", 33, 0, -2); rot("head", -15, 0, 1)
rot("L_upperleg", -14, 0, 2); rot("L_lowerleg", 26); rot("L_foot", -8)
rot("R_upperleg", -14, 0, -2); rot("R_lowerleg", 26); rot("R_foot", -8)
rot("L_upperarm", -66, 0, 9); rot("L_lowerarm", -8); rot("L_hand", -12)
rot("R_upperarm", -34, 0, -9); rot("R_lowerarm", -32); rot("R_hand", -4)
kf(12)

clear_pose()                                    # start standing back up
drop(0.008)
rot("spine", 13, 0, -1); rot("head", -6)
rot("L_upperleg", -6); rot("L_lowerleg", 10)
rot("R_upperleg", -6); rot("R_lowerleg", 10)
rot("L_upperarm", -22, 0, 4); rot("L_lowerarm", -12)
rot("R_upperarm", -18, 0, -4); rot("R_lowerarm", -12)
kf(15)

neutral(18)
finalize(act, 1, 18)


# -------------------------------------------------------------- Harvest
# 0.7 s / 21 frames: crouch, grab, yank the crop back, stand up, settle.
act = ensure_action("Harvest")

neutral(1)

clear_pose()                                    # crouch and reach for the crop
drop(0.055)
rot("spine", 17, 0, -1.5); rot("head", -7, 0, 1)
rot("L_upperleg", -30, 0, 3); rot("L_lowerleg", 52); rot("L_foot", -15)
rot("R_upperleg", -30, 0, -3); rot("R_lowerleg", 52); rot("R_foot", -15)
rot("L_upperarm", -44, 0, 12); rot("L_lowerarm", -26); rot("L_hand", -10)
rot("R_upperarm", -44, 0, -12); rot("R_lowerarm", -26); rot("R_hand", -10)
kf(6)

clear_pose()                                    # pull the arms back, stay crouched
drop(0.080)
rot("spine", 14, 0, 1); rot("head", -6)
rot("L_upperleg", -38, 0, 4); rot("L_lowerleg", 64); rot("L_foot", -19)
rot("R_upperleg", -38, 0, -4); rot("R_lowerleg", 64); rot("R_foot", -19)
rot("L_upperarm", 32, 0, 10); rot("L_lowerarm", 22); rot("L_hand", 8)
rot("R_upperarm", 32, 0, -10); rot("R_lowerarm", 22); rot("R_hand", 8)
kf(10)

clear_pose()                                    # hold the harvest against the chest
drop(0.050)
rot("spine", 12, 0, 1); rot("head", -5)
rot("L_upperleg", -28, 0, 3); rot("L_lowerleg", 48); rot("L_foot", -14)
rot("R_upperleg", -28, 0, -3); rot("R_lowerleg", 48); rot("R_foot", -14)
rot("L_upperarm", 40, 0, 8); rot("L_lowerarm", 28); rot("L_hand", 10)
rot("R_upperarm", 40, 0, -8); rot("R_lowerarm", 28); rot("R_hand", 10)
kf(13)

clear_pose()                                    # rise with the crop
drop(0.015)
rot("spine", 2); rot("head", -1)
rot("L_upperleg", -12, 0, 1); rot("L_lowerleg", 20); rot("L_foot", -6)
rot("R_upperleg", -12, 0, -1); rot("R_lowerleg", 20); rot("R_foot", -6)
rot("L_upperarm", 20, 0, 5); rot("L_lowerarm", 14)
rot("R_upperarm", 20, 0, -5); rot("R_lowerarm", 14)
kf(17)

neutral(21)
finalize(act, 1, 21)


# ----------------------------------------------------------------- Land
# 0.2 s / 6 frames: short knee bend that absorbs the impact and springs back.
act = ensure_action("Land")

clear_pose()                                    # still in the falling pose
rot("spine", 3); rot("head", -2)
rot("L_upperleg", -8, 0, 1); rot("L_lowerleg", 16); rot("L_foot", -5)
rot("R_upperleg", -8, 0, -1); rot("R_lowerleg", 16); rot("R_foot", -5)
rot("L_upperarm", -12, 0, 4); rot("L_lowerarm", -8)
rot("R_upperarm", -12, 0, -4); rot("R_lowerarm", -8)
kf(1)

clear_pose()                                    # impact absorbed
drop(0.050)
rot("spine", 12, 0, -1); rot("head", -5)
rot("L_upperleg", -27, 0, 3); rot("L_lowerleg", 52); rot("L_foot", -16)
rot("R_upperleg", -27, 0, -3); rot("R_lowerleg", 52); rot("R_foot", -16)
rot("L_upperarm", 15, 0, 7); rot("L_lowerarm", -12)
rot("R_upperarm", 15, 0, -7); rot("R_lowerarm", -12)
kf(3)

neutral(6)
finalize(act, 1, 6)


# Restore a locomotion clip as the active action for viewport/export sanity.
idle = bpy.data.actions.get("Idle")
if idle is not None:
    arm.animation_data.action = idle

scene = bpy.context.scene
scene.render.fps = FPS
scene.frame_start = 1
scene.frame_end = 60

# Keep the output directory to the four files owned by this task (no .blend1).
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=OUT)

lines = [
    "Blender " + bpy.app.version_string,
    "Source copy: " + WORK,
    "Output: " + OUT,
    "Rig: object Armature, %d bones, mesh tmpsepuknj1.ply" % len(BONE_NAMES),
    "FPS: %d" % FPS,
    "Root vertical = location channel 1 (local +Y is world up); channel 2 kept at 0 (no fore/aft slide).",
    "",
    "Actions authored (one-shots, no cycle modifier):",
]
for name, frames in CLIPS:
    act = bpy.data.actions.get(name)
    curves = fcurves_of(act)
    lines.append(
        "%s: frames 1-%d, %d frames, %.3f s, %d fcurves"
        % (name, frames, frames, frames / float(FPS), len(curves))
    )
preserved = sorted(set(a.name for a in bpy.data.actions) - {n for n, _ in CLIPS})
lines += [
    "",
    "Pre-existing actions preserved unchanged: " + ", ".join(preserved),
    "Merge note: append ONLY Plant, Harvest and Land from this file into out_locomotion.blend.",
]
with open(REPORT, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(lines) + "\n")

print("\n".join(lines))
print("SAVED", OUT)
print("REPORT", REPORT)
print("DONE")
