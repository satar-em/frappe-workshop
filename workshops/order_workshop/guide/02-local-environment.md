# 02 — Local environment

This document covers chapters 4–6: install the local data services, create a Frappe/ERPNext v16 Bench and run it safely day to day.

## Chapter 04 — MariaDB and Redis

Use Terminal S at the workshop root for the local services. Complete all three steps on the first install. If the services are already installed and initialized, skip the download/build step and resume at startup. Run `./lab` and source `env.sh` as your regular user, never through `sudo`; the local database and password files must remain owned by that account.

### Step 1 — First-time installation in S

Continue only after chapter 3's tool checks pass. If memory is limited, set `JOBS=2` before extraction. Do not repeat this block every day.

<!-- example: code10 -->
**Example code10 — bash.**

```bash
source ./env.sh
./download.sh &&
  ./extract.sh &&
  source ./env.sh &&
  ./test_install.sh
```

The installer downloads verified archives, builds Redis from source and keeps the service files under `.lab/services-bin`. The three services bind only to `127.0.0.1`: MariaDB uses port `13306`, Redis cache uses `16379`, and Redis queue uses `16380`. The queue Redis instance is also used for realtime events. This is a trusted single-machine development environment, not a shared or public service.

Source `env.sh` again after extraction so it can configure the local `mysqlclient` headers and library paths. If the installation check fails, read the diagnostic output before retrying. Inspect the temporary build directory and determine why the first attempt stopped; do not blindly rerun a partial install.

### Step 2 — Initialize and start services in S

Run `./lab init` only once after a successful first install. It creates the private password file. Do not regenerate the password when database files already exist.

<!-- example: code95 -->
**Example code95 — bash.**

```bash
./lab init
```

For the first run and later sessions, start the services in Terminal S. If they are already running, do not start another copy.

<!-- example: code93 -->
**Example code93 — bash.**

```bash
source ./env.sh && ./lab start
```

For a normal daily session, skip the installation block. `./lab init` preserves an existing password file. Stop the three local processes with Ctrl+C in the same terminal.

### Step 3 — Verify connections in B

Wait for `Local services are ready` in Terminal S and leave that terminal open. In Terminal B, run the checks below from the workshop root. Enter the database password at the interactive prompt; retrieve it from the private `.lab.env` file using a secure local editor.

<!-- example: code11 -->
**Example code11 — bash.**

```bash
source ./env.sh
redis-cli -p 16379 ping
redis-cli -p 16380 ping
mariadb --no-defaults -h 127.0.0.1 -P 13306 -u root -p -e "SELECT 1"
```

Two `PONG` responses and the value `1` from MariaDB indicate that the services are responding. If a check fails, inspect the service terminal first.

**Credential warning:** `./lab init` creates the database administrator password in `.lab.env`. On Linux, local socket authentication and a TCP connection to `127.0.0.1` are separate accounts. The fresh-install launcher configures both. If the password file is lost while database files remain, restore the original file from a secure backup. Creating a new password file does not change the existing database password.

### Verify the tool paths before Bench

Keep Terminal B for chapter 5. Both `bench` and `honcho` should resolve from `.lab/tools/bin`.

<!-- example: code12 -->
**Example code12 — bash.**

```bash
source ./env.sh
command -v bench
command -v honcho
```

Run the data-level doctor check. It checks the Redis PING responses and an initial MariaDB response. This alone does not prove that the database password is correct; `bench new-site` in the next chapter performs a real login.

<!-- example: code13 -->
**Example code13 — bash.**

```bash
cd "$ORDER_LAB_HOME"
python doctor.py data
```

| Service | Workshop port → default port | Purpose |
| --- | --- | --- |
| MariaDB | `13306 → 3306` | Site records, users and settings |
| Redis cache | `16379 → 6379` | Cache |
| Redis queue | `16380 → 6379` | Background jobs and realtime events |

**Chapter complete when:** both Redis instances answer PING and MariaDB accepts `SELECT 1` with the private password.

## Chapter 05 — Install Bench and ERPNext

Use a fresh Bench with no sites. Frappe and ERPNext source will live under `$ORDER_LAB_HOME/frappe-bench/apps`; site data and settings are separate, and the MariaDB data directory remains under `.lab/services/native`. The first Bench and app downloads require internet access.

Frappe v16 requires Python 3.14+, Node.js 24+, MariaDB 11.8, Redis/Valkey 6+, Yarn 1.22+ and pip 25.3+. The commands below target those requirements. The official Frappe installation guide recommends Debian 13+ or Ubuntu 24.04+; the Arch recipe here is not an official Frappe-supported distribution. Keep a version inventory because the `version-16` branches move over time.

