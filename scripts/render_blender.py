"""Assets 3D gratuitos: Eduer, cuco, nido, ADN y cromosomas.
Ejecutar con: blender --background --python scripts/render_blender.py
"""
import bpy
import math
import random
from pathlib import Path
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "rendered"
OUT.mkdir(parents=True, exist_ok=True)
random.seed(11)


def material(name, color, roughness=0.5, metallic=0.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    return m


SKIN = material("Piel cálida", (0.64, 0.38, 0.22), 0.55)
SKIN_LIGHT = material("Piel luz", (0.78, 0.51, 0.32), 0.5)
HAIR = material("Cabello oscuro", (0.025, 0.018, 0.015), 0.42)
COAT = material("Bata blanca", (0.93, 0.94, 0.90), 0.48)
SHIRT = material("Camiseta turquesa", (0.02, 0.36, 0.39), 0.55)
PANTS = material("Pantalón oscuro", (0.025, 0.04, 0.06), 0.65)
SHOE = material("Tenis", (0.06, 0.07, 0.09), 0.4)
SOLE = material("Suela", (0.88, 0.88, 0.84), 0.65)
EYE_WHITE = material("Blanco ojos", (0.98, 0.98, 0.96), 0.3)
EYE_DARK = material("Pupilas", (0.015, 0.012, 0.01), 0.25)
BROWN = material("Nido marrón", (0.18, 0.075, 0.025), 0.9)
BROWN2 = material("Nido claro", (0.34, 0.17, 0.065), 0.85)
CREAM = material("Huevo crema", (0.88, 0.79, 0.57), 0.4)
BLUE = material("Azul científico", (0.02, 0.45, 0.72), 0.32)
CYAN = material("Cian ADN", (0.04, 0.72, 0.85), 0.3)
CORAL = material("Coral ADN", (0.95, 0.22, 0.18), 0.36)
YELLOW = material("Amarillo", (0.95, 0.66, 0.08), 0.38)
GREEN = material("Verde", (0.08, 0.34, 0.18), 0.6)
GREY = material("Cuco gris", (0.18, 0.22, 0.25), 0.65)
GREY_LIGHT = material("Cuco claro", (0.43, 0.48, 0.50), 0.65)
CHICK = material("Plumón cuco", (0.17, 0.14, 0.12), 0.72)
CHICK_LIGHT = material("Plumón claro", (0.33, 0.28, 0.23), 0.7)
GAPE = material("Boca anaranjada", (0.93, 0.55, 0.12), 0.45)
BLACK = material("Negro", (0.008, 0.009, 0.012), 0.25)
GLASS = material("Lupa cristal", (0.45, 0.78, 0.90), 0.12, 0.1)


def reset():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for block in list(bpy.data.collections):
        if block.name != "Collection" and block.users == 0:
            bpy.data.collections.remove(block)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 20
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 6
    scene.cycles.transparent_max_bounces = 4
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 4
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.image_settings.color_depth = "8"
    scene.render.resolution_percentage = 100
    scene.render.fps = 30
    try:
        scene.view_settings.view_transform = "AgX"
    except TypeError:
        pass
    world = bpy.data.worlds.get("World") or bpy.data.worlds.new("World")
    scene.world = world
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.07, 0.10, 0.13, 1)
    bg.inputs[1].default_value = 0.35
    return scene


def finish(obj, mat=None, smooth=True):
    if mat:
        obj.data.materials.append(mat)
    if smooth and obj.type == "MESH":
        for p in obj.data.polygons:
            p.use_smooth = True
    return obj


def sphere(name, loc, scale, mat, segments=32, rings=16):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=rings, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    return finish(obj, mat)


def cube(name, loc, scale, mat, bevel=0.04):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    if bevel:
        mod = obj.modifiers.new("Bordes suaves", "BEVEL")
        mod.width = bevel
        mod.segments = 3
        obj.modifiers.new("Normales", "WEIGHTED_NORMAL")
    return finish(obj, mat)


def rod(name, a, b, radius, mat, radius2=None):
    a, b = Vector(a), Vector(b)
    mid = (a + b) / 2
    vec = b - a
    if radius2 is not None:
        bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=radius, radius2=radius2, depth=vec.length, location=mid)
    else:
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=radius, depth=vec.length, location=mid)
    obj = bpy.context.object
    obj.name = name
    obj.rotation_euler = vec.to_track_quat("Z", "Y").to_euler()
    return finish(obj, mat)


