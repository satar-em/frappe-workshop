# 05 — API and testing

This document covers chapters 11–14: prove that the queue is personal, inspect the API response, debug the real web request and run integration tests on a separate site.

## Chapter 11 — Three orders and two users

Use two independent browser sessions and two test accounts to prove that each salesperson sees a personal queue.

### Prepare a minimal sales scenario

If you plan to do the purchasing and stock exercises later, create a company with a base currency and fiscal year, one Customer and one sellable Item in the Setup Wizard.

Create a new Sales Order with a Customer, a delivery date of tomorrow, one item row with quantity 5 and rate 150, and a warehouse if required. For the button exercise, you do not need to create a receipt or invoice. Keep the first order in Draft and submit a second order.

If you completed chapter 7, reuse the order that has already been delivered. Otherwise, perform the delivery test after supplying stock and submitting a Delivery Note. To test partial delivery, deliver 2 of the 5 units and submit the Delivery Note; verify the order's delivery percentage. Complete the order by delivering the remaining 3 units in a second Delivery Note.

### Test user roles

For salesperson A, verify the `Sales User` role and Read permission on Sales Order. A `System Manager` has much broader administrative access. First test B without access to the follow-up DocType, then grant B the `Sales User` role and repeat.

For the ownership-isolation test, A and B must both be allowed to read the same Sales Order, and neither account may be a System Manager. Otherwise, an access denial could hide a broken owner filter.

| Scenario | Action | Expected observation |
| --- | --- | --- |
| Draft | Open the Sales Order | No follow-up button. |
| Submitted, not delivered | Click **New Follow Up** | New form contains the Sales Order reference and `Open` status. |
| 2 of 5 delivered | Reopen the order | Follow-up is still available at 40%. |
| 5 of 5 delivered | Try creating an open follow-up from the list | Button is hidden and the server rejects the open follow-up. |
| On Hold or Closed order | Try an open follow-up | Server rejects it. |
| Close with whitespace-only notes | Save as Closed | Save is rejected. |
| Close with a meaningful outcome | Save | The record remains, but is absent from the open queue. |
| B without permission | Open A's form and API | A's reference must not be disclosed. Do not confuse access denial with a valid empty queue. |
| B with Sales User | Open the same order as B | B's personal queue must not contain A's follow-up. |
| Revoke A's Sales Order Read access | Read the queue as A | The order reference is omitted or the request is denied. |

### Compare the list and report

As user A, create three open follow-ups for one active Sales Order: one due yesterday, one due today and one due in two days. Record their references.

In the Order Follow Up List, filter `status = Open` and sort by `due_date`. In Report Builder, add Name, Sales Order, Follow-up Date, Status and Owner. Filter for open status and a due date up to today.

Compare the first two rows with the list. Close the overdue record with an outcome such as `Customer confirmed delivery`. Only today's record should remain among those three in the report. If you are still Administrator, you will not see records owned by salesperson A when owner permissions apply.

**Chapter complete when:** you have created and closed a follow-up from a Sales Order and compared access for two users.

## Chapter 12 — Inspect the API response

Distinguish a successful empty queue from an authentication or permission error.

### Read the queue in the browser

While logged in as salesperson A, open the URL below in the same browser. It uses the existing session cookie. If you changed the web port, update the URL. A direct browser navigation issues GET.

<!-- example: code41 -->
**Example code41 — text.**

```text
http://development.localhost:8000/api/method/order_lab.api.my_queue
```

Using the records from chapter 11, find the two open references due today and in two days. If there is old test data, compare only the references you just created. If you revoked the user's Sales Order permission in the previous exercise, restore it for this test.

The response may contain fewer than 20 rows. The API first fetches at most 20 open follow-ups for the current owner, sorted by due date and reference, then removes follow-ups whose linked Sales Orders are not readable. If three of those 20 are inaccessible, the response contains 17 rows; later candidates do not fill the gaps. Do not report this as the total number of follow-ups.

### Example response

The response below is synthetic. The actual date depends on the site's date. The code compares the follow-up due date, not the Sales Order delivery date.

<!-- example: code42 -->
**Example code42 — json.**

```json
{"message":[{"ref":"OFU-00002","order":"SAL-ORD-0001","due":"2026-12-25","bucket":"Today"}]}
```

After you close a follow-up, its reference should disappear from the next response. A successful empty list is different from HTTP 403. This endpoint is GET-only and must not change data.

For the raw DocType list that the current role can read, inspect `/api/resource/Order%20Follow%20Up`. An administrator's raw list may include records belonging to other users; `my_queue` explicitly limits results to the current owner.

### Test from the terminal

