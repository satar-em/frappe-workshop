# 04 — App development

This document covers chapters 9–10: create a Bench-generated Frappe app, install the workshop starter without overwriting user work, and trace the request from a form button to the database.

## Chapter 09 — Install the follow-up app

The technical app name is `order_lab`; its display title must be exactly `Order Lab`.

`bench new-app` creates the standard package, module, `hooks.py` and installation metadata. The ZIP archive is **not** a direct `bench get-app` source. The directory `order_lab/` in this workshop is a starter overlay that is copied into a Bench-generated app by `install.py`.

### Enter the Bench root

Confirm that the workshop directory is the parent of `frappe-bench`. Run the install commands from the Bench root. Do not overwrite an existing app. If you already created `order_lab`, compare its files with the starter instead of creating it again.

<!-- example: code23 -->
**Example code23 — bash.**

```bash
cd "${ORDER_LAB_HOME:-.}" &&
  source ./env.sh &&
  cd "$ORDER_LAB_HOME/frappe-bench"
```

<!-- example: code24 -->
**Example code24 — bash.**

```bash
pwd
ls ../install.py
bench version
bench --site development.localhost list-apps
bench --site development.localhost backup --with-files
git config user.name
git config user.email
```

### Configure Git identity

If `git config user.name` and `git config user.email` are empty, set a temporary identity for this shell. Replace the example values with your own. Git may need these values when creating the first commit; environment variables are inherited by child processes.

<!-- example: code25 -->
**Example code25 — bash.**

```bash
export GIT_AUTHOR_NAME="Lab Developer"
export GIT_AUTHOR_EMAIL="developer@example.test"
export GIT_COMMITTER_NAME="$GIT_AUTHOR_NAME"
export GIT_COMMITTER_EMAIL="$GIT_AUTHOR_EMAIL"
```

### Create the app

Run `bench new-app order_lab` only if `apps/order_lab` does not exist. Set the app title to `Order Lab`. A description such as `Sales follow-up training` is sufficient. Automatic CI generation is not needed for this local exercise. If an earlier attempt stopped partway through, inspect the app directory before retrying.

<!-- example: code26 -->
**Example code26 — bash.**

```bash
env -u FRAPPE_BENCH_ROOT bench new-app order_lab
```

### Preview and apply the starter overlay

Read `modules.txt` and run the installer in preview mode. You should see `ADD` entries for new files and `APPEND` for the required `hooks.py` assignments. The installer refuses to overwrite a different existing file. If it reports `Existing file differs`, compare the file manually. Do not rerun the installer to undo your own changes.

<!-- example: code27 -->
**Example code27 — bash.**

```bash
cat apps/order_lab/order_lab/modules.txt
./env/bin/python ../install.py
```

After reviewing the plan, apply it once. If a command fails, determine why before continuing.

<!-- example: code28 -->
**Example code28 — bash.**

```bash
./env/bin/python ../install.py --apply
git -C apps/order_lab status --short
git -C apps/order_lab diff -- order_lab/hooks.py
bench --site development.localhost install-app order_lab
bench --site development.localhost migrate
env -u FRAPPE_BENCH_ROOT bench build --app order_lab
bench --site development.localhost clear-cache
bench --site development.localhost list-apps
```

Restart the normal web process in Terminal A after the app is installed. Keep Terminal S running. In the browser, perform a hard reload and search Desk for **Order Follow Up** as Administrator. The app does not need a standalone page; the entry point is the Sales Order form.

### Save a clean baseline in Git

Before making personal changes, commit the clean starter. Add only the intended app source files. If Git asks for identity, repeat the temporary `export` commands in the same shell.

<!-- example: code29 -->
**Example code29 — bash.**

```bash
git -C apps/order_lab add order_lab
git -C apps/order_lab diff --cached --stat
```

Review the staged file list and ensure that no credentials, site configuration or local data are included. Then create the baseline commit.

<!-- example: code30 -->
**Example code30 — bash.**

```bash
git -C apps/order_lab commit -m "Add personal order follow-ups"
```

### Verify the installation

<!-- example: code31 -->
**Example code31 — bash.**

```bash
ls apps/order_lab/order_lab
git -C apps/order_lab status --short
bench --site development.localhost list-apps
```

Installing an app in a Bench makes its code available to all sites in that Bench. Installing the app on a Site creates its DocTypes and site data. If the app directory exists but `list-apps` does not show it for the development site, these are two different installation layers.

