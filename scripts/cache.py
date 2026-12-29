"""Single scene cache. A changed build or missing output triggers a fresh bake."""

from pathlib import Path
import hashlib, json, os, subprocess, time

HERE = Path(__file__).resolve().parent
LOCAL = Path.home() / "codex-movie-look/chua-v2/work/blender"
BLENDER = os.environ.get("BLENDER", str(LOCAL) if LOCAL.exists() else "blender")


def prepare(job, work, draft=False, still=False):
    work.mkdir(parents=True, exist_ok=True)
    files = [HERE / "studio.py", HERE / "bake.py", job / "build.py", job / "scene.json"]
    files += sorted((HERE.parent / "assets").glob("*.jpg"))
    digest = hashlib.sha256(b"".join(p.read_bytes() for p in files)).hexdigest()
    cfg = json.loads((job / "scene.json").read_text())
    live = cfg["hands"] or cfg.get("animated", False)
    width, spp = (360, 3) if draft else (1080, 16)
    span = []
    required = [work / name for name in ("scene.png", "scene.json", "scene.blend")]
    if live:
        end = round(30 * cfg["brief"]["seconds"])
        start = end - 1 if still else 0
        span = [str(start), str(end)]
        required.extend(work / f"frame-{i:06}.png" for i in range(start, end))
    key = f"{digest} {width} {spp} {span}"
    marker = work / "scene.key"
    if (
        marker.exists()
        and marker.read_text() == key
        and all(p.is_file() for p in required)
    ):
        print("Reuse Cycles", flush=True)
        return
    start = time.monotonic()
    print("Cycles", width, spp, flush=True)
    cmd = [
        BLENDER,
        "-b",
        "--factory-startup",
        "-t",
        os.environ.get("THREADS", "4"),
        "--python-exit-code",
        "1",
        "-P",
        str(HERE / "bake.py"),
        "--",
        str(job),
        str(work),
        str(width),
        str(spp),
        *span,
    ]
    with (work / "scene.log").open("w") as log:
        subprocess.run(cmd, check=True, stdout=log, stderr=subprocess.STDOUT)
    if not all(p.is_file() for p in required):
        raise RuntimeError("Incomplete render")
    marker.write_text(key)
    print("Saved", round(time.monotonic() - start, 2), "s", flush=True)
