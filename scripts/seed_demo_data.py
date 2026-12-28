"""2026-12-28 · Replay a fictional month under session-local MySQL time.
Old offers would fail today's expiry trigger. Replay in order without disabling
constraints, then restore the session clock. See docs/DATABASE_DESIGN.md.
"""

import os
import getpass
import secrets
import random
from datetime import timedelta
import pymysql
from werkzeug.security import generate_password_hash
import _path  # noqa: F401 - 2026-12-28 · expose project imports for direct execution
from config import CONNECTION, MAIN, TEST

AREAS = (
    "Yelahanka|Hebbal|Jakkur|Sahakar Nagar|Malleshwaram|Indiranagar|Whitefield|Hennur".split(
        "|"
    )
)
DONORS = "Saffron Courtyard|Banyan Tiffins|Millet & Mint|Copper Tamarind|Oakleaf Kitchen|The Lemon Ladle|Cardamom Lane|Sunlit Dosa House|Marigold Table|Curry Grove|Mango Pepper|The Little Kadai|Jasmine Pavilion|Meadow Lantern Hall|Nila Courtyard|Golden Fig Hall|Monsoon Terrace|Gulmohar Pavilion|Lotus Palm Hall|Fern Canopy".split(
    "|"
)
NGOS = "Open Basket|Kindred Plates|The Millet Circle|Bright Lunchbox|Sahaaya Table|Green Apron Collective|Neighbour Bowl|Harvest Path|Shared Tiffin|Nourish Grove".split(
    "|"
)
FOODS = [
    ("Vegetable biryani", "plates", "Raita", "litres"),
    ("Idli", "pieces", "Sambar", "litres"),
    ("Chapati", "pieces", "Dal", "kg"),
    ("Rice", "kg", "Vegetable curry", "kg"),
    ("Dosa", "plates", "Chutney", "kg"),
    ("Bread", "packets", "Fresh fruit", "kg"),
    ("Chicken biryani", "plates", "Raita", "litres"),
    ("Food packets", "packets", "Bananas", "pieces"),
    ("Lemon rice", "plates", "Egg curry", "kg"),
]


def seed(database=MAIN, secret=None):
    if database not in (MAIN, TEST):
        raise ValueError("Unknown demo schema")
    # 2026-12-28 · Privileged offline loader keeps historical inserts and clock
    # adjustment out of the web account. Require an empty business dataset.
    with (
        pymysql.connect(
            **CONNECTION,
            user=os.getenv("SETUP_USER", "root"),
            # 2026-12-28 · Ubuntu root authenticates via a private Unix socket.
            # An explicit empty value avoids prompting in the offline cloud job.
            password=secret
            if secret is not None
            else (os.getenv("SETUP_PASSWORD") or getpass.getpass("MySQL setup password: ")),
            database=database,
        ) as conn,
        conn.cursor() as c,
    ):
        c.execute("SELECT EXISTS(SELECT 1 FROM donor) OR EXISTS(SELECT 1 FROM ngo)")
        if c.fetchone()[0]:
            print("Existing business data found. No rows changed.")
            return
        conn.begin()
        c.execute("SELECT UTC_TIMESTAMP()")
        now = c.fetchone()[0]
        rng = random.Random(39)

        def insert(table, cols, *args):
            c.execute(
                f"INSERT INTO {table} ({cols}) VALUES ({','.join(['%s'] * len(args))})",
                args,
            )
            return c.lastrowid

        donors = []
        for i, name in enumerate(DONORS):
            d = insert(
                "donor",
                "name,phone,address,donor_type",
                name,
                f"00010000{i:02}",
                f"{i + 1} Demo Cross, {AREAS[i % 8]}, Bengaluru",
                "RESTAURANT" if i < 12 else "EVENT_HALL",
            )
            donors.append(d)
            if i < 12:
                insert("restaurant", "donor_id,fssai_no", d, f"{i + 1:014}")
            else:
                insert("event_hall", "donor_id,seating_capacity", d, 100 + 25 * i)
        orgs = []
        people = []
        logins = {}
        for i, name in enumerate(NGOS):
            n = insert(
                "ngo",
                "name,phone,area,daily_capacity",
                name,
                f"00020000{i:02}",
                AREAS[i % 8],
                8 + i,
            )
            orgs.append(n)
            username = f"ngo{i + 1}"
            logins[username] = secrets.token_urlsafe(12)
            insert(
                "app_user",
                "username,password_hash,role,ngo_id",
                username,
                generate_password_hash(logins[username]),
                "NGO",
                n,
            )
            people.append(
                [
                    insert(
                        "volunteer",
                        "ngo_id,name,phone",
                        n,
                        ("Mira", "Arun", "Tara", "Isha", "Jatin", "Dev")[i % 2 * 3 + j]
                        + " "
                        + chr(65 + i)
                        + ".",
                        f"0003000{i:02}{j}",
                    )
                    for j in range(3)
                ]
            )
        for i in range(100):
            # 2026-12-28 · Separate expired unattended and overdue active cases.
            if i < 66:
                posted = now - timedelta(hours=(66 - i) * 10 + rng.randrange(8))
                expiry = posted + timedelta(hours=4)
            else:
                posted = now - timedelta(minutes=130 - i)
                expiry = now + timedelta(
                    minutes=35 + 15 * (i - 66) if i < 74 else 360 + (i - 74) * 130
                )
            d = insert(
                "donation",
                "donor_id,posted_at,expires_at",
                donors[(i * 7) % 18 if i < 80 else i % 20],
                posted,
                expiry,
            )
            name, u, side, v = FOODS[(i - 66) % len(FOODS)]
            for j, (food, unit) in enumerate([(name, u), (side, v)], 1):
                insert(
                    "food_item",
                    "donation_id,item_no,item_name,quantity,unit,is_veg",
                    d,
                    j,
                    food,
                    rng.randint(3, 12) * (5 if unit in ("pieces", "plates", "packets") else 1),
                    unit,
                    int(not food.startswith(("Egg", "Chicken"))),
                )

            def clock(minutes):
                c.execute(
                    "SET timestamp=UNIX_TIMESTAMP(%s)",
                    (posted + timedelta(minutes=minutes),),
                )

            k = i % 9
            if i % 7 == 0:
                clock(3)
                old = insert("claim", "donation_id,ngo_id", d, orgs[(k + 1) % 9])
                c.execute(
                    "UPDATE claim SET claim_status='CANCELLED' WHERE claim_id=%s",
                    (old,),
                )
            if i < 48 or 64 <= i < 66 or 74 <= i < 82:
                clock(10)
                claim = insert("claim", "donation_id,ngo_id", d, orgs[k])
                if i < 48:
                    clock(50)
                    insert("pickup", "claim_id,volunteer_id", claim, people[k][i // 9 % 3])
        c.execute("SET timestamp=DEFAULT")
        c.execute(
            "UPDATE donation SET status='EXPIRED' WHERE status='AVAILABLE' AND expires_at<=UTC_TIMESTAMP()"
        )
        conn.commit()
        print("Local demo only. Save generated passwords in a password manager.")
        for key, value in logins.items():
            print(key, value)


if __name__ == "__main__":
    seed()