def capsule(name, a, b, radius, mat):
    rod(name, a, b, radius, mat)
    sphere(name + "A", a, (radius, radius, radius), mat, 24, 12)
    sphere(name + "B", b, (radius, radius, radius), mat, 24, 12)


def torus(name, loc, major, minor, mat, rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_segments=48, minor_segments=12, location=loc, major_radius=major, minor_radius=minor, rotation=rotation)
    obj = bpy.context.object
    obj.name = name
    return finish(obj, mat)


def curve(name, points, radius, mat):
    data = bpy.data.curves.new(name, "CURVE")
    data.dimensions = "3D"
    data.resolution_u = 16
    data.bevel_depth = radius
    data.bevel_resolution = 4
    spline = data.splines.new("BEZIER")
    spline.bezier_points.add(len(points) - 1)
    for p, co in zip(spline.bezier_points, points):
        p.co = co
        p.handle_left_type = "AUTO"
        p.handle_right_type = "AUTO"
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    data.materials.append(mat)
    return obj


def setup_camera(loc, target, ortho, res):
    scene = bpy.context.scene
    bpy.ops.object.camera_add(location=loc)
    cam = bpy.context.object
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = ortho
    scene.camera = cam
    scene.render.resolution_x, scene.render.resolution_y = res
    for i, (pos, energy, size, color) in enumerate([
        ((3, -4, 6), 950, 4.0, (1.0, 0.88, 0.74)),
        ((-3, -2, 4), 600, 3.0, (0.70, 0.85, 1.0)),
        ((0, 3, 5), 1100, 3.0, (0.75, 0.90, 1.0)),
    ]):
        bpy.ops.object.light_add(type="AREA", location=pos)
        light = bpy.context.object
        light.data.energy = energy
        light.data.shape = "DISK"
        light.data.size = size
        light.data.color = color
        light.rotation_euler = (Vector(target) - light.location).to_track_quat("-Z", "Y").to_euler()


def render(name):
    scene = bpy.context.scene
    scene.render.filepath = str(OUT / f"{name}.png")
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED {name}", flush=True)


