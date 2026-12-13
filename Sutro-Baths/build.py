"""Build, animate & export the Blender scene.
Run in this directory with blender -b --factory-startup --python-exit-code 1 -P build.py
"""

from pathlib import Path
import sys

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root))
import bpy
from mathutils import Vector
import numpy as np
import geometry, coast, vaults, gallery, plunge, envelope, ruins, world
from math import tan, radians

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
scene.render.fps = 24
scene.frame_end = 4320
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.world = bpy.data.worlds.new("Sea mist")
scene.world.color = (0.39, 0.48, 0.56)
scene.view_settings.view_transform = "AgX"
bpy.context.preferences.filepaths.save_version = 0
materials = {}


def material(col, kind):
    key = (tuple(col), kind)
    if key in materials:
        return materials[key]
    code = [
        "Enamel",
        "Brass",
        "Bulb",
        "Globe",
        "Recess",
        "Glazing",
        "Brick",
        "Wood",
        "Stone",
        "Ceramic",
        "Water",
    ][kind]
    mat = bpy.data.materials.new(
        code + " · " + "".join(f"{x:02x}" for x in np.rint(col * 255).astype(int))
    )
    color = tuple(np.array(col) ** 2.2) + (1.0,)
    mat.diffuse_color = color
    mat.use_nodes = True
    p = mat.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = color
    p.inputs["Roughness"].default_value = {1: 0.29, 5: 0.16, 10: 0.1}.get(kind, 0.56)
    if kind == 1:
        p.inputs["Metallic"].default_value = 0.68
    if kind in [3, 2]:
        p.inputs["Emission Color"].default_value = color
        p.inputs["Emission Strength"].default_value = 3.2
    if kind == 5:
        p.inputs["Transmission Weight"].default_value = 0.42
        p.inputs["Alpha"].default_value = 0.48
        mat.surface_render_method = "DITHERED"
    if kind == 10:
        p.inputs["Metallic"].default_value = 0.41
        p.inputs["IOR"].default_value = 1.333
    materials[key] = mat
    return mat


