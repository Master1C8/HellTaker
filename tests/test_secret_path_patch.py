import unittest
from pathlib import Path
from tools.build_secret_path_patch import patch, PROJECT, OLD, NEW


class SecretPathPatchTests(unittest.TestCase):
    def test_bound_original_and_rejections(self):
        source = PROJECT / 'build/ru-runtime/helltaker_osx.app/Contents/Resources/Data/Managed/Assembly-CSharp.dll'
        original = source.read_bytes()
        result, offsets = patch(original)
        self.assertEqual(len(result), len(original))
        self.assertEqual(len(offsets), 2)
        self.assertNotIn(OLD.encode('utf-16-le'), result)
        self.assertIn(NEW.encode('utf-16-le'), result)
        for wrong in (result, original[:-1], bytes([original[0] ^ 1]) + original[1:]):
            with self.assertRaisesRegex(ValueError, 'fingerprint mismatch'):
                patch(wrong)


if __name__ == '__main__':
    unittest.main()
