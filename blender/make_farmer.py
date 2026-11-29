import bpy
import math
from mathutils import Vector, Euler, Quaternion

BLEND_OUT = r"D:\Opencode\Games\Fazenda\assets\models\farmer.blend"
GLB_OUT   = r"D:\Opencode\Games\Fazenda\assets\models\farmer.glb"

# ---------------------------------------------------------------- limpa cena
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
for col in bpy.data.collections:
    if col.name != "Scene Collection":
        bpy.data.collections.remove(col)

scene = bpy.context.scene
scene.frame_start = 1
scene.frame_end = 60
scene.render.fps = 30

# ---------------------------------------------------------------- helpers
def mat(name, color, roughness=0.85, metallic=0.0, emission=None, emission_strength=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    if bsdf is None:
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.location = (0, 0)
        out = nt.nodes.get("Material Output")
        if out:
            nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if emission:
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = (*emission, 1.0)
        em.inputs["Strength"].default_value = emission_strength
        em.location = (-300, 200)
        out = nt.nodes.get("Material Output")
        if out:
            nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m

def box(name, size, loc, rot=(0,0,0), color=(0.8,0.8,0.8), parent=None, mat_name=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = (size[0]/2, size[1]/2, size[2]/2)
    ob.rotation_euler = Euler(rot)
    if parent:
        ob.parent = parent
    if mat_name:
        ob.data.materials.append(bpy.data.materials[mat_name])
    return ob

def cyl(name, radius, depth, loc, rot=(0,0,0), color=(0.8,0.8,0.8), parent=None, mat_name=None, segments=8):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth, location=loc, vertices=segments)
    ob = bpy.context.active_object
    ob.name = name
    ob.rotation_euler = Euler(rot)
    if parent:
        ob.parent = parent
    if mat_name:
        ob.data.materials.append(bpy.data.materials[mat_name])
    return ob

def sphere(name, radius, loc, rot=(0,0,0), color=(0.8,0.8,0.8), parent=None, mat_name=None, segs=8, rings=6):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=loc, segments=segs, ring_count=rings)
    ob = bpy.context.active_object
    ob.name = name
    ob.rotation_euler = Euler(rot)
    if parent:
        ob.parent = parent
    if mat_name:
        ob.data.materials.append(bpy.data.materials[mat_name])
    return ob

# ---------------------------------------------------------------- materiais
MATS = {
    "skin": mat("skin", (0.96, 0.82, 0.70)),
    "skin_shadow": mat("skin_shadow", (0.88, 0.72, 0.58)),
    "shirt": mat("shirt", (0.22, 0.50, 0.84)),
    "shirt_dark": mat("shirt_dark", (0.16, 0.38, 0.68)),
    "overall": mat("overall", (0.76, 0.68, 0.56)),
    "overall_dark": mat("overall_dark", (0.60, 0.52, 0.40)),
    "pants": mat("pants", (0.80, 0.74, 0.66)),
    "boots": mat("boots", (0.42, 0.26, 0.16)),
    "boot_dark": mat("boot_dark", (0.30, 0.18, 0.10)),
    "hat": mat("hat", (0.90, 0.80, 0.55)),
    "hat_dark": mat("hat_dark", (0.72, 0.60, 0.35)),
    "hair": mat("hair", (0.30, 0.18, 0.10)),
    "red_bandana": mat("red_bandana", (0.85, 0.25, 0.18)),
    "backpack": mat("backpack", (0.56, 0.38, 0.24)),
    "backpack_dark": mat("backpack_dark", (0.42, 0.28, 0.18)),
    "buckle": mat("buckle", (0.92, 0.78, 0.30)),
}

# ---------------------------------------------------------------- container
scene = bpy.context.scene
farmer = bpy.data.objects.new("Farmer", None)
scene.collection.objects.link(farmer)
farmer.empty_display_type = "PLAIN_AXES"
farmer.location = (0, 0, 0)

# ---------------------------------------------------------------- malhas (objetos separados)
# CABEÇA
head = box("Head", (0.34, 0.34, 0.32), (0, 0, 0.88), color=(0.96,0.82,0.70), parent=farmer, mat_name="skin")
box("HeadShadow", (0.32, 0.08, 0.30), (0, 0.12, 0.88), color=(0.88,0.72,0.58), parent=farmer, mat_name="skin_shadow")

# orelhas
box("LEar", (0.03, 0.08, 0.07), (-0.19, 0, 0.88), color=(0.88,0.72,0.58), parent=farmer, mat_name="skin_shadow")
box("REar", (0.03, 0.08, 0.07), (0.19, 0, 0.88), color=(0.88,0.72,0.58), parent=farmer, mat_name="skin_shadow")

