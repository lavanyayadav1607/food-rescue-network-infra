"""2026-12-28 · Generate zoomable, offline SVGs from the report mapping.
PICKUP is the optional conceptual association. The relational view expands
it to a table and shows the generated guard (docs/ER_DIAGRAM.md).
"""

from pathlib import Path
from html import escape

OUTPUT = Path(__file__).resolve().parents[1] / "app/static/images"


def start(title, subtitle):
    global parts
    parts = [
        """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1540 1100" width="1540" height="1100" role="img">
<style>text{font-family:Arial,sans-serif;font-size:18px;fill:#173f35}.title{font-size:36px;font-weight:700}.head{font-weight:700;fill:#fff}.key{font-size:14px;font-weight:700;fill:#984421}.id{text-decoration:underline}.small{font-size:16px}</style>
<rect width="1540" height="1100" fill="#faf8f1"/><defs>"""
    ]
    # 2026-12-28 · Symbols at a table state its multiplicity per opposite row.
    for name, many, optional in [
        ("one", False, False),
        ("zeroone", False, True),
        ("many", True, True),
        ("some", True, False),
    ]:
        parts.append(
            f'<marker id="{name}" viewBox="0 0 40 30" markerWidth="40" markerHeight="30" refX="40" refY="15" markerUnits="userSpaceOnUse" orient="auto-start-reverse"><g stroke="#34624b" stroke-width="2.5" fill="none">'
        )
        parts.append('<path d="M40 3L21 15 40 27"/>' if many else '<path d="M28 4V26"/>')
        parts.append(
            '<circle fill="#faf8f1" cx="10" cy="15" r="7"/>'
            if optional
            else '<path d="M15 4V26"/>'
        )
        parts.append("</g></marker>")
    parts.append("</defs>")
    text(45, 53, title, "title")
    text(45, 87, subtitle)


def text(x, y, value, cls="", center=False):
    parts.append(
        f'<text x="{x}" y="{y}" class="{cls}" text-anchor="{"middle" if center else "start"}">{escape(value)}</text>'
    )


def path(d, width=2.5, a="", b=""):
    markers = f'marker-start="url(#{a})" marker-end="url(#{b})"' if a else ""
    parts.append(
        f'<path d="{d}" fill="none" stroke="#34624b" stroke-width="{width}" {markers}/>'
    )


def box(x, y, w, h, color):
    parts.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{color}" stroke="#34624b" stroke-width="2"/>'
    )


def save(name):
    (OUTPUT / (name + ".svg")).write_text("\n".join(parts + ["</svg>"]), encoding="utf-8")


def relation(x, y, name, fields):
    box(x, y, 285, 57 + len(fields) * 30, "white")
    box(x, y, 285, 43, "#173f35")
    text(x + 16, y + 28, name, "head")
    for i, entry in enumerate(fields):
        field, *labels = entry.split(":")
        text(x + 15, y + 72 + i * 30, field, "id" if "PK" in labels else "")
        text(x + 188, y + 72 + i * 30, " ".join(labels), "key")


start(
    "Food Rescue Network   /   Relational schema",
    "Crow’s Foot    ·    circle = zero    /    bar = one    /    fork = many    ·    PK primary    FK foreign    U unique    V virtual",
)
relation(45, 135, "RESTAURANT", ["donor_id:PK:FK", "donor_type:FK", "fssai_no:U"])
relation(45, 375, "EVENT_HALL", ["donor_id:PK:FK", "donor_type:FK", "seating_capacity"])
relation(430, 205, "DONOR", ["donor_id:PK", "name", "phone:U", "address", "donor_type"])
relation(
    825,
    205,
    "DONATION",
    ["donation_id:PK", "donor_id:FK", "posted_at", "expires_at", "status"],
)
relation(
    1210,
    205,
    "FOOD_ITEM",
    ["donation_id:PK:FK", "item_no:PK", "item_name", "quantity", "unit", "is_veg"],
)
relation(
    45,
    715,
    "APP_USER",
    ["user_id:PK", "username:U", "password_hash", "role", "ngo_id:FK"],
)
relation(430, 665, "NGO", ["ngo_id:PK", "name", "phone:U", "area", "daily_capacity"])
relation(
    825,
    525,
    "CLAIM",
    [
        "claim_id:PK",
        "donation_id:FK",
        "ngo_id:FK",
        "claimed_at",
        "claim_status",
        "live_donation:V:U",
    ],
)
relation(1210, 570, "PICKUP", ["claim_id:PK:FK", "volunteer_id:FK", "picked_up_at"])
relation(825, 855, "VOLUNTEER", ["volunteer_id:PK", "ngo_id:FK", "name", "phone:U"])
for d, a, b in [
    ("M330 212H382V270H430", "zeroone", "one"),
    ("M330 450H382V353H430", "zeroone", "one"),
    ("M715 300H825", "one", "many"),
    ("M1110 300H1210", "one", "some"),
    ("M960 412V525", "one", "many"),
    ("M330 800H430", "many", "zeroone"),
    ("M715 709H825", "one", "many"),
    ("M575 872V945H825", "one", "many"),
    ("M1110 636H1210", "one", "zeroone"),
    ("M1110 945H1350V717", "one", "many"),
]:
    path(d, 2.5, a, b)
