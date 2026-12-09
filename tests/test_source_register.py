import io
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import source_register


class SourceVerificationTests(unittest.TestCase):
    def test_reports_structure_even_when_live_page_bytes_have_changed(self):
        row = dict(bo_id="10", language="cn", kind="local_html_entry", url="https://example.invalid/",
                   sha256="0" * 64)
        out = io.StringIO()
        with patch.object(source_register, "rows", return_value=[row]), \
             patch.object(source_register, "source_bytes", return_value=b"changed page"), \
             patch.object(source_register, "compare_html", return_value=True) as reparse, redirect_stdout(out):
            self.assertFalse(source_register.check_source("10", "cn", None, "local_html_entry", reparse=True))
        reparse.assert_called_once_with("10", "cn", b"changed page")
        self.assertIn("observations: match", out.getvalue())
