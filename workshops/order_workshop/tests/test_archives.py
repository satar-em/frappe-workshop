"""Check service archive metadata and rejection before extraction, offline."""
from pathlib import Path
import os
import re
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ArchiveTests(unittest.TestCase):
    def test_archive_pairs(self):
        download = (ROOT / "download.sh").read_text()
        extract = (ROOT / "extract.sh").read_text()
        names = re.findall(r"^  ([\w.-]+\.tar\.gz) ", download, re.M)
        hashes = re.findall(r"^  ([a-f0-9]{64})$", download, re.M)
        self.assertEqual(len(names), 2)
        self.assertEqual(len(hashes), 2)
        for name, digest in zip(names, hashes):
            self.assertIn("/" + name + " ", download)
            var = name.split("-")[0].upper() + "_ARCHIVE"
            self.assertIn(f'{var}="$DOWNLOAD_DIR/{name}"', extract)
            self.assertIn(f'{digest} "${var}"', extract)


    def test_invalid_jobs_stops_before_archive_or_stage_work(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as temporary:
            project = Path(temporary)
            (project / ".lab/.em-temp").mkdir(parents=True)
            shutil.copy2(ROOT / "extract.sh", project / "extract.sh")
            result = subprocess.run(
                ["bash", str(project / "extract.sh")],
                cwd=project,
                env={**os.environ, "JOBS": "0"},
                text=True,
                capture_output=True,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("JOBS must be a positive integer", result.stderr)
            self.assertFalse((project / ".lab/services-bin.installing").exists())

    def test_corrupt_download_stops_before_build(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            here = Path(tmp)
            cache = here / ".lab/.em-temp"
            cache.mkdir(parents=True)
            script = shutil.copy(ROOT / "extract.sh", here)
            for name in re.findall(r'\$DOWNLOAD_DIR/([\w.-]+\.tar\.gz)', Path(script).read_text()):
                (cache / name).write_bytes(b"synthetic")
            # Stand in for build tools so the offline suite needs no compiler.
            for tool in ("gcc", "make", "tar"):
                (here / tool).symlink_to("/bin/false")
            result = subprocess.run(["bash", script], cwd=here, capture_output=True, env={
                "PATH": f"{here}:/usr/bin:/bin", "LC_ALL": "C"})
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b"FAILED", result.stdout)
            self.assertFalse((here / ".lab/services-bin.installing").exists())
            self.assertFalse((here / ".lab/services-bin").exists())
