"""Evaluate moving hand meshes against the actual contact surfaces in Blender."""

import bpy, csv, json, sys, runpy
from pathlib import Path
from mathutils.bvhtree import BVHTree

job, out = map(Path, sys.argv[sys.argv.index("--") + 1 :])
sys.path[:0] = [str(Path(__file__).parent), str(job)]
bpy.ops.wm.read_factory_settings(use_empty=True)
cfg = json.loads((job / "scene.json").read_text())
scene = bpy.context.scene
mod = runpy.run_path(str(job / "build.py"))
mod["build"](cfg)
pairs = cfg["contacts"]
if not pairs:
    raise ValueError("Thiếu cặp kiểm tay")
for o in scene.objects:
    for m in o.modifiers:
        m.show_viewport = m.show_render
        if m.type == "SUBSURF":
            m.levels = m.render_levels


def surface(name, graph):
    obj = scene.objects[name].evaluated_get(graph)
    mesh = obj.to_mesh()
    try:
        points = [obj.matrix_world @ v.co for v in mesh.vertices]
        faces = [list(p.vertices) for p in mesh.polygons]
        if not faces:
            raise ValueError(name + " không có mặt")
        return points, BVHTree.FromPolygons(points, faces)
    finally:
        obj.to_mesh_clear()


errors = 0
total = round(30 * cfg["brief"]["seconds"])
with (out / "hands.csv").open("w") as log:
    writer = csv.writer(log)
    writer.writerow(
        ["frame", "hand", "targets", "overlaps", "min_mm", "expected", "ok"]
    )
    for n in range(total):
        scene.frame_set(n)
        if "pose" in mod:
            mod["pose"](n, cfg)
        bpy.context.view_layer.update()
        graph = bpy.context.evaluated_depsgraph_get()
        for pair in pairs:
            hand, tree = surface(pair["hand"], graph)
            overlaps = 0
            gap = float("inf")
            if not pair["targets"]:
                raise ValueError("Thiếu lưới đích")
            for target in pair["targets"]:
                _, other = surface(target, graph)
                overlaps += len(tree.overlap(other))
                gap = min(gap, min(other.find_nearest(p)[3] for p in hand))
            mm = gap * 1000 * scene.unit_settings.scale_length
            contact = any(start <= n < end for start, end in pair["touch"])
            valid = overlaps == 0 and (not contact or mm <= pair["tolerance_mm"])
            writer.writerow(
                [
                    n,
                    pair["hand"],
                    "+".join(pair["targets"]),
                    overlaps,
                    round(mm, 5),
                    contact,
                    valid,
                ]
            )
            errors += int(not valid)
print("Contact failures", errors, "/", total * len(pairs))
if errors:
    raise ValueError("Sửa giao mặt hoặc khe hở trước khi render")
