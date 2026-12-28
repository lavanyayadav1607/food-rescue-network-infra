"""2026-12-28 · Build the laptop ZIP from the four repositories.

The Flask application needs Jinja templates, React assets and a SQL catalog at
the same relative paths. Assemble Git snapshots so local settings, databases
and uncommitted edits never leak into the output. See README and components.json.
"""

import argparse
import io
import json
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import tempfile
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parent
BASE = "https://github.com/lavanyayadav1607/food-rescue-network-"
PROJECT = "food-rescue-network"
OUTPUT = "Food-Rescue-Network.zip"
# 2026-12-28 · Each component owns disjoint paths. Runtime scripts live in
# infra so they can install the combined tree without importing across clones.
PARTS = {
    "ui": ("app/frontend", "app/static", "app/templates", "package.json", "package-lock.json"),
    "api": (
        "app",
        "tests",
        "config.py",
        "run.py",
        "requirements.txt",
        "requirements-dev.txt",
        "pyproject.toml",
    ),
    "db": ("database",),
    "infra": (
        "docs",
        "deploy",
        "scripts",
        "README.md",
        ".env.example",
        ".gitignore",
        "laptop.py",
        "START-HERE.pdf",
        "Start Food Rescue.cmd",
        "Start Food Rescue.command",
        "View Local Logins.cmd",
        "View Local Logins.command",
        "components.json",
        "assemble.py",
    ),
}


def git(folder, *args):
    return subprocess.check_output(["git", "-C", str(folder), *args])


def checkout(key, revision, sources, temp):
    # 2026-12-28 · Branch heads can move separately. Read the exact recorded
    # object, or use a matching local Git history for an offline build.
    if sources:
        folder = sources / f"{PROJECT}-{key}"
    else:
        folder = temp / key
        folder.mkdir()
        git(folder, "init", "--quiet")
        git(folder, "fetch", "--quiet", "--no-tags", "--depth=1", BASE + key + ".git", revision)
    resolved = git(folder, "rev-parse", "--verify", revision + "^{commit}").decode().strip()
    if resolved != revision:
        raise SystemExit(f"Revision mismatch for {key}")
    return folder


def snapshot(folder, revision, key):
    # 2026-12-28 · A Git archive contains no ignored local credentials.
    # Still reject symlinks, unsafe paths and sensitive tracked artifacts.
    raw = git(folder, "archive", "--format=zip", revision, "--", *PARTS[key])
    with ZipFile(io.BytesIO(raw)) as archive:
        for entry in archive.infolist():
            if entry.is_dir():
                continue
            path = PurePosixPath(entry.filename)
            mode = entry.external_attr >> 16
            if (
                path.is_absolute()
                or "\\" in entry.filename
                or ":" in entry.filename
                or any(
                    p in ("..", ".git", ".local", ".venv", "node_modules", "__pycache__")
                    or (p.startswith(".env") and p != ".env.example")
                    for p in path.parts
                )
                or mode & 0o170000 == 0o120000
                or path.suffix.lower() in (".key", ".pem", ".bin", ".pyc", ".log")
            ):
                raise SystemExit(f"Unsafe file in {key}: {path}")
            yield entry.filename, archive.read(entry), bool(mode & 0o111)


def local_links(name, content, pins):
    # 2026-12-28 · GitHub links cross repository boundaries. The ZIP must
    # instead open the corresponding local files during offline demonstrations.
    if name.endswith(".md"):
        prefix = "../" if name.startswith("docs/") else ""
        for key, revision in pins.items():
            for kind in ("blob", "tree"):
                anchor = f"]({BASE}{key}/{kind}/{revision}/"
                content = content.replace(anchor.encode(), ("](" + prefix).encode())
    return content


def build(target, sources):
    root = target / PROJECT
    output = target / OUTPUT
    if root.exists() or output.exists():
        raise SystemExit(
            "An installation or ZIP already exists. Use --output with a fresh folder."
        )
    if not (ROOT / ".git").exists():
        raise SystemExit(
            "Run assemble.py from a Git clone of infra. A ready ZIP uses laptop.py."
        )
    head = git(ROOT, "rev-parse", "HEAD").decode().strip()
    pins = json.loads(git(ROOT, "show", head + ":components.json"))
    if set(pins) != {"ui", "api", "db"} or not all(
        re.fullmatch("[a-f0-9]{40}", value) for value in pins.values()
    ):
        raise SystemExit("Expected three full Git revisions in components.json.")
    target.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target) as work:
        temp = Path(work)
        project = temp / PROJECT
        for key, revision in {**pins, "infra": head}.items():
            folder = ROOT if key == "infra" else checkout(key, revision, sources, temp)
            print(key, revision)
            for name, data, executable in snapshot(folder, revision, key):
                dest = project / name
                dest.parent.mkdir(parents=True, exist_ok=True)
                with dest.open("xb") as stream:
                    stream.write(local_links(name, data, pins))
                if executable:
                    dest.chmod(0o755)
        # 2026-12-28 · Catch a missing prebuilt UI or SQL dependency during
        # assembly. Publish only after validating the compressed archive.
        for filename in (
            "app/__init__.py",
            "app/templates/base.html",
            "app/static/js/react-ui.js",
            "database/07_demo_queries.sql",
            "scripts/init_database.py",
            "START-HERE.pdf",
        ):
            if not (project / filename).is_file():
                raise SystemExit(f"Missing {filename}")
        with ZipFile(temp / OUTPUT, "x", compression=ZIP_DEFLATED) as bundle:
            for file in sorted(project.rglob("*")):
                if file.is_file():
                    bundle.write(file, file.relative_to(temp))
        with ZipFile(temp / OUTPUT) as bundle:
            if bundle.testzip() is not None:
                raise SystemExit("ZIP integrity check failed")
        project.rename(root)
        (temp / OUTPUT).rename(output)
    print("Ready:", output)
    print("Run laptop.py inside", root)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "--output", type=Path, default=ROOT / "build", help="Fresh output directory"
    )
    cli.add_argument(
        "--sources", type=Path, help="Folder containing the other three Git clones"
    )
    options = cli.parse_args()
    if not shutil.which("git"):
        raise SystemExit("Install Git to build from source, or use a prebuilt ZIP.")
    build(options.output.resolve(), options.sources.resolve() if options.sources else None)
