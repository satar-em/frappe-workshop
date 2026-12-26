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
