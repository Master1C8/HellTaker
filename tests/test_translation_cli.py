import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'tools/compile_translation.py'


class TranslationCliTests(unittest.TestCase):
    def test_first_catalog_locale_and_russian_are_valid_targets(self):
        for locale in ['zh', 'ru']:
            result = subprocess.run([sys.executable, str(SCRIPT), '--locale', locale, '--help'],
                                    cwd='/tmp', text=True, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('--input', result.stdout)

    def test_source_english_is_rejected_as_translation_target(self):
        result = subprocess.run([sys.executable, str(SCRIPT), '--locale', 'en', '--help'],
                                cwd='/tmp', text=True, capture_output=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn("invalid choice: 'en'", result.stderr)


if __name__ == '__main__':
    unittest.main()