### Reference: installer implementation

The following is the full `install.py` starter-overlay installer. It previews by default, supports `--apply`, supports a read-only `--check` mode and refuses to overwrite files that differ from the starter. The code is also checked against the repository source by the documentation test.

<!-- example: code32; source: install.py -->
**Example code32 — complete installer implementation.**

```python
"""Add starter files to a fresh Bench-generated app. Never replace edited files."""
import argparse
import ast
from pathlib import Path
import sys
from paths import local

base = Path(__file__).resolve().parent
target = Path.cwd() / "apps" / "order_lab" / "order_lab"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--flow", action="store_true", help="add optional Flow hook")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="fail on missing or differing starter files and hooks")
    mode.add_argument("--apply", action="store_true", help="write files after reviewing the plan")
    args = parser.parse_args()
    hooks = local(target / "hooks.py")
    local(target / "modules.txt")
    if not hooks.is_file() or not (target / "modules.txt").is_file():
        sys.exit("Run in frappe-bench after bench new-app order_lab.")
    if "Order Lab" not in (target / "modules.txt").read_text().splitlines():
        sys.exit("Expected default module Order Lab. Check modules.txt.")
    if args.flow:
        if not (target / "api.py").is_file():
            sys.exit("Install the base project first.")
        try:
            from frappe.flow import ToolContext, tool
        except ImportError:
            sys.exit("Use ./env/bin/python with a Flow-capable Frappe build.")
        plan = [(base / "extra/flow.py", target / "flow.py")]
        keys = {"flow_tools": ["order_lab.flow.read_my_followups"]}
    else:
        root = base / "order_lab"
        plan = [(p, target / p.relative_to(root)) for p in sorted(root.rglob("*"))
                if p.is_file() and p.suffix in (".py", ".js", ".json")]
        keys = {"required_apps": ["erpnext"],
                "doctype_js": {"Sales Order": "public/js/sales_order.js"}}
    existing = hooks.read_text()
    tree = ast.parse(existing)
    additions = ""
    for key, value in keys.items():
        line = f"{key} = {value!r}"
        # Only accept a single unconditional literal assignment. Never import hooks.
        bindings = [n for n in ast.walk(tree) if isinstance(n, ast.Name)
                    and n.id == key and isinstance(n.ctx, (ast.Store, ast.Del))]
        if bindings:
            for stmt in tree.body:
                if isinstance(stmt, ast.Assign) and stmt.targets == bindings and len(bindings) == 1:
                    try:
                        if ast.literal_eval(stmt.value) == value:
                            break
                    except (ValueError, TypeError):
                        pass
            else:
                sys.exit("Merge manually. Existing hook: " + key)
            continue
        additions += "\n" + line + "\n"
    todo = []
    for src, dst in plan:
        local(src)
        local(dst)
        if dst.exists():
            if not dst.is_file():
                sys.exit("Expected a regular file: " + str(dst))
            if dst.read_bytes() == src.read_bytes() or (dst.name == "__init__.py" and not args.check):
                continue
            sys.exit("Existing file differs. Review manually: " + str(dst))
        todo.append((src, dst))
        print("ADD", dst.relative_to(target))
    if additions:
        print("APPEND hooks.py", additions)
    if args.check:
        if todo or additions:
            sys.exit("Missing starter files or hooks.")
        print("Selected starter files and hooks match.")
        return
    if not args.apply:
        print("Preview only. Use --apply after review.")
        return
    for src, dst in todo:
        dst.parent.mkdir(parents=True, exist_ok=True)
        with dst.open("xb") as f:
            f.write(src.read_bytes())
    if additions:
        with hooks.open("a") as f:
            f.write(additions)
    print("Done. Next: install-app or migrate as described in the guide.")


if __name__ == "__main__":
    main()
```

**Chapter complete when:** `order_lab` appears in `list-apps` and searching Desk for **Order Follow Up** opens the DocType.

## Chapter 10 — From click to database

Open `$ORDER_LAB_HOME/frappe-bench/apps/order_lab/order_lab`. From this chapter onward, the installed copy is the source you edit. The downloaded workshop folder is the reference and standalone exercise. Use the following command to inspect the installed package.

<!-- example: code33 -->
**Example code33 — bash.**

```bash
find apps/order_lab/order_lab -type f ! -path '*/__pycache__/*' | sort
```

The flow has three distinct parts:

