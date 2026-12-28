"""2026-12-28 · Launch an independent laptop demo from an extracted source ZIP.

The original manual path needed environment activation, repeated MySQL prompts
and a separate seed step. Keep those scripts available for developers and build
a local shortcut around the same SQL, grants and seed. See START-HERE.pdf.
"""

import argparse
from contextlib import redirect_stdout
from getpass import getpass
from io import StringIO
import os
from pathlib import Path
import secrets
import subprocess
import sys
import webbrowser

ROOT = Path(__file__).resolve().parent
VENV = ROOT / ".venv"
PYTHON = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
ENV_FILE = ROOT / ".env"
PRIVATE = ROOT / ".local/secure"
ACCOUNTS = PRIVATE / "accounts.bin"
PENDING = PRIVATE / "install-pending"


def port(value):
    number = int(value)
    if not 1 <= number <= 65535:
        raise argparse.ArgumentTypeError("Choose a port between 1 and 65535.")
    return number


def bootstrap():
    # 2026-12-28 · A copied venv contains absolute paths. Build one on the
    # destination and use its interpreter directly, including on PowerShell.
    if sys.version_info < (3, 11):
        raise SystemExit("Install Python 3.11 or later. See START-HERE.pdf.")
    if not PYTHON.is_file():
        print("Creating the local Python environment...", flush=True)
        subprocess.run([sys.executable, "-m", "venv", str(VENV)], check=True)
    if Path(sys.prefix).resolve() != VENV.resolve():
        raise SystemExit(subprocess.call([str(PYTHON), str(ROOT / "laptop.py"), *sys.argv[1:]]))
    # 2026-12-28 · A failed download can resume. Ordinary starts work offline.
    from importlib.util import find_spec

    packages = ("flask", "flask_wtf", "pymysql", "dotenv", "cryptography", "wtforms", "pytest")
    if any(find_spec(name) is None for name in packages):
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], check=True
        )


def create_config(db_port, web_port):
    # 2026-12-28 · Use distinct generated credentials per laptop. A fixed
    # secret in a shareable ZIP would give every copy the same session key.
    from cryptography.fernet import Fernet

    values = {
        "MYSQL_HOST": "127.0.0.1",
        "MYSQL_PORT": str(db_port),
        "PORT": str(web_port),
        "SECRET_KEY": secrets.token_hex(32),
        "DEMO_KEY": Fernet.generate_key().decode(),
    }
    for line in (ROOT / ".env.example").read_text(encoding="utf-8").splitlines():
        name, _, value = line.partition("=")
        if name.endswith("_PASSWORD"):
            # 2026-12-28 · Include all four character classes for installations
            # with the default MySQL password validation component enabled.
            value = secrets.token_hex(24) + "aZ9!"
        values.setdefault(name, value)
    PRIVATE.mkdir(parents=True, exist_ok=True, mode=0o700)
    PENDING.touch(mode=0o600, exist_ok=False)
    with ENV_FILE.open("x", encoding="utf-8") as stream:
        ENV_FILE.chmod(0o600)
        for name, value in values.items():
            print(f"{name}={value}", file=stream)


def initialize(args):
    # 2026-12-28 · Refuse a conflicting installation before writing credentials
    # or SQL. A fresh ZIP must never refresh another project's stored routines.
    import pymysql

    first = not ENV_FILE.exists()
    if not first and not PENDING.exists():
        return
    if first and (ACCOUNTS.exists() or PENDING.exists()):
        raise SystemExit("Missing original .env. Restore this copy's private settings.")
    from dotenv import dotenv_values

    db_port = args.mysql_port or 3306
    if not first:
        saved = dotenv_values(ENV_FILE)
        db_port = int(saved["MYSQL_PORT"])
        if saved.get("MYSQL_HOST") != "127.0.0.1" or not saved.get("DEMO_KEY"):
            raise SystemExit("Unexpected settings for an unfinished installation.")
    print(f"Connecting to local MySQL on 127.0.0.1:{db_port}.")
    password = getpass(f"MySQL password for {args.setup_user} (typing is hidden): ")
    with pymysql.connect(
        host="127.0.0.1",
        port=db_port,
        user=args.setup_user,
        password=password,
        autocommit=True,
        connect_timeout=5,
        init_command="SET time_zone='+00:00'",
    ) as conn:
        with conn.cursor() as c:
            c.execute("SELECT VERSION()")
            version = c.fetchone()[0]
            if "mariadb" in version.lower() or tuple(
                int(x) for x in version.split("-")[0].split(".")[:3]
            ) < (8, 0, 16):
                raise SystemExit("Use MySQL Community Server 8.4 LTS.")
            if first:
                c.execute(
                    "SELECT schema_name FROM information_schema.schemata "
                    "WHERE schema_name IN ('food_rescue_network', 'food_rescue_network_test', "
                    "'food_rescue_network_race')"
                )
                databases = c.fetchall()
                c.execute(
                    "SELECT User FROM mysql.user WHERE User IN "
                    "('food_rescue_app','food_rescue_reader','food_rescue_race','food_rescue_test')"
                )
                if databases or c.fetchall():
                    raise SystemExit(
                        "Food Rescue databases or users already exist. Nothing installed. "
                        "Use the original folder or a separate local MySQL instance."
                    )
                create_config(db_port, args.port or 5055)
        # 2026-12-28 · Config reads .env on import. Wait for an accepted
        # connection before the first import so the generated values take effect.
        sys.path.insert(0, str(ROOT / "scripts"))
        import init_database as setup
        from config import MAIN, TEST, RACE

        for database in (MAIN, TEST, RACE):
            setup.install(conn, database)
        setup.grants(conn)
    create_accounts(password)
    PENDING.unlink()
    print("Local setup complete. Use the --accounts option to view your demo logins.")


