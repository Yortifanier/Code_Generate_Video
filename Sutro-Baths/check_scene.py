"""Run inside Blender with the published file open. No scene changes are saved."""

import bpy
from pathlib import Path
import numpy as np
from mathutils import Vector
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import world

s = bpy.context.scene
assert s.frame_end == 4320 and s.render.fps == 24 and len(s.timeline_markers) == 20
assert len(s.camera.animation_data.action.fcurves) == 7
for t in [0, 10, 24, 34, 40, 58, 79, 123, 147, 155, 156, 160, 179]:
    s.frame_set(1 + t * 24)
    e, a, *_ = world.camera(t)
    assert (s.camera.location - Vector(e)).length < 0.0001
    axis = s.camera.rotation_quaternion @ Vector((0, 0, -1))
    assert axis.dot((Vector(a) - Vector(e)).normalized()) > 0.99999
    visible = [
        o
        for o in s.objects
        if o.type == "MESH"
        and not o.hide_render
        and not o.hide_viewport
        and not o.name.startswith("Pacific")
    ]
    expected = world.fixed(t >= world.change)[1].size // 3
    n = sum(len(o.data.polygons) for o in visible)
    assert n == expected, (t, n, expected)
    print("At", t, "s,", n, "triangles, camera OK")
if s.sequence_editor:
    strip = s.sequence_editor.sequences[0]
    assert strip.sound.packed_file
    assert strip.frame_start == 1 and strip.frame_final_duration == 4320
    print("Packed soundtrack passed.")
print("Blender scene passed.")
