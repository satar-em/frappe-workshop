"""Run with bench on a dedicated test site. No live orders required."""
import unittest
from unittest.mock import patch, Mock
import frappe
from order_lab.api import my_queue
from order_lab.order_lab.doctype.order_follow_up.order_follow_up import OrderFollowUp


class TestOrderLab(unittest.TestCase):
    def test_schema_and_controller(self):
        doc = frappe.new_doc("Order Follow Up")
        self.assertIsInstance(doc, OrderFollowUp)
        self.assertEqual(doc.meta.get_field("sales_order").options, "Sales Order")
        self.assertEqual(doc.status, "Open")

    def test_reject_blank_outcome(self):
        doc = frappe.new_doc("Order Follow Up")
        doc.update(dict(status="Closed", sales_order="DEMO", due_date="2026-01-01", notes="  "))
        order = Mock(docstatus=1, status="To Deliver", per_delivered=0)
        with patch("frappe.get_doc", return_value=order):
            with self.assertRaises(frappe.ValidationError):
                doc.validate()
        order.check_permission.assert_called_with("read")

    def test_queue_is_readable(self):
        self.assertIsInstance(my_queue(), list)

    def test_personal_queue_and_closure(self):
        """Use synthetic records inside a savepoint on the dedicated workshop site."""
        if frappe.local.site != "test-order.localhost":
            self.skipTest("Requires the dedicated workshop site")
        from frappe.utils import today

        original_user = frappe.session.user
        suffix = frappe.generate_hash(length=10)
        point = "order_lab_" + suffix
        frappe.db.savepoint(point)
        try:
            frappe.set_user("Administrator")
            # A minimal test fixture avoids posting an ERP transaction or changing stock.
            order = frappe.new_doc("Sales Order")
            order.update(dict(name="LAB-" + suffix, docstatus=1, status="To Deliver", per_delivered=40))
            order.db_insert()
            follow = frappe.get_doc(dict(doctype="Order Follow Up", sales_order=order.name,
                                         due_date=today(), status="Open")).insert()
            users = [f"lab-{suffix}-{i}@example.test" for i in (1, 2)]
            for email in users:
                frappe.get_doc(dict(doctype="User", email=email, first_name="Lab",
                                    send_welcome_email=0, user_type="System User",
                                    roles=[dict(role="Sales User")])).insert()
            frappe.db.set_value("Order Follow Up", follow.name, "owner", users[0])
            frappe.set_user(users[0])
            self.assertEqual(my_queue(), [dict(ref=follow.name, order=order.name,
                                               due=today(), bucket="Today")])
            frappe.set_user(users[1])
            self.assertEqual(my_queue(), [])
            frappe.set_user(users[0])
            follow.reload()
            follow.status = "Closed"
            follow.notes = "Confirmed"
            follow.save()
            self.assertEqual(my_queue(), [])
        finally:
            frappe.set_user(original_user)
            frappe.db.rollback(save_point=point)