# cabelo
box("HairTop", (0.36, 0.12, 0.34), (0, 0.16, 0.92), color=(0.30,0.18,0.10), parent=farmer, mat_name="hair")
box("HairBack", (0.36, 0.14, 0.10), (0, 0.10, 0.78), color=(0.30,0.18,0.10), parent=farmer, mat_name="hair")
box("HairSideL", (0.08, 0.08, 0.06), (-0.14, 0.11, 0.90), color=(0.30,0.18,0.10), parent=farmer, mat_name="hair")
box("HairSideR", (0.08, 0.08, 0.06), (0.14, 0.11, 0.90), color=(0.30,0.18,0.10), parent=farmer, mat_name="hair")
box("HairBangs", (0.12, 0.06, 0.07), (0, 0.18, 0.94), color=(0.30,0.18,0.10), parent=farmer, mat_name="hair")

# rosto
box("LEye", (0.055, 0.045, 0.02), (-0.075, 0.17, 0.915), color=(0.12,0.10,0.10), parent=farmer, mat_name="skin_shadow")
box("REye", (0.055, 0.045, 0.02), (0.075, 0.17, 0.915), color=(0.12,0.10,0.10), parent=farmer, mat_name="skin_shadow")
box("LHighlight", (0.02, 0.015, 0.01), (-0.065, 0.175, 0.93), color=(1,1,1), parent=farmer)
box("RHighlight", (0.02, 0.015, 0.01), (0.085, 0.175, 0.93), color=(1,1,1), parent=farmer)
box("Mouth", (0.085, 0.018, 0.02), (0, 0.115, 0.915), color=(0.58,0.34,0.30), parent=farmer)
box("Nose", (0.045, 0.045, 0.05), (0, 0.155, 0.91), color=(0.92,0.74,0.62), parent=farmer)
box("LBrow", (0.07, 0.025, 0.02), (-0.075, 0.195, 0.915), color=(0.30,0.22,0.16), parent=farmer)
box("RBrow", (0.07, 0.025, 0.02), (0.075, 0.195, 0.915), color=(0.30,0.22,0.16), parent=farmer)
box("LBlush", (0.03, 0.03, 0.02), (-0.105, 0.095, 0.90), color=(0.95,0.65,0.62), parent=farmer)
box("RBlush", (0.03, 0.03, 0.02), (0.105, 0.095, 0.90), color=(0.95,0.65,0.62), parent=farmer)

# lenço vermelho
box("Bandana", (0.30, 0.12, 0.08), (0, 0.195, 0.86), color=(0.85,0.25,0.18), parent=farmer, mat_name="red_bandana")

# TRONCO / ROUPA
box("Torso", (0.44, 0.44, 0.26), (0, 0, 0.62), color=(0.22,0.50,0.84), parent=farmer, mat_name="shirt")
box("TorsoDark", (0.46, 0.10, 0.28), (0, 0, 0.48), color=(0.16,0.38,0.68), parent=farmer, mat_name="shirt_dark")
box("CollarL", (0.18, 0.09, 0.08), (-0.065, 0.045, 0.76), color=(0.16,0.38,0.68), parent=farmer, mat_name="shirt_dark", rot=(0,0,0.25))
box("CollarR", (0.18, 0.09, 0.08), (0.065, 0.045, 0.76), color=(0.16,0.38,0.68), parent=farmer, mat_name="shirt_dark", rot=(0,0,-0.25))

# macacão
box("Overall", (0.48, 0.34, 0.30), (0, 0, 0.55), color=(0.76,0.68,0.56), parent=farmer, mat_name="overall")
box("OverallDark", (0.42, 0.28, 0.32), (0, 0, 0.55), color=(0.60,0.52,0.40), parent=farmer, mat_name="overall_dark")
box("StrapL", (0.09, 0.50, 0.30), (-0.13, 0, 0.55), color=(0.60,0.52,0.40), parent=farmer, mat_name="overall_dark")
box("StrapR", (0.09, 0.50, 0.30), (0.13, 0, 0.55), color=(0.60,0.52,0.40), parent=farmer, mat_name="overall_dark")
box("BuckleL", (0.10, 0.08, 0.04), (-0.13, -0.02, 0.68), color=(0.92,0.78,0.30), parent=farmer, mat_name="buckle")
box("BuckleR", (0.10, 0.08, 0.04), (0.13, -0.02, 0.68), color=(0.92,0.78,0.30), parent=farmer, mat_name="buckle")
box("Pocket", (0.16, 0.13, 0.03), (0.09, -0.05, 0.69), color=(0.60,0.52,0.40), parent=farmer, mat_name="overall_dark")

