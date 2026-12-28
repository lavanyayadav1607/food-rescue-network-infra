"""2026-12-28 · Local provisioning only. Re-running never changes an existing password."""

import getpass
import secrets
from werkzeug.security import generate_password_hash
import _path  # noqa: F401 - 2026-12-28 · expose project imports for direct execution
from app.db import connect


def provision():
    with connect() as conn, conn.cursor() as c:
        c.execute("SELECT role FROM app_user WHERE username='admin'")
        if existing := c.fetchone():
            if existing["role"] != "ADMIN":
                raise SystemExit("Username occupied by an NGO.")
            print("Administrator already exists.")
            return
        password = (
            getpass.getpass("New admin password (12+ characters, blank to generate): ")
            if __import__("sys").stdin.isatty()
            else ""
        )
        generated = not password
        password = password or secrets.token_urlsafe(16)
        if not 12 <= len(password) <= 128:
            raise SystemExit("Use 12–128 characters.")
        c.execute(
            "INSERT INTO app_user(username,password_hash,role) VALUES ('admin',%s,'ADMIN')",
            (generate_password_hash(password),),
        )
        if generated:
            print("Local demo only · admin", password)


if __name__ == "__main__":
    provision()
