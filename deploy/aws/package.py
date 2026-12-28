"""2026-12-28 · Build a deployable archive from an allowlist. The local install
contains real secrets, test fixtures, a virtual environment and database files
that should never be copied to the public machine. See docs/AWS.md.
"""

from pathlib import Path
import sys
import tarfile

ROOT = Path(__file__).resolve().parents[2]


def package(output):
    # 2026-12-28 · Restrict deploy input to executable code, SQL and web assets.
    # Skip links, hidden paths and generated caches even in allowed directories.
    paths = [
        "config.py",
        *[
            "scripts/" + name + ".py"
            for name in ("_path", "init_database", "seed_demo_data", "create_admin")
        ],
    ]
    for pattern in (
        "app/**/*.py",
        "app/templates/**/*.html",
        "app/static/**/*",
        "database/*.sql",
        "deploy/aws/*",
    ):
        for f in ROOT.glob(pattern):
            rel = f.relative_to(ROOT)
            if any(p.startswith(".") or p == "__pycache__" for p in rel.parts):
                continue
            if f.is_file() and f.suffix not in (".pyc", ".pem", ".log", ".key"):
                paths.append(str(rel))
    with tarfile.open(output, mode="x:gz") as archive:
        for name in sorted(set(paths)):
            source = ROOT / name
            if source.resolve() != source:
                raise ValueError("Symlinks are not supported")
            archive.add(source, arcname=name, recursive=False)


if __name__ == "__main__":
    package(sys.argv[1])
