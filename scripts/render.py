#!/usr/bin/env python3
"""Render a resolved job. Keep camera caches, gate the final MP4 on decoded QA."""

from pathlib import Path
import argparse, subprocess, os
from brief import check, ROOT
from cache import prepare, BLENDER


def main():
    if not __debug__:
        raise RuntimeError("Run without -O so QA assertions are active")
    parser = argparse.ArgumentParser()
    parser.add_argument("job", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--draft", action="store_true")
    parser.add_argument("--still", action="store_true")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    job = args.job.resolve()
    cfg = check(job)
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    work = out / "cache"
    import cv2
    from lens import Camera
    from verify import verify

    cv2.setNumThreads(2)
    if not args.verify:
        if cfg["hands"]:
            subprocess.run(
                [
                    BLENDER,
                    "-b",
                    "--factory-startup",
                    "--python-exit-code",
                    "1",
                    "-P",
                    str(ROOT / "scripts/contact.py"),
                    "--",
                    str(job),
                    str(out),
                ],
                check=True,
            )
        prepare(job, work, args.draft, args.still)
    film = Camera(job, work, cfg, 360 if args.draft else 1080)
    if args.still:
        from verify import write

        write(out / "still.png", film.render(film.total - 1))
        print(out / "still.png")
        return
    final = out / "movie.mp4"
    if args.verify:
        verify(final, film, out)
        return
    render(film, out)


def render(film, out):
    from verify import verify

    final = out / "movie.mp4"
    temp = out / f"movie.{os.getpid()}.part.mp4"
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-xerror",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{film.w}x{film.h}",
        "-r",
        "30",
        "-i",
        "-",
        "-an",
        "-vf",
        "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
        "-c:v",
        "libx264",
        "-threads",
        "3",
        "-preset",
        "veryfast",
        "-crf",
        "13",
        "-color_primaries",
        "bt709",
        "-colorspace",
        "bt709",
        "-color_trc",
        "bt709",
        "-movflags",
        "+faststart",
        str(temp),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as enc:
        for n in range(film.total):
            if not n % 60:
                print("Frame", n, "/", film.total, flush=True)
            enc.stdin.write(film.render(n))
    if enc.returncode:
        raise subprocess.CalledProcessError(enc.returncode, cmd)
    verify(temp, film, out)
    os.replace(temp, final)
    print(final)


if __name__ == "__main__":
    main()
