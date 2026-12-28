# CO2 · ER model and relational schema

## Chen notation
![Conceptual model](https://github.com/lavanyayadav1607/food-rescue-network-ui/blob/c45c9c8f80af76e34a7c7e5756e2ec48a0b26198/app/static/images/chen.svg)

Rectangles denote entities. Ellipses denote attributes. Primary identifiers are underlined. item_no is the partial key. Heavy connections mean total participation. The double rectangle and diamond identify the weak entity and its owner. The triangle marked d separates disjoint subtypes. The optional picks up relationship has a time attribute.

## Crow’s Foot mapping
![Relational model](https://github.com/lavanyayadav1607/food-rescue-network-ui/blob/c45c9c8f80af76e34a7c7e5756e2ec48a0b26198/app/static/images/schema.svg)

Read the marker beside each table as how many of that table can occur per opposite row. A circle permits zero, one bar denotes one and the fork denotes many. PICKUP implements the conceptual relationship as its own relation.

|Parent|Children per parent|Requirement for each child|
|---|---|---|
|DONOR|0..1 RESTAURANT and 0..1 EVENT_HALL, exactly one in the app|One matching donor and type|
|DONOR|0..N DONATION|Exactly one donor|
|DONATION|1..N FOOD_ITEM|One identifying owner, with item_no unique within it|
|DONATION|0..N CLAIM|One donation, at most one non-cancelled claim per donation|
|NGO|0..N CLAIM|Exactly one NGO|
|NGO|0..N VOLUNTEER|Exactly one NGO|
|CLAIM|0..1 PICKUP|Exactly one claim|
|VOLUNTEER|0..N PICKUP|Exactly one volunteer from the claimant|
|NGO|0..N APP_USER|One organization for NGO users, zero for admins|

Application creation supplies the donor and item minimums. See [database design](DATABASE_DESIGN.md) for the distinction between SQL and application enforcement. Run `python scripts/diagrams.py` to regenerate both SVGs. In Database Lab, expand Design explorer and use the zoom controls.
