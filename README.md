# Food Rescue Network

**Rescue Food. Restore Hope.**

A restaurant or event hall offers food. An administrator publishes it. An NGO reserves the entire donation and records which volunteer collected it. Two NGOs can see the same offer, but only one can complete a live claim.

Third semester CSE · Database Management Systems (1BCS303) · BMS Institute of Technology & Management · VTU · 2026–27

## Quick start

**For a downloaded laptop ZIP**, extract the folder and open [START-HERE.pdf](START-HERE.pdf). Install Python 3.11 or newer and start MySQL Community Server 8.4 on your laptop. The installer needs internet access for Python packages on its first run. React is already built. No AWS account is needed.

|System|Start the installer and server|See your generated local logins|
|---|---|---|
|Windows|Double-click `Start Food Rescue.cmd` or run `py -3 laptop.py`|Double-click `View Local Logins.cmd` or run `py -3 laptop.py --accounts`|
|macOS|Double-click `Start Food Rescue.command` or run `python3 laptop.py`|Double-click `View Local Logins.command` or run `python3 laptop.py --accounts`|
|Linux|Run `python3 laptop.py`|Run `python3 laptop.py --accounts`|

Enter the local MySQL setup password once. The installer creates its own settings, three schemas, limited MySQL users, eleven demonstration logins and 100 fictional donations. It stops if existing project schemas or users could conflict. A repeat run in the same folder preserves records and passwords. Open [the local site](http://127.0.0.1:5055/) and check [database readiness](http://127.0.0.1:5055/healthz). Press Ctrl+C in the terminal to stop Flask. Start the same way next time.

Use `--setup-only` to install and check without serving, `--mysql-port 3307` for a different initial MySQL port, `--setup-user NAME` to select a privileged local installer or `--port 5060` to change the HTTP port. Use `--no-browser` for a terminal-only launch. Launch commands run from the folder containing `laptop.py`. This installer connects only to a local MySQL service. A Linux socket-authenticated root account needs a password-authenticated local installer account or the manual socket instructions below.

**Keep the installed folder private.** Generated passwords are encrypted in `.local/secure/accounts.bin` and the key is in `.env` on the same laptop. Anyone with both can read the original logins. Changed passwords supersede the initial values. Distribute only the clean ZIP. The installation never needs the cloud database, AWS keys or passwords.

## Build from the four Git repositories

Start with [infra](https://github.com/lavanyayadav1607/food-rescue-network-infra). It holds every setup script, this guide, the AWS service configuration, documentation, screenshots and the tested component revisions in `components.json`. The other checkouts hold the [React and Jinja UI](https://github.com/lavanyayadav1607/food-rescue-network-ui), [Flask API and tests](https://github.com/lavanyayadav1607/food-rescue-network-api) and [MySQL database](https://github.com/lavanyayadav1607/food-rescue-network-db).

With Git and Python installed, run these commands once. On Windows replace `python3` with `py -3`. For a ready-made ZIP skip this build.

```sh
git clone https://github.com/lavanyayadav1607/food-rescue-network-infra.git
cd food-rescue-network-infra
python3 assemble.py
cd build/food-rescue-network
python3 laptop.py
```

The assembler fetches the pinned commits, checks for overlapping paths and packages the tracked files. Output goes to `build/food-rescue-network/` and `build/Food-Rescue-Network.zip`. Use a different output folder for a new build to avoid overwriting a working laptop installation. All local, development and AWS packaging commands below run in the assembled folder.

With four existing sibling clones, run `python3 assemble.py --sources .. --output build/next` from the infra checkout. This reads committed content from the local Git histories without fetching from GitHub. To release a change, commit and push the changed component first, update its full 40-character commit in `components.json`, commit the infra revision and repeat the assembly and tests. Commit the source for each part in its owning repository. Edits under `build/` are disposable.

![Food Rescue Network desktop homepage](docs/screenshots/home.png)

## Demo and reference

[Open the AWS demo](https://www.vikrota.com/) · [Alternate address](https://vikrota.com/) · [Sign in](https://www.vikrota.com/login) · [Operations and cost](docs/AWS.md)

The AWS and laptop demos use independent records and credentials. Use fictional details only in both environments.

[9-minute faculty demo](docs/DEMO_GUIDE.md) · [Test results](docs/TEST_CASES.md) · [Sample report](docs/evidence/sample-report.pdf) · [45 viva questions](docs/VIVA_QUESTIONS.md) · [Design and data flow](docs/ARCHITECTURE.md) · [ER diagrams](docs/ER_DIAGRAM.md)

|Layer|Implementation|
|---|---|
|Presentation|HTML5, Jinja2 page shells, React 19 components, Bootstrap 5.3, custom CSS, Lucide and Chart.js|
|Application|Python 3.11+, Flask Blueprints, Flask-WTF, Werkzeug, python-dotenv, parameterized PyMySQL|
|Storage|MySQL 8.4 InnoDB, ten tables, eight views, six triggers, four business procedures and two helpers|

The React bundle, fonts, browser libraries and imagery are included. A single local Flask process serves the pages, static files and APIs. An installed copy needs neither an internet connection nor a Node process to run.

## Manual installation for developers

This is an alternative to the automatic laptop installer. Pick one setup path for each new folder. The manual method uses port 5000 by default and prints the generated logins at setup. Save them privately. The automatic login viewer applies only to the laptop installer.

### 1. Install the tools

* Install [Python](https://www.python.org/downloads/) 3.11 or newer, including pip and venv. Enable the PATH option on Windows. Check with `python3 --version` on macOS/Linux or `py -3 --version` on Windows.
* Install [MySQL Community Server](https://dev.mysql.com/downloads/mysql/) 8.4 LTS. Use a local server, InnoDB and the default strict SQL mode. Set a strong setup password and start the MySQL service from the installer or service manager. Use an isolated development instance with unused project account names.
* Install [MySQL Workbench](https://dev.mysql.com/downloads/workbench/) for inspecting the schema. Create a local connection to localhost, port 3306, and use Test Connection. Run `SELECT VERSION();` to confirm the server. The command-line client is also suitable.
* Open the extracted folder containing run.py in [VS Code](https://code.visualstudio.com/). Open its integrated terminal at the project root. Git is useful for tracking your changes.

### 2. Create the Python environment

macOS or Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Windows PowerShell

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

If PowerShell cannot activate the environment, use `.\.venv\Scripts\python.exe` in place of `python` in the remaining commands. Select the .venv interpreter in VS Code.

### 3. Configure and initialize MySQL

On a fresh checkout, run the following command once to create a private .env with generated secrets.

```bash
python scripts/init_database.py
```

Review .env using [.env.example](.env.example) as the field reference. Keep the generated passwords. Adjust MYSQL_HOST, MYSQL_PORT and PORT if necessary. MYSQL_SOCKET is an optional absolute Unix socket path. The application uses a fixed Asia/Kolkata business calendar. Set COOKIE_SECURE=1 only behind HTTPS. Do not commit .env or paste the setup password into source code.

Run the same command again to install the database. At the prompt enter the MySQL setup password. By default this uses the local root account for installation only. SETUP_USER can name a different local installer with database, routine, trigger, account creation and grant privileges.

```bash
python scripts/init_database.py
python scripts/create_admin.py
python scripts/seed_demo_data.py
```

* Initialization creates **food_rescue_network**, **food_rescue_network_test** and **food_rescue_network_race** with separate accounts. It preserves rows, installs missing indexes and refreshes routines, triggers and views. Run it with web traffic stopped. It does not migrate an unrelated old schema or reset existing MySQL user passwords.
* At the administrator prompt choose a password of 12–128 characters or press Enter for a generated one. The username is **admin**. There is no public admin registration.
* The optional seed command prompts for the setup password to replay historical timestamps. It prints generated passwords for **ngo1** through **ngo10** once. Save them privately for the classroom. Use **ngo1** and **ngo2** in different browser profiles for the duplicate-claim demonstration. Only salted hashes are saved in app_user. Run the seed before manual NGO or donor creation. It skips existing business data.
* The seed uses fictional Bengaluru-inspired names, dummy phone numbers beginning with zero and dummy 14-digit FSSAI strings. It creates 12 restaurants, 8 halls, 10 NGOs, 30 volunteers, 100 donations and 200 food items. Some offers expire soon. For a later demo post a fresh offer through the dashboard. No automatic reset removes old records.

### 4. Run

```bash
python run.py
```

Open [localhost:5000](http://localhost:5000) unless PORT is overridden. On a Mac where port 5000 is occupied, set `PORT=5055` in .env and open [127.0.0.1:5055](http://127.0.0.1:5055). Press Control-C in the server terminal to stop Flask. After installation macOS users can also run `zsh "Start Food Rescue.command"`.

### 5. Verify

```bash
python -m pytest -q
python scripts/concurrency_demo.py
```

Pytest clears fixtures only in the dedicated test database. Keep that schema disposable. The concurrency demo creates and retains a new isolated example in the race database and prints both connection IDs, the outcomes and the final database state. It does not alter public counts.

For the browser test, install Google Chrome and the optional development dependencies.

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q tests/browser_walkthrough.py
```

The browser walkthrough launches its own temporary local server. To use Playwright Chromium instead, install it with `python -m playwright install chromium` and set BROWSER_CHANNEL to an empty string. See [test evidence and limitations](docs/TEST_CASES.md).

### 6. Edit the frontend

Edit React source in [app/frontend](https://github.com/lavanyayadav1607/food-rescue-network-ui/tree/c45c9c8f80af76e34a7c7e5756e2ec48a0b26198/app/frontend). Only developers rebuilding JSX need Node.js and npm.

```bash
npm ci
npm run build
```

Rebuild after React edits and include the generated app/static/js/react-ui.js and licence notice with releases. Jinja templates, site.css and site.js load directly. Restart Flask after editing Python, templates or the preset SQL catalog. The server runs locally with debug mode off.

## Explore

|Audience|Screens|
|---|---|
|Visitor|[Home](docs/screenshots/home.png), [phone layout](docs/screenshots/mobile.png), live impact, public discovery, [login](docs/screenshots/login.png) and [registration](docs/screenshots/registration.png)|
|Administrator|[Overview](docs/screenshots/overview.png), [donors](docs/screenshots/donors.png), [multi-item editor](docs/screenshots/editor.png), NGO and volunteer directories, claims, pickups and [reports](docs/screenshots/reports.png)|
|NGO|[Overview](docs/screenshots/ngo.png), [discovery](docs/screenshots/discovery.png), [mobile search](docs/screenshots/mobile-discovery.png), volunteer management, claim cancellation, [pickup timeline](docs/screenshots/pickup.png) and own impact|
|Faculty demo|[Lab](docs/screenshots/database-lab.png), [SQL output](docs/screenshots/sql.png), [competing transactions](docs/screenshots/concurrency.png) and zoomable diagrams|

For a donor enter the address as **Street, Locality, Bengaluru**. The public view withholds the street. Contact information is a labelled placeholder. All figures represent this installation's records. Use fictional details during evaluation. The platform cannot independently certify food condition, licence status or NGO identity.

## Database files

Run [01–05](https://github.com/lavanyayadav1607/food-rescue-network-db/tree/cee189e53cfa94dddfff44fdde91d8ce2097a35a/database) through the initializer. [food_rescue.sql](https://github.com/lavanyayadav1607/food-rescue-network-db/blob/cee189e53cfa94dddfff44fdde91d8ce2097a35a/database/food_rescue.sql) is the equivalent combined object script for a selected empty schema in Workbench. It expects an existing database and a privileged installer. It does not create the account grants. [06_seed_data.sql](https://github.com/lavanyayadav1607/food-rescue-network-db/blob/cee189e53cfa94dddfff44fdde91d8ce2097a35a/database/06_seed_data.sql) verifies the Python seed totals. [07_demo_queries.sql](https://github.com/lavanyayadav1607/food-rescue-network-db/blob/cee189e53cfa94dddfff44fdde91d8ce2097a35a/database/07_demo_queries.sql) supplies the ten query demonstrations.

Use this session setup for manual inspection.

```sql
USE food_rescue_network;
SET time_zone = '+00:00';
SHOW FULL TABLES;
SELECT * FROM vw_available_food ORDER BY expires_at LIMIT 5;
SELECT * FROM vw_food_rescue_impact;
```

## Troubleshooting

|Symptom|Check|
|---|---|
|Database unavailable|Start MySQL. Verify port or socket, generated account passwords and successful initialization. The web app refuses a root login.|
|Access denied after copying an old .env|Reuse the original matching credentials or set up a fresh isolated instance. CREATE USER IF NOT EXISTS preserves existing passwords.|
|Old food no longer listed|Expiry is intentional. Check the Expired filter, post new food and cancel overdue claims.|
|Login expired or invalid token|Refresh the form. Use a consistent hostname for cookies. Check COOKIE_SECURE for local HTTP.|
|A UI change does not appear|Rebuild JSX if applicable, restart Flask and reload the tab.|

## Academic references and scope

* [Requirements and VTU mapping](docs/REQUIREMENTS.md) and [development record](docs/ACTIVITY.md)
* [Data dictionary, constraints and ACID](docs/DATABASE_DESIGN.md), [normalization](docs/NORMALIZATION.md) and [SQL practical notebook](docs/SQL_QUERIES.md)
* [Design choices, API contracts and future scope](docs/ARCHITECTURE.md)
* [Offline assets and licences](docs/ASSETS.md)

This academic demonstration runs locally and on a dedicated AWS instance in Mumbai. Identity verification, real food handling audits and emergency notification services are outside its validated scope.
