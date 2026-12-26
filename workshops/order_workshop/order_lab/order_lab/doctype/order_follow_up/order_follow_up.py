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
