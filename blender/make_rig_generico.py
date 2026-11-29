import bpy
import mathutils

BLEND_IN  = r"C:\Users\maico\Documents\person.blend"
BLEND_OUT = r"C:\Users\maico\Documents\person_rigged.blend"

bpy.ops.wm.open_mainfile(filepath=BLEND_IN)

# ---------------------------------------------------------------- encontra o mesh
mesh_ob = None
for ob in bpy.data.objects:
    if ob.type == 'MESH':
        mesh_ob = ob
        break

if mesh_ob is None:
    raise SystemExit("Nenhum mesh encontrado no arquivo.")

print(f"Mesh encontrado: {mesh_ob.name} | vertices={len(mesh_ob.data.vertices)}")

# ---------------------------------------------------------------- bounding box (mundo)
mesh_ob.update_from_editmode()
world_corners = [mesh_ob.matrix_world @ mathutils.Vector(c) for c in mesh_ob.bound_box]
xs = [c.x for c in world_corners]
ys = [c.y for c in world_corners]
zs = [c.z for c in world_corners]
cx = (min(xs) + max(xs)) / 2
cy = (min(ys) + max(ys)) / 2
zmin, zmax = min(zs), max(zs)
zmid = (zmin + zmax) / 2
print(f"BBox: x[{min(xs):.2f},{max(xs):.2f}] y[{min(ys):.2f},{max(ys):.2f}] z[{zmin:.2f},{zmax:.2f}] centro=({cx:.2f},{cy:.2f})")

# ---------------------------------------------------------------- cria armature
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

# proporções aproximadas a partir da bbox
w   = max(xs) - min(xs)
d   = max(ys) - min(ys)
h   = zmax - zmin

# ossos
root   = bone("root",      (cx, cy, zmin),               (cx, cy, zmin + h*0.05))
spine  = bone("spine",     (cx, cy, zmin + h*0.30),      (cx, cy, zmin + h*0.62), root)
head_b = bone("head",      (cx, cy, zmin + h*0.68),      (cx, cy, zmin + h*0.86), spine)
hat_b  = bone("hat",       (cx, cy, zmin + h*0.86),      (cx, cy, zmin + h*0.95), head_b)

# ombros
sh_l = bone("L_shoulder",  (cx - w*0.22, cy, zmin + h*0.55), (cx - w*0.30, cy, zmin + h*0.55), spine)
sh_r = bone("R_shoulder",  (cx + w*0.22, cy, zmin + h*0.55), (cx + w*0.30, cy, zmin + h*0.55), spine)

# braços esquerdo
l_ua = bone("L_upperarm",  (cx - w*0.22, cy, zmin + h*0.55), (cx - w*0.32, cy, zmin + h*0.40), sh_l)
l_la = bone("L_lowerarm",  (cx - w*0.32, cy, zmin + h*0.40), (cx - w*0.38, cy, zmin + h*0.28), l_ua)
l_hd = bone("L_hand",      (cx - w*0.38, cy, zmin + h*0.28), (cx - w*0.40, cy, zmin + h*0.22), l_la)

# braços direito
r_ua = bone("R_upperarm",  (cx + w*0.22, cy, zmin + h*0.55), (cx + w*0.32, cy, zmin + h*0.40), sh_r)
r_la = bone("R_lowerarm",  (cx + w*0.32, cy, zmin + h*0.40), (cx + w*0.38, cy, zmin + h*0.28), r_ua)
r_hd = bone("R_hand",      (cx + w*0.38, cy, zmin + h*0.28), (cx + w*0.40, cy, zmin + h*0.22), r_la)

# quadril/pernas
hip_l = bone("L_hip",      (cx - w*0.12, cy, zmin + h*0.18), (cx - w*0.12, cy, zmin + h*0.12), root)
hip_r = bone("R_hip",      (cx + w*0.12, cy, zmin + h*0.18), (cx + w*0.12, cy, zmin + h*0.12), root)

l_uleg = bone("L_upperleg", (cx - w*0.12, cy, zmin + h*0.12), (cx - w*0.12, cy, zmin + h*0.06), hip_l)
l_lleg = bone("L_lowerleg", (cx - w*0.12, cy, zmin + h*0.06), (cx - w*0.12, cy, zmin + h*0.02), l_uleg)
l_foot = bone("L_foot",     (cx - w*0.12, cy, zmin + h*0.02), (cx - w*0.12, cy, zmin - h*0.01), l_lleg)

r_uleg = bone("R_upperleg", (cx + w*0.12, cy, zmin + h*0.12), (cx + w*0.12, cy, zmin + h*0.06), hip_r)
r_lleg = bone("R_lowerleg", (cx + w*0.12, cy, zmin + h*0.06), (cx + w*0.12, cy, zmin + h*0.02), r_uleg)
r_foot = bone("R_foot",     (cx + w*0.12, cy, zmin + h*0.02), (cx + w*0.12, cy, zmin - h*0.01), r_lleg)

