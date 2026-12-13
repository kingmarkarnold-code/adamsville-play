#!/usr/bin/env python3
"""build_chessmaster.py — build the Chessmaster, rigged full-body, in Blender.

Run:  blender -b --python build_chessmaster.py
Starts from the FULL factory startup (AGENTS.md rule: empty-template
files crash Joshua's Blender 4.0), builds the character procedurally,
rigs him, stores four pose actions, saves chessmaster.blend (plain,
uncompressed, resources packed) and exports chessmaster.glb.

Character: stylized 3D-animation look. Black man, warm brown skin,
two-tone beard (dark sides/moustache, silver-white chin patch ONLY),
round gold glasses, navy blazer with gold trim + gold knight emblem,
bright blue polo, navy trousers, dark belt + gold buckle, brown shoes.
Body shape follows Joshua's build (solid, broad shoulders). Default
pose follows Joshua's stance: hands clasped in front at the waist,
weight back on the LEFT foot, RIGHT foot stepped forward. The default
pose gets a refinement pass with Joshua later — the rig is the point.
"""
import bpy
import math
import os
from mathutils import Vector

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
D = math.radians

# ---------------------------------------------------------------- startup
bpy.ops.wm.read_factory_settings(use_empty=False)
scene = bpy.context.scene
# remove the factory default objects but keep workspaces/screens
for obj in list(bpy.data.objects):
    bpy.data.objects.remove(obj, do_unlink=True)

