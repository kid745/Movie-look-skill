"""Run from the local Blender binary. Render only the finished scene."""

import bpy, sys, json, runpy, os
from pathlib import Path

job, out, width, samples, *span = sys.argv[sys.argv.index("--") + 1 :]
job, out = Path(job), Path(out)
sys.path[:0] = [str(Path(__file__).parent), str(job)]
bpy.ops.wm.read_factory_settings(use_empty=True)
from studio import sc

cfg = json.loads((job / "scene.json").read_text())
sc.render.engine = "CYCLES"
cy = sc.cycles
cy.samples = int(samples)
cy.use_denoising = True
cy.max_bounces = 4
cy.diffuse_bounces = 2
cy.glossy_bounces = 3
cy.volume_bounces = 0
cy.sample_clamp_indirect = 6
cy.adaptive_threshold = 0.055
cy.adaptive_min_samples = min(cy.samples, 4)
ratio = cfg["brief"]["ratio"]
a, b = map(int, ratio.split(":"))
sc.render.resolution_x = round(int(width) * a / min(a, b))
sc.render.resolution_y = round(int(width) * b / min(a, b))
sc.render.resolution_percentage = 100
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
sc.render.image_settings.color_mode = "RGB"
sc.render.image_settings.color_depth = "16"
module = runpy.run_path(str(job / "build.py"))
module["build"](cfg)
bpy.context.view_layer.update()
cam = sc.camera
assert cam and cam.data.type == "PERSP" and not sc.use_nodes
proj = (
    cam.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(), x=a, y=b)
    @ cam.matrix_world.inverted()
)
data = dict(
    matrix=[list(row) for row in proj],
    objects=len(sc.objects),
    width=int(width),
    spp=int(samples),
)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(out / "scene.blend"), relative_remap=False)
if span:
    start, end = map(int, span)
    sc.render.fps = 30
    sc.render.use_persistent_data = True
    for n in range(start, end):
        sc.frame_set(n)
        if "pose" in module:
            module["pose"](n, cfg)
        bpy.context.view_layer.update()
        sc.render.filepath = str(out / f"frame-{n:06}.part.png")
        bpy.ops.render.render(write_still=True)
        os.replace(sc.render.filepath, out / f"frame-{n:06}.png")
    import shutil

    shutil.copyfile(out / f"frame-{end - 1:06}.png", out / "scene.part.png")
    sc.render.filepath = str(out / "scene.part.png")
else:
    sc.render.filepath = str(out / "scene.part.png")
    bpy.ops.render.render(write_still=True)
(out / "scene.json").write_text(json.dumps(data, indent=2))
os.replace(sc.render.filepath, out / "scene.png")
