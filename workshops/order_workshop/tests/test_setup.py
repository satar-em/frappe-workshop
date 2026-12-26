"""Offline checks using disposable project paths and synthetic data."""
from pathlib import Path
import os
import pwd
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import doctor

ROOT = Path(__file__).resolve().parents[1]


class SetupTests(unittest.TestCase):
    def setUp(self):
        fixture = tempfile.TemporaryDirectory(dir=ROOT)
        self.addCleanup(fixture.cleanup)
        self.root = Path(fixture.name)

    def test_preflight_without_local_binaries(self):
        with patch.object(sys, "argv", ["doctor.py", "preflight"]), \
                patch.object(doctor.shutil, "which", return_value="/usr/bin/example") as which, \
                patch.object(doctor, "output", return_value="Python 3.14.1"), \
                patch.object(doctor.platform, "system", return_value="Linux"), \
                patch.object(doctor.platform, "machine", return_value="x86_64"), \
                patch.dict(doctor.os.environ, {"ORDER_LAB_HOME": str(ROOT)}), patch("builtins.print"):
            self.assertEqual(doctor.main(), 0)
            commands = [call.args[0] for call in which.call_args_list]
            self.assertIn("gcc", commands)
            self.assertNotIn("mariadbd", commands)
            self.assertNotIn("bench", commands)

    def test_local_sdk_layouts(self):
        inc = self.root / "include/mariadb"
        inc.mkdir(parents=True)
        (inc / "mysql.h").touch()
        for path in ("lib", "lib64", "lib/x86_64-linux-gnu"):
            directory = self.root / path
            directory.mkdir(parents=True)
            flags = {"MYSQLCLIENT_CFLAGS": f"-I{inc}", "MYSQLCLIENT_LDFLAGS": f"-L{directory} -lmariadb"}
            self.assertFalse(doctor.sdk_flags_ok(self.root, flags))
            (directory / "libmariadb.so").touch()
            self.assertTrue(doctor.sdk_flags_ok(self.root, flags))
            flags["MYSQLCLIENT_LDFLAGS"] = "-L/usr/lib -lmariadb"
            self.assertFalse(doctor.sdk_flags_ok(self.root, flags))

    def test_no_password_regeneration_for_existing_data(self):
        for name in ("lab", "env.sh"):
            shutil.copy(ROOT / name, self.root)
        data = self.root / ".lab/services/native/mysql"
        data.mkdir(parents=True)
        command = ["bash", "lab", "init"]
        if os.geteuid() == 0:
            account = pwd.getpwnam("nobody")
            for path in (self.root, self.root / ".lab", self.root / ".lab/services",
                         self.root / ".lab/services/native", data):
                os.chown(path, account.pw_uid, account.pw_gid)

            def drop_privileges():
                os.setgid(account.pw_gid)
                os.setuid(account.pw_uid)

            run = subprocess.run(command, cwd=self.root, capture_output=True, preexec_fn=drop_privileges)
        else:
            run = subprocess.run(command, cwd=self.root, capture_output=True)
        self.assertNotEqual(run.returncode, 0)
        self.assertIn(b"Existing database", run.stderr)
        self.assertFalse((self.root / ".lab.env").exists())
