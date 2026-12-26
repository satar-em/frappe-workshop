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
