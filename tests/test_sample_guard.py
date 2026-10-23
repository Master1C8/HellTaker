import copy
import tempfile
import unittest
from pathlib import Path

from PIL import Image
from helltaker_localization import core
from tools.probe_sample_guard import binding, inspect, REGISTRY
from tools.probe_menu_guard import compare_menu


class SampleGuardTests(unittest.TestCase):
    def test_named_variant_retains_locale_and_exact_pack_identity(self):
        build = core.PROJECT / 'build/fitted-long-ar-01'
        for state in ('opening-prompt', 'sample-dialogue'):
            row = binding('ar-fit-long-01', build / 'pack', build, state)
            self.assertEqual(row['locale'], 'ar')
            self.assertEqual(row['stateKey'], state)
            previous = core.PROJECT / 'build/shaped-clusters-ar-03'
            with self.assertRaisesRegex(ValueError, 'Sample pack changed'):
                binding('ar-fit-long-01', previous / 'pack', previous, state)

    def test_metric_bound_opening_rejects_stale_font_and_prompt(self):
        build = core.PROJECT / 'build/shaped-clusters-ar-03'
        row = binding('ar', build / 'pack', build, 'opening-prompt')
        self.assertEqual(row['stateKey'], 'opening-prompt')
        stale = core.PROJECT / 'build/shaped-clusters-ar-01'
        # Same encoded dialogue payload; only native font metrics differ.
        with self.assertRaisesRegex(ValueError, 'Sample font changed'):
            binding('ar', stale / 'pack', stale, 'opening-prompt')
        from tools.probe_opening_guard import compare
        with Image.open(core.PROJECT / row['referenceFrame']) as current, Image.open(core.PROJECT / 'evidence/shaped-clusters-runtime-02-ar-marks/native-window.png') as old:
            self.assertEqual(compare(current, current, tuple(row['crops'][0])), 0)
            with self.assertRaisesRegex(ValueError, 'Opening prompt mismatch'):
                compare(old, current, tuple(row['crops'][0]))

    def test_exact_pack_and_font_binding(self):
        build = core.PROJECT / 'build/cjk-feasibility-ja-01'
        row = binding('ja', build / 'pack', build)
        self.assertEqual(row['locale'], 'ja')
        with self.assertRaisesRegex(ValueError, 'Wrong sample locale'):
            binding('zh', build / 'pack', build)
        with tempfile.TemporaryDirectory() as directory:
            patch = Path(directory)
            (patch / 'patch.json').write_text('{"patchSha256":"changed"}')
            with self.assertRaisesRegex(ValueError, 'Sample font changed'):
                binding('ja', build / 'pack', patch)

    def test_installed_inputs_and_both_visual_regions(self):
        # Synthetic installed payloads exercise binding checks, not Unity loading.
        row = copy.deepcopy(core.read_json(REGISTRY)['samples']['ja'])
        frame = core.PROJECT / row['referenceFrame']
        with tempfile.TemporaryDirectory() as directory:
            runtime = Path(directory)
            table = runtime / 'local/m1.json'
            font = runtime / 'helltaker_osx.app/Contents/Resources/Data/sharedassets0.assets'
            for path, payload, key in [(table, b'text', 'm1Sha256'), (font, b'font', 'fontPatchSha256')]:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(payload)
                row[key] = core.sha(payload)
            self.assertEqual(inspect(frame, 123, row, runtime)['cropErrors'], [0, 0])
            for index, crop in enumerate(row['crops']):
                with Image.open(frame) as original:
                    altered = original.convert('RGB')
                altered.paste((2, 2, 26), tuple(crop))
                target = runtime / f'erased-{index}.png'
                altered.save(target)
                with self.assertRaisesRegex(ValueError, 'Opening prompt mismatch'):
                    inspect(target, 123, row, runtime)
            table.write_bytes(b'changed')
            with self.assertRaisesRegex(ValueError, 'Installed sample text changed'):
                inspect(frame, 123, row, runtime)
            table.write_bytes(b'text')
            font.write_bytes(b'changed')
            with self.assertRaisesRegex(ValueError, 'Installed sample font changed'):
                inspect(frame, 123, row, runtime)

    def test_menu_postcondition_rejects_unchanged_dialogue(self):
        run = core.PROJECT / 'evidence/sample-continuation-01-ja'
        with Image.open(run / 'sample-menu.png') as menu, Image.open(run / 'after-advance.png') as dialogue:
            self.assertEqual(compare_menu(menu, menu, 0)['labelMaskErrors'], [0, 0, 0])
            with self.assertRaisesRegex(ValueError, 'Menu label'):
                compare_menu(dialogue, menu, 0)

    def test_menu_guard_uses_content_coordinates_for_both_title_bars(self):
        run = core.PROJECT / 'evidence/sample-continuation-01-ja'
        with Image.open(run / 'sample-menu.png') as menu:
            # A test fixture, never a replacement for the saved native screenshot.
            short = Image.new('RGB', (1280, 748))
            short.paste(menu.crop((0, 56, 1280, 776)), (0, 28))
            self.assertEqual(compare_menu(short, menu, 0)['labelMaskErrors'], [0, 0, 0])
            short.paste((0, 0, 0), (540, 582, 744, 606))
            with self.assertRaisesRegex(ValueError, 'Menu label'):
                compare_menu(short, menu, 0)


if __name__ == '__main__':
    unittest.main()
