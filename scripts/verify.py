"""Verify the encoded video against separate same-time camera evaluations."""

import subprocess, json
import cv2
import numpy as np


def probe(path):
    return json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path)]
        )
    )["streams"]


def write(path, rgb):
    if not cv2.imwrite(str(path), cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)):
        raise IOError(path)


def verify(path, camera, root):
    streams = probe(path)
    assert len(streams) == 1, "Expected one video stream only"
    s = streams[0]
    w, h = camera.w, camera.h
    assert (
        s["codec_name"],
        s["width"],
        s["height"],
        s["r_frame_rate"],
        s["color_space"],
    ) == ("h264", w, h, "30/1", "bt709")
    assert (
        int(s["nb_frames"]) == camera.total
        and abs(float(s["duration"]) - camera.total / 30) < 0.001
    )
    frames = set(np.linspace(0, camera.total - 1, 8, dtype=int))
    shots, steps, scores = [], [], []
    bright_columns = []
    last = None
    proc = subprocess.Popen(
        [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-threads",
            "2",
            "-i",
            str(path),
            "-vf",
            "scale=in_color_matrix=bt709",
            "-pix_fmt",
            "rgb24",
            "-f",
            "rawvideo",
            "-",
        ],
        stdout=subprocess.PIPE,
    )
    for n in range(camera.total):
        im = np.frombuffer(proc.stdout.read(w * h * 3), np.uint8).reshape(h, w, 3)
        small = cv2.resize(im, (144, 144), interpolation=cv2.INTER_AREA)
        if n:
            steps.append(float(cv2.absdiff(last, small).mean()))
        last = small
        if (im[::4, :, 1].mean(axis=0) > 235).any():
            bright_columns.append(n)
        if n in frames:
            master = camera.render(n)
            scores.append(round(cv2.PSNR(master, im), 3))
            shots.append(
                cv2.resize(im, (270, round(270 * h / w)), interpolation=cv2.INTER_AREA)
            )
        if n == 0:
            write(root / "first.png", im)
        if n == camera.total - 1:
            write(root / "final.png", im)
            write(root / "master.png", master)
            lum = cv2.cvtColor(im, cv2.COLOR_RGB2GRAY)
    assert not proc.stdout.read(1) and proc.wait() == 0
    while len(shots) % 4:
        shots.append(np.zeros_like(shots[0]))
    write(
        root / "contact.jpg",
        np.vstack([np.hstack(shots[i : i + 4]) for i in range(0, len(shots), 4)]),
    )
    report = dict(
        width=w,
        height=h,
        frames=camera.total,
        seconds=float(s["duration"]),
        fps=30,
        streams=len(streams),
        bright_column_frames=bright_columns,
        sampled_frames=sorted(map(int,frames)),
        psnr_rgb_db=scores,
        luma_percentiles=np.percentile(lum, [1, 50, 99]).tolist(),
        min_motion=round(min(steps), 5),
        identical_neighbours=steps.count(0.0),
        hands="see hands.csv" if camera.cfg["hands"] else "N/A",
    )
    (root / "qa.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    assert min(scores) > 30, "Kiểm lại mức nén hoặc chuyển động không tái lập được"
    if steps.count(0.0):
        print("Inspect still frames", steps.count(0.0))
    return report
