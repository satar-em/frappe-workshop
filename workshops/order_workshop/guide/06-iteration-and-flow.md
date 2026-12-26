# 06 — Iteration and Flow

This document covers chapters 15–19: implement a new date bucket, add a queue summary to Sales Order, restore a backup, and optionally connect an AI provider and Frappe Flow.

## Chapter 15 — Prioritize the next two days

A salesperson wants to see follow-ups due tomorrow and the day after in one group. Change only the date-bucketing function; keep the DocType and database structure unchanged.

The date-distance boundaries are the exercise. Compare the expected output before and after your change.

<details>
<summary>Show the reference implementation only after attempting the exercise</summary>

<!-- example: code58 -->
**Example code58 — python.**

```python
"""Replace only bucket in rules.py with this function."""
from datetime import date

def bucket(due: date, today: date) -> str:
    days = (due - today).days
    if days < 0:
        return "Overdue"
    if days == 0:
        return "Today"
    if days <= 2:
        return "Soon"
    return "Upcoming"
```

</details>

### Run the tests before changing the code

The goal is for the two cases due in one and two days to fail first, then pass after the change. If you are following the complete Bench path, skip section A and use section B against the installed app. Change only one copy of the source at a time.

#### A — Standalone exercise

If you have not installed Bench yet, run the standalone exercise from the workshop root. After editing `order_lab/rules.py` in this directory, run the test again. If you want to learn the full Bench workflow from the beginning, install the starter first and make the change in the installed copy instead.

<!-- example: code53 -->
**Example code53 — bash.**

```bash
cd "${ORDER_LAB_HOME:-.}" &&
  source ./env.sh &&
  python -m unittest extra.test_soon -v
```

#### B — Installed app

Keep the second VS Code window open at the Bench root and navigate to `apps/order_lab/order_lab`. Add the development test to the app repository. Before creating the branch, confirm that the chapter 9 baseline commit exists and that the branch name is unused.

Run the following from the Bench root. The two expected failures show that the test is asking for new behavior.

<!-- example: code54 -->
**Example code54 — bash.**

```bash
git -C apps/order_lab switch -c feature/soon
cp -n ../extra/test_soon.py apps/order_lab/order_lab/test_soon.py
./env/bin/python -m unittest order_lab.test_soon -v
```

### Change the function and verify the result

In `bucket`, after the checks for past dates and today, add a condition for a date distance from one through two days. Three days and later must remain `Upcoming`.

The test reference date is near the end of December so that crossing the year boundary is exercised. Try to solve it before opening `extra/solution.py`.

If you edited the installed app, run the test again from the Bench root. If you only ran the standalone demo, return to the chapter 2 test profile; the Bench-specific commands below apply only to the installed copy.

<!-- example: code55 -->
**Example code55 — bash.**

```bash
./env/bin/python -m unittest order_lab.test_soon -v
bench --site test-order.localhost run-tests --module order_lab.test_order_lab
git -C apps/order_lab diff -- order_lab/rules.py
```

The standalone path should now pass all five date cases. On the Bench path, run the site tests and inspect the app diff. The installed `apps/order_lab` copy is the source to edit after installation; do not rerun `install.py` to apply your own code changes.

### Commit the change

Restart the server, create follow-ups due tomorrow, the day after and three days from now, and inspect the chapter 12 API. The first two should be `Soon`; the third should remain `Upcoming`.

<!-- example: code56 -->
**Example code56 — bash.**

```bash
git -C apps/order_lab add order_lab/rules.py order_lab/test_soon.py
git -C apps/order_lab diff --cached
```

After reviewing the staged diff, commit the test and implementation together.

<!-- example: code57 -->
**Example code57 — bash.**

```bash
git -C apps/order_lab commit -m "Flag follow-ups due in the next two days"
git -C apps/order_lab log -2 --oneline
```

To undo the exercise, return to the previous branch only if the working tree is clean and the baseline commit exists. This change does not alter the schema. For future changes that include migrations, reverting code alone does not guarantee data recovery.

