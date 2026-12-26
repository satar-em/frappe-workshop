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