def make_eduer(pose="smile"):
    reset()
    # Piernas y tenis
    for side in (-1, 1):
        x = side * 0.22
        capsule("Pantalón", (x, 0, 1.35), (x, 0, 0.38), 0.16, PANTS)
        sphere("Tenis", (x, -0.09, 0.20), (0.19, 0.30, 0.12), SHOE)
        cube("Suela", (x, -0.10, 0.10), (0.38, 0.55, 0.06), SOLE, 0.03)
    sphere("Cadera", (0, 0, 1.38), (0.42, 0.25, 0.28), PANTS)
    # Torso y bata
    sphere("Camiseta", (0, -0.01, 1.91), (0.48, 0.27, 0.56), SHIRT)
    for side in (-1, 1):
        panel = cube("Bata", (side * 0.30, -0.18, 1.80), (0.34, 0.23, 0.94), COAT, 0.12)
        panel.rotation_euler[1] = side * 0.08
        cube("Solapa", (side * 0.22, -0.34, 2.18), (0.22, 0.07, 0.34), COAT, 0.04).rotation_euler[1] = side * 0.28
    cube("Bolsillo", (-0.32, -0.32, 1.75), (0.18, 0.035, 0.20), COAT, 0.025)
    rod("Marcador", (-0.32, -0.36, 1.85), (-0.32, -0.36, 2.02), 0.018, CORAL)
    # Cuello y cabeza
    rod("Cuello", (0, 0, 2.30), (0, 0, 2.53), 0.16, SKIN)
    sphere("Cabeza", (0, 0, 2.82), (0.42, 0.35, 0.48), SKIN_LIGHT)
    for side in (-1, 1):
        sphere("Oreja", (side * 0.42, 0, 2.80), (0.085, 0.06, 0.13), SKIN)
    # Cabello: casco y ondas frontales
    sphere("Cabello", (0, 0.04, 3.06), (0.43, 0.35, 0.30), HAIR)
    for i in range(7):
        x = -0.30 + i * 0.10
        sphere("Onda", (x, -0.24, 3.04 + 0.045 * math.sin(i)), (0.105, 0.10, 0.13), HAIR, 24, 12)
    sphere("Remolino", (0.13, 0.0, 3.29), (0.16, 0.14, 0.10), HAIR)
    # Ojos, cejas, nariz y boca
    eye_scale = 0.105 if pose == "surprise" else 0.085
    for side in (-1, 1):
        sphere("Ojo", (side * 0.16, -0.325, 2.86), (eye_scale, 0.038, eye_scale * 1.03), EYE_WHITE)
        sphere("Pupila", (side * 0.16, -0.361, 2.86), (0.035, 0.016, 0.042), EYE_DARK, 24, 12)
        rod("Cejas", (side * 0.16 - 0.07, -0.32, 3.00), (side * 0.16 + 0.07, -0.32, 3.00 + (0.03 if pose == "surprise" else 0)), 0.017, HAIR)
    sphere("Nariz", (0, -0.385, 2.73), (0.075, 0.085, 0.095), SKIN)
    if pose == "surprise":
        sphere("Boca", (0, -0.335, 2.57), (0.085, 0.025, 0.10), EYE_DARK)
    else:
        curve("Sonrisa", [(-0.12, -0.337, 2.62), (0, -0.36, 2.56), (0.13, -0.337, 2.63)], 0.018, EYE_DARK)
    # Brazos por pose
    left_sh = (-0.51, 0, 2.13)
    right_sh = (0.51, 0, 2.13)
    if pose == "surprise":
        arms = [(left_sh, (-0.88, -0.02, 2.45), (-1.02, -0.05, 2.72)), (right_sh, (0.88, -0.02, 2.45), (1.02, -0.05, 2.72))]
    elif pose == "point":
        arms = [(left_sh, (-0.66, -0.10, 1.75), (-0.72, -0.32, 1.48)), (right_sh, (0.75, -0.18, 2.08), (1.10, -0.30, 2.15))]
    elif pose == "lupa":
        arms = [(left_sh, (-0.66, -0.10, 1.75), (-0.72, -0.32, 1.48)), (right_sh, (0.74, -0.14, 2.02), (0.52, -0.38, 2.42))]
    else:
        arms = [(left_sh, (-0.66, -0.10, 1.75), (-0.72, -0.32, 1.48)), (right_sh, (0.66, -0.10, 1.75), (0.72, -0.32, 1.48))]
    for sh, el, hand in arms:
        capsule("Manga", sh, el, 0.14, COAT)
        capsule("Antebrazo", el, hand, 0.105, COAT)
        sphere("Mano", hand, (0.115, 0.10, 0.13), SKIN_LIGHT)
    # Libreta en mano izquierda
    book = cube("Libreta", (-0.74, -0.40, 1.49), (0.31, 0.08, 0.40), BLUE, 0.025)
    book.rotation_euler[0] = 0.15
    cube("Páginas", (-0.74, -0.445, 1.49), (0.25, 0.015, 0.33), COAT, 0.01)
    # Lupa
    if pose == "lupa":
        torus("Lupa aro", (0.43, -0.48, 2.66), 0.22, 0.025, YELLOW, (math.pi / 2, 0, 0))
        sphere("Lupa vidrio", (0.43, -0.47, 2.66), (0.20, 0.015, 0.20), GLASS)
        rod("Lupa mango", (0.50, -0.44, 2.47), (0.56, -0.40, 2.31), 0.035, BROWN)
    if pose == "point":
        rod("Dedo", (1.08, -0.30, 2.15), (1.32, -0.32, 2.19), 0.035, SKIN_LIGHT)
    setup_camera((4.2, -8.5, 3.4), (0, 0, 1.75), 4.1, (760, 1400))
    render(f"eduer_{pose}")


