"""Cycles primitives adapted from the local chua-v2/scene.py library."""

import bpy as b, os, glob
from math import *
from mathutils import Vector as V

sc = b.context.scene
T = tau
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def obj(name, data, p=(0, 0, 0)):
    o = b.data.objects.new(name, data)
    sc.collection.objects.link(o)
    o.location = p
    return o


def cam(p, q, l, f, ap=3):
    o = obj("Ống kính", b.data.cameras.new("film"), p)
    sc.camera = o
    o.rotation_euler = (V(q) - V(p)).to_track_quat("-Z", "Y").to_euler()
    o.data.lens = l
    d = o.data.dof
    d.use_dof = True
    d.focus_distance = f
    d.aperture_fstop = ap
    d.aperture_blades = 9


def light(p, w, col, r=0.1, q=None, sun=False):
    d = b.data.lights.new("light", "SUN" if sun else "AREA" if q else "POINT")
    o = obj("light", d, p)
    d.energy = w
    d.color = col
    if q:
        o.rotation_euler = (V(q) - V(p)).to_track_quat("-Z", "Y").to_euler()
        if sun:
            d.angle = r
        else:
            d.shape = "DISK"
            d.size = r
    else:
        d.shadow_soft_size = r
    return o


warm = (1, 0.43, 0.13)
honey = (1, 0.64, 0.33)
cool = (0.42, 0.65, 1)


def node(m, n):
    return m.node_tree.nodes.new("ShaderNode" + n)


def link(m, a, c):
    m.node_tree.links.new(a, c)


def wire(m, n, i, v):
    if isinstance(v, b.types.NodeSocket):
        link(m, v, n.inputs[i])
    else:
        n.inputs[i].default_value = v


def blend(m, a, c, t=1, mode="MULTIPLY"):
    n = node(m, "MixRGB")
    n.blend_type = mode
    wire(m, n, 0, t)
    wire(m, n, 1, a)
    wire(m, n, 2, c)
    return n.outputs[0]


def mat(name, col, rough=0.55, metal=0, em=0):
    m = b.data.materials.new(name)
    m.use_nodes = True
    s = m.node_tree.nodes.get("Principled BSDF")
    s.inputs["Base Color"].default_value = (*col, 1)
    s.inputs["Roughness"].default_value = rough
    s.inputs["Metallic"].default_value = metal
    if em:
        s.inputs["Emission Color"].default_value = (*col, 1)
        s.inputs["Emission Strength"].default_value = em
        m.cycles.emission_sampling = "NONE"
    return m


def pbr(k, c, scale=1, rough=1, bump=0.4, metal=0):
    m = mat(k, c, metal=metal)
    s = m.node_tree.nodes["Principled BSDF"]
    co = node(m, "NewGeometry").outputs["Position"]
    v = node(m, "VectorMath")
    v.operation = "MULTIPLY"
    wire(m, v, 0, co)
    wire(m, v, 1, (scale,) * 3 if type(scale) != tuple else scale)

    def tex(t):
        n = node(m, "TexImage")
        n.image = b.data.images.load(
            os.path.abspath(glob.glob(ROOT + "/assets/" + k + "_" + t + "_*jpg")[0]),
            check_existing=True,
        )
        if t != "diff":
            n.image.colorspace_settings.name = "Non-Color"
        n.projection = "BOX"
        n.projection_blend = 0.18
        wire(m, n, 0, v.outputs[0])
        return n.outputs[0]

    base = blend(m, tex("diff"), (*c, 1))
    wire(m, s, "Base Color", base)
    mult = node(m, "Math")
    mult.operation = "MULTIPLY"
    wire(m, mult, 0, tex("rough"))
    wire(m, mult, 1, rough)
    roughness = mult.outputs[0]
    wire(m, s, "Roughness", roughness)
    t = node(m, "Bump")
    wire(m, t, 0, bump)
    wire(m, t, 1, 0.012)
    wire(m, t, "Height", base)
    wire(m, s, "Normal", t.outputs[0])
    return m


