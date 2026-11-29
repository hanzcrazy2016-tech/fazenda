import bpy
import mathutils

BLEND_IN  = r"C:\Users\maico\Documents\person.blend"
BLEND_OUT = r"C:\Users\maico\Documents\person_rig_only.blend"

bpy.ops.wm.open_mainfile(filepath=BLEND_IN)

# ---------------------------------------------------------------- encontra o mesh (só pra medir)
mesh_ob = None
for ob in bpy.data.objects:
    if ob.type == 'MESH':
        mesh_ob = ob
        break

if mesh_ob is None:
    raise SystemExit("Nenhum mesh encontrado no arquivo.")

mesh_ob.update_from_editmode()
world_corners = [mesh_ob.matrix_world @ mathutils.Vector(c) for c in mesh_ob.bound_box]
xs = [c.x for c in world_corners]
ys = [c.y for c in world_corners]
zs = [c.z for c in world_corners]
cx = (min(xs) + max(xs)) / 2
cy = (min(ys) + max(ys)) / 2
zmin, zmax = min(zs), max(zs)
h = zmax - zmin
w = max(xs) - min(xs)
print(f"BBox: centro=({cx:.2f},{cy:.2f}) w={w:.2f} h={h:.2f} z[{zmin:.2f},{zmax:.2f}]")

# ---------------------------------------------------------------- cria armature sozinha
bpy.ops.object.armature_add(enter_editmode=True, location=(cx, cy, zmin))
arm = bpy.context.active_object
arm.name = "Armature"
arm.location = (cx, cy, zmin)

eb = arm.data.edit_bones

def bone(name, head, tail, parent=None, roll=0.0):
    b = eb.new(name)
    b.head = mathutils.Vector(head)
    b.tail = mathutils.Vector(tail)
    b.roll = roll
    if parent:
        b.parent = parent
    return b

root   = bone("root",      (cx, cy, zmin),               (cx, cy, zmin + h*0.05))
spine  = bone("spine",     (cx, cy, zmin + h*0.30),      (cx, cy, zmin + h*0.62), root)
head_b = bone("head",      (cx, cy, zmin + h*0.68),      (cx, cy, zmin + h*0.86), spine)
hat_b  = bone("hat",       (cx, cy, zmin + h*0.86),      (cx, cy, zmin + h*0.95), head_b)

sh_l = bone("L_shoulder",  (cx - w*0.22, cy, zmin + h*0.55), (cx - w*0.30, cy, zmin + h*0.55), spine)
sh_r = bone("R_shoulder",  (cx + w*0.22, cy, zmin + h*0.55), (cx + w*0.30, cy, zmin + h*0.55), spine)

l_ua = bone("L_upperarm",  (cx - w*0.22, cy, zmin + h*0.55), (cx - w*0.32, cy, zmin + h*0.40), sh_l)
l_la = bone("L_lowerarm",  (cx - w*0.32, cy, zmin + h*0.40), (cx - w*0.38, cy, zmin + h*0.28), l_ua)
l_hd = bone("L_hand",      (cx - w*0.38, cy, zmin + h*0.28), (cx - w*0.40, cy, zmin + h*0.22), l_la)

r_ua = bone("R_upperarm",  (cx + w*0.22, cy, zmin + h*0.55), (cx + w*0.32, cy, zmin + h*0.40), sh_r)
r_la = bone("R_lowerarm",  (cx + w*0.32, cy, zmin + h*0.40), (cx + w*0.38, cy, zmin + h*0.28), r_ua)
r_hd = bone("R_hand",      (cx + w*0.38, cy, zmin + h*0.28), (cx + w*0.40, cy, zmin + h*0.22), r_la)

hip_l = bone("L_hip",      (cx - w*0.12, cy, zmin + h*0.18), (cx - w*0.12, cy, zmin + h*0.12), root)
hip_r = bone("R_hip",      (cx + w*0.12, cy, zmin + h*0.18), (cx + w*0.12, cy, zmin + h*0.12), root)

l_uleg = bone("L_upperleg", (cx - w*0.12, cy, zmin + h*0.12), (cx - w*0.12, cy, zmin + h*0.06), hip_l)
l_lleg = bone("L_lowerleg", (cx - w*0.12, cy, zmin + h*0.06), (cx - w*0.12, cy, zmin + h*0.02), l_uleg)
l_foot = bone("L_foot",     (cx - w*0.12, cy, zmin + h*0.02), (cx - w*0.12, cy, zmin - h*0.01), l_lleg)

r_uleg = bone("R_upperleg", (cx + w*0.12, cy, zmin + h*0.12), (cx + w*0.12, cy, zmin + h*0.06), hip_r)
r_lleg = bone("R_lowerleg", (cx + w*0.12, cy, zmin + h*0.06), (cx + w*0.12, cy, zmin + h*0.02), r_uleg)
r_foot = bone("R_foot",     (cx + w*0.12, cy, zmin + h*0.02), (cx + w*0.12, cy, zmin - h*0.01), r_lleg)

bpy.ops.object.mode_set(mode="OBJECT")

# Nao conecta ao mesh. Nenhum modificador Armature, nenhum vertex group.

bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
print(f"Salvo: {BLEND_OUT}")
print("DONE")
