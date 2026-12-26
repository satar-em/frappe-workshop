import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

import native
from paths import ROOT


class NativeSecurityTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=ROOT)
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def test_password_file_requires_private_user_owned_format(self):
        path = self.root / ".lab.env"
        password = "a" * 48
        path.write_text(f"LAB_DB_PASSWORD={password}\n", encoding="ascii")
        path.chmod(0o644)
        with self.assertRaises(SystemExit):
            native.load_password_file(path)

        path.chmod(0o600)
        self.assertEqual(native.load_password_file(path), password)

        path.write_text("LAB_DB_PASSWORD=not-a-password\n", encoding="ascii")
        path.chmod(0o600)
        with self.assertRaises(SystemExit):
            native.load_password_file(path)

    def test_private_directory_is_owned_and_mode_700(self):
        directory = self.root / ".lab" / "services"
        directory.mkdir(parents=True)
        directory.chmod(0o755)
        secured = native.ensure_private_dir(directory)
        self.assertEqual(secured, directory)
        self.assertEqual(directory.stat().st_mode & 0o777, 0o700)

        outside = self.root / "outside"
        outside.mkdir()
        linked = self.root / "linked"
        linked.symlink_to(outside, target_is_directory=True)
        with self.assertRaises(SystemExit):
            native.ensure_private_dir(linked)

    def test_env_script_restricts_existing_runtime_directories(self):
        script = self.root / "env.sh"
        shutil.copy2(ROOT / "env.sh", script)
        runtime = self.root / ".lab"
        (runtime / "home").mkdir(parents=True)
        runtime.chmod(0o755)
        (runtime / "home").chmod(0o755)
        command = (
            'source "$1"; '
            'stat -c "%a" "$2" "$2/home" "$2/services/native" '
            '"$2/services-bin" "$2/tools"'
        )
        result = subprocess.run(
            ["bash", "-c", command, "bash", str(script), str(runtime)],
            text=True,
            capture_output=True,
            check=True,
        )
        self.assertEqual(result.stdout.splitlines(), ["700"] * 5)


if __name__ == "__main__":
    unittest.main()
