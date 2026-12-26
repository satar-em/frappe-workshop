"""All writes go into a temporary fake Bench directory."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class TestInstall(unittest.TestCase):
    def test_preview_apply_repeat_and_conflict(self):
        script = Path(__file__).resolve().parents[1] / "install.py"
        with tempfile.TemporaryDirectory(dir=script.parent) as d:
            app = Path(d) / "apps/order_lab/order_lab"
            app.mkdir(parents=True)
            (app / "hooks.py").write_text('app_name = "order_lab"\n')
            (app / "modules.txt").write_text("Order Lab\n")
            def execute(*args):
                return subprocess.run([sys.executable, str(script), *args],
                    cwd=d, capture_output=True, text=True)
            self.assertEqual(execute().returncode, 0)
            self.assertFalse((app / "api.py").exists())
            self.assertEqual(execute("--apply").returncode, 0)
            self.assertEqual(execute("--apply").returncode, 0)
            self.assertEqual((app / "hooks.py").read_text().count("doctype_js"), 1)
            (app / "rules.py").write_text("# my work")
            self.assertNotEqual(execute("--apply").returncode, 0)
            self.assertEqual((app / "rules.py").read_text(), "# my work")
