"""Exercises adapter code with a small Frappe substitute, not a DB test."""
import unittest
from datetime import date
from types import ModuleType, SimpleNamespace
from unittest.mock import Mock, patch
import importlib
import sys


class TestAdapters(unittest.TestCase):
    def setUp(self):
        f = self.f = ModuleType("frappe")
        f.whitelist = lambda **opts: lambda func: func
        f.get_list = Mock()
        f.get_doc = Mock()
        f.throw = Mock(side_effect=ValueError)
        f.session = SimpleNamespace(user="reader@example.test")
        env = {"frappe": f, "frappe.utils": SimpleNamespace(
            getdate=date.fromisoformat, today=lambda: "2026-12-31", flt=float),
            "frappe.model": ModuleType("frappe.model"),
            "frappe.model.document": SimpleNamespace(Document=object)}
        ctx = patch.dict(sys.modules, env)
        ctx.start()
        self.addCleanup(ctx.stop)
        self.api = importlib.import_module("order_lab.api")
        mod = importlib.import_module("order_lab.order_lab.doctype.order_follow_up.order_follow_up")
        self.doc = mod.OrderFollowUp()
        self.doc.sales_order, self.doc.due_date = "SO-1", "2026-12-31"
        self.doc.status, self.doc.notes = "Open", ""

    def test_invisible_order(self):
        self.f.get_list.side_effect = [
            [dict(name="FU-1", sales_order="SO-1", due_date="2026-12-31", notes="hidden"),
             dict(name="FU-2", sales_order="SO-2", due_date="2026-12-30")],
            [{"name": "SO-1"}]]
        self.assertEqual(self.api.my_queue(), [
            dict(ref="FU-1", order="SO-1", due="2026-12-31", bucket="Today")])
        args = self.f.get_list.call_args_list[0].kwargs
        self.assertEqual(args["filters"], dict(owner=self.f.session.user, status="Open"))
        self.assertEqual(args["limit_page_length"], 20)

    def test_empty(self):
        self.f.get_list.return_value = []
        self.assertEqual(self.api.my_queue(), [])
        self.assertEqual(self.f.get_list.call_count, 1)

    def test_denied(self):
        self.f.get_doc.return_value.check_permission.side_effect = PermissionError
        with self.assertRaises(PermissionError):
            self.doc.validate()
        self.f.get_doc.return_value.check_permission.assert_called_once_with("read")

    def test_no_order(self):
        self.doc.sales_order = ""
        with self.assertRaises(ValueError):
            self.doc.validate()

    def test_valid(self):
        self.f.get_doc.return_value = Mock(status="To Deliver", per_delivered="40", docstatus=1)
        self.doc.validate()
        self.f.get_doc.return_value.check_permission.assert_called_once_with("read")

    def test_delivery(self):
        self.f.get_doc.return_value = Mock(status="To Bill", per_delivered=100, docstatus=1)
        with self.assertRaises(ValueError):
            self.doc.validate()
