"""Collect the required fields. Never infer missing production settings."""

from pathlib import Path
import math, json, argparse, shutil, re

ROOT = Path(__file__).resolve().parents[1]
FORM = ROOT / "templates/form.txt"
FIELDS = [s.split("=")[0].strip() for s in FORM.read_text().splitlines()]


def read_form(path):
    values = {}
    for line in path.read_text().splitlines():
        if not line.strip():
            continue
        k, sep, v = line.partition("=")
        k = k.strip()
        if not sep or k not in FIELDS or k in values:
            raise ValueError("Dòng không hợp lệ hoặc trùng tên " + line)
        values[k] = v.strip()
    missing = [k for k in FIELDS if not values.get(k)]
    if missing:
        raise ValueError("Cần hỏi người dùng để điền " + ", ".join(missing))
    topic, seconds, ratio, style, camera, focus = [values[k] for k in FIELDS]
    if not re.fullmatch(r"[1-9]\d*:[1-9]\d*", ratio):
        raise ValueError("Tỉ lệ phải có dạng 9:16")
    a, b = map(int, ratio.split(":"))
    g = math.gcd(a, b)
    a, b = a // g, b // g
    sec = float(seconds.replace(",", "."))
    frames = round(sec * 30)
    if frames < 2:
        raise ValueError("Video cần ít nhất hai khung")
    return dict(
        topic=topic,
        seconds=sec,
        ratio=f"{a}:{b}",
        style=style,
        camera=camera,
        focus=focus,
    )


def check(job):
    doc = read_form(job / "prompt.txt")
    cfg = json.loads((job / "scene.json").read_text())
    if cfg.get("brief") != doc:
        raise ValueError("Form khác scene.json. Áp thay đổi vào cảnh trước khi render.")
    if not cfg.get("prompt"):
        raise ValueError("Thiếu mô tả cảnh")
    if type(cfg.get("hands")) is not bool:
        raise ValueError("Khai báo hands true hoặc false")
    required = (
        ["build.py"]
        if cfg["hands"] or cfg.get("animated")
        else ["build.py", "motion.py"]
    )
    if not all((job / p).is_file() for p in required):
        raise ValueError("Thiếu mã dựng cảnh. Cần " + ", ".join(required))
    return cfg


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("job", type=Path)
    parser.add_argument("--form", type=Path)
    parser.add_argument(
        "--example", action="store_true", help="Chỉ dùng để chạy lại mẫu đồng hồ"
    )
    args = parser.parse_args()
    if not args.form:
        print(FORM.read_text())
        return
    spec = read_form(args.form)
    if args.example:
        sample = ROOT / "templates/example.txt"
        if spec != read_form(sample):
            raise ValueError(
                "Mẫu đồng hồ chỉ nhận đúng form kiểm thử. Tạo cảnh mới cho form này."
            )
        cfg = json.loads((ROOT / "templates/scene.json").read_text())
    else:
        cfg = dict(prompt=spec["topic"], hands=None)
    args.job.mkdir(parents=True, exist_ok=False)
    cfg["brief"] = spec
    (args.job / "scene.json").write_text(
        json.dumps(cfg, ensure_ascii=False, indent=2) + "\n"
    )
    shutil.copyfile(args.form, args.job / "prompt.txt")
    if args.example:
        for name in ("build.py", "motion.py"):
            shutil.copyfile(ROOT / "templates" / name, args.job / name)
    print(args.job / "scene.json")


if __name__ == "__main__":
    main()