### Initialize a fresh Bench

This is a one-time step. In Terminal B, start at the workshop root with `ORDER_LAB_HOME` set and the chapter 4 service checks passing. If the Bench directory already exists, inspect it before doing anything. Do not overwrite a previous Bench.

<!-- example: code14 -->
**Example code14 — bash.**

```bash
cd "$ORDER_LAB_HOME"
bench init --frappe-branch version-16 --python "$(command -v python3.14)" --no-backups --skip-redis-config-generation --skip-assets frappe-bench
cd frappe-bench
source ../env.sh
./env/bin/python --version
cat Procfile
```

### Configure the local services

Read `configure.py` from the Bench root and run it in preview mode first. It preserves the original `Procfile` and creates separate `Procfile.lab` and `Procfile.debug` files. This prevents Bench from starting additional Redis instances and prevents the web process from being started twice during debugging.

On a long project path, sourcing `env.sh` after Bench creation may create the internal `b -> frappe-bench` symlink in the workshop root. It is only a short alias for the optional Flow socket. Use the real `frappe-bench` directory for editing and normal commands. If the socket path remains too long, skip the optional Flow section.

<!-- example: code15 -->
**Example code15 — bash.**

```bash
cat ../configure.py
./env/bin/python ../configure.py
```

After reviewing the ports and process list, apply the configuration once in the empty Bench. The script saves the original shared settings and refuses to proceed if it finds a site.

<!-- example: code16 -->
**Example code16 — bash.**

```bash
./env/bin/python ../configure.py --apply
cat Procfile.lab
cat Procfile.debug
bench get-app --skip-assets --branch version-16 erpnext
if [[ -f apps/frappe/island-toolchain/package.json ]]; then
  yarn install --production=false --cwd apps/frappe/island-toolchain --frozen-lockfile
fi
env -u FRAPPE_BENCH_ROOT bench build --force
```

The `FRAPPE_BENCH_ROOT` shortcut is removed for the frontend build because Vite compares canonical page paths. If the output says `The page-island build failed`, do not treat the build as successful even if the shell returned zero. Inspect the first build error, Node version and package-registry connectivity. If initialization stopped partway through, inspect the directory before retrying `bench init`.

### Create the development site

Read the MariaDB root password from the local `$ORDER_LAB_HOME/.lab.env` file using a secure editor. Enter only the value to the right of `=` at the MariaDB password prompt. Choose a separate Administrator password for the site.

Do not create all three workshop sites at once. Create each site only when its chapter requires it. They share the same app code but have separate data:

| Site | Chapter | Purpose | Web port |
| --- | --- | --- | --- |
| `development.localhost` | 5 | Main development and sales exercises | 8000 |
| `test-order.localhost` | 14 | Disposable integration tests; no separate web server is required for CLI tests | — |
| `restore-lab.localhost` | 17 | Empty restore destination with an independent web process | 8001 |

