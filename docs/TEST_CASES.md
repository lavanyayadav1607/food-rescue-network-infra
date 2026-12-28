# Validation record · 28 December 2026

## Executed locally

On macOS 26.7.3 arm64, Python 3.13.13, Flask 3.1.3, Flask-WTF 1.3.0, WTForms 3.3.2, PyMySQL 1.2.4, MySQL Community Server 8.4.13, React 19.3.1, pytest 9.2.0 and Chrome through Playwright 1.66.1.

The combined run used the following command in a Unix shell. On Windows run the two pytest commands in the README separately.

```bash
python -m pytest -q --tb=short tests/test_*.py tests/browser_walkthrough.py
```

**Initial local result — 42 passed in 7.37s**. The suite consists of 41 pytest cases and one end-to-end browser test. The supplied report's MariaDB results are independent of this run. The [captured output](evidence/pytest.txt) is retained.

|Checks|Count|Outcome and source|
|---|---:|---|
|UT-01–04, EC-02, ST-06|5|[Auth](https://github.com/lavanyayadav1607/food-rescue-network-api/blob/b713f909bba0b36a480c5c83c02926a1402dacd4/tests/test_auth.py) passed registration, salted hash, duplicate username rollback, duplicate phone, bad password, rate limit, admin access, profile, password and logout.|
|UT-05–06, ST-01–03/08|6|[Donor](https://github.com/lavanyayadav1607/food-rescue-network-api/blob/b713f909bba0b36a480c5c83c02926a1402dacd4/tests/test_donors.py) passed creation, update, type integrity, duplicate subtype rollback, invalid inputs and deletion restrictions.|
|EC-03–06, ST-05/07, report p.26|9|[Donation](https://github.com/lavanyayadav1607/food-rescue-network-api/blob/b713f909bba0b36a480c5c83c02926a1402dacd4/tests/test_donations.py) passed multi-item post, edit and delete, mixed diet, FK, NULL, decimal, empty list, negative quantity, expiry and rollback.|
|ST-04/10/11, EC-08|4|[Claim](https://github.com/lavanyayadav1607/food-rescue-network-api/blob/b713f909bba0b36a480c5c83c02926a1402dacd4/tests/test_claims.py) passed claim, duplicate, cancellation, reclaim, history retention, expiry, overdue, daily limit and transitions.|
|EC-07 and expanded races|3|[Concurrency](https://github.com/lavanyayadav1607/food-rescue-network-api/blob/b713f909bba0b36a480c5c83c02926a1402dacd4/tests/test_concurrency.py) passed two NGOs for one donation, one NGO with one remaining slot for two offers and expiry during a lock wait.|
|ST-09|3|[Pickup](https://github.com/lavanyayadav1607/food-rescue-network-api/blob/b713f909bba0b36a480c5c83c02926a1402dacd4/tests/test_pickups.py) passed correct and repeated pickup, cancelled claim, wrong volunteer, forged transition, volunteer CRUD and protected history.|
|CO3 and matching|4|[Reports](https://github.com/lavanyayadav1607/food-rescue-network-api/blob/b713f909bba0b36a480c5c83c02926a1402dacd4/tests/test_reports.py) passed two-item totals, zero denominators, CSV, invalid range, IST midnight boundaries and matching eligibility.|
|UT-07, EC-01 and security|7|[Access and errors](https://github.com/lavanyayadav1607/food-rescue-network-api/blob/b713f909bba0b36a480c5c83c02926a1402dacd4/tests/test_security.py) passed invalid CSRF, wrong role, cross-NGO requests, parameter binding, public redaction, fixed SQL catalog, denied reader privileges, empty results, dashboards and simulated connection failure.|
|CO5 browser integration|1|[Chrome](https://github.com/lavanyayadav1607/food-rescue-network-api/blob/b713f909bba0b36a480c5c83c02926a1402dacd4/tests/browser_walkthrough.py) passed a three-session handover plus mobile registration using real forms and CSRF, React controls, charts, CSV and a live Lab race.|

## Database evidence

* The [fixture](https://github.com/lavanyayadav1607/food-rescue-network-api/blob/b713f909bba0b36a480c5c83c02926a1402dacd4/tests/conftest.py) checks database and current account before child-first row cleanup. All destructive fixtures use food_rescue_network_test. Direct HTTP tests normally disable CSRF for business-case isolation. A separate invalid-token test and the browser walkthrough exercise CSRF.
* In a recorded CLI race, MySQL connections 389 and 390 were both pending before the shared lock was released. NGO A committed in 186.24 ms, NGO B received the duplicate message in 186.53 ms and one ACTIVE claim remained on donation 5 with status CLAIMED. The observed times include the deliberate 180 ms gate. These are not throughput benchmarks. The [browser capture](screenshots/concurrency.png) records a separate run.
* The combined schema, verification SQL and ten demo queries ran in the official MySQL client with exit code 0. The seven named views and one effective-state view returned data. EXPLAIN chose idx_donation_open for 26 estimated rows. See [SQL notes](SQL_QUERIES.md).
* Fresh-install rehearsal used an extracted archive, a second empty socket-only MySQL data directory and the same Python environment. The initializer generated .env and installed three schemas. Admin creation, seeding and repeat initialization preserved 100 offers and 48 completed rescues. The restricted web account created a donor, posted an offer, claimed it and recorded pickup. A separate race returned one winner. The temporary rehearsal instance was then stopped and removed.
* Before user changes, 100 posts included 26 available, 10 claimed, 48 completed and 16 expired. The metrics were 48.0% rescue success, 16.0% expiry and 82.8% claim completion from 48 of 58 non-cancelled claims. Seed rows are fictional.

## Browser evidence and limitations

The second responsive sweep observed zero page overflow for the tested pages at 320, 375, 390, 768, 1024, 1161, 1200, 1280, 1366 and 1440 CSS pixels. The sweep recorded no browser script or HTTP errors. The homepage took 96 ms and the report page 59 ms to navigate and resolve fonts on this local machine. See [navigation timings](evidence/browser.txt). These are sample observations with a warm local server. Screenshots reflect the state at capture. A desktop Chrome viewport emulates width only. Physical mobile devices, Windows, Linux, alternative browsers, assistive-technology certification, sustained load, forced crash recovery and public hosting were outside this initial test run.

## Findings corrected during the build

The first experiment required an unnecessary update privilege for the observer. A shared read lock gave the correct contention. The seventh query used a reserved alias and was renamed. Both dashboards initially failed when a shared activity macro was removed during React integration. Restoring it and testing both pages resolved the issue. The first 37-case run reported 24 WTForms tuple deprecations. SelectChoice removed them. The first browser assertion expected a chart in an empty schema. The corrected walkthrough checks the empty chart container and requires a real canvas after a pickup. A 1–9 px artwork overflow disappeared after local clipping. See [development record](ACTIVITY.md).

## Final packaging checks

The browser test additionally compared each rendered Chart.js dataset with the analytics API after pickup. A separate [guest and print check](evidence/browser-final.txt) opened all 15 distinct homepage links, confirmed nine populated charts in the seeded app and exercised both diagram sliders. The first print preview clipped canvases. The revised [six-page A4 sample](evidence/sample-report.pdf) shows the nine plots and all six report sections. The [fresh installation transcript](evidence/clean-install.txt) includes a separate observed race.

## 2026-12-28 · AWS rollout and regression checks

The first sandbox run hit a local socket permission error. With access to the isolated test database, all 44 non-browser cases passed and the Chrome walkthrough raised the count to 45. The independent-origin regression added a further case. The [final combined run](evidence/pytest-deployment.txt) passed **46 tests in 14.30 s**, including [four deployment checks](https://github.com/lavanyayadav1607/food-rescue-network-api/blob/b713f909bba0b36a480c5c83c02926a1402dacd4/tests/test_deployment.py). Ruff and shell syntax checks passed.

|Environment|Observed result|
|---|---|
|AWS configuration|One new Mumbai t3a.micro, standard credits, encrypted 12 GiB disk, IMDSv2 required. Instance, system and storage checks passed. No AWS profile was attached to the app.|
|Certificate|Both SANs verified, initial expiry 2027-03-28. Certbot renewal simulation succeeded. Scheduled renewal and deploy hook configured. Actual future renewal is pending.|
|DNS and HTTPS|The registry listed the new delegation. Google and Cloudflare returned the new IPv4 address for both names. Mumbai returned HTTP 308 to the matching HTTPS host and 200 for both /food pages. The Mac resolved www, while its resolver still failed for the apex. Chrome displayed the homepage through www.|
|Authentication and API|Ran against www with the Mac resolver and against the apex with the AWS IPv4 address pinned and full TLS hostname verification. Both returned 200 for readiness, React assets and public pages. Verified Secure, HttpOnly and SameSite cookie flags, bad CSRF 400, guest API 401, NGO crossing into admin 403 and logout invalidation. Signed in as admin and ngo1, checked nine chart datasets, all ten Lab queries and NGO notifications.|
|Database|Observed 11 accounts, 20 donors, 10 NGOs, 30 volunteers, 100 donations, 200 food items and 48 completed donations. The isolated two-client race committed one claim. MySQL reported skip_networking=1. The remote schemas exclude the local test database.|
|Resilience|A controlled reboot changed the kernel boot ID. During startup HTTP timed out and briefly returned 502. MySQL became ready before Gunicorn. All three services and both timers returned automatically. All 100 donations remained. The subsequent service restart and dual-host rollout passed readiness again.|
|Resources|After the final functional checks the machine reported 378 MiB available, 6.9 GiB free disk, zero swap use and about 80 MiB web service peak memory. These are observations during a small demonstration. Sustained load was not measured.|
|Backup|The initial gzip integrity check passed. Dump contents included ten tables, six routines and six triggers. The updated release also completed a backup. The files and environment are root-owned mode 0600. No full restore drill or offsite replication has been performed.|

The local browser walkthrough exercises writes against the isolated test schema. Public checks used read operations, authenticated sessions and one isolated Lab race. They did not modify the 100 main demo donations. See the [operations guide](AWS.md) for coverage limits.

## 2026-12-28 · Laptop package

A macOS arm64 trial extracted the ZIP into a path containing a space, created a new Python 3.13 virtual environment and installed the declared dependencies. A separate loopback MySQL 8.4.13 instance used a nonstandard port. A bad setup password left no credential file. The correct password installed all three schemas, generated eleven local logins and seeded 100 donations. The setup password was absent from .env. A repeat start preserved the same settings, logins and row count. An independent copy refused to overwrite existing project names.

The extracted server returned a successful health result, the React bundle and both dashboards after CSRF-protected sign-in. The [extracted standard suite](evidence/laptop-install.txt) passed 45 tests. The [full local run](evidence/pytest-laptop.txt) passed 46 including the opt-in Chrome walkthrough. An earlier server process on this Mac predated the readiness endpoint and returned HTTP 404 for it. Refreshing that local process loaded the current routes and returned 200 on home, login and readiness.

Checked the macOS shortcut syntax and reviewed three rendered A4 pages. Fresh Windows and Linux laptop installations, OS-specific double-click behavior and a MySQL service managed by a Windows installer have not been exercised. The test used a local disposable server, without copying the AWS database.

## 2026-12-28 · Infrastructure verification

The optional [CloudFormation template](../deploy/aws/instance.yaml) passed the AWS ValidateTemplate API syntax check with five input parameters. No stack was created. Resource provisioning, replacement behavior and a full rollout from this template remain untested. The live deployment was provisioned separately.

## 2026-12-28 · Four-component assembly

The three component Git histories were read at the revisions recorded in components.json. The UI's lockfile build reproduced the bundled JavaScript and license notice byte for byte. A local archive assembled from the four repositories passed the [clean installation check](evidence/assembled-install.txt), including real MySQL, negative login, existing schema detection, rerun preservation, two HTTP dashboard logins and 45 standard tests. ZIP path inspection verified the executable macOS scripts and Windows CRLF batch files. Cross-repository links were mapped to local paths for offline use.

The source-to-package comparison revealed that an unanchored Repositories/ ignore pattern also matched the Python app/repositories folder on a case-insensitive Mac. The API commit already contained both Python files. Anchoring the pattern to the workspace root protects the combined source tree too. Assembly from local Git histories and public download from GitHub are separate operations.
