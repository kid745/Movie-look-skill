"""Analytic moving geometry in the same camera as the baked, static watch."""

import cv2
import numpy as np
from math import sin, cos, pi, tau

rng = np.random.default_rng(21)
dust = rng.uniform([-3, -5, 0.62], [3, 5, 3.7], (660, 3))
phase = rng.uniform(0, tau, len(dust))
radii = rng.uniform(0.55, 2.2, len(dust))


def lens(u):
    q = 1 - (1 - u) ** 1.55
    return (1.015 + 0.158 * q, -0.022 * sin(pi * u) ** 2, 0.021 * sin(pi * u) ** 2)


def draw(image, project, t, duration, cfg):
    scale = min(image.shape[:2]) / 1080
    a = tau * (t - duration + 1) / 60

    def blade(points, z, ink, dx=0, dy=0):
        points = [
            (dx + x * cos(a) + y * sin(a), dy + y * cos(a) - x * sin(a), z)
            for x, y in points
        ]
        pts = np.rint(project(points) * 16).astype("int32")
        cv2.fillPoly(image, [pts], ink, cv2.LINE_AA, shift=4)

    def circle(y, r, z, ink):
        blade(
            [(r * cos(i * tau / 40), y + r * sin(i * tau / 40)) for i in range(40)],
            z,
            ink,
        )

    body = [(-0.014, -0.39), (-0.012, 1.16), (0, 1.304), (0.012, 1.16), (0.014, -0.39)]
    tint = tuple(cfg["needle"])
    edge = (79, 21, 7)
    hi = (255, 150, 73)
    shadow = np.zeros(image.shape[:2], np.uint8)
    outline = [
        (0.055 + x * cos(a) + y * sin(a), -0.04 + y * cos(a) - x * sin(a), 0.39)
        for x, y in body
    ]
    cv2.fillPoly(shadow, [np.rint(project(outline)).astype("int32")], 85, cv2.LINE_AA)
    x, y, w, h = cv2.boundingRect(shadow)
    sl = np.s_[max(0, y - 10) : y + h + 10, max(0, x - 10) : x + w + 10]
    alpha = cv2.GaussianBlur(shadow[sl], (0, 0), max(0.7, scale * 2.3))
    image[sl] = cv2.multiply(
        image[sl], cv2.cvtColor(255 - alpha, cv2.COLOR_GRAY2RGB), scale=1 / 255
    )
    blade([(x * 1.32, y) for x, y in body], 0.521, edge)
    blade(body, 0.526, tint)
    blade([(-0.012, -0.31), (-0.011, 1.12), (-0.006, 1.08), (-0.004, -0.31)], 0.528, hi)
    for r, c in [(0.058, edge), (0.052, tint), (0.031, edge), (0.025, hi)]:
        circle(-0.285, r, 0.53, c)
    for j, (r, c) in enumerate(
        [(0.078, edge), (0.069, hi), (0.054, edge), (0.045, tint), (0.026, hi)]
    ):
        circle(0, r, 0.533 + j * 0.003, c)
    xyz = dust.copy()
    xyz[:, 0] += 0.07 * np.sin(phase + t * 1.4) + 0.042 * (t - duration)
    xyz[:, 1] += 0.11 * np.cos(phase + 0.88 * t)
    xyz[:, 2] += 0.07 * np.cos(phase + t)
    uv = project(xyz)
    h, w = image.shape[:2]
    for i in np.flatnonzero(
        (uv[:, 0] > -25) & (uv[:, 0] < w + 25) & (uv[:, 1] > -25) & (uv[:, 1] < h + 25)
    ):
        x, y = uv[i]
        radius = scale * (radii[i] + 0.48 * xyz[i, 2] ** 2)
        m = max(2, int(2 * radius + 1))
        x0, y0 = (max(0, int(x) - m), max(0, int(y) - m))
        x1, y1 = (min(w, int(x) + m + 1), min(h, int(y) + m + 1))
        if x1 <= x0 or y1 <= y0:
            continue
        d2 = (
            (np.arange(x0, x1) - x) ** 2 + (np.arange(y0, y1)[:, None] - y) ** 2
        ) / radius**2
        energy = (0.54 + 0.36 * sin(phase[i] + 1.8 * t)) * min(1, 2.25 * scale / radius)
        emission = energy * (np.exp(-1.6 * d2) + 0.12 * np.exp(-0.36 * d2))
        tile = image[y0:y1, x0:x1]
        tile[:] = np.minimum(255, tile + emission[:, :, None] * [254, 193, 103])