# braços
box("LUpperArm", (0.13, 0.22, 0.16), (-0.30, 0, 0.68), color=(0.22,0.50,0.84), parent=farmer, mat_name="shirt")
box("LSleeve", (0.14, 0.09, 0.17), (-0.30, 0, 0.56), color=(0.16,0.38,0.68), parent=farmer, mat_name="shirt_dark")
box("LLowerArm", (0.11, 0.20, 0.14), (-0.30, 0, 0.40), color=(0.96,0.82,0.70), parent=farmer, mat_name="skin")
sphere("LHand", 0.06, (-0.30, 0, 0.27), color=(0.96,0.82,0.70), parent=farmer, mat_name="skin")

box("RUpperArm", (0.13, 0.22, 0.16), (0.30, 0, 0.68), color=(0.22,0.50,0.84), parent=farmer, mat_name="shirt")
box("RSleeve", (0.14, 0.09, 0.17), (0.30, 0, 0.56), color=(0.16,0.38,0.68), parent=farmer, mat_name="shirt_dark")
box("RLowerArm", (0.11, 0.20, 0.14), (0.30, 0, 0.40), color=(0.96,0.82,0.70), parent=farmer, mat_name="skin")
sphere("RHand", 0.06, (0.30, 0, 0.27), color=(0.96,0.82,0.70), parent=farmer, mat_name="skin")

# pernas
box("LUpperLeg", (0.16, 0.24, 0.18), (-0.115, 0, 0.46), color=(0.80,0.74,0.66), parent=farmer, mat_name="pants")
box("LLowerLeg", (0.15, 0.24, 0.17), (-0.115, 0, 0.26), color=(0.80,0.74,0.66), parent=farmer, mat_name="pants")
box("LBoot", (0.19, 0.14, 0.25), (-0.115, 0, 0.08), color=(0.42,0.26,0.16), parent=farmer, mat_name="boots")
box("LBootDark", (0.20, 0.06, 0.26), (-0.115, 0, -0.03), color=(0.30,0.20,0.13), parent=farmer, mat_name="boot_dark")
box("LBootTop", (0.17, 0.04, 0.09), (-0.115, 0, 0.16), color=(0.30,0.20,0.13), parent=farmer, mat_name="boot_dark")

box("RUpperLeg", (0.16, 0.24, 0.18), (0.115, 0, 0.46), color=(0.80,0.74,0.66), parent=farmer, mat_name="pants")
box("RLowerLeg", (0.15, 0.24, 0.17), (0.115, 0, 0.26), color=(0.80,0.74,0.66), parent=farmer, mat_name="pants")
box("RBoot", (0.19, 0.14, 0.25), (0.115, 0, 0.08), color=(0.42,0.26,0.16), parent=farmer, mat_name="boots")
box("RBootDark", (0.20, 0.06, 0.26), (0.115, 0, -0.03), color=(0.30,0.20,0.13), parent=farmer, mat_name="boot_dark")
box("RBootTop", (0.17, 0.04, 0.09), (0.115, 0, 0.16), color=(0.30,0.20,0.13), parent=farmer, mat_name="boot_dark")

# chapéu
box("HatBrim", (0.38, 0.40, 0.045), (0, 0, 1.16), color=(0.90,0.80,0.55), parent=farmer, mat_name="hat")
box("HatCrown", (0.23, 0.25, 0.22), (0, 0, 1.32), color=(0.80,0.58,0.28), parent=farmer, mat_name="hat")
box("HatBand", (0.24, 0.24, 0.035), (0, 0, 1.265), color=(0.62,0.22,0.20), parent=farmer, mat_name="hat_dark")

# mochila
backpack = bpy.data.objects.new("Backpack", None)
backpack.empty_display_type = "PLAIN_AXES"
scene.collection.objects.link(backpack)
backpack.location = (0, -0.02, 0.62)
backpack.parent = farmer
box("PackBody", (0.30, 0.34, 0.16), (0, 0, 0), color=(0.56,0.38,0.24), parent=backpack, mat_name="backpack")
box("PackTop", (0.26, 0.08, 0.17), (0, 0.11, 0), color=(0.42,0.28,0.18), parent=backpack, mat_name="backpack_dark")

# ---------------------------------------------------------------- armature
bpy.ops.object.armature_add(enter_editmode=True, location=(0,0,0))
arm = bpy.context.active_object
arm.name = "FarmerArmature"
arm.location = (0,0,0)

