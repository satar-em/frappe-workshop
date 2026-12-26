"""Exercise setup and path checks using disposable directories in the project."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class WorkspaceTests(unittest.TestCase):
    def setUp(self):
        fixture = tempfile.TemporaryDirectory(dir=ROOT)
        self.addCleanup(fixture.cleanup)
        self.root = Path(fixture.name)
        (self.root / "apps/frappe").mkdir(parents=True)
        (self.root / "sites").mkdir()
        self.settings = self.root / "sites/common_site_config.json"
        self.settings.write_text('{"custom": true}\n')
        (self.root / "Procfile").write_text(
            "web: bench serve\nredis_cache: redis-server\nwatch: bench watch\nworker: bench worker\n"
        )

    def execute(self, *args, script="configure.py"):
        return subprocess.run([sys.executable, ROOT / script, *args],
                              cwd=self.root, capture_output=True, text=True)

    def test_configure(self):
        original = self.settings.read_bytes()
        self.assertEqual(self.execute().returncode, 0)
        self.assertEqual(self.settings.read_bytes(), original)
        self.assertFalse((self.root / "Procfile.lab").exists())
        self.assertEqual(self.execute("--apply").returncode, 0)
        config = json.loads(self.settings.read_text())
        self.assertTrue(config["custom"])
        self.assertEqual(config["socketio_port"], 19000)
        self.assertEqual(config["db_port"], 13306)
        self.assertEqual((self.root / "sites/common_site_config.before-lab").read_bytes(), original)
        self.assertEqual((self.root / "Procfile.debug").read_text(), "watch: env -u FRAPPE_BENCH_ROOT bench watch\nworker: bench worker\n")
        self.assertNotIn("redis", (self.root / "Procfile.lab").read_text())
        self.assertNotEqual(self.execute("--apply").returncode, 0)

    def test_existing_site(self):
        site = self.root / "sites/another"
        site.mkdir()
        (site / "site_config.json").write_text("{}")
        self.assertNotEqual(self.execute("--apply").returncode, 0)
        self.assertFalse((self.root / "Procfile.lab").exists())

    def test_linked_destination(self):
        app = self.root / "apps/order_lab/order_lab"
        app.mkdir(parents=True)
        (app / "hooks.py").write_text("")
        (app / "modules.txt").write_text("Order Lab\n")
        (app / "public").symlink_to(self.root / "sites")
        self.assertNotEqual(self.execute("--apply", script="install.py").returncode, 0)
        self.assertFalse((self.root / "sites/js").exists())
        self.assertFalse((app / "api.py").exists())

    def test_stale_config_temporary_file(self):
        temp = self.settings.with_suffix(".lab.tmp")
        temp.write_text("keep")
        original = self.settings.read_bytes()
        self.assertNotEqual(self.execute("--apply").returncode, 0)
        self.assertEqual(temp.read_text(), "keep")
        self.assertEqual(self.settings.read_bytes(), original)
        self.assertFalse((self.root / "Procfile.lab").exists())
        self.assertFalse((self.root / "sites/common_site_config.before-lab").exists())