def make_cuckoo():
    reset()
    sphere("Cuerpo", (0, 0, 0.95), (0.56, 0.42, 0.68), GREY)
    sphere("Pecho", (0, -0.32, 0.90), (0.42, 0.18, 0.46), GREY_LIGHT)
    for side in (-1, 1):
        wing = sphere("Ala", (side * 0.46, 0.06, 0.93), (0.18, 0.37, 0.55), GREY)
        wing.rotation_euler[1] = side * 0.20
    sphere("Cabeza", (0, -0.02, 1.57), (0.40, 0.34, 0.37), GREY)
    rod("Cola", (0, 0.30, 0.62), (0, 0.86, 0.35), 0.16, GREY, 0.24)
    # Pico y ojos
    rod("Pico", (0, -0.28, 1.55), (0, -0.69, 1.50), 0.12, YELLOW, 0.015)
    for side in (-1, 1):
        sphere("Ojo", (side * 0.20, -0.28, 1.69), (0.09, 0.045, 0.09), YELLOW)
        sphere("Pupila", (side * 0.20, -0.325, 1.69), (0.035, 0.02, 0.04), BLACK)
        sphere("Gafa", (side * 0.20, -0.35, 1.70), (0.19, 0.035, 0.13), BLACK)
        rod("Pata", (side * 0.19, 0, 0.42), (side * 0.19, -0.02, 0.08), 0.035, YELLOW)
        for dx in (-0.07, 0, 0.07):
            rod("Dedo", (side * 0.19, -0.02, 0.08), (side * 0.19 + dx, -0.18, 0.05), 0.02, YELLOW)
    rod("Puente gafas", (-0.04, -0.36, 1.70), (0.04, -0.36, 1.70), 0.022, BLACK)
    for side in (-1, 1):
        rod("Patita gafas", (side * 0.36, -0.32, 1.72), (side * 0.43, 0.08, 1.69), 0.022, BLACK)
    setup_camera((3.4, -6.5, 2.8), (0, 0, 0.95), 2.8, (1100, 1100))
    render("cuckoo_spy")


def make_nest(with_chick=False):
    reset()
    # Cuenco con anillos entrelazados
    for i in range(14):
        z = 0.18 + i * 0.035
        r = 0.74 + 0.06 * math.sin(i * 0.6)
        ring = torus("Fibra nido", (0, 0, z), r, 0.035, BROWN if i % 2 else BROWN2, (0.12 * math.sin(i), 0.08 * math.cos(i), i * 0.3))
    sphere("Fondo", (0, 0, 0.16), (0.75, 0.75, 0.16), BROWN)
    # Huevos hospedadores
    for i, (x, y) in enumerate([(-0.35, -0.16), (0.05, -0.26), (0.34, -0.02)]):
        egg = sphere("Huevo", (x, y, 0.52), (0.18, 0.15, 0.24), CREAM)
        egg.rotation_euler = (0.15, 0.1 * i, 0.3 * i)
        for j in range(7):
            ang = random.random() * math.tau
            sphere("Mancha", (x + 0.12 * math.cos(ang), y + 0.11 * math.sin(ang), 0.60 + random.random() * 0.06), (0.018, 0.012, 0.012), BROWN, 12, 8)
    if with_chick:
        # Polluelo de cuco: plumón oscuro, ojo cerrado y boca anaranjada abierta.
        body = sphere("Polluelo", (0.02, 0.20, 0.74), (0.29, 0.27, 0.33), CHICK)
        body.rotation_euler[0] = -0.18
        sphere("Pecho polluelo", (0.02, 0.02, 0.66), (0.22, 0.14, 0.24), CHICK_LIGHT)
        sphere("Cabeza polluelo", (0.02, 0.06, 1.06), (0.25, 0.23, 0.22), CHICK)
        # plumón despeinado en la nuca
        for i in range(7):
            a = -0.9 + i * 0.3
            sphere("Plumón", (0.02 + 0.20 * math.sin(a), 0.22, 1.20 + 0.05 * math.cos(a)),
                   (0.045, 0.045, 0.09), CHICK, 16, 8).rotation_euler[1] = a
        for side in (-1, 1):
            # alitas pegadas al cuerpo
            wing = sphere("Alita", (side * 0.24, 0.17, 0.80), (0.07, 0.16, 0.20), CHICK)
            wing.rotation_euler[1] = side * 0.25
            # párpado cerrado
            curve("Ojo cerrado", [(side * 0.12 - 0.04, -0.15, 1.10),
                                   (side * 0.12, -0.17, 1.11),
                                   (side * 0.12 + 0.04, -0.15, 1.10)], 0.011, EYE_DARK)
        # boca: interior oscuro + reborde anaranjado ovalado (sin pico, es un polluelo)
        sphere("Boca interior", (0.02, -0.14, 0.96), (0.145, 0.06, 0.105), EYE_DARK)
        rim = torus("Reborde boca", (0.02, -0.17, 0.96), 0.118, 0.018, GAPE, (math.pi / 2, 0, 0))
        rim.scale = (1.12, 0.85, 1.0)
        sphere("Mandíbula", (0.02, -0.17, 0.86), (0.10, 0.04, 0.03), GAPE)
    setup_camera((2.6, -4.3, 3.2), (0, 0, 0.55), 2.35, (1400, 1100))
    render("nest_chick" if with_chick else "nest_eggs")