eb = arm.data.edit_bones

def bone(name, head, tail, parent=None, roll=0):
    b = eb.new(name)
    b.head = Vector(head)
    b.tail = Vector(tail)
    b.roll = roll
    if parent:
        b.parent = parent
    return b

root   = bone("root",      (0,0,0),      (0,0,0.05))
spine  = bone("spine",     (0,0,0.50),   (0,0,0.80), root)
head_b = bone("head",      (0,0,0.86),   (0,0,1.02), spine)
hat_b  = bone("hat",       (0,0,1.10),   (0,0,1.22), head_b)

l_uparm = bone("L_upperarm", (-0.28,0,0.66), (-0.30,0,0.56), spine)
l_larm  = bone("L_lowerarm", (-0.30,0,0.56), (-0.30,0,0.40), l_uparm)
l_hand  = bone("L_hand",     (-0.30,0,0.40), (-0.30,0,0.30), l_larm)

r_uparm = bone("R_upperarm", (0.28,0,0.66), (0.30,0,0.56), spine)
r_larm  = bone("R_lowerarm", (0.30,0,0.56), (0.30,0,0.40), r_uparm)
r_hand  = bone("R_hand",     (0.30,0,0.40), (0.30,0,0.30), r_uparm)

l_upleg = bone("L_upperleg", (-0.10,0,0.44), (-0.10,0,0.30), root)
l_lowleg= bone("L_lowerleg", (-0.10,0,0.30), (-0.10,0,0.12), l_upleg)
l_foot  = bone("L_foot",     (-0.10,0,0.12), (-0.10,0,-0.02), l_lowleg)

r_upleg = bone("R_upperleg", (0.10,0,0.44), (0.10,0,0.30), root)
r_lowleg= bone("R_lowerleg", (0.10,0,0.30), (0.10,0,0.12), r_upleg)
r_foot  = bone("R_foot",     (0.10,0,0.12), (0.10,0,-0.02), r_lowleg)

bpy.ops.object.mode_set(mode="OBJECT")

# ---------------------------------------------------------------- vincular malhas aos bones
def bind(mesh_name, bone_name):
    ob = bpy.data.objects[mesh_name]
    mod = ob.modifiers.new(name="Armature", type="ARMATURE")
    mod.object = arm
    mod.use_bone_envelopes = False
    mod.use_vertex_groups = True
    vg = ob.vertex_groups.new(name=bone_name)
    for v in ob.data.vertices:
        vg.add([v.index], 1.0, "REPLACE")

for m, b in [
    ("Head","head"), ("HeadShadow","head"), ("LEar","head"), ("REar","head"),
    ("HairTop","head"), ("HairBack","head"), ("HairSideL","head"), ("HairSideR","head"),
    ("HairBangs","head"), ("LEye","head"), ("REye","head"), ("LHighlight","head"),
    ("RHighlight","head"), ("Mouth","head"), ("Nose","head"), ("LBrow","head"),
    ("RBrow","head"), ("LBlush","head"), ("RBlush","head"), ("Bandana","head"),
    ("Torso","spine"), ("TorsoDark","spine"), ("CollarL","spine"), ("CollarR","spine"),
    ("Overall","spine"), ("OverallDark","spine"), ("StrapL","spine"), ("StrapR","spine"),
    ("BuckleL","spine"), ("BuckleR","spine"), ("Pocket","spine"),
    ("LUpperArm","L_upperarm"), ("LSleeve","L_upperarm"), ("LLowerArm","L_lowerarm"), ("LHand","L_hand"),
    ("RUpperArm","R_upperarm"), ("RSleeve","R_upperarm"), ("RLowerArm","R_lowerarm"), ("RHand","R_hand"),
    ("LUpperLeg","L_upperleg"), ("LLowerLeg","L_lowerleg"), ("LBoot","L_foot"), ("LBootDark","L_foot"), ("LBootTop","L_foot"),
    ("RUpperLeg","R_upperleg"), ("RLowerLeg","R_lowerleg"), ("RBoot","R_foot"), ("RBootDark","R_foot"), ("RBootTop","R_foot"),
    ("HatBrim","hat"), ("HatCrown","hat"), ("HatBand","hat"),
]:
    bind(m, b)

