"""2026-12-28 · Install only missing tables and refresh programmable objects.
No reset/drop database path. See docs/DATABASE_DESIGN.md for privilege boundaries.
"""

import getpass
import os
import re
import secrets
import pymysql
import _path  # noqa: F401 - 2026-12-28 · expose project imports for direct execution
from config import ROOT, MAIN, TEST, RACE, USERS, CONNECTION


def statements(path):
    # 2026-12-28 · Decode SQL and Lab labels consistently on Windows and macOS.
    delimiter = ";"
    lines = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip().startswith("--") or not line.strip():
            continue
        if line.startswith("DELIMITER "):
            delimiter = line.split()[1]
            continue
        lines.append(line)
        if line.rstrip().endswith(delimiter):
            yield "\n".join(lines).rstrip()[: -len(delimiter)]
            lines = []
    if lines:
        raise ValueError(f"Unterminated SQL in {path}")


def install(conn, name):
    cur = conn.cursor()
    cur.execute(
        f"CREATE DATABASE IF NOT EXISTS `{name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci"
    )
    conn.select_db(name)
    for path in sorted((ROOT / "database").glob("0[1-5]_*.sql")):
        for sql in statements(path):
            cur.execute(sql)
    print("Installed", name)


def grants(conn, *, include_tests=True):
    # 2026-12-28 · Lab projections cannot read credentials. Normal web users
    # perform lifecycle writes through procedures only. The race has its own DB.
    cur = conn.cursor()
    for key, (user, password) in USERS.items():
        # 2026-12-28 · A public installation never needs a destructive test
        # account or Lab rights on the local test schema. See deploy/aws/seed.py.
        if key == "test" and not include_tests:
            continue
        if not password:
            raise SystemExit("Configure passwords in .env first.")
        cur.execute(
            "CREATE USER IF NOT EXISTS %s@'localhost' IDENTIFIED BY %s",
            (user, password),
        )

        def grant(priv, db, table="*", kind=""):
            cur.execute(f"GRANT {priv} ON {kind}`{db}`.{table} TO %s@'localhost'", (user,))

        if key == "app":
            grant("SELECT, SHOW VIEW", MAIN)
            for t in (
                "donor",
                "restaurant",
                "event_hall",
                "donation",
                "food_item",
                "volunteer",
            ):
                grant("INSERT, UPDATE, DELETE", MAIN, t)
            for t in ("ngo", "app_user"):
                grant("INSERT, UPDATE", MAIN, t)
            for s in (
                "claim_donation",
                "cancel_claim",
                "record_pickup",
                "expire_donations",
                "lab_objects",
            ):
                grant("EXECUTE", MAIN, "sp_" + s, "PROCEDURE ")
        if key == "lab":
            for db in [MAIN, TEST] if include_tests else [MAIN]:
                cur.execute(
                    "SELECT table_name FROM information_schema.tables WHERE table_schema=%s AND table_name<>'app_user'",
                    (db,),
                )
                for (t,) in cur.fetchall():
                    grant("SELECT, SHOW VIEW", db, t)
        if key == "race":
            grant("SELECT, INSERT", RACE)
            grant("EXECUTE", RACE, "sp_claim_donation", "PROCEDURE ")
        if key == "test":
            grant("SELECT, INSERT, UPDATE, DELETE, EXECUTE, SHOW VIEW", TEST)


if __name__ == "__main__":
    if not (ROOT / ".env").exists():
        data = (
            (ROOT / ".env.example")
            .read_text(encoding="utf-8")
            .replace("replace-with-secure-random-value", secrets.token_hex(32))
        )
        with (ROOT / ".env").open("x", encoding="utf-8") as f:
            os.chmod(f.name, 0o600)
            for line in data.splitlines():
                print(
                    line + (secrets.token_urlsafe(28) if line.endswith("PASSWORD=") else ""),
                    file=f,
                )
        print("Generated private .env. Review settings, then run this command again.")
        raise SystemExit()
    identifiers = [MAIN, TEST, RACE] + [x[0] for x in USERS.values()]
    if not all(
        re.fullmatch("[a-zA-Z0-9_]+", i)
        and i.lower()
        not in ("mysql", "sys", "root", "information_schema", "performance_schema")
        for i in identifiers
    ):
        raise SystemExit("Use project-specific simple database and user names.")
    with pymysql.connect(
        **CONNECTION,
        user=os.getenv("SETUP_USER", "root"),
        password=os.getenv("SETUP_PASSWORD") or getpass.getpass("MySQL setup password: "),
    ) as conn:
        for db in (MAIN, TEST, RACE):
            install(conn, db)
        grants(conn)
