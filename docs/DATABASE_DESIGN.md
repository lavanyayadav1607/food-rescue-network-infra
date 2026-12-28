# MySQL design and evidence · 2026-12-28

Read [ER diagrams](ER_DIAGRAM.md), [normalization](NORMALIZATION.md), [DDL](https://github.com/lavanyayadav1607/food-rescue-network-db/blob/cee189e53cfa94dddfff44fdde91d8ce2097a35a/database/01_schema.sql), [triggers](https://github.com/lavanyayadav1607/food-rescue-network-db/blob/cee189e53cfa94dddfff44fdde91d8ce2097a35a/database/04_triggers.sql), [procedures](https://github.com/lavanyayadav1607/food-rescue-network-db/blob/cee189e53cfa94dddfff44fdde91d8ce2097a35a/database/05_procedures.sql) and [tests](TEST_CASES.md) together. The supplied report pp. 9–23 gives the baseline. Lowercase SQL names avoid platform-specific table lookup differences.

## Data dictionary

|Relation|Key and attributes|Integrity and meaning|
|---|---|---|
|donor|donor_id PK, name, phone U, address, donor_type|Restaurant or event hall. Unique pair (donor_id, donor_type) supports composite references.|
|restaurant|donor_id PK, donor_type, fssai_no U|Composite FK to donor, fixed RESTAURANT. Fourteen digits stored as characters preserve leading zeroes.|
|event_hall|donor_id PK, donor_type, seating_capacity|Composite FK to donor, fixed EVENT_HALL. Capacity > 0.|
|donation|donation_id PK, donor_id FK, posted_at, expires_at, status|One donor per offer. Expiry must follow posting. Defaults to AVAILABLE.|
|food_item|PK (donation_id FK, item_no), item_name, quantity, unit, is_veg|Weak entity. Positive item number and DECIMAL(8,2) quantity. Boolean limited to 0 or 1. Deleting an eligible parent cascades.|
|ngo|ngo_id PK, name, phone U, area, daily_capacity|Positive limit counts whole claims on an IST day.|
|volunteer|volunteer_id PK, ngo_id FK, name, phone U|One NGO. A pickup blocks deletion.|
|claim|claim_id PK, donation_id FK, ngo_id FK, claimed_at, claim_status, live_donation U|The generated virtual integer is NULL on cancellation and donation_id otherwise. Multiple NULLs permit cancelled history.|
|pickup|claim_id PK and FK, volunteer_id FK, picked_up_at|The claim key permits at most one pickup. Both parent references restrict deletion.|
|app_user|user_id PK, username U, password_hash, role, ngo_id FK|Only ADMIN may have NULL ngo_id. NGO requires an existing organization.|

U means unique. The nullable NGO reference and generated expression are the only optional values. Each unique phone applies within its own relation. Keep addresses in the form “Street, Locality, Bengaluru”. The public listing uses the penultimate comma-delimited component when it contains letters and spaces. Other address shapes can hide the locality. The administrator must review the structure before publishing.

## Allocation protocol

1. Flask reads the signed session user ID, then loads role and NGO from MySQL. A changed browser field cannot transfer ownership. The application checks the use-by time before submitting a write.
2. On an idle connection, sp_claim_donation begins a transaction and locks the requested donation, then the NGO by primary key with SELECT FOR UPDATE. Another NGO waits on the same donation. Two offers for one NGO serialize at the NGO row.
3. MySQL samples the UTC session clock after lock waits with SYSDATE. The first consistent read for the current day occurs after the NGO lock. Count non-cancelled claims in the half-open UTC interval for the current IST day. A picked-up claim still counts. A cancellation releases its slot for that original day.
4. An unavailable, expired, missing, empty or over-capacity offer signals SQLSTATE 45000. An exit handler rolls back and resends the error. The before-insert trigger enforces the state, time and limit for inserts. The generated unique key is a second invariant even if a writer races. The after-insert trigger changes the donation to CLAIMED. Only then does the procedure commit.
5. Cancellation and pickup first resolve ownership and lock the donation, NGO and active claim in the same order. Pickup locks the chosen volunteer and rechecks expiry. The trigger checks membership before insert. The pickup trigger changes the claim to PICKED_UP, and the claim trigger changes the donation to COMPLETED. A second insert fails by state and by the pickup key.
6. Cancellation leaves the row as CANCELLED. The trigger restores AVAILABLE while time remains and sets EXPIRED otherwise. The original report has no cancellation clock. The timeline identifies this missing timestamp explicitly.

```mermaid
stateDiagram-v2
  [*] --> AVAILABLE
  AVAILABLE --> CLAIMED: successful claim
  AVAILABLE --> EXPIRED: use-by time
  CLAIMED --> COMPLETED: handover before use-by
  CLAIMED --> AVAILABLE: cancel before use-by
  CLAIMED --> EXPIRED: cancel overdue claim
```

An overdue claim is still ACTIVE on a CLAIMED donation. OVERDUE is a display stage. This preserves accountability, blocks a late pickup and permits cancellation. The admin overview counts overdue in active totals. The Active and Overdue tabs separate them. Time-dependent views hide expired availability immediately. A POST action named Mark expired calls sp_expire_donations to persist unattended expiry. No GET writes, no background scheduler and no silent history deletion.

## Time, roles and enforcement limits

Every application connection sets its time zone to +00:00. Stored DATETIME values represent UTC. Display uses Asia/Kolkata, UTC+05:30. For example 21 May 2026 spans 20 May 18:30:00 UTC inclusive to 21 May 18:30:00 UTC exclusive. That example is a regression fixture. Reporting and capacity work on any date. Use default MySQL SYSDATE semantics and InnoDB REPEATABLE READ. Set the same UTC session in Workbench. The offline seed loader uses SET timestamp for historical events and resets it before commit, preserving triggers.

|Boundary|Enforcement|
|---|---|
|InnoDB|Domains, FKs, uniqueness, disjoint subtype, item ownership, active uniqueness and one pickup|
|Procedure and trigger|Lock order, capacity, stale expiry, ownership, volunteer compatibility, terminal transitions and state updates|
|Flask transactions|At least one line per post, one subtype per donor, NGO with account, immutable donation contents after any claim, confirmation and browser ownership|
|Operations|Administrators supply truthful addresses and expiry. NGO administrators choose capacity. No external validation of licences or food condition.|

Use the procedures for all allocation writes. Privileged direct SQL can omit a subtype, create an empty parent or change a stored status. The web account has no direct claim or pickup writes. Direct trigger checks alone cannot serialize an arbitrary privileged caller's pre-existing transaction snapshot. The unit of concurrency tested here is the stored procedure. Deadlocks and timeouts roll back and surface a retry message without automatic resubmission.

## ACID in the demo

**Atomicity** is observable when a duplicate username rolls back its newly inserted NGO or an invalid second line leaves no parent. **Consistency** comes from foreign keys, checks, triggers and the live key. **Isolation** is observable in the two-client race and the separate capacity test. **Durability** is observable by reading the committed winner over a different connection. A power-loss experiment was outside this test run.

## Accounts and installation

The setup account creates objects and remains the routine definer. Keep it available. The runtime account has SELECT and SHOW VIEW, limited writes and EXECUTE on public procedures. The dedicated reader has SELECT and SHOW VIEW on approved tables and views except app_user. Browser input chooses an integer from the fixed list. sp_lab_objects discloses names without granting TRIGGER or DDL. The race account inserts fixtures and executes allocation only in the race database. A distinct test account can clear rows only in the test schema. Existing users retain their existing passwords and grants. Start with unused dedicated account names on a trusted local server.

## Report clarifications

The report used MariaDB for earlier tests and a claim_food wrapper. Here the target is real MySQL 8.4, sp_claim_donation handles the claim, and sp_cancel_claim, sp_record_pickup and sp_expire_donations complete its lifecycle. lock_active_claim and sp_lab_objects are internal helpers. The reserved identifier LINES in an initial Lab alias caused MySQL 1064 and became item_lines. The seven requested views plus vw_donations avoid repeating effective expiry logic. React, in-app alerts, reports, recommendations, lab experiments and separate schemas add no core entities. The demonstration scripts keep all three schemas structurally identical.
