# Food Rescue Network · 1BCS303
BMS Institute of Technology & Management · VTU · Semester III · 2026–27

## CO1 · Problem and scope
Calls and scattered messages can promise the same surplus to two organizations. Collect a single offer from a restaurant or event hall, publish it through an administrator, allow one NGO to claim the whole offer before expiry and document who collected it. Keep previous cancellations visible. SDG 9 is primary because the shared transaction record supplies coordination infrastructure. SDGs 2 and 12 describe the hunger and waste goals. Weight, packs and plates stay separate. These records cannot establish meals served.

## Traceability and implementation plan · 2026-12-28
The 50-page supplied report establishes the entities, relationships and rubric. The implementation request adds richer screens, isolated labs and explicit MySQL testing. Original screenshots and historical MariaDB results are reference material only.

|Phase / report pages (printed)|Criterion and required outcome|Implementation target|Acceptance evidence|
|---|---|---|---|
|1 · 1–4|CO1 requirements, roles and limits|This matrix, README|Trace to UT, ST and EC cases|
|2 · 9–16, 22–23|CO2/3/4 ten tables, weak items, disjoint donors, live uniqueness, locks|database/01 through 05, Lab diagrams|constraints, expiry, capacity and two-session tests|
|3 · 5–8, 17–23|CO5 Flask, parameter binding, hashed access, atomic forms|app/db.py, routes, services|registration rollback, permissions and CSRF|
|4 · 27|CO1/5 public live counts, availability, authentication|public and auth templates|browser checks, public address privacy|
|5 · 28–33|CO5 donor and donation CRUD, claim, cancellation, volunteer, pickup|Admin and NGO workspaces|ST-01–11, ownership and expiry checks|
|6 · 19–21, 33–34|CO3 aggregates without item fanout, exports and trends|reports and SQL views|known totals, date bounds and EXPLAIN|
|7 · 9–23|CO2/3/4 Lab, ER, schema, normalization, race|Database Lab, scripts, docs|run every preset, inspect final race state|
|8 · 2, 26, 35|CO1/5 filters, matches, timelines, alerts|food cards and claim detail|one card per offer, mixed diet and stale page checks|
|9 · 24–26|CO5 regression and performance|tests, docs/TEST_CASES.md|independent MySQL schema and browser|
|10 · rubric ii–iii|CO1–5 evaluation material|README and docs|screenshots, guide and viva|

Target a local single server, i3 equivalent, 4 GB RAM, 10 GB free, browser and keyboard, Python 3.11+, MySQL 8.4 InnoDB, VS Code and Workbench on macOS, Windows or Linux. Aim for common pages under two seconds with 100 offers. Use accessible responsive controls, offline assets, parameter binding, short transactions and explicit errors. No donor or volunteer accounts. NGO identity, food condition and licence authenticity are outside this system's verification capabilities.

## 2026-12-28 · Final VTU evaluation mapping

|Rubric item|Source and database evidence|Screen or artifact|
|---|---|---|
|CO1 problem, functional and non-functional requirements, report quality|This analysis, [installation](../README.md) and [limits](ARCHITECTURE.md)|[Homepage](screenshots/home.png), [registration](screenshots/registration.png) and [demo](DEMO_GUIDE.md)|
|CO2 attributes, notation, cardinality, schema completeness|[DDL](https://github.com/lavanyayadav1607/food-rescue-network-db/blob/cee189e53cfa94dddfff44fdde91d8ce2097a35a/database/01_schema.sql), [Chen and Crow’s Foot](ER_DIAGRAM.md), [DFD](ARCHITECTURE.md)|[Lab](screenshots/database-lab.png) and [data dictionary](DATABASE_DESIGN.md)|
|CO3 SQL, joins, subqueries, aggregates, optimization and edge cases|[Presets](https://github.com/lavanyayadav1607/food-rescue-network-db/blob/cee189e53cfa94dddfff44fdde91d8ce2097a35a/database/07_demo_queries.sql), [indexes](https://github.com/lavanyayadav1607/food-rescue-network-db/blob/cee189e53cfa94dddfff44fdde91d8ce2097a35a/database/02_indexes.sql), [views](https://github.com/lavanyayadav1607/food-rescue-network-db/blob/cee189e53cfa94dddfff44fdde91d8ce2097a35a/database/03_views.sql), [trigger rules](https://github.com/lavanyayadav1607/food-rescue-network-db/blob/cee189e53cfa94dddfff44fdde91d8ce2097a35a/database/04_triggers.sql), [procedures](https://github.com/lavanyayadav1607/food-rescue-network-db/blob/cee189e53cfa94dddfff44fdde91d8ce2097a35a/database/05_procedures.sql)|[Query output](screenshots/sql.png), [reports](screenshots/reports.png) and [race](screenshots/concurrency.png)|
|CO4 1NF–3NF, redundancy, PK, FK and referential integrity|[Dependencies and anomalies](NORMALIZATION.md), [schema](https://github.com/lavanyayadav1607/food-rescue-network-ui/blob/c45c9c8f80af76e34a7c7e5756e2ec48a0b26198/app/static/images/schema.svg) and [tests](TEST_CASES.md)|Database Lab → Design explorer → Normalization|
|CO5 integration, CRUD, design and error handling|[Database adapter](https://github.com/lavanyayadav1607/food-rescue-network-api/blob/b713f909bba0b36a480c5c83c02926a1402dacd4/app/db.py), [routes](https://github.com/lavanyayadav1607/food-rescue-network-api/tree/b713f909bba0b36a480c5c83c02926a1402dacd4/app/routes), [React](https://github.com/lavanyayadav1607/food-rescue-network-ui/tree/c45c9c8f80af76e34a7c7e5756e2ec48a0b26198/app/frontend), [Jinja](https://github.com/lavanyayadav1607/food-rescue-network-ui/tree/c45c9c8f80af76e34a7c7e5756e2ec48a0b26198/app/templates), [errors](https://github.com/lavanyayadav1607/food-rescue-network-api/blob/b713f909bba0b36a480c5c83c02926a1402dacd4/app/errors.py) and [Chrome test](https://github.com/lavanyayadav1607/food-rescue-network-api/blob/b713f909bba0b36a480c5c83c02926a1402dacd4/tests/browser_walkthrough.py)|[Admin overview](screenshots/overview.png), [editor](screenshots/editor.png), [NGO discovery](screenshots/discovery.png), [pickup](screenshots/pickup.png)|

## 2026-12-28 · Cloud extension

The owner requested always-on access at vikrota.com and www.vikrota.com with fictional data. The latest instruction requires a new small Mumbai instance. The earlier shared-server option is superseded. Plan and acceptance checks cover dedicated capacity, isolated credentials, DNS, TLS, application readiness, role separation, restart behavior and bounded local backups. See [deployment design](AWS.md), [activity](ACTIVITY.md) and [tests](TEST_CASES.md).

## 2026-12-28 · Laptop distribution and repository ownership

Provide the complete application and an illustrated installation guide for another laptop. Keep the React and Jinja sources in UI, Python service and tests in API, and SQL definitions in DB. Infra owns installation, packaging, deployment configuration and all documentation. Validate the assembled tree with fresh credentials, a clean local MySQL instance, an existing-name collision, a repeat run and both user roles. Record local verification separately from GitHub publication. See [quick start](../README.md#quick-start) and [validation](TEST_CASES.md).