def make_egg():
    reset()
    sphere("Huevo único", (0, 0, 0.28), (0.23, 0.19, 0.31), CREAM)
    for j in range(15):
        ang = random.random() * math.tau
        z = random.uniform(0.15, 0.43)
        sphere("Mancha", (0.17 * math.cos(ang), 0.14 * math.sin(ang), z), (0.018, 0.014, 0.016), BROWN, 12, 8)
    setup_camera((2, -4, 1.7), (0, 0, 0.28), 0.85, (500, 700))
    render("egg_single")


def make_dna():
    reset()
    n = 42
    for i in range(n):
        t = i / (n - 1)
        z = -1.55 + 3.1 * t
        a = t * math.tau * 2.1
        p1 = (0.43 * math.cos(a), 0.43 * math.sin(a), z)
        p2 = (-p1[0], -p1[1], z)
        sphere("Base A", p1, (0.095, 0.095, 0.095), CYAN, 20, 10)
        sphere("Base B", p2, (0.095, 0.095, 0.095), CORAL, 20, 10)
        if i % 2 == 0:
            rod("Enlace", p1, p2, 0.025, YELLOW)
        if i:
            rod("Cadena A", prev1, p1, 0.035, CYAN)
            rod("Cadena B", prev2, p2, 0.035, CORAL)
        prev1, prev2 = p1, p2
    setup_camera((4.5, -6.0, 0.2), (0, 0, 0), 4.1, (1000, 1400))
    render("dna")


def make_chromosomes():
    reset()
    for x, mat, name in [(-0.7, CYAN, "Z"), (0.7, CORAL, "W")]:
        sphere("Centrómero", (x, 0, 0), (0.16, 0.16, 0.16), YELLOW)
        capsule("Cromátida", (x - 0.43, 0, -0.95), (x + 0.43, 0, 0.95), 0.17, mat)
        capsule("Cromátida", (x + 0.43, 0, -0.95), (x - 0.43, 0, 0.95), 0.17, mat)
    setup_camera((2.5, -7, 1.2), (0, 0, 0), 3.5, (1200, 1200))
    render("chromosomes")


def make_neuron():
    reset()
    sphere("Soma", (0, 0, 0), (0.28, 0.28, 0.28), CYAN)
    for i in range(9):
        a = i * math.tau / 9
        p1 = (0.65 * math.cos(a), 0.65 * math.sin(a), random.uniform(-0.35, 0.35))
        p2 = (1.25 * math.cos(a + 0.15), 1.25 * math.sin(a + 0.15), random.uniform(-0.7, 0.7))
        curve("Dendrita", [(0, 0, 0), p1, p2], 0.035, CYAN)
        sphere("Terminal", p2, (0.07, 0.07, 0.07), YELLOW, 16, 8)
    rod("Axón", (0, 0, -0.15), (0.2, 0.1, -1.45), 0.045, CORAL)
    for j in range(5):
        z = -0.4 - j * 0.20
        rod("Mielina", (0.07, 0.035, z), (0.10, 0.05, z - 0.13), 0.08, CORAL)
    setup_camera((2, -4, 2.8), (0, 0, -0.2), 3.6, (1200, 1200))
    render("neuron")


if __name__ == "__main__":
    for pose in ["smile", "lupa", "point", "surprise"]:
        make_eduer(pose)
    make_cuckoo()
    make_nest(False)
    make_nest(True)
    make_egg()
    make_dna()
    make_chromosomes()
    make_neuron()
    print(f"Assets en {OUT}")
