# Builds the riders with MPFB (MakeHuman for Blender) and exports each as riders/<name>.glb.
# Needs Blender with the MPFB extension and the "MakeHuman system assets" pack (CC0), then:
#   Blender -b -P riders/make.py -- riders
import sys, os, bpy, bmesh, numpy
from bl_ext.blender_org.mpfb.services.humanservice import HumanService
from bl_ext.blender_org.mpfb.services.exportservice import ExportService

OUT = sys.argv[-1]
RACE = {"caucasian": (0.9, 0.05, 0.05), "african": (0.05, 0.9, 0.05), "asian": (0.05, 0.05, 0.9)}
# name: gender (0 female, 1 male), race, skin, hair, eyebrows, weight (0.5 is average, riders are slim), and optionally:
# bust (cup size, firmness), blonde hair, and face targets that move the face away from the one its race and age give
RIDERS = {
    "m1": (1.0, "caucasian", "young_caucasian_male", "short02", "eyebrow001", 0.3),
    "m2": (1.0, "african", "young_african_male", "short04", "eyebrow004", 0.32),
    "m3": (1.0, "asian", "young_asian_male", "short03", "eyebrow007", 0.27),
    "m4": (1.0, "caucasian", "young_caucasian_male2", "short01", "eyebrow002", 0.28),
    "m5": (1.0, "african", "middleage_african_male", "short04", "eyebrow005", 0.33),
    "m6": (1.0, "caucasian", "middleage_caucasian_male", "short03", "eyebrow003", 0.32),
    "f1": (0.0, "caucasian", "young_caucasian_female", "ponytail01", "eyebrow010", 0.3),
    "f2": (0.0, "african", "young_african_female", "braid01", "eyebrow011", 0.32),
    "f3": (0.0, "asian", "young_asian_female", "ponytail01", "eyebrow012", 0.27),
    "f4": (0.0, "caucasian", "young_caucasian_female2", "bob01", "eyebrow009", 0.28),
    "f5": (0.0, "asian", "middleage_asian_female", "long01", "eyebrow008", 0.32),
    "f6": (0.0, "caucasian", "middleage_caucasian_female", "bob02", "eyebrow006", 0.31),
    "f7": (0.0, "caucasian", "young_caucasian_female", "ponytail01", "eyebrow010", 0.3, (0.8, 1.0), True,
           [("head-oval", 0.6), ("chin-width-decr", 0.4), ("nose-compression-compress", 0.3)]),
    "f8": (0.0, "caucasian", "young_caucasian_female2", "braid01", "eyebrow009", 0.29, (0.8, 1.0), True,
           [("head-round", 0.4), ("chin-prominent-incr", 0.3), ("nose-flaring-decr", 0.4)]),
}


def build(name, gender, race, skin, hair, brows, weight, bust=(0.45, 0.6), blonde=False, face=()):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    c, a, s = RACE[race]
    info = {
        "phenotype": {"gender": gender, "age": 0.65 if skin.startswith("middleage") else 0.45, "muscle": 0.6, "weight": weight, "proportions": 0.6, "height": 0.5,
                      "cupsize": bust[0], "firmness": bust[1], "race": {"caucasian": c, "african": a, "asian": s}},
        "rig": "game_engine", "eyes": "low-poly.mhclo", "eyebrows": brows + ".mhclo", "eyelashes": "eyelashes02.mhclo",
        "hair": hair + ".mhclo", "tongue": "", "teeth": "", "proxy": "", "clothes": ["shoes05.mhclo"],
        "targets": [{"target": t, "value": v} for t, v in face],
        "skin_mhmat": skin + ".mhmat", "skin_material_type": "GAMEENGINE", "eyes_material_type": "MAKESKIN",
        "clothes_material_type": "GAMEENGINE", "skin_material_settings": {}, "eyes_material_settings": {},
        "expressions": [], "name": name,
    }
    settings = HumanService.get_default_deserialization_settings()
    settings["subdiv_levels"] = 0
    body = HumanService.deserialize_from_dict(info, settings)
    for o in body.parent.children:  # bake the body shape in: glTF would write the unshaped base mesh under a fitted rig
        if o.data.shape_keys:
            bpy.context.view_layer.objects.active = o
            bpy.ops.object.shape_key_remove(all=True, apply_mix=True)
    cycling_shoes(body, (0.92, 0.92, 0.92) if gender < 0.5 else (0.02, 0.02, 0.02))
    if blonde:
        bleach(next(o for o in body.parent.children if o.name.endswith(hair)))
    ExportService.bake_modifiers_remove_helpers(body, bake_masks=True)  # also drops the feet inside the shoes
    for o in [body] + [o for o in body.parent.children if o.name.endswith(".low-poly")]:  # skin and eyes are opaque
        for m in o.data.materials:
            bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            for link in list(bsdf.inputs["Alpha"].links):
                m.node_tree.links.remove(link)
            bsdf.inputs["Alpha"].default_value = 1
    return body