bpy.ops.object.mode_set(mode="OBJECT")

# ---------------------------------------------------------------- vincula mesh ao armature
mod = mesh_ob.modifiers.new(name="Armature", type="ARMATURE")
mod.object = arm
mod.use_bone_envelopes = False
mod.use_vertex_groups = True

# cria vertex groups com nomes dos ossos e atribui vértices por região aproximada
bone_names = [
    "root","spine","head","hat",
    "L_shoulder","R_shoulder",
    "L_upperarm","L_lowerarm","L_hand",
    "R_upperarm","R_lowerarm","R_hand",
    "L_hip","R_hip",
    "L_upperleg","L_lowerleg","L_foot",
    "R_upperleg","R_lowerleg","R_foot",
]
for bn in bone_names:
    mesh_ob.vertex_groups.new(name=bn)

# limitações z para cada região
z_spine_lo   = zmin + h*0.30
z_spine_hi   = zmin + h*0.62
z_head_lo    = zmin + h*0.62
z_head_hi    = zmin + h*0.86
z_torso_lo   = zmin + h*0.45
z_torso_hi   = zmin + h*0.70
z_arm_up_lo  = zmin + h*0.35
z_arm_up_hi  = zmin + h*0.60
z_arm_lo_lo  = zmin + h*0.20
z_arm_lo_hi  = zmin + h*0.45
z_leg_up_lo  = zmin + h*0.08
z_leg_up_hi  = zmin + h*0.30
z_leg_lo_lo  = zmin + h*0.00
z_leg_lo_hi  = zmin + h*0.12

for v in mesh_ob.data.vertices:
    co = mesh_ob.matrix_world @ v.co
    z = co.z
    x = co.x
    # cabeça
    if z_head_lo <= z <= z_head_hi:
        mesh_ob.vertex_groups["head"].add([v.index], 1.0, "REPLACE")
        mesh_ob.vertex_groups["hat"].add([v.index], 0.5, "REPLACE")
    # tronco
    elif z_spine_lo <= z <= z_spine_hi:
        mesh_ob.vertex_groups["spine"].add([v.index], 1.0, "REPLACE")
        mesh_ob.vertex_groups["root"].add([v.index], 0.3, "REPLACE")
    # ombros / peito
    elif z_torso_lo <= z <= z_torso_hi:
        if x < cx:
            mesh_ob.vertex_groups["L_shoulder"].add([v.index], 1.0, "REPLACE")
        else:
            mesh_ob.vertex_groups["R_shoulder"].add([v.index], 1.0, "REPLACE")
        mesh_ob.vertex_groups["spine"].add([v.index], 0.5, "REPLACE")
    # braços superiores
    elif z_arm_up_lo <= z <= z_arm_up_hi:
        if x < cx:
            mesh_ob.vertex_groups["L_upperarm"].add([v.index], 1.0, "REPLACE")
        else:
            mesh_ob.vertex_groups["R_upperarm"].add([v.index], 1.0, "REPLACE")
    # braços inferiores / mãos
    elif z_arm_lo_lo <= z <= z_arm_lo_hi:
        if x < cx:
            mesh_ob.vertex_groups["L_lowerarm"].add([v.index], 0.8, "REPLACE")
            mesh_ob.vertex_groups["L_hand"].add([v.index], 0.4, "REPLACE")
        else:
            mesh_ob.vertex_groups["R_lowerarm"].add([v.index], 0.8, "REPLACE")
            mesh_ob.vertex_groups["R_hand"].add([v.index], 0.4, "REPLACE")
    # pernas superiores
    elif z_leg_up_lo <= z <= z_leg_up_hi:
        if x < cx:
            mesh_ob.vertex_groups["L_upperleg"].add([v.index], 1.0, "REPLACE")
            mesh_ob.vertex_groups["L_hip"].add([v.index], 0.4, "REPLACE")
        else:
            mesh_ob.vertex_groups["R_upperleg"].add([v.index], 1.0, "REPLACE")
            mesh_ob.vertex_groups["R_hip"].add([v.index], 0.4, "REPLACE")
    # pernas inferiores / pés
    elif z_leg_lo_lo <= z <= z_leg_lo_hi:
        if x < cx:
            mesh_ob.vertex_groups["L_lowerleg"].add([v.index], 0.8, "REPLACE")
            mesh_ob.vertex_groups["L_foot"].add([v.index], 0.6, "REPLACE")
        else:
            mesh_ob.vertex_groups["R_lowerleg"].add([v.index], 0.8, "REPLACE")
            mesh_ob.vertex_groups["R_foot"].add([v.index], 0.6, "REPLACE")

print("Vertex groups criados e vértices atribuídos.")

# ---------------------------------------------------------------- salva
bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
print(f"Salvo: {BLEND_OUT}")
print("DONE")