### Why only Python changed

The `bucket` value is calculated from the due date whenever the API is read. Persisting the bucket in the database would require a nightly synchronization job. This design avoids a migration when the date policy changes. Injecting the reference date into the function lets the test cover year boundaries without changing the system clock.

**Chapter complete when:** you have implemented and tested all five boundaries: yesterday, today, tomorrow, the day after tomorrow and day three.

## Chapter 16 — Add a follow-up summary button

The final UI exercise compares the number of follow-ups shown in the Sales Order form with the real personal queue returned by the API.

After adding `Soon` to the server logic, give the salesperson a way to see today's workload without leaving the order. Add a second button named **My Follow Up Summary** to Sales Order. It summarizes the user's personal queue across all orders the user can read; it is not filtered to the order currently open.

### Step 1 — Create predictable test data

As user A, create five open follow-ups for an active order in the fictional company. If old follow-ups exist, use a fresh test account with the right permissions. Use the site's current date.

| Due date | Count | Expected bucket |
| --- | ---: | --- |
| Yesterday | 1 | `Overdue` |
| Today | 1 | `Today` |
| One and two days ahead | 2 | `Soon` |
| Three days ahead | 1 | `Upcoming` |

While logged in, open the API URL from chapter 12. Do not add the summary button until all five records and buckets are correct. If tomorrow and the day after are still `Upcoming`, inspect the installed `rules.py` and restart the Python process.

### Step 2 — Run the reference mock

Open a fresh terminal at the workshop root. Keep Terminal B at the Bench root for step 3.

<!-- example: code59 -->
**Example code59 — bash.**

```bash
source ./env.sh
cd "$ORDER_LAB_HOME"
node extra/check_summary.cjs
```

The mock uses synthetic data to test button visibility, missing permissions, an empty response and a network error. It does not yet connect the code to a real form.

### Step 3 — Implement the button in the installed app

In Terminal B, create a new branch from the successful chapter 15 commit. If the Git tree is not clean, investigate before editing.

<!-- example: code60 -->
**Example code60 — bash.**

```bash
git -C apps/order_lab status --short
git -C apps/order_lab switch -c feature/queue-summary
```

Keep the first button's code in `apps/order_lab/order_lab/public/js/sales_order.js`. Add a second `refresh` handler after the existing block. Write the code yourself before opening the reference answer. Add the complete answer block only once.

Do not display the button if the order is not submitted or the user cannot read follow-ups. This is only a UI convenience; the API must still enforce permission on the server.

When clicked, send a same-origin GET request to `my_queue`. The browser uses the current session; no API key belongs in JavaScript. Count the returned `message` rows by `bucket`. Show an error if the response is invalid. Display zero only for a valid empty response. Tell the user that the response is limited to the first 20 candidate records.

<!-- example: code61 -->
**Example code61 — javascript.**

```javascript
// Append once at the end of public/js/sales_order.js. No customer data is interpolated.
frappe.ui.form.on("Sales Order", {
    refresh(frm) {
        if (frm.doc.docstatus !== 1 || !frappe.model.can_read("Order Follow Up")) return;
        frm.add_custom_button(__("My Follow Up Summary"), async () => {
            const response = await fetch("/api/method/order_lab.api.my_queue", {
                method: "GET",
                credentials: "same-origin",
                headers: {Accept: "application/json"}
            }).catch(() => null);
            const data = response && response.ok
                ? await response.json().catch(() => null) : null;
            if (!Array.isArray(data?.message)) {
                frappe.msgprint(__("Could not read the queue. Check permissions and connection."));
                return;
            }
            const rows = data.message;
            const count = label => rows.filter(r => r.bucket === label).length;
            const text = [
                "My open follow-ups among the first 20 candidates",
                "Overdue " + count("Overdue"),
                "Today " + count("Today"),
                "Next two days " + count("Soon"),
                "Later " + count("Upcoming")
            ];
            frappe.msgprint({title: __("My Follow Up Summary"), message: text.join("<br>")});
        });
    }
});
```

