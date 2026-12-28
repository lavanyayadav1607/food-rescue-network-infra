"""2026-12-28 · Run once as root on a fresh host. See docs/AWS.md.

Ubuntu uses OS authentication for root. No database admin secret enters the
worker. Write the initial accounts into private tmpfs for the SSH handoff.
"""

import contextlib
import os
from pathlib import Path
import secrets
import sys
import pymysql
from dotenv import load_dotenv

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / "scripts"))


def main():
    # 2026-12-28 · A cloud deployment must never load the developer's .env.
    if os.geteuid() != 0 or (root / ".env").exists():
        raise SystemExit("Use a clean release and Ubuntu socket authentication.")
    os.umask(0o077)
    conf = Path("/etc/food-rescue/app.env")
    conf.parent.mkdir(mode=0o700, exist_ok=True)
    if not conf.exists():
        with conf.open("x") as f:
            for key in ("SECRET_KEY", "MYSQL_PASSWORD", "LAB_PASSWORD", "RACE_PASSWORD"):
                print(key, secrets.token_hex(32), sep="=", file=f)
            print("MYSQL_SOCKET=/run/mysqld/mysqld.sock", file=f)
            print("COOKIE_SECURE=1\nTRUST_FRONT_PROXY=1\nPUBLIC_HOST=vikrota.com", file=f)
    load_dotenv(conf, override=True)
    import init_database as setup
    from config import MAIN, RACE, CONNECTION
    from create_admin import provision
    from seed_demo_data import seed

    # 2026-12-28 · The Lab needs its own race schema. Refuse to reseed populated
    # tables or rotate credentials on an ordinary code update.
    with pymysql.connect(user="root", **CONNECTION) as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT COUNT(*) FROM information_schema.schemata WHERE schema_name IN (%s,%s)",
                (MAIN, RACE),
            )
            if cur.fetchone()[0]:
                raise SystemExit("Existing database detected. Skip seeding on updates.")
        for name in (MAIN, RACE):
            setup.install(conn, name)
        setup.grants(conn, include_tests=False)
    with Path("/run/food-rescue-accounts").open("x") as f, contextlib.redirect_stdout(f):
        provision()
        seed(secret="")


if __name__ == "__main__":
    main()
