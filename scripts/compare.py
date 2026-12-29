"""Create an external visual QA sheet. It never enters the movie."""

from pathlib import Path
import argparse
import cv2
import numpy as np


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out", type=Path)
    ap.add_argument("references", nargs="+", type=Path)
    args = ap.parse_args()
    tiles = []
    lines = ["file,p01,p50,p99,Y_le_4_pct,Y_ge_251_pct"]
    for file in [*args.references, args.out / "master.png", args.out / "final.png"]:
        image = cv2.imread(str(file))
        if image is None:
            raise FileNotFoundError(file)
        luma = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        stats = [
            *np.percentile(luma, [1, 50, 99]),
            (luma <= 4).mean() * 100,
            (luma >= 251).mean() * 100,
        ]
        lines.append(file.name + "," + ",".join(f"{x:.4f}" for x in stats))
        h, w = luma.shape
        scale = min(450 / w, 800 / h)
        tile = np.full((850, 466, 3), 18, np.uint8)
        thumb = cv2.resize(
            image, (round(w * scale), round(h * scale)), interpolation=cv2.INTER_AREA
        )
        a, b = thumb.shape[:2]
        y, x = (800 - a) // 2, (466 - b) // 2
        tile[y : y + a, x : x + b] = thumb
        cv2.putText(
            tile,
            file.name,
            (12, 831),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (235, 235, 235),
            1,
            cv2.LINE_AA,
        )
        tiles.append(tile)
    assert cv2.imwrite(str(args.out / "compare.png"), np.hstack(tiles))
    (args.out / "exposure.csv").write_text("\n".join(lines) + "\n")
    print(*lines, sep="\n")


if __name__ == "__main__":
    main()
