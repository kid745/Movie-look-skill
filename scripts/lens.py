"""Render one continuous shot from the finished scene."""

import runpy, json
import cv2
import numpy as np


def size(ratio, width):
    a, b = map(int, ratio.split(":"))
    k = max(2, round(width / min(a, b) / 2) * 2)
    return a * k, b * k


class Camera:
    def __init__(self, job, cache, cfg, width):
        self.cfg = cfg
        spec = cfg["brief"]
        self.total = round(30 * spec["seconds"])
        self.w, self.h = size(spec["ratio"], width)
        self.cache = cache
        self.live = cfg["hands"] or cfg.get("animated", False)
        if self.live:
            return
        self.motion = runpy.run_path(str(job / "motion.py"))
        img = cv2.imread(str(cache / "scene.png"))
        if img is None:
            raise ValueError("Missing scene.png")
        self.plate = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        matrix = json.loads((cache / "scene.json").read_text())["matrix"]
        self.matrix = np.asarray(matrix)

    def render(self, n):
        w, h = self.w, self.h
        if self.live:
            plate = cv2.imread(str(self.cache / f"frame-{n:06}.png"))
            if plate is None:
                raise ValueError(f"Missing live frame {n}")
            return cv2.resize(
                cv2.cvtColor(plate, cv2.COLOR_BGR2RGB),
                (w, h),
                interpolation=cv2.INTER_CUBIC,
            )
        zoom, dx, dy = self.motion["lens"](n / (self.total - 1))
        if zoom + 1e-6 < 1 + 2 * max(abs(dx), abs(dy)):
            raise ValueError("Ống kính vượt biên vùng dựng")
        plate = self.plate
        ph, pw = plate.shape[:2]
        offsets = np.array([w * (0.5 + dx), h * (0.5 + dy)])
        scales = np.array([w * zoom, h * zoom])
        xf = np.column_stack((np.diag(scales / [pw, ph]), offsets - scales * 0.5))
        frame = cv2.warpAffine(
            plate, xf, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE
        )

        def project(xyz):
            p = np.asarray(xyz) @ self.matrix[:, :3].T + self.matrix[:, 3]
            if (p[:, 3] <= 0).any():
                raise ValueError("Geometry behind camera")
            return p[:, :2] / p[:, 3, None] * [0.5, -0.5] * scales + offsets - 0.5

        self.motion["draw"](frame, project, n / 30, self.total / 30, self.cfg)
        return frame
