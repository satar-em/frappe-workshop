# 07 — Delivery and troubleshooting

This document covers chapters 20–21: hand the project to another developer with reproducible evidence, then diagnose common environment and application failures one layer at a time.

## Chapter 20 — Handover and maintenance

A handover should record the app revision, test evidence and recovery procedure without exposing private information.

### Handover exercise

Imagine another developer must continue the project tomorrow. They should be able to identify the versions, make a change on the test site and return to the previous version if needed. Record only non-sensitive output.

<!-- example: code78 -->
**Example code78 — bash.**

```bash
bench version
bench --site development.localhost list-apps
git -C apps/order_lab status --short
git -C apps/order_lab log -3 --oneline
git -C apps/frappe rev-parse HEAD
git -C apps/erpnext rev-parse HEAD
```

In `ACCEPTANCE.md`, mark the result of each stage. A code revision and a data backup are different things. Git does not contain the site's database, uploaded files or encryption keys.

### Run the checks before the next change

The first command below requires the chapter 15 change. The second requires the chapter 14 test site. The third requires the chapter 16 summary button. If you only completed the standalone demo, run the standalone checks instead.

<!-- example: code79 -->
**Example code79 — bash.**

```bash
./env/bin/python -m unittest order_lab.test_soon -v
bench --site test-order.localhost run-tests --module order_lab.test_order_lab
node ../extra/check_summary.cjs apps/order_lab/order_lab/public/js/sales_order.js
```

The demo tests only files under the workshop folder. To verify the installed version, run the Bench-specific commands from the Bench root.

### Package the app source

After cleaning and committing the intended files, archive the committed app source from the Bench root. First verify that no sensitive file is tracked or present in the commit history. The command below exports only the current commit.

<!-- example: code80 -->
**Example code80 — bash.**

```bash
git -C apps/order_lab ls-files
git -C apps/order_lab status --short
```

<!-- example: code81 -->
**Example code81 — bash.**

```bash
git -C apps/order_lab archive --format=zip --prefix=order_lab/ -o "$PWD/order_lab-$(date +%Y%m%d-%H%M%S).zip" HEAD
```

This ZIP is not a complete production deployment. Reinstallation also requires compatible Frappe and ERPNext revisions, a secure site backup and the separately managed site configuration and secrets.

### What to do after each kind of change

| Change | Required follow-up |
| --- | --- |
| Python business rule | Unit tests and restart the process that imports the module. |
| Form JavaScript | Browser test; rebuild assets if needed and clear the relevant cache. |
| DocType or schema | Back up, migrate on the test site, assess data changes, then migrate the target site. |
| Hook or Flow tool | Review registration, migrate, clear cache and restart the relevant process. |
| Frappe or ERPNext upgrade | Use a separate Bench, database and ports; test both a fresh install and an upgrade path. |

### Design the next feature

Add a filter for “follow-ups on this Sales Order only.” Before coding, create two test orders and two users. Pass the order name to the Python function and apply the filter on the server before the 20-record limit. Preserve both owner and linked-order permission checks. Acceptance requires that user B cannot see user A's data even if B guesses the order reference.

For a larger next project, try HRMS or Helpdesk in a separate Bench. Do not add them to this environment until their compatible versions, backup and restore procedure have been verified.

The development server, sample files and local credentials are not ready for public production use. A real deployment needs separate review of identity, permissions, HTTPS, recovery, patching, audit logging and data confidentiality.

**Chapter complete when:** you can record code, data, tests and rollback steps separately.

## Chapter 21 — Troubleshooting and next steps

Start with the first failing layer and retest only that layer. If the host kernel was upgraded and a service no longer starts, compare `uname -r` with the installed directories under `/usr/lib/modules`.

### Start with the symptom