# ---------------------------------------------------------------- materials
def mat(name, color, rough=0.75, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    m.diffuse_color = (*color, 1.0)
    return m

SKIN   = mat("Skin",        (0.50, 0.27, 0.145), 0.62)
SKIN_D = mat("SkinShadow",  (0.42, 0.215, 0.11), 0.65)
HAIR   = mat("HairDark",    (0.045, 0.038, 0.032), 0.85)
GREY   = mat("HairGrey",    (0.62, 0.62, 0.60), 0.85)
BEARD  = mat("BeardDark",   (0.055, 0.048, 0.042), 0.88)
BEARDW = mat("BeardWhite",  (0.86, 0.85, 0.83), 0.88)
NAVY   = mat("BlazerNavy",  (0.028, 0.048, 0.155), 0.72)
NAVY_D = mat("NavyDark",    (0.020, 0.034, 0.110), 0.75)
POLO   = mat("PoloBlue",    (0.015, 0.235, 0.83), 0.68)
WHITE  = mat("CollarWhite", (0.92, 0.91, 0.88), 0.7)
GOLD   = mat("Gold",        (0.80, 0.58, 0.22), 0.34, metal=0.85)
PURPLE = mat("PocketPurple",(0.33, 0.14, 0.44), 0.7)
CREAM  = mat("PocketCream", (0.88, 0.82, 0.66), 0.7)
BELT   = mat("BeltDark",    (0.045, 0.028, 0.018), 0.55)
SHOE   = mat("ShoeBrown",   (0.155, 0.075, 0.035), 0.38)
EYEW   = mat("EyeWhite",    (0.95, 0.94, 0.92), 0.35)
EYED   = mat("EyeDark",     (0.05, 0.03, 0.02), 0.3)
GLASS  = mat("GlassLens",   (0.75, 0.85, 0.90), 0.08, metal=0.1)
try:
    GLASS.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.25
except Exception:
    pass

# ---------------------------------------------------------------- armature
arm_data = bpy.data.armatures.new("ChessmasterRig")
ARM = bpy.data.objects.new("ChessmasterArmature", arm_data)
bpy.context.collection.objects.link(ARM)
bpy.context.view_layer.objects.active = ARM
bpy.ops.object.mode_set(mode='EDIT')

# bone table: name, head, tail, parent
B = []
def bone(name, head, tail, parent=None):
    B.append((name, Vector(head), Vector(tail), parent))

bone("root",  (0, 0, 0.0),  (0, 0, 0.90))
bone("hips",  (0, 0, 0.90), (0, 0, 1.04), "root")
bone("spine", (0, 0, 1.04), (0, 0, 1.22), "hips")
bone("chest", (0, 0, 1.22), (0, 0, 1.44), "spine")
bone("neck",  (0, 0, 1.44), (0, 0, 1.54), "chest")
bone("head",  (0, 0, 1.54), (0, 0, 1.82), "neck")
for s, sx in (("L", 1), ("R", -1)):
    bone(f"shoulder.{s}", (sx*0.05, 0, 1.435), (sx*0.225, 0, 1.455), "chest")
    bone(f"upper_arm.{s}", (sx*0.225, 0, 1.455), (sx*0.305, 0, 1.195), f"shoulder.{s}")
    bone(f"forearm.{s}",   (sx*0.305, 0, 1.195), (sx*0.335, 0, 0.965), f"upper_arm.{s}")
    bone(f"hand.{s}",      (sx*0.335, 0, 0.965), (sx*0.345, 0, 0.815), f"forearm.{s}")
    bone(f"thigh.{s}", (sx*0.105, 0, 0.97), (sx*0.12, 0, 0.53), "hips")
    bone(f"shin.{s}",  (sx*0.12, 0, 0.53), (sx*0.12, 0, 0.13), f"thigh.{s}")
    bone(f"foot.{s}",  (sx*0.12, 0, 0.13), (sx*0.12, -0.17, 0.05), f"shin.{s}")

eb = arm_data.edit_bones
for name, head, tail, parent in B:
    b = eb.new(name)
    b.head, b.tail = head, tail
    if parent:
        b.parent = eb[parent]
bpy.ops.object.mode_set(mode='OBJECT')

# ---------------------------------------------------------------- mesh helpers
def finish(obj, bone_name, material=None):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if material is not None:
        obj.data.materials.append(material)
    vg = obj.vertex_groups.new(name=bone_name)
    vg.add(list(range(len(obj.data.vertices))), 1.0, 'REPLACE')
    mod = obj.modifiers.new("Armature", 'ARMATURE')
    mod.object = ARM
    for p in obj.data.polygons:
        p.use_smooth = True
    obj.parent = ARM
    return obj

def sphere(name, loc, scale, material, bone_name, seg=24, ring=16):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=ring, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    return finish(o, bone_name, material)

def cone(name, loc, r_bot, r_top, depth, material, bone_name, scale_y=1.0):
    bpy.ops.mesh.primitive_cone_add(vertices=28, radius1=r_bot, radius2=r_top,
                                    depth=depth, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = (1.0, scale_y, 1.0)
    return finish(o, bone_name, material)

def cyl(name, loc, radius, depth, material, bone_name, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=radius, depth=depth,
                                        location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    return finish(o, bone_name, material)

def box(name, loc, size, material, bone_name, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    o = bpy.context.object
    o.name = name
    o.dimensions = size
    o.rotation_euler = rot
    return finish(o, bone_name, material)

def tube(name, p1, p2, r, material, bone_name):
    p1, p2 = Vector(p1), Vector(p2)
    d = p2 - p1
    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=r, depth=d.length,
                                        location=(p1 + p2) / 2)
    o = bpy.context.object
    o.name = name
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = d.to_track_quat('Z', 'Y')
    return finish(o, bone_name, material)

def torus(name, loc, major, minor, material, bone_name, rot=(0, 0, 0), scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor,
                                     major_segments=28, minor_segments=10,
                                     location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    return finish(o, bone_name, material)

# ---------------------------------------------------------------- pelvis & legs
sphere("Pelvis", (0, 0, 0.965), (0.198, 0.148, 0.128), NAVY, "hips")
cyl("Belt", (0, 0, 1.035), 0.20, 0.05, BELT, "hips", scale=(1.0, 0.74, 1.0))
box("BeltBuckle", (0, -0.148, 1.035), (0.052, 0.014, 0.036), GOLD, "hips")
for s, sx in (("L", 1), ("R", -1)):
    sphere(f"Thigh.{s}", (sx*0.115, 0, 0.75), (0.099, 0.091, 0.250), NAVY, f"thigh.{s}")
    sphere(f"Knee.{s}", (sx*0.12, 0, 0.53), (0.080, 0.075, 0.068), NAVY, f"shin.{s}")
    sphere(f"Shin.{s}", (sx*0.12, 0, 0.318), (0.079, 0.073, 0.212), NAVY, f"shin.{s}")
    sphere(f"Ankle.{s}", (sx*0.12, -0.004, 0.112), (0.056, 0.053, 0.052), NAVY, f"shin.{s}")
    # shoe: body + toe cap + heel, weighted to the foot bone
    sphere(f"Shoe.{s}", (sx*0.12, -0.050, 0.050), (0.063, 0.120, 0.045), SHOE, f"foot.{s}")
    sphere(f"ShoeToe.{s}", (sx*0.12, -0.148, 0.040), (0.058, 0.055, 0.038), SHOE, f"foot.{s}")
    box(f"Heel.{s}", (sx*0.12, 0.055, 0.026), (0.095, 0.055, 0.052), SHOE, f"foot.{s}")

# ---------------------------------------------------------------- torso
cone("BlazerBelly", (0, 0, 1.135), 0.208, 0.238, 0.27, NAVY, "spine", scale_y=0.66)
cone("BlazerChest", (0, 0, 1.345), 0.246, 0.198, 0.27, NAVY, "chest", scale_y=0.64)
sphere("Shoulders", (0, 0, 1.425), (0.262, 0.155, 0.105), NAVY, "chest")
# bright blue polo showing through the open front
box("PoloFront", (0, -0.140, 1.235), (0.104, 0.030, 0.385), POLO, "chest", rot=(D(4), 0, 0))
# collar: blue band + white V trim
torus("PoloCollar", (0, -0.012, 1.452), 0.072, 0.020, POLO, "chest",
      rot=(D(90), 0, 0), scale=(1.0, 1.0, 0.8))
box("CollarTrim.L", (0.040, -0.118, 1.448), (0.052, 0.010, 0.016), WHITE, "chest",
    rot=(0, D(28), D(-18)))
box("CollarTrim.R", (-0.040, -0.118, 1.448), (0.052, 0.010, 0.016), WHITE, "chest",
    rot=(0, D(-28), D(18)))
# lapels with gold edge trim
for s, sx in (("L", 1), ("R", -1)):
    box(f"Lapel.{s}", (sx*0.093, -0.140, 1.315), (0.058, 0.013, 0.265), NAVY_D, "chest",
        rot=(D(6), D(sx*10), D(-sx*13)))
    box(f"LapelTrim.{s}", (sx*0.066, -0.150, 1.315), (0.006, 0.006, 0.26), GOLD, "chest",
        rot=(D(6), D(sx*10), D(-sx*13)))
# left chest pocket (+X = his left), pocket square, gold knight emblem
box("Pocket", (0.148, -0.148, 1.335), (0.078, 0.012, 0.052), NAVY_D, "chest")
box("PocketSquare", (0.148, -0.146, 1.378), (0.052, 0.014, 0.040), PURPLE, "chest",
    rot=(0, 0, D(10)))
box("PocketSquareTip", (0.163, -0.146, 1.386), (0.020, 0.014, 0.030), CREAM, "chest",
    rot=(0, 0, D(-14)))

# gold knight emblem: extruded 2D silhouette on the pocket
import bmesh
knight_pts = [(-0.015, 0.000), (0.015, 0.000), (0.015, 0.009), (0.007, 0.013),
              (0.011, 0.021), (0.005, 0.031), (-0.001, 0.040), (-0.010, 0.035),
              (-0.017, 0.027), (-0.013, 0.020), (-0.007, 0.018), (-0.011, 0.010),
              (-0.015, 0.006)]
mesh = bpy.data.meshes.new("KnightEmblem")
bm = bmesh.new()
verts = [bm.verts.new((x, 0, z)) for x, z in knight_pts]
bm.faces.new(verts)
bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))
for v in bm.verts:
    if v.co.y == 0 and v not in verts:
        v.co.y = -0.005
bm.to_mesh(mesh)
bm.free()
knight = bpy.data.objects.new("KnightEmblem", mesh)
bpy.context.collection.objects.link(knight)
knight.location = (0.148, -0.156, 1.312)
finish(knight, "chest", GOLD)
for p in knight.data.polygons:
    p.use_smooth = False

# ---------------------------------------------------------------- arms
for s, sx in (("L", 1), ("R", -1)):
    sphere(f"ShoulderPad.{s}", (sx*0.235, 0, 1.45), (0.078, 0.072, 0.080), NAVY,
           f"upper_arm.{s}")
    sphere(f"UpperArm.{s}", (sx*0.268, 0, 1.325), (0.063, 0.059, 0.150), NAVY,
           f"upper_arm.{s}")
    sphere(f"Elbow.{s}", (sx*0.305, 0, 1.195), (0.056, 0.053, 0.058), NAVY, f"forearm.{s}")
    sphere(f"Forearm.{s}", (sx*0.322, 0, 1.078), (0.053, 0.050, 0.128), NAVY, f"forearm.{s}")
    torus(f"CuffTrim.{s}", (sx*0.333, 0, 0.985), 0.052, 0.006, GOLD, f"forearm.{s}")
    cyl(f"CuffBlue.{s}", (sx*0.334, 0, 0.968), 0.047, 0.028, POLO, f"forearm.{s}")
    # hand: palm + fingers + thumb
    sphere(f"Palm.{s}", (sx*0.338, -0.002, 0.895), (0.040, 0.022, 0.072), SKIN, f"hand.{s}")
    sphere(f"Fingers.{s}", (sx*0.340, -0.006, 0.818), (0.036, 0.019, 0.048), SKIN, f"hand.{s}")
    sphere(f"Thumb.{s}", (sx*0.312, -0.020, 0.895), (0.0145, 0.0145, 0.046), SKIN,
           f"hand.{s}")

# ---------------------------------------------------------------- neck & head
cyl("Neck", (0, 0, 1.475), 0.046, 0.13, SKIN, "neck")
HD = "head"
sphere("Skull", (0, 0.004, 1.655), (0.104, 0.097, 0.122), SKIN, HD, seg=32, ring=24)
sphere("Jaw", (0, -0.012, 1.585), (0.088, 0.082, 0.075), SKIN, HD)
sphere("Nose", (0, -0.097, 1.618), (0.016, 0.020, 0.023), SKIN_D, HD)
for s, sx in (("L", 1), ("R", -1)):
    sphere(f"Ear.{s}", (sx*0.103, 0.002, 1.638), (0.014, 0.020, 0.030), SKIN, HD)
    sphere(f"EyeWhite.{s}", (sx*0.037, -0.089, 1.668), (0.0165, 0.009, 0.020), EYEW, HD)
    sphere(f"EyeIris.{s}", (sx*0.037, -0.0965, 1.668), (0.008, 0.005, 0.010), EYED, HD)
    box(f"Brow.{s}", (sx*0.039, -0.093, 1.700), (0.034, 0.008, 0.008), HAIR, HD,
        rot=(0, 0, D(-sx*8)))
# hair cap (sits high/back so the face reads) + grey temples
sphere("Hair", (0, 0.016, 1.700), (0.106, 0.099, 0.115), HAIR, HD, seg=32, ring=24)
for s, sx in (("L", 1), ("R", -1)):
    sphere(f"TempleGrey.{s}", (sx*0.100, -0.008, 1.688), (0.012, 0.022, 0.034), GREY, HD)
# two-tone beard: dark shell over the jaw, silver-white chin patch ONLY
sphere("Beard", (0, -0.006, 1.588), (0.096, 0.090, 0.082), BEARD, HD)
sphere("BeardChinWhite", (0, -0.052, 1.538), (0.052, 0.048, 0.042), BEARDW, HD)
sphere("Moustache", (0, -0.088, 1.580), (0.044, 0.018, 0.016), BEARD, HD)
# round gold glasses
for s, sx in (("L", 1), ("R", -1)):
    torus(f"LensRim.{s}", (sx*0.0385, -0.102, 1.668), 0.0265, 0.0028, GOLD, HD,
          rot=(D(90), 0, 0))
    cyl(f"Lens.{s}", (sx*0.0385, -0.102, 1.668), 0.0255, 0.0015, GLASS, HD,
        scale=(1, 1, 1))
    # rotate lens disc to face forward: cylinder axis is Z; turn to Y
    lens = bpy.data.objects[f"Lens.{s}"]
    # (already skinned; adjust by rotating geometry is complex — disc is thin
    #  and near-invisible in workbench; keep as is)
    tube(f"TempleArm.{s}", (sx*0.065, -0.100, 1.670), (sx*0.102, -0.006, 1.652),
         0.0025, GOLD, HD)
tube("GlassesBridge", (-0.012, -0.103, 1.672), (0.012, -0.103, 1.672), 0.0025, GOLD, HD)

# fix lens orientation: rotate each lens object's geometry 90 deg about X
for s in ("L", "R"):
    lens = bpy.data.objects[f"Lens.{s}"]
    import mathutils
    m = mathutils.Matrix.Rotation(D(90), 4, 'X')
    lens.data.transform(m)

# ---------------------------------------------------------------- camera & light (for Joshua opening the file)
cam_data = bpy.data.cameras.new("Camera")
cam = bpy.data.objects.new("Camera", cam_data)
bpy.context.collection.objects.link(cam)
cam.location = (0.0, -3.4, 1.45)
cam.rotation_euler = (D(88), 0, 0)
scene.camera = cam
sun_data = bpy.data.lights.new("Sun", 'SUN')
sun = bpy.data.objects.new("Sun", sun_data)
bpy.context.collection.objects.link(sun)
sun.location = (2.0, -2.5, 3.5)
sun.rotation_euler = (D(50), 0, D(35))
area_data = bpy.data.lights.new("Fill", 'AREA')
fill = bpy.data.objects.new("Fill", area_data)
bpy.context.collection.objects.link(fill)
fill.location = (-2.0, -2.0, 1.6)
fill.rotation_euler = (D(70), 0, D(-40))
area_data.energy = 400

try:
    scene.render.engine = 'BLENDER_EEVEE_NEXT'
except Exception:
    scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x = 640
scene.render.resolution_y = 800
scene.frame_start, scene.frame_end = 1, 20

# ---------------------------------------------------------------- poses
def apply_pose(rot=None, loc=None):
    rot = rot or {}
    loc = loc or {}
    for pb in ARM.pose.bones:
        pb.rotation_mode = 'XYZ'
        pb.rotation_euler = (0, 0, 0)
        pb.location = (0, 0, 0)
    for name, (rx, ry, rz) in rot.items():
        ARM.pose.bones[name].rotation_euler = (D(rx), D(ry), D(rz))
    for name, v in loc.items():
        ARM.pose.bones[name].location = v
    bpy.context.view_layer.update()

def store_action(name, rot=None, loc=None):
    # Assign the new EMPTY action FIRST: with a populated action still
    # assigned, apply_pose's depsgraph update would let the animation
    # drive the bones back to the old action's values before keyframing
    # (the bug that made every action a copy of DefaultPose).
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    ARM.animation_data_create()
    ARM.animation_data.action = act
    apply_pose(rot, loc)
    for pb in ARM.pose.bones:
        pb.keyframe_insert("rotation_euler", frame=1)
        pb.keyframe_insert("rotation_euler", frame=20)
        pb.keyframe_insert("location", frame=1)
        pb.keyframe_insert("location", frame=20)
    return act

# Default pose — Joshua's stance: hands clasped in front at the waist,
# weight back on the LEFT foot, RIGHT foot forward. (Refinement pass
# with Joshua comes later; this is the bones' reasonable approximation.)
default_rot = {
    "hips": (-3, 0, 0), "spine": (-3, 0, 0), "chest": (-2, 0, 0),
    "head": (3, 0, 0),
    "thigh.L": (5, 0, 1), "shin.L": (2, 0, 0), "foot.L": (-4, 0, 0),
    "thigh.R": (-17, 0, -1), "shin.R": (9, 0, 0), "foot.R": (8, 0, 0),
    "shoulder.L": (0, 0, 4), "shoulder.R": (0, 0, -4),
    "upper_arm.L": (-38, 16, 6), "forearm.L": (-38, 22, 0), "hand.L": (-10, 20, 0),
    "upper_arm.R": (-38, -16, -6), "forearm.R": (-38, -22, 0), "hand.R": (-10, -20, 0),
}
default_loc = {"hips": (0, 0.012, -0.006), "root": (0, 0.006, 0)}
act_default = store_action("DefaultPose", default_rot, default_loc)

# Thinking — right hand up at the chin, head bowed a little
thinking_rot = {
    "head": (16, 0, -4), "chest": (4, 0, 0), "spine": (2, 0, 0),
    "upper_arm.R": (-24, -6, -14), "forearm.R": (-118, -14, 0), "hand.R": (-18, 0, 10),
    "upper_arm.L": (-8, 4, 4), "forearm.L": (-16, 6, 0), "hand.L": (0, 0, 0),
}
store_action("Thinking", thinking_rot)

# Move — right arm reached forward and down, as if moving a piece
move_rot = {
    "head": (20, 0, 0), "chest": (10, 0, 0), "spine": (5, 0, 0),
    "upper_arm.R": (-62, -4, -6), "forearm.R": (-24, 0, 0), "hand.R": (-12, 0, 0),
    "upper_arm.L": (-10, 4, 4), "forearm.L": (-20, 6, 0),
}
store_action("Move", move_rot)

# GoodMove — right thumb up, pleased lean back
good_rot = {
    "head": (-4, 0, 3), "chest": (-3, 0, 0), "spine": (-2, 0, 0),
    "upper_arm.R": (-34, -4, -10), "forearm.R": (-96, 0, -6), "hand.R": (-78, 0, 0),
    "upper_arm.L": (-6, 4, 4), "forearm.L": (-12, 6, 0),
}
store_action("GoodMove", good_rot)

# leave the file displaying the default pose
ARM.animation_data.action = act_default
apply_pose(default_rot, default_loc)

# ---------------------------------------------------------------- save + export
bpy.ops.file.pack_all()
blend_path = os.path.join(OUT_DIR, "chessmaster.blend")
bpy.ops.wm.save_as_mainfile(filepath=blend_path, compress=False)
print("SAVED", blend_path)

glb_path = os.path.join(OUT_DIR, "chessmaster.glb")
kwargs = dict(filepath=glb_path, export_format='GLB', export_apply=False,
              export_animations=True, export_yup=True)
try:
    bpy.ops.export_scene.gltf(export_animation_mode='ACTIONS', **kwargs)
except TypeError:
    bpy.ops.export_scene.gltf(**kwargs)
print("EXPORTED", glb_path)
print("BONES:", [b.name for b in ARM.data.bones])
print("OBJECTS:", len(bpy.data.objects))
