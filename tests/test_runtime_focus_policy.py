"""A normal QA command must fail before it can affect the owner's desktop."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from helltaker_localization import core

class FocusPolicyTests(unittest.TestCase):
    def test_default_launch_rejected_before_output_or_preview_changes(self):
        with tempfile.TemporaryDirectory() as temp:
            out=Path(temp)/'must-not-exist'
            result=subprocess.run([sys.executable,str(core.PROJECT/'tools/run_guarded_renderer_probe.py'),
                '--output',str(out),'--start-from-configuration'],capture_output=True,text=True)
            self.assertEqual(result.returncode,2)
            self.assertIn('Live preview launch can take desktop focus',result.stderr)
            self.assertFalse(out.exists())

    def test_empty_failure_injection_cannot_bypass_launch_gate(self):
        with tempfile.TemporaryDirectory() as temp:
            out=Path(temp)/'must-not-exist'
            result=subprocess.run([sys.executable,str(core.PROJECT/'tools/run_guarded_renderer_probe.py'),
                '--output',str(out),'--test-failure-after-first-repair'],capture_output=True,text=True)
            self.assertEqual(result.returncode,2)
            self.assertIn('requires a repair candidate',result.stderr)
            self.assertFalse(out.exists())