1. The browser renders the button.
2. The server validates and saves the follow-up.
3. A separate read request returns the personal queue.

### Form event and button

The `doctype_js` entry in `hooks.py` connects `public/js/sales_order.js` to Sales Order. The `refresh` event runs when the form opens or refreshes.

The **New Follow Up** button appears only when the Sales Order is submitted, not stopped/on hold/closed, not fully delivered, and the current user has Create permission for the follow-up DocType. The button calls `frappe.new_doc` with the Sales Order reference; no record has been saved yet. On narrow screens, also inspect the menu of additional buttons.

<!-- example: code34 -->
**Example code34 — javascript.**

```javascript
frappe.new_doc("Order Follow Up", {sales_order: so.name});
```

### DocType and server validation

`order_lab/doctype/order_follow_up/order_follow_up.json` defines the model:

- `sales_order` is a Link field;
- `due_date` is a Date field;
- `status` is a Select field with `Open` and `Closed`;
- `notes` stores a short outcome.

The core fields are required. The default status is `Open`, the default due date is today, and names use the `OFU-` prefix. This is a normal DocType, so Save is sufficient; it is not a submittable document.

In `order_follow_up.js`, `toggle_reqd` makes the outcome mandatory when the user selects `Closed`. The Link query in the form filters on `docstatus`, but does not enforce every business rule. A user could select a fully delivered order through another path; the server controller rejects an open follow-up for that order.

In `order_follow_up.py`, the `validate` method loads the Sales Order from the database and checks the current user's `read` permission on that order. It then passes the trusted server values to `rules.py`. Hiding the button is not enough: the same rules must apply when a record is created through the API or another client.

### Read the personal queue

After Save, a GET request to `my_queue` in `api.py` reads at most 20 open follow-ups for the current owner, ordered by due date. It then removes rows whose linked Sales Orders are not readable by the current user.

The API returns only the follow-up reference, Sales Order reference, due date and date bucket. It does not return notes or customer names. The result may contain fewer than 20 rows because the first 20 candidate follow-ups are fetched before inaccessible orders are filtered out. A later authorized row does not fill the gap; this is an explicit contract of the current exercise, not a count of every follow-up in the company.

The rules intentionally allow multiple follow-ups for one Sales Order. When the order becomes fully delivered, an existing follow-up is not automatically closed; the owner should record the outcome and close it. A closed follow-up with a non-empty outcome can be created directly. A Link to a Sales Order may affect what happens when the order is cancelled or deleted, so test that behavior only with synthetic data.

### Inspect the browser request

Open browser DevTools with F12 and select **Network → Fetch/XHR**. Click **New Follow Up**, choose a date and save. Inspect the save request for the DocType and `sales_order` field. After closing the form, search Desk for the generated `OFU-...` reference. Never share session cookies or authentication headers.

### Source examples

The following snippets are the starter versions. Use the installed files for changes.

<!-- example: code35 -->
**Example code35 — javascript.**

```javascript
frappe.ui.form.on("Sales Order", {
    refresh(frm) {
        const so = frm.doc;
        if (so.docstatus !== 1 || !frappe.model.can_create("Order Follow Up")) return;
        if (["Closed", "On Hold", "Cancelled", "Completed"].includes(so.status)) return;
        if (Number(so.per_delivered || 0) >= 100) return;
        frm.add_custom_button(__("New Follow Up"), () => {
            frappe.new_doc("Order Follow Up", {sales_order: so.name});
        });
    }
});
```

<!-- example: code36 -->
**Example code36 — json.**

```json
{
 "doctype": "DocType",
 "name": "Order Follow Up",
 "module": "Order Lab",
 "autoname": "format:OFU-{#####}",
 "engine": "InnoDB",
 "track_changes": 1,
 "sort_field": "due_date",
 "sort_order": "ASC",
 "field_order": ["sales_order","due_date","status","notes"],
 "fields": [
  {"fieldname":"sales_order","fieldtype":"Link","label":"Sales Order","options":"Sales Order","reqd":1,"in_list_view":1,"in_standard_filter":1},
  {"fieldname":"due_date","fieldtype":"Date","label":"Follow-up Date","reqd":1,"default":"Today","in_list_view":1,"in_standard_filter":1},
  {"fieldname":"status","fieldtype":"Select","label":"Status","options":"Open\nClosed","default":"Open","reqd":1,"in_list_view":1,"in_standard_filter":1},
  {"fieldname":"notes","fieldtype":"Small Text","label":"Outcome / Notes"}
 ],
 "permissions": [
  {"role":"System Manager","create":1,"read":1,"write":1,"delete":1,"report":1},
  {"role":"Sales User","if_owner":1,"create":1,"read":1,"write":1,"report":1}
 ]
}
```

