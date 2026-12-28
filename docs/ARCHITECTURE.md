# Three-tier design and data flow

## 2026-12-28 · Choice of frontend
The report calls for Flask and Jinja2. The implementation request subsequently selected React components in Flask/Jinja2 shells. Routes, sessions and validation live in one Flask process. The browser needs no separate development server. React owns each interactive subtree. Jinja renders the surrounding navigation, forms and page content and includes escaped JSON for first paint. This avoids maintaining two routing systems while keeping client state local to the components that need it.

[React’s incremental integration guide](https://react.dev/learn/add-react-to-an-existing-project) and [Flask’s JSON and fetch guide](https://flask.palletsprojects.com/en/stable/patterns/javascript/) describe the integration points.

```mermaid
flowchart TB
  subgraph UI[Presentation]
    Browser[Browser] --- Shell[HTML and Bootstrap 5.3 with custom CSS]
    Shell --- React[React components and Chart.js]
  end
  subgraph Server[Application]
    Routes[Flask Blueprints and CSRF] --- Templates[Jinja templates]
    Routes --- Security[Session lookup and authorization]
    Security --- Logic[Forms and services]
    Logic --- SQL[PyMySQL and parameterized SQL]
  end
  subgraph Storage[Data]
    DB[(MySQL 8.4 InnoDB)] --- Rules[Constraints and six triggers]
    DB --- Reads[Eight views and indexes]
    DB --- Actions[Transaction procedures]
  end
  Browser <-->|HTTP forms and HTML| Routes
  React <-->|Same-origin JSON| Routes
  SQL <-->|One request connection| DB
```

## 2026-12-28 · Public request path

On EC2, nginx forwards dynamic requests to one private Gunicorn worker over a Unix socket. Flask renders Jinja page shells, serves the JSON API, authenticates requests and owns CSRF validation. nginx serves the prebuilt React bundle directly. Both layers use the same HTTPS origin. The deployment keeps the requested React interaction model and a single place to manage sessions, routes and form validation. MySQL accepts only local socket connections. See [deployment tests](TEST_CASES.md) and [public server configuration](../deploy/aws/nginx.conf).

## DFD level 0
```mermaid
flowchart LR
  D[Restaurant or hall] -->|Food and use-by details| A[Administrator]
  A -->|Donors, offers and report filters| P((0 Food Rescue Network))
  P -->|Directories, activity and reports| A
  N[NGO] -->|Registration, claim and pickup| P
  P -->|Available food and own history| N
  N -->|Collection instructions| V[Volunteer]
  V -->|Handover confirmation| N
  P -->|Area-only listings and totals| Public[Visitor]
```

## DFD level 1
```mermaid
flowchart LR
  A[Administrator] -->|Login| P1((1 Access))
  N[NGO] -->|Register or log in| P1
  P1 <-->|Account and membership| U[(app_user and ngo)]
  P1 -->|Admin session| P2((2 Publish))
  A -->|Donor and items| P2
  P2 --> D[(donor and subtypes)]
  P2 --> O[(donation and food_item)]
  P1 -->|NGO session| P3((3 Discover and reserve))
  N -->|Search, claim or cancel| P3
  P3 <-->|Availability and status| O
  P3 <-->|Daily limit| U
  P3 --> C[(claim)]
  N -->|Volunteer and confirmation| P4((4 Collect))
  P4 <-->|Membership| V[(volunteer)]
  P4 --> P[(pickup)]
  P4 -->|Claim transition| C
  P4 -->|Completion| O
  O --> P5((5 Analyze))
  C --> P5
  P --> P5
  D --> P5
  P5 -->|Reports| A
  P5 -->|Own impact| N
```

## Code map
|Boundary|Responsibility|Files|
|---|---|---|
|HTTP|Public, auth, admin, NGO and API blueprints|[Routes](https://github.com/lavanyayadav1607/food-rescue-network-api/tree/b713f909bba0b36a480c5c83c02926a1402dacd4/app/routes), [role checks](https://github.com/lavanyayadav1607/food-rescue-network-api/blob/b713f909bba0b36a480c5c83c02926a1402dacd4/app/decorators.py)|
|Views|Jinja components, CSRF forms, accessible shell|[Templates](https://github.com/lavanyayadav1607/food-rescue-network-ui/tree/c45c9c8f80af76e34a7c7e5756e2ec48a0b26198/app/templates), [CSS](https://github.com/lavanyayadav1607/food-rescue-network-ui/blob/c45c9c8f80af76e34a7c7e5756e2ec48a0b26198/app/static/css/site.css)|
|Browser state|Discovery search and view, editor, SQL Lab, alerts, charts|[React source](https://github.com/lavanyayadav1607/food-rescue-network-ui/tree/c45c9c8f80af76e34a7c7e5756e2ec48a0b26198/app/frontend), [shell controls](https://github.com/lavanyayadav1607/food-rescue-network-ui/blob/c45c9c8f80af76e34a7c7e5756e2ec48a0b26198/app/static/js/site.js)|
|Write operations|WTForms and transactions for registration, donor subtypes, items|[Forms](https://github.com/lavanyayadav1607/food-rescue-network-api/blob/b713f909bba0b36a480c5c83c02926a1402dacd4/app/forms.py), [writes](https://github.com/lavanyayadav1607/food-rescue-network-api/blob/b713f909bba0b36a480c5c83c02926a1402dacd4/app/services/writes.py)|
|Read operations|Parent-level paging and batched item retrieval|[Catalog](https://github.com/lavanyayadav1607/food-rescue-network-api/blob/b713f909bba0b36a480c5c83c02926a1402dacd4/app/repositories/catalog.py)|
|SQL sessions|Autocommit, explicit transaction context, cleanup|[Database](https://github.com/lavanyayadav1607/food-rescue-network-api/blob/b713f909bba0b36a480c5c83c02926a1402dacd4/app/db.py), [settings](https://github.com/lavanyayadav1607/food-rescue-network-api/blob/b713f909bba0b36a480c5c83c02926a1402dacd4/config.py)|
|Evaluation|Reports and controlled query presets|[Reports](https://github.com/lavanyayadav1607/food-rescue-network-api/blob/b713f909bba0b36a480c5c83c02926a1402dacd4/app/services/reports.py), [Lab](https://github.com/lavanyayadav1607/food-rescue-network-api/blob/b713f909bba0b36a480c5c83c02926a1402dacd4/app/services/lab.py)|

## HTTP contracts

|Method and path|Scope|Inputs and result|
|---|---|---|
|GET /api/public/stats|Public|Counts and completed totals per unit|
|GET /api/public/available-food|Public|Offer page with street omitted|
|GET /api/ngo/available-food|NGO|q, donor, area, type, veg, soon, recent, sort, page → rows with lines, totals, pager and epoch seconds|
|GET /api/ngo/notifications|NGO|Current alerts and links to scoped records|
|GET /api/admin/analytics|Admin|period, start, end, donor_id, ngo_id, status → metrics, charts and tables|
|GET /api/admin/reports/export|Admin|Same cohort in a UTF-8 CSV download|
|POST /api/admin/database-lab/query|Admin|JSON object with integer index 0–9 → rows, count and milliseconds|
|POST /api/admin/database-lab/race|Admin|Empty JSON object → observed pending calls, results and final persisted rows|

POST form examples are /ngo/claim/&lt;donation_id&gt;, /ngo/claims/&lt;claim_id&gt;/pickup with volunteer_id, and /ngo/claims/&lt;claim_id&gt;/cancel. Flask redirects on success. Registration, volunteer, donor and donation forms use the same origin and a hidden CSRF token. React sends the page token as X-CSRFToken on JSON POST. Expired sessions return 401 on the API and redirect HTML pages to login. Wrong roles return 403. Private records outside the current NGO return 404. Business conflicts return 409 with curated text. Connection failures return 503.

## Limits and future work

The local server has an in-process login limiter. The [2026-12-28 cloud extension](AWS.md) adds nginx throttling, a readiness endpoint, TLS and service restarts. Neither environment has external uptime alerts. One read view can be newer than another if an offer changes during page rendering. Mutations always revalidate. Ranking examines the first 200 available offers by expiry. The dashboard takes the best three, scoring 40 for a matching locality, up to 35 as the remaining window shrinks from six hours to zero and up to 25 for remaining capacity divided by daily capacity. Zero slots or expired food disqualifies a candidate. This is an explainable rule using text. No coordinates, AI model or verification service is used.

Future work includes donor self-registration, volunteer login, NGO verification, maps with coordinates, QR pickup evidence, email and SMS, mobile clients and logged food safety audits. Each identity or audit change needs a migration and revised ER model. The current project adds no business tables or stored fields.