| Symptom | First check |
| --- | --- |
| Host tool not found | Source `env.sh` in the current terminal and check the resolved path. |
| MariaDB build cannot find `mysqlclient` headers | Run the host doctor and check the local include and library paths. |
| Port is open but login fails | Compare the service host/port and password with the site configuration. |
| Follow-up button is missing | Check order status, permissions, `hooks.py` and browser cache. |
| Queue response is unexpected | Check the current user, owner filter, linked Sales Order Read permission and HTTP status. |
| Site tests fail | Check the test site, installed apps, `allow_tests` and the first traceback. |

### Inspect host services and resources

After extraction, source `env.sh` and run `python doctor.py host` from the workshop root if the `mysqlclient` build fails. If a header or library is missing, inspect the local build. If only `pkg-config` metadata is missing while both local include and library paths are valid, you may not need to install a second database.

Use the following commands to inspect service health and available resources. Raw logs can contain secrets; share only the minimum relevant lines after redaction.

<!-- example: code82 -->
**Example code82 — bash.**

```bash
cd "${ORDER_LAB_HOME:-.}" &&
  source ./env.sh &&
  python doctor.py data
df -h .
ss -ltn | grep -E ":(8000|8001|19000|13306|16379|16380) "
```

For database connection errors, compare `python doctor.py data` from the workshop root with `db_host` and `db_port` in `sites/common_site_config.json`. Do not paste that configuration file or passwords into a chat.

The password in `.lab.env` must continue to match the password configured for the existing database. For HTTP 500, inspect the traceback in Terminal A, the VS Code Debug Console and the Bench `logs` directory. In this architecture, the web process runs directly on the Arch host.

For stuck background jobs, use `bench doctor` to inspect workers and the scheduler. Enabling a scheduler on a restored copy can create real external side effects. Before enabling it, inspect integrations and queued jobs.

### Check the model connection

If the model returns text but does not call the tool, run `check_route.py --tool` from Arch. Then inspect the Agent's tool configuration and the current user's access to `my_queue`.

### After a DocType change

Review the JSON file and Git diff. Migrate and test on the disposable site first. Then back up the development site and apply the same change. Record the revision IDs of every app before an upgrade. Make one change at a time.

### Continue the project

For a future assistant improvement, create a fixed English test set of user questions. For each prompt, record the expected API output, model response, response time and any error. If the model reports data outside the user's permission, stop using it with real data until the cause is understood.

The access acceptance criterion is zero unauthorized disclosure. Only after this path is stable should you add HRMS or Helpdesk, one at a time, on a compatible version.

Do not use `honcho -f Procfile.lab start` in production. A production deployment needs separately pinned versions, HTTPS, secret management, automated backups, tested recovery, worker monitoring and an explicit Flow Server operating model. Before real business use, review local accounting, payroll, currency, calendar and print requirements.

### Prepare a safe issue report

When asking for help, include the stage, environment, kernel and Bench versions, command, expected result, actual result and the first relevant error. Remove passwords, tokens, customer identifiers and site configuration. Share only the minimum useful log excerpt.

<!-- example: code83 -->
**Example code83 — text.**

```text
Stage and goal:
Runtime environment (Arch / Bench / Console):
Kernel and Bench versions:
Command or action performed:
Expected result and actual result:
First error and 20 relevant lines, with sensitive data removed:
```

| Common error | First check |
| --- | --- |
| `bench` not found | Source `env.sh` and verify the tool path in this terminal. |
| Redis on `localhost:11000` or `13000` | Compare `common_site_config.json` with the selected `Procfile.lab`. |
| MariaDB `Access denied` | Check the current `.lab.env` password, host, port and connection user. |
| Port 8000 is occupied | Check that normal and F5 web processes are not both running. |
| Browser shows another site's data | Check the default site; for a second site use `bench --site SITE serve --port 8001`. |
| Button is absent | Check order status, permissions, `hooks.py` and browser cache. |
| Soon test still fails | Check which `rules.py` is imported and which interpreter runs the test. |
| Breakpoint is hollow | Check the selected profile, installed source path and running process. |
| Flow tool is missing | Check the Frappe version, hook registration, migration and Flow Server log. |

**Chapter complete when:** you can apply one change on the test site, measure the result and identify a rollback path.
