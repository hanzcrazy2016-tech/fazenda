import bpy
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOCO = ROOT / "blender" / "out_locomotion.blend"
ACTS = ROOT / "blender" / "out_actions.blend"
FINAL = ROOT / "blender" / "person_final.blend"
GLB = ROOT / "assets" / "models" / "person.glb"
REPORT = ROOT / "blender" / "merge_report.txt"

WANTED = {
    "Idle": (1, 30),
    "Walk": (1, 24),
    "Run": (1, 16),
    "JumpStart": (1, 6),
    "Jump": (1, 9),
    "Fall": (1, 9),
    "Plant": (1, 18),
    "Harvest": (1, 21),
    "Land": (1, 6),
}
NEW_NAMES = {"Plant", "Harvest", "Land"}

lines = []


def log(msg):
    print(msg)
    lines.append(str(msg))


def main():
    for path in (LOCO, ACTS):
        if not path.exists():
            raise RuntimeError("missing input blend: " + str(path))

    bpy.ops.wm.open_mainfile(filepath=str(LOCO))
    log("opened " + str(LOCO))

    # Append only the three new actions; out_actions.blend also contains the
    # six unchanged source locomotion actions, which must NOT be copied.
    with bpy.data.libraries.load(str(ACTS), link=False) as (src, dst):
        available = [n for n in src.actions if n in NEW_NAMES]
        log("append candidates: " + ", ".join(sorted(available)))
        missing = sorted(NEW_NAMES - set(available))
        if missing:
            raise RuntimeError("actions missing in source: " + ", ".join(missing))
        dst.actions = available

    for act in bpy.data.actions:
        act.use_fake_user = True

    errors = []
    for name, (start, end) in sorted(WANTED.items()):
        act = bpy.data.actions.get(name)
        if act is None:
            errors.append("missing action " + name)
            continue
        fr = act.frame_range
        if abs(fr[0] - start) > 0.01 or abs(fr[1] - end) > 0.01:
            errors.append("bad frame range for %s: %s" % (name, tuple(fr)))
        log("%s frames=%d..%d" % (name, fr[0], fr[1]))

    extra = sorted(a.name for a in bpy.data.actions if a.name not in WANTED)
    if extra:
        errors.append("unexpected actions: " + ", ".join(extra))
    log("action count: %d" % len(bpy.data.actions))

    if errors:
        for e in errors:
            log("ERROR " + e)
        raise RuntimeError("merge validation failed")

    bpy.ops.wm.save_as_mainfile(filepath=str(FINAL))
    log("saved " + str(FINAL))

    GLB.parent.mkdir(parents=True, exist_ok=True)
    kwargs = dict(
        filepath=str(GLB),
        export_format="GLB",
        export_animations=True,
        export_skins=True,
    )
    # Prefer explicit ACTIONS mode when supported by the installed exporter.
    try:
        bpy.ops.export_scene.gltf(export_animation_mode="ACTIONS", **kwargs)
        log("export mode: ACTIONS")
    except TypeError:
        bpy.ops.export_scene.gltf(**kwargs)
        log("export mode: default")
    log("exported " + str(GLB))

    log("VERIFICATION: PASS")
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