def object_mesh(name, module, after):
    g = geometry.Mesh()
    module.build(g)
    v, i = g.arrays()
    del g
    print(name, len(i) // 3, flush=True)
    assert np.isfinite(v).all()
    mesh = bpy.data.meshes.new(name)
    # Duplicate face corners retain hard edges in the real-time draw buffers.
    mesh.from_pydata(v[:, :3].tolist(), [], i.reshape(-1, 3).tolist())
    uv = mesh.uv_layers.new(name="Meters")
    uv.data.foreach_set("uv", v[i, 9:11].copy().ravel())
    swatch, idx = np.unique(v[i[::3]][:, [6, 7, 8, 11]], axis=0, return_inverse=True)
    for q in swatch:
        mesh.materials.append(material(q[:3], int(q[3])))
    mesh.polygons.foreach_set("material_index", idx.astype("i").ravel())
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    for frame, hide in [(1, after), (world.change * 24 + 1, not after)]:
        obj.hide_render = hide
        obj.hide_viewport = hide
        for key in ("hide_render", "hide_viewport"):
            obj.keyframe_insert(data_path=key, frame=frame)
    # Read Blender's finalized mesh, including vertices, flat normals and triangle order.
    mesh.calc_loop_triangles()
    vout = np.empty_like(v)
    xyz = np.empty((len(mesh.vertices), 3), "f")
    mesh.vertices.foreach_get("co", xyz.ravel())
    vout[:, :3] = xyz
    mesh.vertices.foreach_get("normal", xyz.ravel())
    vout[:, 3:6] = xyz
    uvout = np.empty((len(mesh.loops), 2), "f")
    mesh.uv_layers[0].data.foreach_get("uv", uvout.ravel())
    tris = np.empty(len(mesh.loop_triangles) * 3, "i")
    mesh.loop_triangles.foreach_get("vertices", tris)
    ids = np.empty(len(mesh.polygons), "i")
    mesh.polygons.foreach_get("material_index", ids)
    assert np.array_equal(tris, i)
    vout[tris, 9:11] = uvout
    vout[tris, 6:9] = np.repeat(swatch[ids, :3], 3, axis=0)
    vout[tris, 11] = np.repeat(swatch[ids, 3], 3)
    assert np.isfinite(vout).all()
    return vout, tris


buffers = {}
for phase, groups in [
    (
        "hall",
        [
            ("Point Lobos · Cliff House", coast),
            ("Boiler house · lanterns · walls", envelope),
            ("Ironwork · glazed roofs", vaults),
            ("Plunge · slides · rings", plunge),
            ("Stair · terraces · stands", gallery),
        ],
    ),
    ("after", [("Interpretive remains", ruins)]),
]:
    vs = []
    indices = []
    offset = 0
    for name, module in groups:
        v, i = object_mesh(name, module, phase == "after")
        vs.append(v)
        indices.append(i + offset)
        offset += len(v)
    buffers[phase + "V"] = np.vstack(vs)
    buffers[phase + "I"] = np.concatenate(indices)
np.savez(root / "baths.npz", **buffers)
bpy.ops.mesh.primitive_plane_add(size=2000, location=(0, 0, 0))
water = bpy.context.object
water.name = "Pacific · still water level"
water.data.materials.append(material(np.array([0.17, 0.55, 0.57]), 10))
bpy.ops.object.light_add(type="SUN", location=(0, 0, 40))
sun = bpy.context.object
sun.rotation_euler = Vector(world.sun).to_track_quat("Z", "Y").to_euler()
sun.data.energy = 3.5
sun.data.angle = 0.034
sun.data.color = (1, 0.86, 0.69)
bpy.ops.object.camera_add()
camera = scene.camera = bpy.context.object
camera.name = "The glass hall · 24 fps"
camera.rotation_mode = "QUATERNION"
camera.data.sensor_fit = "VERTICAL"
camera.data.sensor_height = 24
camera.data.clip_end = 1500
camera.data.clip_start = 0.35
for i, t in enumerate(world.cuts[:-1]):
    scene.timeline_markers.new("Shot %02d" % (i + 1), frame=int(1 + 24 * t))
last = None
for j in range(4320):
    eye, at, f, focus, _, _, _, k = world.camera(j / 24)
    camera.location = eye
    q = (Vector(at) - Vector(eye)).to_track_quat("-Z", "Y")
    if last is not None and q.dot(last) < 0:
        q.negate()
    last = q
    camera.rotation_quaternion = q
    camera.data.lens = 12 / tan(radians(f) * 0.5)
    for key in ("location", "rotation_quaternion"):
        camera.keyframe_insert(data_path=key, frame=j + 1)
    camera.data.keyframe_insert(data_path="lens", frame=j + 1)
# Carry the score inside the Blender file for timeline playback, even when
# someone downloads the .blend separately. The EGL renderer uses its own WAV.
for wav in [root / "score.wav", root / "media" / "Sutro-Baths.wav"]:
    if wav.exists() and wav.stat().st_size > 1000000:
        editor = scene.sequence_editor_create()
        strip = editor.sequences.new_sound("Sutro · chamber waltz and atmosphere", str(wav), 1, 1)
        scene.render.use_sequencer = False
        bpy.ops.file.pack_all()
        assert strip.sound.packed_file
        print("Packed stereo soundtrack", strip.frame_final_duration, flush=True)
        break
scene.frame_set(24 * 47)
for area in bpy.context.screen.areas:
    if area.type == "VIEW_3D":
        area.spaces.active.region_3d.view_perspective = "CAMERA"
        area.spaces.active.overlay.show_overlays = False
        area.spaces.active.shading.color_type = "MATERIAL"
bpy.ops.wm.save_as_mainfile(filepath=str(root / "Sutro-Baths.blend"), compress=True)
