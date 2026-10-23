import tempfile
import unittest
from pathlib import Path
import UnityPy
from helltaker_localization import core
from tools.build_settings_probe import build, VERSIONS

class SettingsProbeTests(unittest.TestCase):
    def test_each_script_uses_actual_settings_font_without_mutating_body(self):
        for locale in VERSIONS:
            with self.subTest(locale=locale), tempfile.TemporaryDirectory(dir=core.PROJECT/'build') as tmp:
                output=Path(tmp)/'candidate'
                report=build(locale,output)
                self.assertLessEqual(report['widthBound'],160)
                self.assertEqual(report['fontSize'],30)
                base=core.PROJECT/f'build/fitted-long-{locale}-{VERSIONS[locale]}'
                source=next(o.assets_file for o in UnityPy.load((base/'sharedassets0.assets').read_bytes()).objects)
                actual=next(o.assets_file for o in UnityPy.load((output/'sharedassets0.assets').read_bytes()).objects)
                self.assertEqual(source.objects[358].get_raw_data(),actual.objects[358].get_raw_data())
                self.assertNotEqual(source.objects[359].get_raw_data(),actual.objects[359].get_raw_data())
                self.assertEqual((base/'pack/files/local/m1.json').read_bytes(),(output/'pack/files/local/m1.json').read_bytes())
                table=core.split_table((output/'pack/files/local/m.json').read_bytes())
                self.assertTrue(all(table[i][0]==report['encoded'] for i in range(14,18)))
                core.verify_pack(output/'pack')

    def test_unknown_locale_rejected_before_output(self):
        with tempfile.TemporaryDirectory(dir=core.PROJECT/'build') as tmp:
            output=Path(tmp)/'candidate'
            with self.assertRaisesRegex(ValueError,'Explicit supported settings locale'):
                build('unknown',output)
            self.assertFalse(output.exists())
