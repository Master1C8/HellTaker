"""Exercise the exact native UI field replacement boundary, not substring matching."""
import struct
import unittest
from tools.build_initial_text_patch import replace_ui_text
from tools.inventory_unity_assets import ui_text


def payload(text):
    prefix = bytearray(124)
    encoded = text.encode('utf-8')
    raw = bytes(prefix) + struct.pack('<i', len(encoded)) + encoded
    return raw + b'\0' * (-len(raw) % 4)


class InitialTextPatchTests(unittest.TestCase):
    def test_exact_replacements_both_overlap_directions_and_unicode(self):
        for old, new in [('High', 'High volume'), ('High volume', 'High'),
                         ('x', 'ТЕСТ Ёй 123'), ('ТЕСТ Ёй 123', '')]:
            with self.subTest(old=old, new=new):
                source = payload(old)
                result = replace_ui_text(source, old, new)
                self.assertEqual(new, ui_text(result)['text'])
                self.assertEqual(source[:124], result[:124])
                self.assertEqual(result, replace_ui_text(result, new, new))
                self.assertEqual(source, replace_ui_text(result, new, old))

    def test_substring_does_not_satisfy_expected_source(self):
        source = payload('High volume')
        replace_ui_text(source, 'High volume', 'Тест')
        with self.assertRaisesRegex(ValueError, 'Initial UI text source mismatch'):
            replace_ui_text(source, 'High', 'Тест')


if __name__ == '__main__':
    unittest.main()
