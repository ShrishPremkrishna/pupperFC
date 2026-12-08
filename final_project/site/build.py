#!/usr/bin/env python3
"""Build the Pupper FC website into a folder of static files.

    python3 site/build.py OUT_DIR        # e.g. python3 site/build.py ~/workspace/shrish-io/pupperfc

OUT_DIR is replaced. It gets the page (index.html, site.css, font.css, site.js, media/) and, under play/, the operator
screen from fc/ui with the app packed beside it:
    play/index.html   fc/ui/play.html; the only edits: kit paths made relative, browser.js loaded first
    play/kit/         fc/ui/kit, kit paths made relative
    play/browser.js, engine.js, web.css   the web copy's own files (site/play)
    play/fc.zip       host.py + the fc modules and config the app loads in sim (no link key, no venue file)
Python 3 standard library only.
"""
import shutil
import sys
import zipfile
from pathlib import Path

SITE = Path(__file__).resolve().parent
FC = SITE.parent / "fc"
MODULES = ["__init__", "app", "ballcal", "brain", "core", "goals", "link", "media", "ops", "play", "runlog", "sim",
           "robot/drive_bridge"]
CONFIG = ["field.json", "params.json", "robots.json", "ball_color.json", "ball_profiles.json", "presets/*.json",
          "robots/*.json"]
TITLE = "<title>Pupper FC</title>"


def build(out: Path) -> None:
    if out.exists():
        shutil.rmtree(out)
    (out / "play" / "kit").mkdir(parents=True)
    for name in ("index.html", "site.css", "font.css", "site.js"):
        shutil.copy(SITE / name, out / name)
    shutil.copytree(SITE / "media", out / "media")

    screen = (FC / "ui" / "play.html").read_text()
    assert TITLE in screen, "play.html: the <title> line browser.js is hooked after has changed"
    screen = screen.replace('"/kit/', '"./kit/').replace(TITLE, TITLE + '\n<script src="browser.js"></script>')
    (out / "play" / "index.html").write_text(screen)
    for f in (FC / "ui" / "kit").iterdir():
        (out / "play" / "kit" / f.name).write_text(f.read_text().replace('"/kit/', '"./'))
    for name in ("browser.js", "engine.js", "web.css"):
        shutil.copy(SITE / "play" / name, out / "play" / name)

    with zipfile.ZipFile(out / "play" / "fc.zip", "w", zipfile.ZIP_DEFLATED) as z:
        z.write(SITE / "play" / "host.py", "host.py")
        for m in MODULES:
            z.write(FC / f"{m}.py", f"fc/{m}.py")
        for pattern in CONFIG:
            for p in sorted((FC / "config").glob(pattern)):
                z.write(p, f"fc/config/{p.relative_to(FC / 'config')}")
    print(f"built {out}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    build(Path(sys.argv[1]).expanduser().resolve())
