"""Pocket watch example. Camera looks down on the XY workbench, Z is up."""

from studio import (
    b,
    sc,
    mat,
    mesh,
    obj,
    V,
    light,
    cam,
    box,
    ring,
    cyl,
    turn,
    pbr,
    haze,
    ball,
    path,
    bevel,
    pi,
    tau,
    sin,
    cos,
    exp,
)
import random


def build(cfg):
    random.seed(16)
    origin = (0, 0, 0.34)
    eye = (2.55, -6.4, 9.3)
    cam(eye, origin, 55, (V(eye) - V((0, 0, 0.42))).length, 0.24)
    sc.world = b.data.worlds.new("Sky")
    sc.world.color = (0.009, 0.019, 0.038)
    light((-4, 2.8, 4.7), 740, (1, 0.64, 0.34), 1.12, origin)
    light((4, -1, 3), 165, (0.25, 0.58, 1), 3.2, origin)
    light((-1, -4, 4), 46, (1, 0.8, 0.55), 2, origin)
    strip = light((-1.4, 4, 4.6), 230, (1, 0.8, 0.52), 3, origin)
    strip.data.shape = "RECTANGLE"
    strip.data.size_y = 0.48
    box((0, 0, 2.5), (14, 14, 6), haze(0.013, 0.36))
    sc.view_settings.look = "AgX - Punchy"
    light((2.6, 3.8, 2.4), 165, (0.32, 0.66, 1), 0.65, origin)
    oak = pbr("medieval_wood", (0.23, 0.122, 0.081), (0.15, 0.19, 0.18), 0.91, 0.85)
    bronze = pbr("rusty_metal_02", (2.6, 1.65, 0.74), 0.72, 0.54, 0.34, 0.79)
    gold = mat("gilt", (0.9, 0.49, 0.14), 0.225, 0.88)
    steel = mat("steel", (0.32, 0.4, 0.45), 0.18, 0.87)
    black = mat("enamel", cfg["dial"], 0.24, 0.36)
    ruby = mat("ruby", (0.44, 0.011, 0.008), 0.16, 0.36)
    ivory = mat("ivory", (0.91, 0.73, 0.4), 0.32, 0.47)
    lume = mat("lume", cfg["lume"], 0.24, 0, 9)
    for x, y in [(-3.53, 1.05), (-0.36, 1.78)]:
        flag = box((x, y, 2.6), (1.86, 8, 0.042), black, 0, -0.53)
        flag.visible_camera = False
        flag.visible_glossy = False
    box((0, 0, -0.12), (18, 18, 0.24), oak)

    def lathe(r, inner, z, h, material):
        e = min(0.012, h * 0.25, (r - inner) * 0.22)
        profile = [
            (inner, z),
            (r - e, z),
            (r, z + e),
            (r, z + h - e),
            (r - e, z + h),
            (inner + e, z + h),
            (inner, z + h - e),
            (inner, z),
        ]
        turn((0, 0, 0), profile, material, 192)

    def polar(a, r, z):
        return (r * sin(a), r * cos(a), z)

    def peg(x, y, z, r):
        cyl((x, y, z), r, 0.025, steel)
        box(
            (x, y, z + 0.0125), (r * 1.5, 0.008, 0.002), black, 0, random.uniform(0, pi)
        )

    lathe(1.55, 0, 0, 0.25, bronze)
    lathe(1.54, 1.385, 0.24, 0.215, bronze)
    lathe(1.39, 0.92, 0.245, 0.145, black)
    lathe(0.93, 0, 0.245, 0.02, black)
    for r, z, t, m in [
        (1.53, 0.39, 0.032, gold),
        (1.48, 0.443, 0.036, gold),
        (1.399, 0.446, 0.017, ivory),
        (1.36, 0.395, 0.012, gold),
        (0.943, 0.389, 0.015, gold),
        (0.917, 0.382, 0.009, steel),
        (1.55, 0.14, 0.025, gold),
    ]:
        ring((0, 0, z), r, t, m, 180)
    ring((0, 2.14, 0.21), 0.353, 0.056, bronze, 96)
    ring((0, 2.14, 0.21), 0.31, 0.012, gold, 96)
    for y, r, h, m in [
        (1.7, 0.112, 0.44, bronze),
        (1.82, 0.183, 0.15, gold),
        (1.7, 0.139, 0.055, gold),
        (1.6, 0.158, 0.05, gold),
    ]:
        cyl((0, y, 0.21), r, h, m, 64, 0.02).rotation_euler.x = pi / 2

    def gear(x, y, z, r, n, m):
        vs = []
        fs = []
        for h in [0, 0.043]:
            for j in range(n * 4):
                a = tau * j / (4 * n)
                for R in (r * 0.68, r * (1 if j % 4 in (1, 2) else 0.876)):
                    vs.append((R * cos(a), R * sin(a), h))
        k = 8 * n
        for i in range(0, k, 2):
            j = (i + 2) % k
            fs.extend(
                [
                    (i, j, j + 1, i + 1),
                    (i + k, i + 1 + k, j + 1 + k, j + k),
                    (i + 1, j + 1, j + 1 + k, i + 1 + k),
                    (j, i, i + k, j + k),
                ]
            )
        bevel(mesh("gear", vs, fs, m, (x, y, z)), 0.004)
        for j in range(3):
            box((x, y, z + 0.019), (1.44 * r, 0.122 * r, 0.033), m, 0.005, j * pi / 3)
        cyl((x, y, z + 0.025), r * 0.28, 0.052, m)
        peg(x, y, z + 0.064, r * 0.165)

    for x, y, r, n, m in [
        (-0.39, 0.22, 0.39, 32, gold),
        (0.377, 0.32, 0.38, 29, bronze),
        (0.05, -0.39, 0.35, 27, gold),
        (-0.57, -0.37, 0.181, 16, steel),
        (0.6, -0.23, 0.164, 15, gold),
    ]:
        gear(x, y, 0.274, r, n, m)
        ring((x, y, 0.332), r * 0.28, 0.008, ivory)
        ball((x, y, 0.36), (0.029, 0.029, 0.015), ruby, 16)
    for x, y, r in [
        (-1.79, 1.78, 0.56),
        (1.36, 2.4, 0.61),
        (-1.18, -2.28, 0.53),
        (-1.6, -1.53, 0.31),
        (1.84, -3.19, 0.88),
    ]:
        gear(x, y, 0, r, round(r * 53), bronze)
    for a, r, z in [(-pi / 3, 0.87, 0.434), (pi / 3, 1.17, 0.47)]:
        for dx, m, h in [(0.067, gold, 0), (0.024, black, 0.016)]:
            verts = [
                (x * cos(a) + y * sin(a), y * cos(a) - x * sin(a), z + h)
                for x, y in [
                    (0, -0.22),
                    (-dx, 0.05),
                    (-dx * 0.46, r * 0.6),
                    (-dx * 0.92, r * 0.71),
                    (0, r),
                    (dx * 0.92, r * 0.71),
                    (dx * 0.46, r * 0.6),
                    (dx, 0.05),
                ]
            ]
            o = mesh("lancet", verts, [tuple(reversed(range(8)))], m)
            o.modifiers.new("blade", "SOLIDIFY").thickness = 0.014
            bevel(o, 0.005)
    cyl((0, 0, 0.423), 0.094, 0.19, bronze)
    font = b.data.fonts.load("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf")
    for j, t in enumerate("XII I II III IV V VI VII VIII IX X XI".split()):
        a = j * tau / 12
        d = b.data.curves.new("index", "FONT")
        d.body = t
        d.font = font
        d.align_x = d.align_y = "CENTER"
        d.size = 0.282
        d.extrude = 0.006
        d.bevel_depth = 0.002
        d.materials.append(ivory)
        o = obj(t, d, polar(a, 1.117, 0.402))
        o.rotation_euler.z = -a
        o.scale.x = 0.88
        box(polar(a, 1.288, 0.4), (0.056, 0.111, 0.025), gold, 0.006, -a)
        box(polar(a, 1.288, 0.417), (0.034, 0.085, 0.013), lume, 0.005, -a)
        ball(polar(a, 0.977, 0.4), (0.019, 0.019, 0.012), lume, 16)
    for j in range(60):
        a = j * tau / 60
        if j % 5:
            box(polar(a, 1.306, 0.398), (0.012, 0.057, 0.013), gold, 0.002, -a)
        if j % 5 == 2:
            peg(*polar(a + 0.045, 1.444, 0.462), 0.025)
    for j in range(216):
        a = j * tau / 216
        box(polar(a, 1.547, 0.277), (0.018, 0.03, 0.164), bronze, 0.006, -a)
        ball(polar(a, 1.406, 0.464), (0.015, 0.015, 0.013), gold, 10)
    for j in range(24):
        a = j * tau / 24
        cyl(
            (0.18 * sin(a), 1.82, 0.21 + 0.18 * cos(a)), 0.014, 0.135, bronze, 12
        ).rotation_euler.x = pi / 2
    for j in range(58):
        a = j * tau / 58
        x = -1.58 + 1.58 * cos(a)
        y = 2.48 + 1.53 * sin(a)
        tilt = 0.12 if j % 2 else 1.22
        pts = []
        for k in range(32):
            u, v = (0.127 * cos(k * tau / 32), 0.068 * sin(k * tau / 32))
            pts.append(
                (
                    x - u * sin(a) + v * cos(a) * cos(tilt),
                    y + u * cos(a) + v * sin(a) * cos(tilt),
                    0.092 + 0.11 * exp(-min(j, 58 - j) * 0.27) + v * sin(tilt),
                )
            )
        path(pts, 0.021, gold, True)
    for sign in (-1, 1):
        path(
            [
                (
                    0.1 + u * 0.97,
                    -1.85 - u * 0.1 + sign * (0.14 - 0.14 * u / 2.6),
                    0.045,
                    0.15 + min(1, u * 2.3),
                )
                for u in [0, 0.16, 0.42, 1.1, 2.6]
            ],
            0.038,
            steel,
        )
    for x, y in [
        (-0.33, -1.74),
        (-0.1, -1.89),
        (-0.24, -2.08),
        (0.32, 3.12),
        (0.67, 3.3),
        (1.07, 3.63),
    ]:
        cyl((x, y, 0.038), 0.067, 0.076, bronze, 32, 0.007)
        peg(x, y, 0.085, 0.063)
    for i in range(48):
        x = random.uniform(-4, 2.5)
        y = random.uniform(3.65, 5.5)
        ball((x, y, 0.024), (0.025,) * 3, gold, 12)