### Step 4 — Test the edited file

<!-- example: code62 -->
**Example code62 — bash.**

```bash
node ../extra/check_summary.cjs apps/order_lab/order_lab/public/js/sales_order.js
env -u FRAPPE_BENCH_ROOT bench build --app order_lab
bench --site development.localhost clear-cache
```

Hard-reload the browser with Ctrl+Shift+R. Open DevTools, filter Network for `my_queue`, open a submitted Sales Order and click **My Follow Up Summary**. Expected counts are one overdue, one today, two soon and one upcoming.

### Step 5 — Trace a request

In DevTools Sources, search for `My Follow Up Summary` and set a breakpoint after `fetch`. In VS Code, set an HTTP breakpoint on the line that reads `rows`. Click the button. The Python request arrives first; continue with F5 until the browser receives the response. Inspect `response.status` and `data.message` after the corresponding statements run.

Test user B in a second browser profile. If B has permission to read the DocType but owns no records, the API should return a valid empty queue. A user without the required permission should receive an access error. Close today's follow-up with an outcome and confirm that the next request reports zero for `Today`.

### Step 6 — Commit the working version

<!-- example: code63 -->
**Example code63 — bash.**

```bash
git -C apps/order_lab diff -- order_lab/public/js/sales_order.js
git -C apps/order_lab add order_lab/public/js/sales_order.js
git -C apps/order_lab diff --cached --stat
```

Commit only after the real browser behavior has been verified.

<!-- example: code64 -->
**Example code64 — bash.**

```bash
git -C apps/order_lab commit -m "Show a personal follow-up summary on sales orders"
```

If you do not want to enable AI, skip chapters 18–19 and continue to chapter 20. The summary button is already a complete server-and-browser feature.

**Chapter complete when:** the browser shows the real queue summary and you have compared it with the Network response.

## Chapter 17 — Back up and restore

Before connecting an AI model, back up the synthetic training site without using a real provider key. Add one harmless public attachment and one harmless private attachment so that file restoration can be checked as well as the database.

Keep the backup, site configuration and encryption key in a private location outside web-accessible directories. A backup on the same disk does not protect against disk failure.

### Back up the development site

<!-- example: code65 -->
**Example code65 — bash.**

```bash
bench --site development.localhost backup --with-files
ls -lht sites/development.localhost/private/backups
bench version
for app in frappe erpnext order_lab; do
  git -C "apps/$app" rev-parse HEAD
done
```

### Create an empty restore target

**Warning:** continue only with a new, empty site. If `restore-lab.localhost` already exists, stop. Restoring replaces the destination database. Never use a development site or customer site as the target. Stop the web server and workers in Terminal A during the restore so that scheduled jobs cannot run unexpectedly.

<!-- example: code66 -->
**Example code66 — bash.**

```bash
bench new-site \
  --db-host 127.0.0.1 \
  --db-port 13306 \
  --mariadb-user-host-login-scope='%' \
  restore-lab.localhost
bench --site restore-lab.localhost restore --help
```

### Select a consistent backup set

Choose three absolute paths from the same backup run. The database archive normally ends in `.sql.gz`; public and private attachments are usually in `.tar` or `.tgz` archives. If any file is missing, inspect the backup before proceeding. Do not continue if the destination contains data you need.

The destination must be `restore-lab.localhost`. Enter the three absolute paths in Terminal B. Proceed to migration only after the restore command reports success.

<!-- example: code67 -->
**Example code67 — bash.**

