"""Offline regression tests with disposable copies and no real credentials."""
from pathlib import Path
import os
import pwd
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class IntegrityTests(unittest.TestCase):
    def setUp(self):
        fixture = tempfile.TemporaryDirectory(dir=ROOT)
        self.addCleanup(fixture.cleanup)
        self.root = Path(fixture.name)
        self.app = self.root / "apps/order_lab/order_lab"
        self.app.mkdir(parents=True)
        self.hooks = self.app / "hooks.py"
        self.hooks.write_text("")
        (self.app / "modules.txt").write_text("Order Lab\n")

    def install(self, *args):
        return subprocess.run([sys.executable, str(ROOT / "install.py"), *args],
                              cwd=self.root, capture_output=True, text=True)

    def run_lab(self, *args):
        command = ["bash", "lab", *args]
        if os.geteuid() == 0:
            try:
                account = pwd.getpwnam("nobody")
            except KeyError:
                self.skipTest("A non-root nobody account is required for this security test")
            os.chown(self.root, account.pw_uid, account.pw_gid)

            def drop_privileges():
                os.setgid(account.pw_gid)
                os.setuid(account.pw_uid)

            return subprocess.run(command, cwd=self.root, capture_output=True, preexec_fn=drop_privileges)
        return subprocess.run(command, cwd=self.root, capture_output=True)

    def test_duplicate_hook(self):
        original = "required_apps = ['erpnext']\nrequired_apps = []\n"
        self.hooks.write_text(original)
        self.assertNotEqual(self.install("--apply").returncode, 0)
        self.assertEqual(self.hooks.read_text(), original)
        self.assertFalse((self.app / "rules.py").exists())

    def test_equivalent_formatting(self):
        self.hooks.write_text('required_apps=["erpnext"]  # keep\n')
        self.assertEqual(self.install("--apply").returncode, 0)
        self.assertEqual(self.hooks.read_text().count("required_apps"), 1)

    def test_drift(self):
        self.assertEqual(self.install("--check").returncode, 1)
        self.assertEqual(self.hooks.read_text(), "")
        self.assertFalse((self.app / "rules.py").exists())
        self.assertEqual(self.install("--apply").returncode, 0)
        self.assertEqual(self.install("--check").returncode, 0)
        rules = self.app / "rules.py"
        rules.write_text("# edits")
        self.assertEqual(self.install("--check").returncode, 1)
        self.assertEqual(rules.read_text(), "# edits")

    def test_initializer_directory(self):
        (self.app / "order_lab/doctype/__init__.py").mkdir(parents=True)
        self.assertNotEqual(self.install("--apply").returncode, 0)
        self.assertFalse((self.app / "rules.py").exists())

    def test_password_mode(self):
        for name in ("lab", "env.sh"):
            shutil.copy(ROOT / name, self.root)
        def init():
            return self.run_lab("init")
        self.assertEqual(init().returncode, 0)
        secret = self.root / ".lab.env"
        self.assertEqual(secret.stat().st_mode & 0o777, 0o600)
        original = secret.read_bytes()
        self.assertEqual(init().returncode, 0)
        secret.chmod(0o644)
        self.assertNotEqual(init().returncode, 0)
        self.assertEqual(secret.read_bytes(), original)

    def test_dynamic_hook(self):
        self.hooks.write_text("required_apps = build_list()\n")
        self.assertEqual(self.install("--apply").returncode, 1)
        self.assertFalse((self.app / "api.py").exists())

    def test_check_preserves_initializer(self):
        self.assertEqual(self.install("--apply").returncode, 0)
        init = self.app / "order_lab/doctype/__init__.py"
        init.write_text("# custom")
        self.assertEqual(self.install("--apply").returncode, 0)
        self.assertEqual(self.install("--check").returncode, 1)
        self.assertEqual(init.read_text(), "# custom")

    def test_lab_refuses_root_before_creating_runtime(self):
        if os.geteuid() != 0:
            self.skipTest("Root-only guard is exercised only when the suite runs as root")
        for name in ("lab", "env.sh"):
            shutil.copy(ROOT / name, self.root)
        result = subprocess.run(["bash", "lab", "init"], cwd=self.root, capture_output=True)
        self.assertEqual(result.returncode, 1)
        self.assertIn(b"regular user, not root", result.stderr)
        self.assertFalse((self.root / ".lab").exists())

    def test_insecure_start_stops_before_python(self):
        for name in ("lab", "env.sh"):
            shutil.copy(ROOT / name, self.root)
        secret = self.root / ".lab.env"
        secret.write_text("synthetic")
        secret.chmod(0o644)
        result = self.run_lab("start")
        self.assertEqual(result.returncode, 1)
        self.assertIn(b"mode 600", result.stderr)
        self.assertNotIn(b"synthetic", result.stderr)