A trailing backslash (`\`) means the command continues on the next line. Copy the complete block. A browser may visually wrap a long line; that does not add a newline to the command.

<!-- example: code17 -->
**Example code17 — bash.**

```bash
bench new-site \
  --db-host 127.0.0.1 \
  --db-port 13306 \
  --mariadb-user-host-login-scope='%' \
  development.localhost
bench --site development.localhost install-app erpnext
bench use development.localhost
bench --site development.localhost set-config developer_mode 1
bench --site development.localhost clear-cache
bench version
bench --site development.localhost list-apps
```

There is no default `admin` password in this workflow. `frappe` and `erpnext` should both appear in the installed-app list. Continue to chapter 6 to start the web process. If PDF printing is part of your test, check the Chromium dependencies for your environment.

### Record the installed revisions

<!-- example: code18 -->
**Example code18 — bash.**

```bash
python ../doctor.py bench
bench version
git -C apps/frappe rev-parse HEAD
git -C apps/erpnext rev-parse HEAD
```

The `version-16` branch changes over time. Record the date, full Frappe and ERPNext commit IDs, Bench version, Python, Node, Yarn, MariaDB and Redis versions in your run notes. The commands above select a branch, not an immutable release.

### What was created on disk?

| Bench path | Purpose |
| --- | --- |
| `apps/frappe` | Framework, ORM and permission system |
| `apps/erpnext` | Accounting, sales, purchasing and stock logic |
| `sites/development.localhost` | Development site files and configuration |
| `sites/common_site_config.json` | Shared Redis and database host/port settings |
| `env/bin/python` | Python interpreter for the Bench app and debugger |
| `logs` | Local process logs |

**Chapter complete when:** the development site exists and both Frappe and ERPNext appear in `list-apps`.

## Chapter 06 — Login and daily operation

Use the browser and terminal to compare the site login with the web-server response. Practice a safe pause and restart.

For normal operation, Terminal S should still be running from chapter 4. If it is not, start the local services again. In Terminal A, run only `honcho -f Procfile.lab start` from the Bench root. The default Bench `Procfile` is not configured for this workshop.

### Terminal A — Normal web process

Open a fresh terminal at the workshop root. The `ORDER_LAB_HOME` variable identifies the project path. The block below moves to the Bench root and keeps Terminal A occupied until you stop it.

<!-- example: code19 -->
**Example code19 — bash.**

```bash
cd "${ORDER_LAB_HOME:-.}" &&
  source ./env.sh &&
  python doctor.py data &&
  cd "$ORDER_LAB_HOME/frappe-bench" &&
  honcho -f Procfile.lab start
```

Open `http://development.localhost:8000` and sign in as Administrator with the password you chose. Create the fictional `Lab Trading` company using an appropriate base currency and fiscal year. Do not expose development services to a public network. Check Bench ports with `ss -ltn` and protect them with the host firewall.

### Terminal B — Bench commands

If Terminal B is still open from chapter 5, keep using it. If you opened a new one, start at the workshop root. The following block leaves B at the Bench root.

<!-- example: code20 -->
**Example code20 — bash.**

```bash
cd "${ORDER_LAB_HOME:-.}" &&
  source ./env.sh &&
  cd "$ORDER_LAB_HOME/frappe-bench" &&
  curl --noproxy '*' -fsS --resolve development.localhost:8000:127.0.0.1 http://development.localhost:8000/api/method/ping &&
  bench --site development.localhost list-apps
```

The expected HTTP response is `pong`. Leave the web server running in A and use B for Bench commands. If `curl --resolve` works but the browser cannot find the host, check that `development.localhost` resolves to loopback and that the browser is not sending it through a proxy.

### End a session

Stop the debugger first, then stop Honcho with Ctrl+C in Terminal A. If you started Flow manually, also run `bench flow-server stop`. Stop the native services with Ctrl+C in their own terminal. Deleting `.lab/services/native` destroys the local database and queue data; it is not a normal shutdown step.

### Resume in a later session

In S, start the local services from the workshop root and wait for the ready message. Do not repeat installation, site creation or app installation.

In A, start the normal Bench process and leave the terminal open.

In B, verify the HTTP response and installed apps. In the browser, sign in to the development site and confirm that the fictional company is still present.

Keep the services and web server running if you want to continue to the next chapter.

### Temporarily maintain one site (optional)

The workshop runs the web process and background workers together through `honcho -f Procfile.lab start` in Terminal A. Ctrl+C stops all development processes for this Bench, but does not delete sites or databases. If MariaDB and Redis are running in S, stop them separately only after no site in that Bench needs them.

Several Frappe sites can share the same Bench, web process and workers. Apps are code loaded into those shared processes; an app does not have an independent process to stop. There is no separate `bench stop-site` command for shutting down one site in this setup. To take only one site out of normal use, enable maintenance mode and disable its scheduler. This does not stop shared workers, and jobs already queued may still run.

These maintenance commands are optional and are not part of normal startup or shutdown. Record whether the scheduler was enabled before changing it. Re-enable it only if it was enabled before the maintenance window.

<!-- example: code85 -->
**Example code85 — bash.**

```bash
bench --site development.localhost set-maintenance-mode on
bench --site development.localhost disable-scheduler
```

Maintenance mode restricts normal user access. Disabling the scheduler prevents future scheduled events for that site, but does not stop shared workers or remove already queued jobs. To restore the site, turn maintenance mode off. Uncomment the second line only if the scheduler was enabled before the pause.

<!-- example: code86 -->
**Example code86 — bash.**

```bash
bench --site development.localhost set-maintenance-mode off
# bench --site development.localhost enable-scheduler
```

If you only want to stop the entire development environment, Ctrl+C in the Honcho terminal is simpler than changing the state of individual sites. Stop database and queue services only when no other site in the same Bench needs them.

**Chapter complete when:** you can log in and have restarted the environment once without losing the company's test data.