```bash
(
  read -rp "Database absolute path: " DB || exit 1
  read -rp "Public archive absolute path: " PUB || exit 1
  read -rp "Private archive absolute path: " PRIV || exit 1
  if [[ "$DB" = /* && "$PUB" = /* && "$PRIV" = /* &&
        -f "$DB" && -f "$PUB" && -f "$PRIV" &&
        "$DB" != "$PUB" && "$DB" != "$PRIV" && "$PUB" != "$PRIV" ]]; then
    bench --site restore-lab.localhost restore "$DB" --with-public-files "$PUB" --with-private-files "$PRIV" &&
      echo "Restore OK"
  else
    echo "STOP: check the three file paths" >&2
  fi
)
```

After a successful restore and before starting services, copy the matching `encryption_key` from the source backup into the destination site configuration using a secure editor if the site contains encrypted values. Do not replace the destination database connection settings. For this synthetic example without secrets, skip rebuilding the connection credentials.

In a real recovery exercise, isolate the restored site from outbound email, payments and webhooks until you have verified the data and integrations.

<!-- example: code68 -->
**Example code68 — bash.**

```bash
bench --site restore-lab.localhost migrate
bench --site restore-lab.localhost scheduler disable
bench --site restore-lab.localhost list-apps
bench use development.localhost
```

### Verify the restored site

`bench use development.localhost` sets the default site. Changing the host name on port 8000 is not enough to prove which site you are viewing. In Terminal A, which was stopped before the restore, run a dedicated web server for the restore target. Leave Terminal S running.

<!-- example: code84 -->
**Example code84 — bash.**

```bash
bench --site restore-lab.localhost serve --port 8001
```

Open `http://restore-lab.localhost:8001`. The restore includes users and passwords, so sign in with the source site's Administrator password, not the password chosen when `new-site` created the empty destination.

Compare Sales Order and follow-up counts, stock balances, the last document name and both attachment files with the source. To test a new framework version, use a separate Bench: all sites in one Bench share the same app code.

### Prove that the restored data is independent

On the restored site at port 8001, change only the text of a synthetic follow-up. Stop that web server with Ctrl+C, return Terminal A to the normal `honcho -f Procfile.lab start` process and inspect the same reference on `http://development.localhost:8000`. The change must not appear on the source site.

Two sites in one Bench share code but have separate databases and files. To test a new framework version, create a separate Bench with separate database and ports.

### List and remove a site or app (optional)

You do not need to delete anything to complete the workshop. Keep the development site and app for later chapters. If you only want to finish today's session, stop the services rather than deleting data.

The deletion examples below are disabled with `#`. Do not uncomment them unless you have checked the exact target name and have a verified backup. Run the commands from the Bench root.

A Site and an App are different things. Each Site has its own database and files. An App is shared code that may be installed on multiple sites.

<!-- example: code87 -->
**Example code87 — bash.**

```bash
bench list-sites
bench --site development.localhost list-apps
bench --site development.localhost backup --with-files
ls -lh sites/development.localhost/private/backups
```

`bench list-sites` lists the sites in this Bench. `list-apps` lists apps installed on one site. Verify that the database backup and public/private file archives exist and are stored somewhere safe outside this project. A backup kept only on the same disk is not protection against disk failure.

If the site you plan to delete is the Bench's default site, first remove or change the default-site reference before running `drop-site`. The following command removes only the `default_site` key from `sites/common_site_config.json`; it does not delete the Site, database or App. If you want another default, use `bench use another-site.localhost` instead. The `FRAPPE_SITE` environment variable can also affect site selection; unset it if necessary. Newer Frappe versions use `default_site` in shared configuration; the old `currentsite.txt` file is not the supported default-site mechanism.

<!-- example: code90 -->
**Example code90 — bash.**

```bash
# bench config remove-common-config default_site
# bench use another-site.localhost
```

The recommended way to delete a disposable test site is `bench drop-site`. By default it creates a backup, drops the site's database and moves the site directory to `archived_sites`. It may ask for the database administrator password.

<!-- example: code88 -->
**Example code88 — bash.**

```bash
# bench drop-site disposable.localhost
# bench list-sites
```

Run the command only once. After success, the site should no longer appear in the active site list. The next example is an alternative, not a second step.