For a browser-independent check, use `extra/check_queue.py`. Create an API key for a restricted test user in **User → API Access**. Do not use the Administrator key. The script connects to `127.0.0.1:8000` and the default Host; adjust it before running if your setup differs.

The key and secret are entered through hidden prompts. Enter the login user exactly as Frappe stores it and a follow-up reference such as `OFU-00002`. Use `present` while it is open and `absent` after closing it. Keep fewer than 20 candidate records during this exercise.

<!-- example: code43 -->
**Example code43 — bash.**

```bash
cd "${ORDER_LAB_HOME:-.}" &&
  source ./env.sh &&
  python extra/check_queue.py
```

You can use curl as an alternative. Do not paste a token into shell history or a tracked file. Rotate the test token after the exercise. Real deployments must use HTTPS.

<!-- example: code44 -->
**Example code44 — bash.**

```bash
(
  set +x
  read -rsp "API key: " key
  echo
  read -rsp "API secret: " secret
  echo
  url=http://development.localhost:8000
  for path in 'method/frappe.auth.get_logged_user' 'method/order_lab.api.my_queue'; do
    printf 'Authorization: token %s:%s\n' "$key" "$secret" |
      curl --noproxy '*' --resolve development.localhost:8000:127.0.0.1 -sS -H @- -w '\nHTTP %{http_code}\n' "$url/api/$path"
  done
)
```

### Separate permission failures from empty results

The browser window logged in as A should show A's open follow-up. Open a private browser window as B and request the same endpoint. If B can read the Sales Order but does not own the follow-up, A's reference must not appear. A user with no permission may receive an access error. Do not convert every error into an empty array.

The queue reads only the first 20 candidates before filtering inaccessible orders. The number returned is not the total number of follow-ups for the company. Keep this limitation visible in the UI and in any assistant prompt.

**Chapter complete when:** you have read the JSON response as the same user and verified that closing a follow-up changes the next response.

## Chapter 13 — Debug web requests in VS Code

Stop the normal web process and let VS Code launch the Python process that receives the browser request. This ensures the breakpoint is in the process that produces the response.

### Prepare the Bench debugger

The normal Terminal A process is running at this point. Stop it with Ctrl+C. Open `frappe-bench` as the VS Code workspace. In Terminal B, where `env.sh` is already sourced, copy the debugger template from the workshop. The standalone `.vscode/launch.json` is for the demo and chapter 2 tests; do not overwrite it.

There are three relevant paths, all relative to the workshop root:

- `.vscode/launch.json` — standalone demo and test profiles;
- `templates/bench/.vscode/launch.json` — the Bench template;
- `frappe-bench/.vscode/launch.json` — the active Bench profiles.

If the destination exists, `cp -n` leaves it unchanged. If you already have workshop profiles, do not copy again. Merge only missing entries from the template into the destination's `configurations` array, preserving your own settings.

<!-- example: code45 -->
**Example code45 — bash.**

```bash
cd "${ORDER_LAB_HOME:?Source env.sh first}/frappe-bench" &&
  mkdir -p .vscode &&
  cp -n ../templates/bench/.vscode/launch.json .vscode/launch.json &&
  code .
```

In Run and Debug, you should see `Order Lab | Frappe HTTP`, `Order Lab | Site tests` and `Order Lab | Flow tool`. Select the HTTP profile first. Before pressing F5, free the web port by starting the debug Procfile in Terminal A.

<!-- example: code46 -->
**Example code46 — bash.**

```bash
honcho -f Procfile.debug start
```

In VS Code, start `Order Lab | Frappe HTTP` with F5. Set a breakpoint on `rows = frappe.get_list` in `apps/order_lab/order_lab/api.py`. While logged in, open `/api/method/order_lab.api.my_queue` in the browser. Inspect `frappe.session.user` and then `rows` in Variables. Press F5 to continue.

For a second exercise, set a breakpoint in `order_follow_up.py` on the controller's `validate` method and save a follow-up form. The HTTP profile does not debug a separate worker process or a remote Flow service. Use browser DevTools Sources for JavaScript. Python changes require a debugger restart because hot reload is disabled.

### Select the right profile and interpreter

If you use a second VS Code window, open the Bench root and select this Bench's `env/bin/python`. For the HTTP request, debug the installed source under `apps/order_lab/order_lab`.

Set a breakpoint in `api.py` on `rows = frappe.get_list(...)` and open the API URL as an authorized user. Use F10 to step over the query and inspect the result on the next line. The browser will wait while the process is paused.