<!-- example: code37 -->
**Example code37 — javascript.**

```javascript
frappe.ui.form.on("Order Follow Up", {
    setup(frm) {
        frm.set_query("sales_order", () => ({
            filters: { docstatus: 1 }
        }));
    },
    refresh(frm) {
        frm.toggle_reqd("notes", frm.doc.status === "Closed");
    },
    status(frm) {
        frm.toggle_reqd("notes", frm.doc.status === "Closed");
    }
});
```

<!-- example: code38; source: order_lab/order_lab/doctype/order_follow_up/order_follow_up.py -->
**Example code38 — follow-up controller.**

```python
import frappe
from frappe.model.document import Document
from frappe.utils import flt
from order_lab.rules import RuleError, validate_entry


class OrderFollowUp(Document):
    def validate(self):
        if not self.sales_order or not self.due_date:
            frappe.throw("Sales order and due date are required.")
        order = frappe.get_doc("Sales Order", self.sales_order)
        order.check_permission("read")
        try:
            validate_entry(self.status, self.notes, order.docstatus,
                           order.status, flt(order.per_delivered))
        except RuleError as exc:
            frappe.throw(str(exc))
```

<!-- example: code39; source: order_lab/rules.py -->
**Example code39 — shared business rules.**

```python
"""Business rules. No database or Frappe imports."""
from datetime import date


class RuleError(ValueError):
    pass


def validate_entry(status, notes, docstatus, order_status, delivered):
    if status not in ("Open", "Closed"):
        raise RuleError("Invalid follow-up status.")
    if status == "Closed" and not (notes or "").strip():
        raise RuleError("Enter an outcome before closing the follow-up.")
    if status == "Open":
        if docstatus != 1:
            raise RuleError("Open follow-ups require a submitted order.")
        if order_status in ("Closed", "On Hold", "Cancelled", "Completed"):
            raise RuleError("This order is inactive.")
        if delivered >= 100:
            raise RuleError("This order has been fully delivered.")


def bucket(due: date, today: date) -> str:
    days = (due - today).days
    if days < 0:
        return "Overdue"
    if days == 0:
        return "Today"
    return "Upcoming"
```

<!-- example: code40; source: order_lab/api.py -->
**Example code40 — read-only queue API.**

```python
import frappe
from frappe.utils import getdate, today
from order_lab.rules import bucket


@frappe.whitelist(methods=["GET"])
def my_queue():
    """Read at most 20 open personal follow-ups, skipping inaccessible orders."""
    rows = frappe.get_list(
        "Order Follow Up",
        filters={"owner": frappe.session.user, "status": "Open"},
        fields=["name", "sales_order", "due_date"],
        order_by="due_date asc, name asc", limit_page_length=20,
    )
    if not rows:
        return []
    visible = frappe.get_list(
        "Sales Order", filters={"name": ["in", [r["sales_order"] for r in rows]]},
        fields=["name"], limit_page_length=20,
    )
    allowed = {r["name"] for r in visible}
    current = getdate(today())
    return [
        {"ref": r["name"], "order": r["sales_order"], "due": str(r["due_date"]),
         "bucket": bucket(getdate(r["due_date"]), current)}
        for r in rows if r["sales_order"] in allowed
    ]
```

### Version 16 API notes

This workshop's `my_queue` endpoint is read-only and explicitly allows GET. Keep that boundary strict: use GET only for reads and declare `@frappe.whitelist(methods=["POST"])` for every state-changing method. Whitelisting alone is not proof that a method is read-only or that unsafe HTTP verbs are blocked. A 2026 Frappe security advisory on workflow approval is a useful reminder to review method restrictions and update to patched framework releases. Do not add a write operation to `my_queue` or return an empty list when an authorization error occurs.

The endpoint uses the standard `/api/method/...` RPC route. Frappe also documents API v2, but this read-only exercise does not need a migration to it. The important invariant is that the server checks the user's permissions and returns only the fields required by the UI.

**Chapter complete when:** you can trace the hook, button, DocType, server validation and read-only queue request from source to browser.