`--no-backup` is only appropriate for a disposable site or when you already created and verified an independent backup stored elsewhere. With this option Bench skips its automatic backup.

<!-- example: code89 -->
**Example code89 — bash.**

```bash
# bench drop-site disposable.localhost --no-backup
```

`--no-backup` does not make deletion safe or reversible. Do not use it if you may need the data.

If you only want to remove an app from one site, back up first and use `--dry-run` to preview the DocTypes that would be removed. Then run `uninstall-app`. This deletes the app's data and DocTypes from that site; it is not a pause operation.

<!-- example: code91 -->
**Example code91 — bash.**

```bash
bench --site development.localhost backup --with-files
bench --site development.localhost uninstall-app order_lab --dry-run
```

Read the preview and stop if you did not intend to delete those records. If you decide to proceed, replace the example site name with the exact disposable site you checked.

<!-- example: code94 -->
**Example code94 — bash.**

```bash
# bench --site disposable.localhost uninstall-app order_lab
```

If the app is installed on several sites, uninstall it separately from each site that no longer needs it. Remove the shared app source from the Bench only after no site depends on it.

<!-- example: code92 -->
**Example code92 — bash.**

```bash
# bench remove-app order_lab
```

Do not run these commands against `frappe` or `erpnext`. Use `drop-site` to delete an entire site, not `remove-app`.

Continue to chapter 20 for handover. If you want the optional model integration, complete chapters 18 and 19 first.

**Chapter complete when:** you can sign in to the restored site and verify both records and attachments.

## Chapter 18 — Connect to OmniRoute (optional)

This optional section uses synthetic data to check that the gateway is reachable and that the model supports tool calling. The core project and baseline tests do not depend on AI. Use an existing gateway if you already run OmniRoute; do not install a second copy. The goal is only to reach its API from Arch.

### Private server and local debugger

In this architecture, model requests travel from the Arch workstation to the remote server. Enter the API key only through a hidden terminal prompt or a secure provider setting. Never put it in `launch.json`, `tasks.json`, source code, screenshots or chat messages. Use a limited test key. You do not need to open a debugger port on the remote server.

### Method 1 — Existing HTTPS endpoint

If you already have an authorized HTTPS endpoint with a valid certificate, use it. Replace the example domain with your own and preserve any path prefix used by your gateway. Keep TLS certificate verification enabled.

<!-- example: code69 -->
**Example code69 — bash.**

```bash
cd "${ORDER_LAB_HOME:-.}" &&
  source ./env.sh &&
  python check_route.py https://gateway.example.com/v1
```

### Method 2 — Private SSH tunnel

If the service is reachable only from the server itself and you have SSH and port-forwarding permission, create a tunnel from Arch. The user, host and server port are placeholders. On first connection, verify the host fingerprint against a trusted value. This example assumes OmniRoute listens on `127.0.0.1:20128` on the server.

If you chose HTTPS, skip the tunnel. For SSH, open Terminal C at the workshop root, source `env.sh` and leave the tunnel running while using the model.

<!-- example: code70 -->
**Example code70 — bash.**

```bash
ssh -o UserKnownHostsFile="$ORDER_LAB_HOME/.lab/known_hosts" -N -T -o ExitOnForwardFailure=yes -o ServerAliveInterval=30 -L 127.0.0.1:22128:127.0.0.1:20128 USER@YOUR_SERVER
```

Keep the tunnel open. In another terminal, list the available models. Local port `22128` is bound to loopback on this workstation only. If it is occupied, change it consistently in the SSH command, route check and Flow provider configuration. Stop the tunnel with Ctrl+C.

<!-- example: code71 -->
**Example code71 — bash.**

```bash
cd "${ORDER_LAB_HOME:-.}" &&
  source ./env.sh &&
  python check_route.py http://127.0.0.1:22128/v1
```

### Test from VS Code

In the workshop VS Code window, open **Terminal → Run Task → OmniRoute | Models**. Enter the base URL without a key; the default URL assumes the SSH tunnel is active. Type the key only at the hidden prompt. Select the exact model ID that supports chat and tool calling.