# The sneakers come with long socks: cut them down to a low shoe in one plain colour, and show the leg above it again.
def cycling_shoes(body, rgb, top=0.09):
    shoes = next(o for o in body.parent.children if o.name.endswith("shoes05"))
    bm = bmesh.new()
    bm.from_mesh(shoes.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if (shoes.matrix_world @ v.co).z > top], context="VERTS")
    bm.to_mesh(shoes.data)
    bm.free()
    shoes.data.materials.clear()
    shoes.data.materials.append(plain("shoes", rgb))
    hidden = next(g for g in body.vertex_groups if g.name.startswith("Delete."))
    hidden.remove([v.index for v in body.data.vertices if (body.matrix_world @ v.co).z > top - 0.01])


# MakeHuman's hair textures are all dark. Keep each strand's light and shade, from dark gold up to pale blonde.
def bleach(hair, dark=(0.42, 0.3, 0.14), light=(0.98, 0.88, 0.6)):
    img = next(n.image for m in hair.data.materials for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and "diffuse" in n.image.name)
    px = numpy.empty(len(img.pixels), numpy.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(-1, 4)
    shade = px[:, :3] @ numpy.float32([0.3, 0.59, 0.11])
    t = numpy.clip(shade / numpy.percentile(shade[px[:, 3] > 0.5], 95), 0, 1)[:, None]
    px[:, :3] = numpy.float32(dark) + t * (numpy.float32(light) - numpy.float32(dark))
    img.pixels.foreach_set(px.ravel())
    img.update()


def plain(name, rgb):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*rgb, 1)
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.6
    return m


# The page draws the kit on the skin. Each vertex gets _KIT: how far it is inside the jersey's hems and inside the
# shorts' hems, in metres, negative outside. The page cuts at 0 for every pixel, so the hems come out as clean lines.
# A vertex belongs to the arm, leg or trunk whose bone moves it most: the sleeve ends part way down the upper arm, the
# shorts part way down the thigh, the jersey meets the shorts at the waist and stops at the collar.
def mark_kit(body):
    rig = body.parent
    names = {g.index: g.name for g in body.vertex_groups}
    bones = {b.name: (rig.matrix_world @ b.head_local, rig.matrix_world @ b.tail_local) for b in rig.data.bones}
    waist, collar = bones["spine_01"][0].z, bones["neck_01"][0].z + 0.01

    def inside(name, p, upto):  # metres from bone `name`'s hem at `upto` of its length, toward its head
        a, b = bones[name]
        return (upto - (p - a).dot(b - a) / (b - a).length_squared) * (b - a).length

    def kit(v):
        g = max((e for e in v.groups if names.get(e.group) in bones), key=lambda e: e.weight, default=None)  # bones only, not MPFB's own groups
        name, p = names[g.group] if g else "", body.matrix_world @ v.co
        if name.startswith(("upperarm_", "lowerarm_", "hand_", "thumb_", "index_", "middle_", "ring_", "pinky_")):
            return inside("upperarm_" + name[-1], p, 0.45), -1
        if name.startswith(("thigh_", "calf_", "foot_", "ball_")):
            return -1, inside("thigh_" + name[-1], p, 0.7)
        if name.startswith(("spine_", "clavicle_", "pelvis")):
            return min(p.z - waist, collar - p.z), waist - p.z
        return collar - p.z, -1  # neck and head

    attr = body.data.attributes.new("_KIT", "FLOAT2", "POINT")
    for v in body.data.vertices:
        attr.data[v.index].vector = kit(v)


def export(name):
    for img in bpy.data.images:
        w, h = img.size
        if w > 1024:
            img.scale(1024, max(1, h * 1024 // w))
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, name + ".glb"), export_format="GLB", use_selection=True,
                              export_skins=True, export_animations=False, export_morph=False, export_yup=True,
                              export_image_format="WEBP", export_image_quality=80, export_attributes=True)


for name, args in RIDERS.items():
    body = build(name, *args)
    mark_kit(body)
    export(name)