text(45, 585, "Disjoint donor subtypes", "key")
text(45, 615, "Each subtype references (donor_id, donor_type).", "small")
text(45, 643, "The application creates exactly one per donor.", "small")
text(
    45,
    1068,
    "An administrator has no NGO. An NGO user has exactly one. A cancelled claim generates NULL. All other claims generate the donation ID.",
)
save("schema")


def entity(x, y, name, weak=False):
    if weak:
        box(x - 99, y - 32, 198, 64, "white")
    box(x - 93, y - 26, 186, 52, "#173f35")
    text(x, y + 6, name, "head", True)


def diamond(x, y, label, weak=False):
    for m in [1.1, 1] if weak else [1]:
        parts.append(
            f'<path d="M{x - 79 * m} {y}l{79 * m} {-48 * m} {79 * m} {48 * m} {-79 * m} {48 * m}Z" fill="#f7dda2" stroke="#9b5e32" stroke-width="2"/>'
        )
    text(x, y + 6, label, "", True)


def attr(x, y, owner, label, key=False):
    path(f"M{x} {y}L{owner[0]} {owner[1]}", 1.4)
    parts.append(
        f'<ellipse cx="{x}" cy="{y}" rx="78" ry="23" stroke="#71947c" fill="white" stroke-width="1.5"/>'
    )
    text(x, y + 5, label, "id" if key else "small", True)


start(
    "Food Rescue Network   /   Conceptual ER model",
    "Chen notation    ·    thick line = required participation    ·    double border = identifying relationship or weak entity    ·    d = disjoint",
)
for x, y, label, ox, oy in [
    (120, 134, "fssai_no", 120, 208),
    (123, 450, "seating_capacity", 123, 373),
    (398, 172, "donor_id", 520, 300),
    (562, 139, "phone", 520, 300),
    (730, 166, "name", 520, 300),
    (455, 416, "address", 520, 300),
    (625, 419, "donor_type", 520, 300),
    (876, 157, "donation_id", 947, 300),
    (1050, 143, "posted_at", 947, 300),
    (1060, 408, "expires_at", 947, 300),
    (835, 412, "status", 947, 300),
    (1260, 151, "item_no (part)", 1367, 300),
    (1440, 155, "item_name", 1367, 300),
    (1260, 431, "quantity", 1367, 300),
    (1454, 428, "unit", 1367, 300),
    (1367, 505, "is_veg", 1367, 300),
    (726, 555, "claim_id", 947, 636),
    (754, 735, "claim_status", 947, 636),
    (884, 830, "claimed_at", 947, 636),
    (1165, 787, "picked_up_at", 1165, 636),
    (1266, 859, "volunteer_id", 1370, 636),
    (1455, 793, "phone", 1370, 636),
    (1446, 569, "name", 1370, 636),
    (385, 536, "ngo_id", 485, 636),
    (563, 507, "name", 485, 636),
    (324, 750, "phone", 485, 636),
    (549, 750, "area", 485, 636),
    (712, 880, "daily_capacity", 485, 636),
    (228, 808, "user_id", 125, 966),
    (285, 867, "username", 125, 966),
    (339, 959, "password_hash", 125, 966),
    (136, 1051, "role", 125, 966),
]:
    attr(x, y, (ox, oy), label, label.endswith("_id"))
for d, w in [
    ("M213 208L320 300 216 373", 5),
    ("M320 300H520", 5),
    ("M520 300H734", 2),
    ("M734 300H947", 5),
    ("M947 300H1367", 5),
    ("M947 300V509", 2),
    ("M947 509V636", 5),
    ("M485 636H693", 2),
    ("M693 636H947", 5),
    ("M947 636H1370", 2),
    ("M485 636L436 833V956H965", 2),
    ("M965 956H1370V636", 5),
    ("M125 966V636H485", 2),
]:
    path(d, w)
for x, y, n in [
    (120, 208, "RESTAURANT"),
    (123, 373, "EVENT_HALL"),
    (520, 300, "DONOR"),
    (947, 300, "DONATION"),
    (1367, 300, "FOOD_ITEM"),
    (485, 636, "NGO"),
    (947, 636, "CLAIM"),
    (1370, 636, "VOLUNTEER"),
    (125, 966, "APP_USER"),
]:
    entity(x, y, n, n == "FOOD_ITEM")
for x, y, n in [
    (734, 300, "posts"),
    (1158, 300, "contains"),
    (947, 509, "receives"),
    (693, 636, "makes"),
    (1165, 636, "picks up"),
    (965, 956, "has"),
    (125, 636, "logs in as"),
]:
    diamond(x, y, n, n == "contains")
parts.append(
    '<path d="M320 250L270 340H370Z" fill="#f7dda2" stroke="#9b5e32" stroke-width="2"/>'
)
text(320, 311, "d", "", True)
for x, y, v in [
    (630, 285, "1"),
    (825, 285, "N"),
    (1050, 285, "1"),
    (1250, 285, "N"),
    (961, 370, "1"),
    (961, 590, "N"),
    (585, 621, "1"),
    (808, 621, "N"),
    (1040, 621, "0..1"),
    (1250, 621, "N"),
    (450, 933, "1"),
    (1345, 933, "N"),
    (138, 735, "N"),
    (324, 620, "0..1"),
]:
    text(x, y, v, "key")
text(
    560,
    1056,
    "PICKUP stores the optional handover. NGO membership is required for NGO users only.",
    "small",
)
save("chen")
