"""Blender scene builder for 3D kinetic typography. Runs INSIDE Blender:

    blender -b -P tools/blender/text3d.py -- job.json

Do not call it directly: tools/blender3d.py prepares job.json (shapes Arabic text, picks the
font, presets) and encodes the frames. Works with Blender 4.2+ (EEVEE or Cycles).
"""
import json
import math
import sys

import bpy

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
job = json.load(open(argv[0], encoding="utf-8"))

W, H, FPS = job["width"], job["height"], job["fps"]
FRAMES = max(int(round(job["seconds"] * FPS)), 1)
PRESET = job["preset"]


def hex_rgba(h, a=1.0):
    h = h.lstrip("#")
    srgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]
    return (*lin, a)


# ---------- clean scene ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.resolution_x, scene.render.resolution_y = W, H
scene.render.resolution_percentage = job.get("pct", 100)
scene.render.fps = FPS
scene.frame_start, scene.frame_end = 1, FRAMES
scene.render.film_transparent = job["transparent"]
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA" if job["transparent"] else "RGB"
scene.render.filepath = job["out"].rstrip("/") + "/frame_"
scene.view_settings.view_transform = "Standard"

engines = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
want = job["engine"]
if want == "eevee":
    want = next((e for e in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE") if e in engines), "CYCLES")
elif want == "cycles":
    want = "CYCLES"
scene.render.engine = want
if want == "CYCLES":
    scene.cycles.samples = job["samples"]
    scene.cycles.use_denoising = True
    scene.cycles.device = "GPU" if job.get("gpu") else "CPU"
else:
    try:
        scene.eevee.taa_render_samples = job["samples"]
    except AttributeError:
        pass

world = bpy.data.worlds.new("World")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs[0].default_value = hex_rgba(job["background"])
bg.inputs[1].default_value = 0.6


# ---------- materials ----------
def material(name, color, metallic, emission=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = hex_rgba(color)
    p.inputs["Metallic"].default_value = metallic
    p.inputs["Roughness"].default_value = 0.28
    if emission:
        for key in ("Emission Color", "Emission"):
            if key in p.inputs:
                p.inputs[key].default_value = hex_rgba(color)
                break
        p.inputs["Emission Strength"].default_value = emission
    return m


face_mat = material("face", job["color"], job["metallic"], job["glow"])
accent_mat = material("accent", job["accent"], job["metallic"], job["glow"] * 1.5)

# ---------- one curve object per word, built from HarfBuzz-shaped glyph outlines ----------
lines = job["lines"]  # [[{"contours": [...], "width": em, "accent": bool}, ...], ...] in reading order
size = job["size"]
line_h = size * 1.35
objs = []
for li, words in enumerate(lines):
    row = []
    for wi, w in enumerate(words):
        cu = bpy.data.curves.new(f"w{li}_{wi}", "CURVE")
        cu.dimensions = "2D"
        cu.fill_mode = "BOTH"
        cu.extrude = job["extrude"] * size
        cu.bevel_depth = job["bevel"] * size
        cu.bevel_resolution = 3
        cu.resolution_u = 8
        pts = [p for c in w["contours"] for p in c]
        cx = (min(p[0] for p in pts) + max(p[0] for p in pts)) / 2 if pts else 0
        cy = 0.3  # optical centre of the em box (baseline at 0)
        for contour in w["contours"]:
            sp = cu.splines.new("BEZIER")
            sp.bezier_points.add(len(contour) - 1)
            sp.use_cyclic_u = True
            for bp, (x, y, hlx, hly, hrx, hry) in zip(sp.bezier_points, contour):
                bp.co = ((x - cx) * size, (y - cy) * size, 0)
                bp.handle_left_type = bp.handle_right_type = "FREE"
                bp.handle_left = ((hlx - cx) * size, (hly - cy) * size, 0)
                bp.handle_right = ((hrx - cx) * size, (hry - cy) * size, 0)
        ob = bpy.data.objects.new(f"w{li}_{wi}", cu)
        scene.collection.objects.link(ob)
        ob.rotation_euler = (math.radians(90), 0, 0)  # stand up, facing -Y (the camera)
        ob.data.materials.append(accent_mat if w["accent"] else face_mat)
        ob["width"] = w["width"] * size
        row.append(ob)
    objs.append(row)

bpy.context.view_layer.update()
gap = size * 0.3
for li, row in enumerate(objs):
    widths = [ob["width"] for ob in row]
    total = sum(widths) + gap * (len(row) - 1)
    # reading order → screen position: RTL puts the first word on the right
    x = total / 2 if job["rtl"] else -total / 2
    z = (len(objs) - 1) / 2 * line_h - li * line_h
    for ob, w in zip(row, widths):
        ob.location = (x - w / 2 if job["rtl"] else x + w / 2, 0, z)
        x = x - w - gap if job["rtl"] else x + w + gap

# ---------- camera + lights ----------
flat = [ob for row in objs for ob in row]
bpy.context.view_layer.update()
span_x = max((abs(o.location.x) + o["width"] / 2 for o in flat), default=1) * 2
span_z = len(objs) * line_h
cam_data = bpy.data.cameras.new("cam")
cam_data.lens = 50
cam = bpy.data.objects.new("cam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
cam_data.sensor_fit = "HORIZONTAL"
aspect = W / H
fov_h = 2 * math.atan(cam_data.sensor_width / 2 / cam_data.lens)
margin = job["margin"]
need_w = max(span_x * margin, span_z * margin * aspect)  # visible width that fits the text both ways
dist = max(need_w / 2 / math.tan(fov_h / 2), size * 3)
# 3/4 view from slightly right and below so the extrusion reads as 3D; always aimed at the centre
aim = bpy.data.objects.new("aim", None)
scene.collection.objects.link(aim)
tc = cam.constraints.new("TRACK_TO")
tc.target = aim
tc.track_axis, tc.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
ANG = job["angle"]
def cam_pos(k):
    return (dist * k * math.sin(math.radians(ANG)), -dist * k * math.cos(math.radians(ANG)), -dist * k * 0.08)
cam.location = cam_pos(1.0)


def area(name, loc, energy, color="#ffffff", size_=None):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy = energy * dist * dist
    ld.size = size_ or dist * 0.6
    ld.color = hex_rgba(color)[:3]
    lo = bpy.data.objects.new(name, ld)
    scene.collection.objects.link(lo)
    lo.location = loc
    c = lo.constraints.new("TRACK_TO")
    tgt = bpy.data.objects.new(name + "_t", None)
    scene.collection.objects.link(tgt)
    c.target = tgt
    return lo


area("key", (-dist * 0.6, -dist * 0.8, dist * 0.6), 60)
area("fill", (dist * 0.8, -dist * 0.6, dist * 0.1), 18, job["accent"])
area("rim", (0, dist * 0.6, dist * 0.5), 45)


# ---------- animation ----------
def key(ob, path, frame, value, interp="BEZIER", easing="EASE_OUT"):
    setattr(ob, path, value)
    ob.keyframe_insert(data_path=path, frame=frame)
    fc = ob.animation_data.action
    # set interpolation of the keyframes just inserted (Blender 4.x / 5.x action APIs)
    curves = []
    try:
        curves = list(fc.fcurves)
    except AttributeError:
        for layer in getattr(fc, "layers", []):
            for strip in layer.strips:
                for bag in strip.channelbags:
                    curves += list(bag.fcurves)
    for c in curves:
        if c.data_path == path:
            for kp in c.keyframe_points:
                if int(round(kp.co.x)) == frame:
                    kp.interpolation = interp
                    kp.easing = easing


s = lambda t: max(int(round(1 + t * FPS)), 1)  # seconds → frame
stagger = job["stagger"]
intro = job["intro"]
for i, ob in enumerate(flat):
    t0 = 0.1 + i * stagger
    base_loc = tuple(ob.location)
    if PRESET == "pop":
        key(ob, "scale", s(t0), (0.001, 0.001, 0.001))
        key(ob, "scale", s(t0 + intro), (1, 1, 1), "BACK")
        key(ob, "rotation_euler", s(t0), (math.radians(20), 0, math.radians(-25)))
        key(ob, "rotation_euler", s(t0 + intro), (math.radians(90), 0, 0), "BACK")
    elif PRESET == "flip":
        key(ob, "rotation_euler", s(t0), (math.radians(-90), 0, 0))
        key(ob, "rotation_euler", s(t0 + intro), (math.radians(90), 0, 0), "BACK")
        key(ob, "scale", s(t0), (1, 1, 1))
    elif PRESET == "slam":
        key(ob, "location", s(t0), (base_loc[0], -dist * 0.7, base_loc[2]))
        key(ob, "location", s(t0 + intro * 0.6), base_loc, "EXPO", "EASE_IN")
        key(ob, "scale", s(t0 + intro * 0.6), (1.18, 1.18, 0.85))
        key(ob, "scale", s(t0 + intro), (1, 1, 1), "ELASTIC")
    elif PRESET == "rise":
        key(ob, "location", s(t0), (base_loc[0], base_loc[1], base_loc[2] - size * 1.4))
        key(ob, "location", s(t0 + intro), base_loc, "EXPO")
        key(ob, "rotation_euler", s(t0), (math.radians(0), 0, 0))
        key(ob, "rotation_euler", s(t0 + intro), (math.radians(90), 0, 0), "EXPO")
    # "orbit": words are static, the camera moves

# camera move over the whole clip
end = FRAMES
if PRESET == "orbit":
    pivot = bpy.data.objects.new("pivot", None)
    scene.collection.objects.link(pivot)
    cam.parent = pivot
    key(pivot, "rotation_euler", 1, (0, 0, math.radians(-28)), "SINE", "EASE_IN_OUT")
    key(pivot, "rotation_euler", end, (0, 0, math.radians(28)), "SINE", "EASE_IN_OUT")
else:
    key(cam, "location", 1, cam_pos(1.08), "SINE", "EASE_IN_OUT")
    key(cam, "location", end, cam_pos(0.97), "SINE", "EASE_IN_OUT")
if job["dof"]:
    cam_data.dof.use_dof = True
    cam_data.dof.focus_distance = dist
    cam_data.dof.aperture_fstop = 2.8

if job.get("blend"):
    bpy.ops.wm.save_as_mainfile(filepath=job["blend"])
if job.get("still") is not None:
    scene.frame_set(s(job["still"]))
    scene.render.filepath = job["out"].rstrip("/") + "/still.png"
    bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
print("TEXT3D_DONE", FRAMES)