# mochila segue a spine (não deforma, apenas objeto filho da bone via child-of? Simples: parent objeto na spine)
# Para simplificar na exportação, manter mochila como objeto separado com child_of para spine sem deform
for m in ["PackBody","PackTop"]:
    ob = bpy.data.objects[m]
    mod = ob.modifiers.new(name="Armature", type="ARMATURE")
    mod.object = arm
    mod.use_bone_envelopes = False
    mod.use_vertex_groups = True
    vg = ob.vertex_groups.new(name="spine")
    for v in ob.data.vertices:
        vg.add([v.index], 1.0, "REPLACE")

# ---------------------------------------------------------------- animações
arm.animation_data_create()
arm.animation_data.action = bpy.data.actions.new(name="FarmerIdle")
action = arm.animation_data.action
action.use_fake_user = True

def key(bone_name, frame, loc=None, rot=None, scale=None):
    pb = arm.pose.bones[bone_name]
    if loc is not None:
        pb.location = loc
        pb.keyframe_insert(data_path="location", frame=frame)
    if rot is not None:
        pb.rotation_quaternion = rot
        pb.keyframe_insert(data_path="rotation_quaternion", frame=frame)
    if scale is not None:
        pb.scale = scale
        pb.keyframe_insert(data_path="scale", frame=frame)

def q(eul):
    return Quaternion(eul)

# IDLE (frames 1-30, loop)
# respiração sutil no root
key("root", 1, loc=(0,0,0))
key("spine", 1, loc=(0,0,0))
key("head", 1, rot=q((0,0,0)))
key("root", 15, loc=(0,0,0.015))
key("spine", 15, loc=(0,0,0))
key("head", 15, rot=q((0, math.radians(2), 0)))
key("root", 30, loc=(0,0,0))
key("spine", 30, loc=(0,0,0))
key("head", 30, rot=q((0,0,0)))

# WALK (frames 31-60, loop)
walk = bpy.data.actions.new(name="FarmerWalk")
arm.animation_data_create()
arm.animation_data.action = walk
walk.use_fake_user = True

# ciclo de 24 frames (1 passo) repetido para 30
def walk_key(bone_name, frame, loc=None, rot=None):
    pb = arm.pose.bones[bone_name]
    if loc is not None:
        pb.location = loc
        pb.keyframe_insert(data_path="location", frame=frame)
    if rot is not None:
        pb.rotation_quaternion = rot
        pb.keyframe_insert(data_path="rotation_quaternion", frame=frame)

# começo (31) pé direito para frente, esquerdo para trás
walk_key("L_upperleg", 31, rot=q((math.radians(-25),0,0)))
walk_key("L_lowerleg", 31, rot=q((math.radians(40),0,0)))
walk_key("R_upperleg", 31, rot=q((math.radians(10),0,0)))
walk_key("R_lowerleg", 31, rot=q((math.radians(-15),0,0)))
walk_key("L_upperarm", 31, rot=q((math.radians(15),0,0)))
walk_key("R_upperarm", 31, rot=q((math.radians(-15),0,0)))
walk_key("spine", 31, rot=q((math.radians(5),0,0)))
walk_key("root", 31, loc=(0,0,0))

# meio (43) pés trocados
walk_key("L_upperleg", 43, rot=q((math.radians(10),0,0)))
walk_key("L_lowerleg", 43, rot=q((math.radians(-15),0,0)))
walk_key("R_upperleg", 43, rot=q((math.radians(-25),0,0)))
walk_key("R_lowerleg", 43, rot=q((math.radians(40),0,0)))
walk_key("L_upperarm", 43, rot=q((math.radians(-15),0,0)))
walk_key("R_upperarm", 43, rot=q((math.radians(15),0,0)))
walk_key("spine", 43, rot=q((math.radians(-5),0,0)))
walk_key("root", 43, loc=(0.08,0,0.02))

# fim (55) volta ao início (loop)
walk_key("L_upperleg", 55, rot=q((math.radians(-25),0,0)))
walk_key("L_lowerleg", 55, rot=q((math.radians(40),0,0)))
walk_key("R_upperleg", 55, rot=q((math.radians(10),0,0)))
walk_key("R_lowerleg", 55, rot=q((math.radians(-15),0,0)))
walk_key("L_upperarm", 55, rot=q((math.radians(15),0,0)))
walk_key("R_upperarm", 55, rot=q((math.radians(-15),0,0)))
walk_key("spine", 55, rot=q((math.radians(5),0,0)))
walk_key("root", 55, loc=(0,0,0))

# ---------------------------------------------------------------- salvar blend
bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)

# ---------------------------------------------------------------- exportar glb
bpy.ops.export_scene.gltf(
    filepath=GLB_OUT,
    export_format="GLB",
)

print("BLEND:", BLEND_OUT)
print("GLB:", GLB_OUT)
print("Done.")
