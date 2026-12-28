# Development record and implementation tracker

## 2026-12-28 · Baseline
Phase 1 complete. Empty Git workspace, no MySQL server found, local port 5000 held by Control Center. Reviewed the full report including the Chapter 6 multi-item duplication defect and the Wix Author (Dreamy) reference. Plan and mapping in [requirements](REQUIREMENTS.md). Phases 2–10 pending validation. Keep assessment and demo schemas separate from application data.

## 2026-12-28 · Implementation and validation

|Phase|Implementation status and rationale|Evidence|
|---|---|---|
|2 Database|Implemented ten relations on MySQL 8.4.13. Preserve cancellation history with a virtual unique key, fix server-local day boundaries and use a common lock order.|[Design](DATABASE_DESIGN.md), [tests](TEST_CASES.md)|
|3 Backend|Implemented separate blueprints, validated forms, scope checks, explicit transactions and generated credentials for local accounts.|[Architecture](ARCHITECTURE.md)|
|4 Website|Created original local imagery and SVG identity. Kept contact a labelled placeholder. Public filters and responses withhold street details.|[Home](screenshots/home.png), [assets](ASSETS.md)|
|5 Dashboards|Implemented admin and NGO CRUD and role-aware operations. The user selected React with Jinja shells and Flask APIs during the build. Kept URL and session ownership in Flask.|[Overview](screenshots/overview.png), [discovery](screenshots/discovery.png)|
|6 Analytics|Implemented filtered cohorts, nine Chart.js panels, six report tables, separate-unit totals, print styles and CSV.|[Query notes](SQL_QUERIES.md)|
|7 Academic Lab|Implemented preset catalog, metadata, diagrams, normalization and two-connection race. MySQL denied FOR UPDATE to the gate holder. FOR SHARE preserved blocking with fewer privileges.|[Lab evidence](screenshots/concurrency.png)|
|8 Enhancements|Implemented explainable recommendations, on-open alerts, server-anchored countdowns, scope-aware history and responsive controls.|[NGO](screenshots/ngo.png)|
|9 Tests|Fixed SQL alias, missing activity macro, choice deprecations, overly strict empty-chart assertion and overflow. Tested real MySQL, restricted accounts and Chrome. Verified installation from an extracted source copy.|[Results and limits](TEST_CASES.md)|
|10 Documentation|Completed the installation guide, diagrams, SQL, normalization, rubric mapping, 15 screenshots, nine-minute walkthrough and 45 questions.|[README](../README.md)|

At the end of the initial build, validation covered the local academic application only. The separate cloud phase below followed a later request.

## 2026-12-28 · Final review

An extracted copy initialized successfully on a second fresh MySQL instance. The final browser walkthrough also compared Chart.js datasets with the analytics API. The first A4 export clipped desktop canvases and repeated a fixed skip link. A print-only resize, margins and table-header rules corrected the layout. Visually inspected all six pages of the [revised PDF](evidence/sample-report.pdf). Rechecked public links, zoom controls and guest widths in [Chrome](evidence/browser-final.txt). See [test record](TEST_CASES.md) for the scope of the local checks.

The post-print regression run passed all 42 cases in 7.37 seconds. Verified all 11 local demo sign-ins against their stored hashes and checked the source archive for the generated application and database credentials.

## 2026-12-28 · Dedicated AWS deployment

|Stage|Status and evidence|
|---|---|
|Scope and design|Complete. The owner's later instruction superseded the proposed shared host. AWS command history showed only the read-only assessments on the existing instance. No application, packages or DNS targets were installed there. See [requirements](REQUIREMENTS.md) and [design](AWS.md).|
|Compute|Complete. AWS rejected ARM capacity requests in all Mumbai zones and automatic placement. The price lookup supported a single 1 GiB t3a.micro. Verified its public key through EC2 console output before transferring the allowlisted release.|
|DNS and TLS|Complete at the registry, Route 53 and server. The original nameservers refused requests. New delegation, two A records and the two-name certificate passed public checks. Local apex resolution was still pending at handoff.|
|Application and data|Complete. Created independent runtime secrets and fictional accounts. Moved the one-time account handoff from tmpfs to the Mac's encrypted file over SSH, then removed the temporary server copy. Database roles and the separate race schema were verified.|
|Recovery|Complete for service startup. The first backup precheck used a wildcard outside the privileged shell. It stopped before reboot. Expanding it inside the protected directory allowed the integrity check and reboot test to pass. Gunicorn 27 attempted to create an optional control socket in a nonexistent home. Disabling it cleared the warning without relaxing filesystem protections.|
|Usability|The initial redirect from www depended on the apex resolving. The Mac still failed that lookup. Release r2 preserves the incoming hostname, trusts only the two exact domains and retains host-only secure cookies. Both sign-in flows and the complete local suite passed. See [validation record](TEST_CASES.md).|
|Handoff|Complete. Revoked the temporary SSH ingress rule. The dedicated security group showed TCP 80 and 443 only. Post-removal checks returned status ok for both health endpoints and HTTP 200 for the www homepage. The Mac still required the www name without an IP override.|

## 2026-12-28 · Laptop export and four-repository build

|Stage|Status and evidence|
|---|---|
|Portable installation|Implemented a common Python launcher and Windows/macOS shortcuts. The manual workflow required several password prompts and virtual environment activation. The launcher creates the environment and credentials on the target laptop. The existing private Mac MySQL shortcut remains usable.|
|Data safety|A clean install checks for an existing project before DDL. A failed MySQL login created no .env. A repeat start kept the original 11 accounts and records. A second copy stopped on a naming conflict. See [clean laptop check](evidence/laptop-install.txt).|
|Credential handoff|The first verifier parsed the viewer’s trailing blank line as a twelfth record. Corrected the extra newline and fixed the helper encoding to UTF-8 for Windows. Rechecked the eleven accounts and both dashboard logins.|
|Documentation|The first PDF print preview overlapped two footers. Shorter copy and adjusted spacing left visible clearance above all three footers. Inspected each rendered page of [the guide](../START-HERE.pdf).|
|Repository split|Keep the existing Flask paths after assembly. Store full component commits in components.json. Build from Git archives to keep ignored state, accounts and deployments out of the ZIP. The infrastructure checkout owns the installer, documentation and deployment procedures. See [build instructions](../README.md#build-from-the-four-git-repositories).|
|Infrastructure reuse|The original rollout used operator-local IDs. The optional CloudFormation template parameterizes networking and key selection, limits SSH to a single address during maintenance and leaves DNS unchanged. AWS syntax validation passed. No stack was launched.|
|Assembly verification|The independently built React bundle matched the package. Source comparison found a case-insensitive ignore collision affecting app/repositories in the combined workspace. Anchored the workspace exclusions. A rebuilt archive passed the [fresh installation trial](evidence/assembled-install.txt). Source verification establishes a local build only.|
