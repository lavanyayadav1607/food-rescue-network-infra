# Food Rescue Network · nine-minute faculty demonstration

## Before class

Start MySQL and Flask as described in the [README](../README.md). Have admin, ngo1 and ngo2 ready in three separate browser profiles. Tabs in the same browser profile share their session. Check the clock, an available volunteer and spare daily slots for both NGOs. If old seed offers have expired, post a fresh donation. Keep the [diagrams](ER_DIAGRAM.md), [test evidence](TEST_CASES.md) and [viva](VIVA_QUESTIONS.md) available. The app uses only local assets after installation. Use fictional data.

|Time|Action|Point to explain|
|---|---|---|
|0:00–0:40|Open the home page and scroll to impact.|One food offer used to be promised by telephone to more than one NGO. Read the live MySQL counts. Separate plates from kilograms.|
|0:40–1:35|Log in as admin. Add “Demo Pepper Kitchen”, phone 0009876543, address “7 Demo Road, Hebbal, Bengaluru”, dummy FSSAI 00000000012345. Search for Pepper, edit the street and save.|The donor and restaurant commit together. Composite type FK prevents conflicting subtypes. Change sample values on a repeat run.|
|1:35–2:25|Post 30 pieces of idli and 4 litres of sambar. Choose a use-by time three hours ahead in IST. Open the offer.|Show the owner ID and item numbers. Explain the weak entity, positive quantity and future use-by checks.|
|2:25–3:30|Open Discover Food as both NGOs. Search Pepper and view the same offer in both windows before either claims it. Confirm as ngo1. Now submit the older ngo2 form.|One card covers both items. The second submission is rejected. A browser countdown alone cannot enforce this rule.|
|3:30–4:25|In ngo1, open the active claim. Cancel it and show the Cancelled tab. In ngo2, find the offer again and claim it.|Cancellation leaves a row with a NULL generated key. An unexpired offer becomes available again.|
|4:25–5:10|Open My Volunteers in ngo2. Select an existing volunteer at pickup or add a new one. Open My Claims and confirm Record pickup. Show pickup history.|The pickup FK is also the PK. One transaction confirms volunteer membership and changes both statuses.|
|5:10–6:00|Admin opens the donation timeline, then Analytics & Reports. Filter to today, change donor, export CSV and open print preview.|Review success, expiry and completion denominators. Identify the two item units and one rescue.|
|6:00–7:00|Database Lab, run presets 1, 2, 4, 7 and 9.|Explain INNER JOIN, optional LEFT JOIN, inclusion of zero-claim NGOs in the mean, aggregates by unit and the index selected by EXPLAIN.|
|7:00–7:55|Expand database structure and both diagrams. Zoom in on FOOD_ITEM and PICKUP. Open normalization.|Explain partial keys, total participation, disjoint donor types, 2NF and the transitive donor-name dependency removed in 3NF.|
|7:55–8:40|Open Concurrency demo and run competing claims. Point out both connection IDs, the two outcomes and the persisted row.|The isolated demo holds a shared lock briefly, releases both calls and reads back the winner. Discuss rollback, checks, isolation and commit. Either NGO may win.|
|8:40–9:00|Return to impact and state the project limits.|SDG 9 provides the academic link. Mention SDGs 2 and 12, verification, food safety and future mobile access.|

## Recovery during the demo

* If a claim disappears from Active, check Overdue and cancel it. A completed or expired donation cannot be reused.
* If a form expires, refresh the page and enter the values again. A duplicate phone or FSSAI is a useful integrity demonstration.
* If charts are empty, clear date and ownership filters. Print from Reports. Browser print dialogs vary.
* Use `python scripts/concurrency_demo.py` for the same experiment in the terminal. It creates fresh records in the race database. The [screenshots](screenshots) document an earlier run if presenting without the server.