def create_accounts(password):
    # 2026-12-28 · Use the existing offline generators. Capture their output
    # privately so the web server and exported package never carry demo logins.
    from cryptography.fernet import Fernet
    from seed_demo_data import seed

    cipher = Fernet(os.environ["DEMO_KEY"])
    rows = (
        cipher.decrypt(ACCOUNTS.read_bytes()).decode().splitlines() if ACCOUNTS.exists() else []
    )

    def save():
        # 2026-12-28 · Persist admin first in case seeding has to be retried.
        temp = ACCOUNTS.with_suffix(".tmp")
        temp.write_bytes(cipher.encrypt(("\n".join(rows) + "\n").encode()))
        temp.chmod(0o600)
        temp.replace(ACCOUNTS)

    if not rows:
        # 2026-12-28 · The helper prints a middle dot. Pin both ends to UTF-8
        # so the generated login survives different Windows console encodings.
        output = subprocess.check_output(
            [sys.executable, "-X", "utf8", "scripts/create_admin.py"],
            stdin=subprocess.DEVNULL,
            encoding="utf-8",
        )
        if "admin " not in output:
            raise SystemExit("An administrator already exists. Keep the original credentials.")
        rows.append("admin " + output.split()[-1])
        save()
    output = StringIO()
    with redirect_stdout(output):
        seed(secret=password)
    rows.extend(line for line in output.getvalue().splitlines() if line.startswith("ngo"))
    if len(rows) != 11:
        raise SystemExit("Incomplete demo logins. Check the original folder before retrying.")
    save()


def show_accounts():
    # 2026-12-28 · Viewing passwords is an explicit local action, never an HTTP route.
    from cryptography.fernet import Fernet
    from dotenv import dotenv_values

    key = dotenv_values(ENV_FILE).get("DEMO_KEY") if ENV_FILE.exists() else None
    if not key or not ACCOUNTS.exists():
        raise SystemExit(
            "Run the laptop installer first. Manual installs use your saved logins."
        )
    print("Initial local demo logins. Changed passwords supersede these.")
    # 2026-12-28 · Each saved record includes a newline. An extra empty
    # record confused the verification of the eleven generated logins.
    print(Fernet(key).decrypt(ACCOUNTS.read_bytes()).decode().rstrip())


def run(args):
    import pymysql

    if args.accounts:
        show_accounts()
        return
    # 2026-12-28 · Ignore inherited cloud/database variables for this launcher.
    # The laptop uses only its own configuration and loopback or a local socket.
    for name in list(os.environ):
        if name.startswith("MYSQL_") or name in {
            "SECRET_KEY",
            "LAB_PASSWORD",
            "TEST_PASSWORD",
            "RACE_PASSWORD",
            "PORT",
            "COOKIE_SECURE",
            "PUBLIC_HOST",
            "TRUST_FRONT_PROXY",
            "DEMO_KEY",
            "SETUP_USER",
            "SETUP_PASSWORD",
        }:
            del os.environ[name]
    try:
        initialize(args)
        from config import CONNECTION
        from app import create_app
        from app.db import first
        from werkzeug.serving import make_server

        if CONNECTION["host"] not in ("localhost", "127.0.0.1", "::1"):
            raise SystemExit("This launcher accepts only a local MySQL installation.")
        app = create_app()
        with app.app_context():
            count = first("SELECT COUNT(*) AS n FROM donation")["n"]
            print(f"Database ready. {count} donations.")
    except pymysql.MySQLError as error:
        reason = {
            1045: "Check your MySQL password and the original .env.",
            2003: "Start MySQL Server and check the MySQL port.",
            1049: "Run the manual database installer if you created .env yourself.",
        }.get(error.args[0], "Check the setup account privileges and MySQL version.")
        raise SystemExit(f"MySQL error {error.args[0]}. {reason} See START-HERE.pdf.") from None
    if args.setup_only:
        return
    # 2026-12-28 · Bind before opening the browser. Another project on the
    # requested port must not receive a local demo login by mistake.
    web_port = args.port or port(os.environ.get("PORT", "5055"))
    with make_server("127.0.0.1", web_port, app, threaded=True) as server:
        url = f"http://127.0.0.1:{web_port}/"
        print(f"Open {url}  |  Press Ctrl+C here to stop.", flush=True)
        if not args.no_browser:
            webbrowser.open(url)
        server.serve_forever()


if __name__ == "__main__":
    os.chdir(ROOT)
    parser = argparse.ArgumentParser(
        description="Install and start the local Food Rescue demo."
    )
    parser.add_argument(
        "--mysql-port", type=port, help="Local MySQL port for a fresh installation"
    )
    parser.add_argument("--setup-user", default="root", help="Local MySQL setup account")
    parser.add_argument("--port", type=port, help="Override the browser port")
    parser.add_argument("--accounts", action="store_true", help="Show original local logins")
    parser.add_argument(
        "--setup-only", action="store_true", help="Install and check, then exit"
    )
    parser.add_argument("--no-browser", action="store_true", help="Start without opening a tab")
    options = parser.parse_args()
    try:
        bootstrap()
        run(options)
    except KeyboardInterrupt:
        print("\nStopped.")
    except subprocess.CalledProcessError as error:
        raise SystemExit(
            "Setup step failed. See START-HERE.pdf and the error above."
        ) from error