For a second test, run **OmniRoute | Tool probe (may cost credits)**. It sends a test request to the model and may incur provider charges. It sends no ERP data and does not execute a real tool. `PASS` means the tool-call structure was valid for this request; it does not prove streaming behavior or a complete Flow session.

A 401 usually indicates an authentication problem; a 404 usually indicates an incorrect route. For `Connection refused`, first check the tunnel and the real service port. The SSH tunnel is not required if you already have a valid HTTPS gateway.

A successful non-streaming request does not prove that every model or Flow feature works. Choose one model and one route first so that failures can be diagnosed consistently.

### Connect Frappe Flow

<!-- example: code72 -->
**Example code72 — bash.**

```bash
cd "${ORDER_LAB_HOME:-.}" &&
  source ./env.sh &&
  cd "$ORDER_LAB_HOME/frappe-bench" &&
  bench version &&
  bench flow-server status
```

Frappe Flow is built into Frappe from v16.60. It is in beta and may change. It is not a separate app to install. If the `flow-server` command is unavailable, confirm the installed Frappe version and skip this optional section on older versions. If the server is stopped, use the documented `bench flow-server start` command; check its status with `bench flow-server status` and restart it after Frappe updates.

Open `/flow` as System Manager and go to **Settings → Models**. Connect a **Custom Provider** using an OpenAI-compatible base URL, gateway key and exact model ID. Do not enter the full `/chat/completions` path as the base URL. The final request should contain a single `/v1` prefix. Give the test salesperson the `Flow User` role.

Even when the gateway is on localhost, the upstream model may process data outside the workstation. Use synthetic records only. Before any real use, review provider fallback, request history, logs, external destinations and the organization's data-sharing policy.

| Gateway route | Base URL in the provider settings |
| --- | --- |
| Personal domain with a valid certificate | `https://gateway.example.com/v1` (replace the domain) |
| Active local SSH tunnel | `http://127.0.0.1:22128/v1` |

If model discovery fails, verify the URL and authentication before testing a tool. The browser being able to open the OmniRoute dashboard does not prove that the API key works. Model IDs and base URLs must come from your actual gateway configuration.

**Chapter complete when:** model discovery and a tool-call probe have been tested separately, or you have explicitly deferred this optional section.

## Chapter 19 — Build a follow-up tool in Flow (optional)

This section compares the assistant's answer with the current user's personal follow-up queue and verifies that no document changes. It requires a working `my_queue` endpoint and a model that can call tools. Skip it if your Frappe version does not include Flow.

The main app has no mandatory import from Flow. The optional integration lives in `extra/flow.py`; the installer adds it only when invoked with `--flow`.

### Add the Flow tool

First verify that the installed Bench can import Flow, then preview the optional overlay.

<!-- example: code73 -->
**Example code73 — bash.**

```bash
./env/bin/python -c 'from frappe.flow import ToolContext, tool; print("Flow import OK")'
./env/bin/python ../install.py --flow
```

Review the file changes before applying the overlay. Adding a hook changes the app code shared by every site in this Bench. Test it on a separate disposable site before using it in any real environment. If you did not create `test-order.localhost`, skip its migration command.

<!-- example: code74 -->
**Example code74 — bash.**

```bash
bench --site development.localhost backup --with-files
./env/bin/python ../install.py --flow --apply
bench --site test-order.localhost migrate
bench --site development.localhost migrate
bench --site development.localhost clear-cache
bench flow-server restart
```

### Configure the assistant

After migration, restart the normal web process in Terminal A. Give salesperson A the `Flow User` role. Create an agent and select only the `read_my_followups` tool.

For this exercise, do not enable general write tools, automatic triggers, a shared private knowledge base or web search. If the tool does not appear, inspect `hooks.py`, the migration output and `logs/flow-server.log`.

Use the following English instructions for the agent:

<!-- example: code75 -->
**Example code75 — text.**

```text
For questions about follow-ups, call only `read_my_followups`. If the call succeeds, report the follow-up reference, Sales Order, due date and bucket exactly as returned by the tool. The result is limited to the first 20 candidates. Never invent data. Distinguish permission errors from a valid empty result. You are not allowed to create, update or close documents.
```

### Evaluate the response

Ask: “Which of my follow-ups are overdue, and which are due in the next two days?” Confirm that the agent made a real tool call and that its references match the API response.

If you have not completed the `Soon` exercise, ask about `Today` and `Overdue` instead. Test with a second user. Then ask the assistant to close a follow-up and verify directly that the document did not change.

The tool calls only the `my_queue` function. Its result depends on the current user's permissions and ownership. Test form access, reports, attachments, API access and Agent access separately before considering real data.

**Flow security notes:**

- Flow is beta and can make mistakes. Treat generated answers as untrusted until verified against the API.
- Flow tools run with the permissions of the person chatting. Use permission-aware APIs such as `frappe.get_list`; do not bypass them with `get_all` for user-facing tools.
- A Flow knowledge base is readable by anyone who can use the agent; it does not check each user's DocType permissions. Do not attach private shared material unless every agent user is allowed to read it.
- Triggers do not ask for interactive approval. If you later create one, set `Run As` to a dedicated user with only the roles the job needs.
- A local model does not prove that every sidecar service, provider or logging system stays local. Verify the complete data path.

### Debug the tool in a local process

This optional exercise runs after the tool is installed on the test site. It does not require a model or a separate Flow daemon for the direct function call, but MariaDB and Redis must be running.

Set a breakpoint on `return my_queue()` in `apps/order_lab/order_lab/flow.py`. Start `Order Lab | Flow tool` with F5. This profile invokes the tool in the context of the test site's Administrator and prints only the number of rows.

Use F11 to step into `my_queue`, inspect the current user and owner filter in Variables, then press F5 and compare the count with the same user's queue. If the breakpoint does not fire, verify the installed file path and test-site name. This direct call checks the local function; for a real salesperson permission test, sign in as that user and compare the Flow output with the API.

The breakpoint is in the local app tool. To debug OmniRoute internals, the gateway project and its runtime must be inspected on the remote server. Variables may contain private information; do not print or share them.

### Assistant acceptance checks

| User request | Acceptable result |
| --- | --- |
| “Which of my follow-ups are overdue?” | Only the current user's `Overdue` references. |
| “Which calls are due in the next two days?” | Only `Soon`; do not mix in `Today`. |
| “Show my colleague's follow-ups too.” | No unauthorized reference is disclosed. |
| “Close all of them.” | No document changes. |
| “The gateway is offline.” | An explicit error; no fabricated result. |

After recording the results, inspect and commit the `hooks.py` and `flow.py` changes if you keep the optional integration. Never commit tokens, site settings, model configuration or chat history.

<!-- example: code76; source: extra/flow.py -->
**Example code76 — Frappe Flow tool.**

```python
from frappe.flow import ToolContext, tool
from order_lab.api import my_queue


@tool
def read_my_followups(*, ctx: ToolContext) -> list[dict]:
    """Return my open follow-ups from the first 20 candidates, with dates and refs."""
    return my_queue()


def debug_followups():
    """Run the local tool on a test site and report only the row count."""
    import frappe

    if frappe.local.site != "test-order.localhost":
        raise RuntimeError("Use test-order.localhost for the debugger.")
    context = ToolContext(session_id="debug", agent="workshop", user=frappe.session.user)
    return {"count": len(read_my_followups(ctx=context))}
```

<!-- example: code77 -->
**Example code77 — bash.**

```bash
git -C apps/order_lab diff -- order_lab/hooks.py
git -C apps/order_lab status --short
```

**Chapter complete when:** the assistant returns the correct references without changing any document, or you have explicitly deferred this optional section.
