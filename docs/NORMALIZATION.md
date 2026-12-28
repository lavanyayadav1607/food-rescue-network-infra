# CO4 · From a donation sheet to 3NF

## Worked example

Suppose a sheet contains offer 7, donor 3 called Grove, expiry 14:00 and one cell containing “Idli 20 pieces, Dal 2 kg”. A second offer from Grove repeats its contact details.

**1NF** gives every attribute an atomic value. In the following rows the key is (donation_id, item_no).

|Donation|Line|Donor|Name|Use by|Item|Quantity|Unit|
|---|---|---|---|---|---|---|---|
|7|1|3|Grove|14:00|Idli|20|pieces|
|7|2|3|Grove|14:00|Dal|2|kg|

**2NF** removes partial dependencies. The item depends on both key parts. Donor ID and expiry depend only on donation_id. Keep the two FOOD_ITEM rows and move the shared attributes into a single DONATION row. Changing the deadline now takes one write.

**3NF** removes the transitive dependency donation_id → donor_id → donor name. Store donor 3's details once in DONOR. DONATION references 3. A similar issue would arise if CLAIM contained both volunteer_id and ngo_id. Since a volunteer has one NGO, store volunteer_id in PICKUP and use a trigger to check the match. This also avoids empty pickup columns in open claims.

## Functional dependencies

|Determinant|Determines|
|---|---|
|donor_id, or alternate key donor.phone|name, phone, address, donor_type and the other key|
|restaurant.donor_id, or fssai_no|restaurant identity and fixed discriminator|
|event_hall.donor_id|seating_capacity and fixed discriminator|
|donation_id|donor_id, posted_at, expires_at, status|
|donation_id together with item_no|item_name, quantity, unit, is_veg|
|ngo_id, or ngo.phone|name, phone, area, daily_capacity and the other key|
|volunteer_id, or volunteer.phone|ngo_id, name, phone and the other key|
|claim_id|donation_id, ngo_id, claimed_at, claim_status|
|pickup.claim_id|volunteer_id, picked_up_at|
|user_id, or username|password_hash, role, ngo_id and the other key|

A phone is unique within its table. A name is never a key. live_donation cannot identify historical rows because cancelled rows have NULL. The non-cancelled subset is unique per donation.

## Anomalies avoided

* **Insert** — a donor can register through an administrator before offering any food.
* **Update** — editing a donor phone changes one row even if the donor has many donations.
* **Delete** — deleting the last never-claimed donation removes dependent items and preserves the donor. A pickup keeps the volunteer reference protected.

## What “3NF” covers here

The independent business attributes follow the 3NF decomposition above. The physical schema includes two intentional implementation details. The subtype discriminator is a constant repeated for the composite FK. The virtual live_donation column is derived from donation_id and claim_status for conditional uniqueness. Neither is an independent fact to edit. Treating these columns as freely stored attributes would complicate a literal 3NF proof. Donation status materializes lifecycle state for indexing and is synchronized by triggers for claim transitions. The effective expiry view also accounts for passage of time.

Compare the [diagrams](ER_DIAGRAM.md), [SQL constraints](https://github.com/lavanyayadav1607/food-rescue-network-db/blob/cee189e53cfa94dddfff44fdde91d8ce2097a35a/database/01_schema.sql) and the Database Lab normalization explorer.
