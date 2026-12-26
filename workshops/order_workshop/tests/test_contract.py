"""Static contracts. Live authorization still requires a real site."""
import json
import re
from pathlib import Path
import unittest

APP = Path(__file__).resolve().parents[1] / "order_lab"
DOCTYPE = APP / "order_lab/doctype/order_follow_up/order_follow_up.json"


class StarterContract(unittest.TestCase):
    def setUp(self):
        self.schema = json.loads(DOCTYPE.read_text(encoding="utf-8"))

    def test_fields_and_status(self):
        fields = {field["fieldname"]: field for field in self.schema["fields"]}
        self.assertEqual(len(fields), len(self.schema["fields"]))
        self.assertCountEqual(self.schema["field_order"], fields.keys())
        self.assertEqual(fields["sales_order"]["fieldtype"], "Link")
        self.assertEqual(fields["sales_order"]["options"], "Sales Order")
        self.assertEqual(fields["due_date"]["fieldtype"], "Date")
        self.assertEqual(fields["status"]["options"].splitlines(), ["Open", "Closed"])
        self.assertEqual(fields["status"]["default"], "Open")
        for key in ("sales_order", "due_date", "status"):
            self.assertEqual(fields[key]["reqd"], 1)
        self.assertFalse(fields["notes"].get("reqd"))

    def test_personal_access_defaults(self):
        permissions = self.schema["permissions"]
        self.assertCountEqual([p["role"] for p in permissions], ["Sales User", "System Manager"])
        sales = next(p for p in permissions if p["role"] == "Sales User")
        for key in ("if_owner", "read", "write", "create"):
            self.assertEqual(sales[key], 1)
        for key in ("delete", "share", "export"):
            self.assertFalse(sales.get(key))

    def test_expected_sources(self):
        for path in ("api.py", "rules.py", "test_order_lab.py", "public/js/sales_order.js",
                     "order_lab/doctype/__init__.py", "order_lab/doctype/order_follow_up/__init__.py",
                     "order_lab/doctype/order_follow_up/order_follow_up.py",
                     "order_lab/doctype/order_follow_up/order_follow_up.js"):
            self.assertTrue((APP / path).is_file(), path)

    def test_queue_api_is_explicitly_read_only(self):
        api_source = (APP / "api.py").read_text(encoding="utf-8")
        self.assertIn('@frappe.whitelist(methods=["GET"])', api_source)
        self.assertIn('filters={"owner": frappe.session.user, "status": "Open"}', api_source)
        self.assertIn('fields=["name", "sales_order", "due_date"]', api_source)
        self.assertIn('order_by="due_date asc, name asc", limit_page_length=20', api_source)
        self.assertRegex(api_source, r'frappe\.get_list\(\s*"Sales Order"')
        self.assertNotIn("frappe.get_all", api_source)

    def test_controller_checks_linked_order_permission(self):
        controller = APP / "order_lab/doctype/order_follow_up/order_follow_up.py"
        source = controller.read_text(encoding="utf-8")
        self.assertIn('frappe.get_doc("Sales Order", self.sales_order)', source)
        self.assertIn('order.check_permission("read")', source)