def haze(d, g=0.35):
    m = mat("Hơi nước", (0, 0, 0))
    m.node_tree.nodes.remove(m.node_tree.nodes["Principled BSDF"])
    n = node(m, "VolumeScatter")
    wire(m, n, 0, (0.79, 0.87, 1, 1))
    wire(m, n, 1, d)
    wire(m, n, 2, g)
    wire(m, m.node_tree.nodes["Material Output"], "Volume", n.outputs[0])
    return m


def mesh(name, vs, fs, m, p=(0, 0, 0), sm=False):
    d = b.data.meshes.new(name)
    d.from_pydata(vs, [], fs)
    d.materials.append(m)
    if sm:
        d.polygons.foreach_set("use_smooth", [True] * len(fs))
    return obj(name, d, p)


def bevel(o, r):
    if r:
        mod = o.modifiers.new("rounded", "BEVEL")
        mod.width = r
        mod.segments = 3
        mod.harden_normals = True
    return o


boxes = {}


def box(p, sz, m, r=0, ang=0):
    key = (tuple(sz), m)
    if key not in boxes:
        x, y, z = [a / 2 for a in sz]
        o = mesh(
            "block",
            [(i * x, j * y, k * z) for k in (-1, 1) for j in (-1, 1) for i in (-1, 1)],
            [
                (0, 2, 3, 1),
                (4, 5, 7, 6),
                (0, 1, 5, 4),
                (2, 6, 7, 3),
                (0, 4, 6, 2),
                (1, 3, 7, 5),
            ],
            m,
            p,
        )
        boxes[key] = o.data
    else:
        o = obj("block", boxes[key], p)
    o.rotation_euler.z = ang
    return bevel(o, r)


def grid(name, vs, n, m, p=(0, 0, 0), wrap=True, rev=False):
    fs = []
    for j in range(len(vs) // n - 1):
        for i in range(n - int(not wrap)):
            a = j * n + i
            h = j * n + (i + 1) % n
            f = (a, h, h + n, a + n)
            fs.append(f[::-1] if rev else f)
    return mesh(name, vs, fs, m, p, True)


def turn(p, profile, m, n=48, name="đúc"):
    return grid(
        name,
        [
            (r * cos(i * T / n), r * sin(i * T / n), z)
            for r, z in profile
            for i in range(n)
        ],
        n,
        m,
        p,
    )


def cyl(p, r, h, m, n=36, e=0.003):
    e = min(e, h * 0.24, r * 0.21)
    l = h / 2
    return turn(
        p, [(0, -l), (r - e, -l), (r, -l + e), (r, l - e), (r - e, l), (0, l)], m, n
    )


def ball(p, sz, m, n=24):
    x, y, z = sz
    return grid(
        "hạt",
        [
            (
                x * cos(j * pi / n) * cos(i * T / n),
                y * cos(j * pi / n) * sin(i * T / n),
                z * sin(j * pi / n),
            )
            for j in range(-n // 2, n // 2 + 1)
            for i in range(n)
        ],
        n,
        m,
        p,
    )


def path(pts, r, m, closed=False, res=2):
    c = b.data.curves.new("nét", "CURVE")
    c.dimensions = "3D"
    c.bevel_depth = r
    c.bevel_resolution = res
    c.materials.append(m)
    s = c.splines.new("POLY")
    s.points.add(len(pts) - 1)
    for a, v in zip(s.points, pts):
        a.co = (*v[:3], 1)
        a.radius = v[3] if len(v) > 3 else 1
    s.use_cyclic_u = closed
    return obj("nét", c)


def ring(p, r, h, m, n=48):
    return path(
        [
            (p[0] + r * cos(i * T / n), p[1] + r * sin(i * T / n), p[2])
            for i in range(n)
        ],
        h,
        m,
        True,
    )
