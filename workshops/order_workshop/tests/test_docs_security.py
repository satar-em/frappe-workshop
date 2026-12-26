from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import check_docs


class DocsSecurityTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.repo = Path(self.temp.name)
        (self.repo / "guide").mkdir()

    def tearDown(self):
        self.temp.cleanup()

    def test_markdown_links_cannot_escape_repository(self):
        source = self.repo / "guide" / "README.md"
        source.write_text("[outside](../../../../etc/passwd)\n", encoding="utf-8")
        with patch.object(check_docs, "REPO", self.repo):
            with self.assertRaisesRegex(SystemExit, "escapes repository root"):
                check_docs.check_markdown_links([source])

    def test_repo_file_scan_skips_symlinks(self):
        link = self.repo / "guide" / "external.md"
        link.symlink_to(Path("/etc/passwd"))
        with patch.object(check_docs, "REPO", self.repo):
            found = list(check_docs.iter_repo_files({".md"}))
        self.assertNotIn(link, found)


if __name__ == "__main__":
    unittest.main()
