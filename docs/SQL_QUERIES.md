# CO3 · SQL practical notebook

## Reproduce the lab

Use MySQL Workbench or the MySQL client. Select food_rescue_network and set the session time zone to UTC. Run the [ten SELECT and EXPLAIN statements](https://github.com/lavanyayadav1607/food-rescue-network-db/blob/cee189e53cfa94dddfff44fdde91d8ce2097a35a/database/07_demo_queries.sql) individually. Database Lab reads the same file at startup and passes a fixed statement to a SELECT-only account. UTC results in the SQL explorer are raw database values. The application converts visible business dates to IST.

|Preset|Question and reasoning|Initial sample rows observed|
|---|---|---|
|1 INNER JOIN|Which donors have an unexpired open offer? Begin with donation, with one donor per ID.|26|
|2 LEFT JOIN|Which claims have a pickup? Keep cancelled and pending rows even with no pickup match.|73|
|3 Nested subquery|Who has never received a claim? NOT EXISTS also includes a donor with no offers.|1|
|4 Aggregate subquery|Who is above average? Divide all claims by all ten NGOs, including those with zero. NULLIF covers an empty directory.|6|
|5 GROUP BY|How many posts per donor? Count only child keys after a left join.|20|
|6 HAVING|Which donors posted at least twice? Filter groups after aggregation.|18|
|7 COUNT, SUM and AVG|What are the per-unit line totals, distinct offers and mean line quantities?|5|
|8 View|What is each NGO's activity and remaining capacity?|10|
|9 EXPLAIN|Which access path did the optimizer choose for open donations?|1|
|10 Units|How much was collected in each unit?|5|

These numbers describe a single run on 28 December 2026. They change as food expires or users edit data. A donor with no offers appears in preset 3. The unclaimed-donor report restricts its population to donors with posted offers in the selected cohort.

## DDL, DML and transactions

The [schema](https://github.com/lavanyayadav1607/food-rescue-network-db/blob/cee189e53cfa94dddfff44fdde91d8ce2097a35a/database/01_schema.sql) creates the owner and weak-item keys. [Indexes](https://github.com/lavanyayadav1607/food-rescue-network-db/blob/cee189e53cfa94dddfff44fdde91d8ce2097a35a/database/02_indexes.sql) are installed only if missing. [Views](https://github.com/lavanyayadav1607/food-rescue-network-db/blob/cee189e53cfa94dddfff44fdde91d8ce2097a35a/database/03_views.sql) implement reusable joins, summaries, effective expiry and quantities. See [trigger and procedure protocol](DATABASE_DESIGN.md).

Run this disposable DML example only on the test schema with a test NGO present and the tests stopped. The session rolls it back.

```sql
USE food_rescue_network_test;
SET time_zone='+00:00';
START TRANSACTION;
SET @org = (SELECT MIN(ngo_id) FROM ngo);
INSERT INTO volunteer (ngo_id, name, phone) VALUES (@org, 'Practice', '0000987001');
SET @v = LAST_INSERT_ID();
UPDATE volunteer SET name='Practice updated' WHERE volunteer_id=@v;
SELECT volunteer_id, name FROM volunteer WHERE volunteer_id=@v;
DELETE FROM volunteer WHERE volunteer_id=@v;
ROLLBACK;
```

Run allocation calls separately because each procedure begins and commits its own transaction. The parameter order is (donation, NGO) for sp_claim_donation, (claim, NGO) for sp_cancel_claim and (claim, NGO, volunteer) for sp_record_pickup. sp_expire_donations takes no arguments. The [concurrency script](../scripts/concurrency_demo.py) supplies valid IDs in the isolated race schema.

## Index evidence and query grain

On the seeded local MySQL 8.4.13 server, preset 9 returned access type **range**, key **idx_donation_open**, estimated **26** rows and “Using where; Using index”. Equality on status followed by a time range fits the key. The primary key is available in the InnoDB secondary index. A different data distribution can change a plan. The NGO/day index narrows the IST claim count. The FK indexes already cover donor and volunteer parent lookups. A name index can help indexed ordering or prefix matches. A substring LIKE pattern can require a scan.

The catalog pages parent IDs before retrieving ordered items with one batched IN query. A vegetarian search excludes any parent with a non-veg item. Report totals operate at donation, claim or line level separately. A distinct offer count is necessary when joining items. Adding DISTINCT to SUM(quantity) would incorrectly discard equal quantities from different items.

## Metric dictionary

Filters select the **posting date** of donations. Today, last 7 days and last 30 days include today. Custom endpoints include both selected dates. The end bound is the next IST midnight. Day and Monday-week buckets display observed dates. Pickups and expiries are charted on event dates within the selected group of offers. The NGO filter selects its non-cancelled ownership to avoid crediting a later pickup to a previous claimant. For all historical cancellations, use the Claims directory and its claim-date filter.

|Rate|Numerator|Denominator|
|---|---|---|
|Rescue success|Completed donations|All posted donations|
|Food expiry|Expired donations|All posted donations|
|Claim completion|Picked-up claims|Active plus picked-up claims|

Multiply by 100. Zero denominator displays zero. Overdue claims remain active until cancellation. The CSV carries the same filters and tables and protects text that could be interpreted as spreadsheet formulas. Quantities are grouped by unit throughout. No meal conversion is assumed.