To debug the controller, open `apps/order_lab/order_lab/order_lab/doctype/order_follow_up/order_follow_up.py` and set a breakpoint on `order.check_permission("read")`. Save a follow-up from an active order and inspect `self.status` and `order.per_delivered`. Use F11 to step into Frappe code if needed.

If the breakpoint is hollow, check the file path in Call Stack, the active VS Code window, selected profile and loaded module. Put breakpoints on executable statements, not blank or comment lines. The HTTP profile cannot stop a worker or remote service. Restart the debugger after editing Python.

### Return to normal operation

Stop the web debugger in VS Code with Shift+F5. Stop Honcho in Terminal A with Ctrl+C. To return to normal mode, start the regular Procfile from the Bench root.

<!-- example: code47 -->
**Example code47 — bash.**

```bash
honcho -f Procfile.lab start
```

A browser request may wait while the debugger is paused. If port 8000 is already occupied, ensure the normal and debug web processes are not running at the same time. There is no need to expose the local debugger port on a public network.

**Chapter complete when:** you have stopped once in the real `validate` method and once while `my_queue` handles an authorized request.

## Chapter 14 — Test on a separate site

Run integration tests against a separate disposable site. Keep three test types distinct:

1. `tests/` contains pure-Python tests and small Frappe adapters/mocks.
2. `tests/forms.cjs` simulates client-side form events.
3. `order_lab/test_order_lab.py` runs inside a real Frappe site with a test database.

Manual access checks with two browser accounts are still required.

### Create the dedicated test site

**Warning:** the following commands create a new, empty site. If `test-order.localhost` already exists and contains useful data, stop. Use the database root password for the local MariaDB service and choose a separate Administrator password. If the site already exists, skip creation and install only missing apps after checking `list-apps`.

<!-- example: code48 -->
**Example code48 — bash.**

```bash
bench new-site \
  --db-host 127.0.0.1 \
  --db-port 13306 \
  --mariadb-user-host-login-scope='%' \
  test-order.localhost
bench --site test-order.localhost install-app erpnext
bench --site test-order.localhost install-app order_lab
bench --site test-order.localhost set-config allow_tests 1
bench use development.localhost
```

### Run the site tests

The tests create synthetic records and roll their changes back. They do not post real sales or stock transactions. Never run them on a production site. If the test site requests Setup Wizard completion, use fictional data.

<!-- example: code49 -->
**Example code49 — bash.**

```bash
bench --site test-order.localhost migrate
bench --site test-order.localhost run-tests --module order_lab.test_order_lab
```

Expect four tests. They check controller discovery and the Link field, closing without notes using a synthetic order, reading the queue through the ORM, and separation between two Sales User accounts on the test site. The fourth test uses a synthetic order and two users, and verifies that a closed follow-up is removed from the queue. The suite does not test real accounting or stock postings.

If zero tests run, verify the module name and that the test site has the required apps. If you enabled tests on the development site by mistake, set `allow_tests` back to `0` there after reviewing the change.

### Diagnose the failing layer

Start by asking which layer failed:

- If the button is missing, check `docstatus`, order status, delivery percentage, Create permission and `hooks.py`.
- If the form opens but Save fails, read the validation message and the traceback in Terminal A.
- If the record saves but the API is empty, inspect owner, follow-up status, due date and permission to read the linked Sales Order.

Inspect app registration and metadata from the Bench console.

<!-- example: code50 -->
**Example code50 — bash.**

```bash
bench --site development.localhost list-apps
bench --site development.localhost console
```

<!-- example: code51 -->
**Example code51 — python.**

```python
import frappe
print(frappe.get_hooks("doctype_js").get("Sales Order"))
print(frappe.get_meta("Order Follow Up").get_field("sales_order").options)
print(type(frappe.new_doc("Order Follow Up")))
```

Exit the console with Ctrl+D. A Python-only change requires restarting the process that imports it. A DocType JSON change requires migration on the test site first. A JavaScript change may require an asset build, cache clear and hard browser reload.

For the site integration tests, use the `Order Lab | Site tests` profile only after chapter 14 has created `test-order.localhost`. This profile targets that exact site. Confirm that it is disposable before pressing F5. MariaDB and Redis must be running; a second web server is not needed for these four tests.

### Check the app environment

Run the final doctor check from Terminal B during normal operation. If a breakpoint is active, the ping may time out because the request is paused.

<!-- example: code52 -->
**Example code52 — bash.**

```bash
python ../doctor.py app
```

The doctor checks the app path, VS Code configuration and HTTP response. Also perform the manual role checks from chapters 11 and 12.

**Chapter complete when:** you understand the difference between standalone tests, site integration tests and tests with real user accounts, and have recorded the test-site output.
