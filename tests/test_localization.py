import base64
import copy
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from helltaker_localization import core as c


class AdapterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = c.validate_source(c.read_json(c.SOURCE))

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='helltaker-test-')
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name)
        self.root = self.path / 'fake-game'
        self.original = {}
        for name, info in self.source['files'].items():
            raw = base64.b64decode(info['rawBase64'])
            self.original[name] = raw
            p = self.root / name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(raw)

    def authored(self, locale='ru', key='local/1.json:L0008', text='Проба — café Ω'):
        return {'locale': locale, 'sourceFingerprint': self.source['fingerprint'],
                'translations': {key: {'sourceSha256': self.source['records'][key]['sourceSha256'],
                                       'text': text}}}

    def pack(self, locale='ru', text='Проба — café Ω', label=None):
        output = self.path / (label or locale)
        c.build_pack(self.source, locale, output, self.authored(locale, text=text), 'probe')
        return output

    def assert_original(self):
        self.assertEqual({k: (self.root/k).read_bytes() for k in self.original}, self.original)

    def reseal(self, pack, name):
        p = pack / 'pack.json'
        data = c.read_json(p)
        raw = (pack/'files'/name).read_bytes()
        data['files'][name]['sha256'] = c.sha(raw)
        data['files'][name]['lineCount'] = len(c.split_table(raw))
        data['fingerprint'] = c.fingerprint({k: v for k, v in data.items() if k != 'fingerprint'})
        p.write_bytes(c.json_bytes(data))

    def test_actual_47_tables_identity_is_byte_exact(self):
        pack = self.path/'identity'
        c.build_pack(self.source, 'en', pack, kind='identity')
        for name, raw in self.original.items():
            self.assertEqual((pack/'files'/name).read_bytes(), raw, name)
        self.assertEqual(len(c.verify_pack(pack)['files']), 47)

    def test_display_ordinal_preserves_number_with_localized_suffix(self):
        record = self.source['records']['localHM/hm_2.json:L0006']
        c.validate_text(record, 'Ты Подопытный 66 из 6-й экспериментальной партии.')
        c.validate_text(record, record['text'])
        with self.assertRaisesRegex(c.LocalizationError, 'Controls, URLs or numbers changed'):
            c.validate_text(record, 'Ты Подопытный 66 из 7-й экспериментальной партии.')
        with self.assertRaisesRegex(c.LocalizationError, 'Controls, URLs or numbers changed'):
            c.validate_text(record, 'Ты Подопытный 66 из экспериментальной партии.')
        mixed = 'Go to https://example.com/6th with [6th] on the 6th day'
        mixed_record = {'text': mixed, 'protected': c.protected_values(mixed)}
        c.validate_text(mixed_record, 'Перейди на https://example.com/6th с [6th] в 6-й день')
        for wrong in ('Перейди на https://example.com/6 с [6th] в 6-й день',
                      'Перейди на https://example.com/6th с [6] в 6-й день'):
            with self.assertRaisesRegex(c.LocalizationError, 'Controls, URLs or numbers changed'):
                c.validate_text(mixed_record, wrong)

    def test_complete_draft_is_reviewable_but_cannot_be_selected(self):
        from tools.compile_translation import compile_wording
        wording = c.read_json(c.PROJECT / 'translations/ru/wording.json')
        authored = compile_wording(self.source, wording, 'ru')
        pack = self.path / 'ru-draft'
        c.build_pack(self.source, 'ru', pack, authored, 'draft')
        self.assertEqual(c.verify_pack(pack)['kind'], 'draft')
        self.assertEqual(len(authored['translations']), 565)
        for allow_probe in (False, True):
            with self.assertRaisesRegex(c.LocalizationError, 'Draft is review-only'):
                c.install(self.root, pack, allow_probe=allow_probe)
            self.assert_original()
            self.assertFalse((self.root / c.STATE_DIR).exists())
        authored['translations'].pop(next(iter(authored['translations'])))
        with self.assertRaisesRegex(c.LocalizationError, 'cover every visible'):
            c.build_pack(self.source, 'ru', self.path / 'incomplete', authored, 'draft')

    def test_draft_cannot_claim_reviewed_translation_status(self):
        from tools.compile_translation import compile_wording
        authored = compile_wording(self.source, c.read_json(c.PROJECT / 'translations/ru/wording.json'), 'ru')
        with self.assertRaisesRegex(c.LocalizationError, 'not a reviewed translation'):
            c.build_pack(self.source, 'ru', self.path / 'release', authored, 'translation')

    def test_bom_endings_blank_rows_and_supplementary_unicode(self):
        raw = b'\xff\xfe' + 'a\r\n\r\nक्\nعربي\r日本語 😀'.encode('utf-16-le')
        self.assertEqual(c.join_table(c.split_table(raw)), raw)
        self.assertEqual(len(c.split_table(raw)), 5)
        self.assertEqual(c.split_table(b'\xff\xfe'), [])

    def test_wrong_encoding_rejected(self):
        with self.assertRaises(c.LocalizationError):
            c.split_table(b'hello\n')

    def test_extract_checks_complete_source_bytes_and_file_set(self):
        extracted = c.inspect_source(self.root)
        self.assertEqual(extracted, self.source)
        (self.root/'local/extra.json').write_bytes(b'\xff\xfe')
        with self.assertRaises(c.LocalizationError):
            c.inspect_source(self.root)

    def test_duplicate_json_ids_rejected(self):
        p = self.path/'duplicate.json'
        p.write_text('{"same":1,"same":2}')
        with self.assertRaises(c.LocalizationError):
            c.read_json(p)

    def test_unknown_locale_has_no_fallback_or_output(self):
        out = self.path/'bad'
        with self.assertRaises(c.LocalizationError):
            c.build_pack(self.source, 'xx', out, self.authored(), 'probe')
        self.assertFalse(out.exists())

    def test_locale_binding_is_explicit(self):
        with self.assertRaises(c.LocalizationError):
            c.build_pack(self.source, 'ar', self.path/'bad', self.authored('ru'), 'probe')

    def test_partial_translation_cannot_be_a_release(self):
        a = self.authored()
        a['status'] = 'editor-reviewed'
        with self.assertRaises(c.LocalizationError):
            c.build_pack(self.source, 'ru', self.path/'bad', a)

    def test_full_english_template_cannot_be_reported_translated(self):
        a = c.template(self.source, 'ru')
        with self.assertRaises(c.LocalizationError):
            c.build_pack(self.source, 'ru', self.path/'bad', a)
        a['status'] = 'editor-reviewed'
        with self.assertRaises(c.LocalizationError):
            c.build_pack(self.source, 'ru', self.path/'bad', a)

    def test_stale_source_and_row_fail(self):
        a = self.authored()
        a['sourceFingerprint'] = 'stale'
        with self.assertRaises(c.LocalizationError):
            c.build_pack(self.source, 'ru', self.path/'bad', a, 'probe')
        a = self.authored()
        a['translations']['local/1.json:L0008']['sourceSha256'] = 'stale'
        with self.assertRaises(c.LocalizationError):
            c.build_pack(self.source, 'ru', self.path/'bad', a, 'probe')

    def test_unknown_or_preserved_ids_fail(self):
        a = self.authored(key='local/m.json:L0002', text='changed')
        with self.assertRaises(c.LocalizationError):
            c.build_pack(self.source, 'ru', self.path/'bad', a, 'probe')

    def test_newlines_nul_empty_and_bidi_override_fail(self):
        record = self.source['records']['local/1.json:L0008']
        for text in ('hello\nworld', 'hello\rworld', '\x00', '   ', 'abc\u202edef'):
            with self.subTest(text=repr(text)), self.assertRaises(c.LocalizationError):
                c.validate_text(record, text)

    def test_controls_numeric_values_and_header_frames_preserved(self):
        cases = [('local/m1.json:L0021', 'Continue [ENTER]'),
                 ('local/10_pm.json:L0012', 'Espresso 5:16pm'),
                 ('local/m2.json:L0001', 'Глава II - Проба'),
                 ('local/1.json:L0001', 'Pandemonica')]
        for key, text in cases:
            with self.subTest(key=key), self.assertRaises(c.LocalizationError):
                c.validate_text(self.source['records'][key], text)

    def test_credit_names_urls_and_markup_are_not_unchecked(self):
        for key, text in [('local/m.json:L0025', 'Different creator (twitter.com/vanripperart)'),
                          ('local/1.json:L0008', '<size=100>Probe</size>')]:
            with self.subTest(key=key), self.assertRaises(c.LocalizationError):
                c.validate_text(self.source['records'][key], text)

    def test_tampered_pack_fails_even_after_attacker_updates_hashes(self):
        p = self.pack()
        name = 'local/m.json'
        file = p/'files'/name
        rows = c.split_table(file.read_bytes())
        del rows[1]
        file.write_bytes(c.join_table(rows))
        self.reseal(p, name)
        with self.assertRaises(c.LocalizationError):
            c.verify_pack(p)

    def test_resealed_protected_control_tamper_fails(self):
        p = self.pack()
        name = 'local/m1.json'
        file = p/'files'/name
        rows = c.split_table(file.read_bytes())
        rows[20] = ('Press [ESC] to continue.', rows[20][1])
        file.write_bytes(c.join_table(rows))
        self.reseal(p, name)
        with self.assertRaises(c.LocalizationError):
            c.verify_pack(p)

    def test_probe_requires_explicit_lab_install(self):
        with self.assertRaises(c.LocalizationError):
            c.install(self.root, self.pack())
        self.assert_original()
        self.assertFalse((self.root/c.STATE_DIR).exists())

    def test_select_switch_restore_and_noop_replay(self):
        ru = self.pack()
        ar = self.pack('ar', 'عَرَبي Helltaker')
        self.assertEqual(c.install(self.root, ru, True)['status'], 'applied')
        self.assertEqual(c.install(self.root, ru, True)['status'], 'current')
        self.assertEqual(c.status(self.root)['locale'], 'ru')
        c.install(self.root, ar, True)
        self.assertEqual(c.status(self.root)['locale'], 'ar')
        for name, raw in self.original.items():
            self.assertEqual((self.root/c.STATE_DIR/'original'/name).read_bytes(), raw)
        c.restore(self.root)
        self.assert_original()
        self.assertEqual(c.restore(self.root)['status'], 'current')

    def test_external_modification_is_not_overwritten(self):
        c.install(self.root, self.pack(), True)
        path = self.root/'local/1.json'
        modified = path.read_bytes() + 'external'.encode('utf-16-le')
        path.write_bytes(modified)
        self.assertEqual(c.status(self.root)['status'], 'external-change')
        with self.assertRaises(c.LocalizationError):
            c.restore(self.root)
        self.assertEqual(path.read_bytes(), modified)

    def test_corrupted_original_backup_prevents_restore(self):
        c.install(self.root, self.pack(), True)
        live = c.current_hashes(self.root)
        (self.root/c.STATE_DIR/'original/local/1.json').write_bytes(b'corrupt')
        with self.assertRaises(c.LocalizationError):
            c.restore(self.root)
        self.assertEqual(c.current_hashes(self.root), live)

    def test_failed_write_rolls_back_to_previous_active_locale(self):
        c.install(self.root, self.pack(), True)
        previous = c.current_hashes(self.root)
        ar = self.pack('ar', 'عربي')
        original_write = c.atomic_write
        fault = {'count': 0}
        def fail_once(path, data):
            if str(path).startswith(str(self.root/'local') + '/'):
                fault['count'] += 1
                if fault['count'] == 2:
                    raise OSError('simulated disk failure')
            return original_write(path, data)
        with patch.object(c, 'atomic_write', side_effect=fail_once), self.assertRaises(OSError):
            c.install(self.root, ar, True)
        self.assertEqual(c.current_hashes(self.root), previous)
        self.assertEqual(c.status(self.root)['locale'], 'ru')

    def test_process_interruption_is_resumable_without_blind_overwrite(self):
        pack = self.pack()
        original_write = c.atomic_write
        def interrupt(path, data):
            original_write(path, data)
            if str(path).startswith(str(self.root/'local') + '/'):
                raise KeyboardInterrupt()
        with patch.object(c, 'atomic_write', side_effect=interrupt), self.assertRaises(KeyboardInterrupt):
            c.install(self.root, pack, True)
        self.assertEqual(c.status(self.root)['status'], 'recovery-required')
        c.recover(self.root)
        self.assert_original()
        self.assertEqual(c.status(self.root)['locale'], 'en')

    def test_interrupted_initial_backup_can_resume(self):
        pack = self.pack()
        original_write = c.atomic_write
        count = {'n': 0}
        def interrupt(path, data):
            original_write(path, data)
            if '/original/' in str(path):
                count['n'] += 1
                if count['n'] == 2:
                    raise KeyboardInterrupt()
        with patch.object(c, 'atomic_write', side_effect=interrupt), self.assertRaises(KeyboardInterrupt):
            c.install(self.root, pack, True)
        self.assert_original()
        self.assertEqual(c.status(self.root)['status'], 'initialization-incomplete')
        c.recover(self.root)
        self.assertEqual(c.status(self.root)['locale'], 'en')

    def test_concurrent_adapter_operation_is_rejected(self):
        with c.lock(self.root):
            with self.assertRaises(c.LocalizationError):
                with c.lock(self.root):
                    self.fail('Concurrent lock acquired')

    def test_symlink_payload_and_live_file_are_rejected(self):
        p = self.pack()
        file = p/'files/local/1.json'
        file.unlink()
        file.symlink_to(self.root/'local/1.json')
        with self.assertRaises(c.LocalizationError):
            c.verify_pack(p)
        game_file = self.root/'local/1.json'
        target = self.path/'outside.json'
        game_file.rename(target)
        game_file.symlink_to(target)
        with self.assertRaises(c.LocalizationError):
            c.inspect_source(self.root)

    def test_changed_source_records_cannot_be_resealed(self):
        bad = copy.deepcopy(self.source)
        bad['records']['local/1.json:L0008']['role'] = 'preserve-exactly'
        bad['fingerprint'] = c.fingerprint({k: v for k, v in bad.items() if k != 'fingerprint'})
        with self.assertRaises(c.LocalizationError):
            c.validate_source(bad)

    def test_path_traversal_and_unknown_resources_fail(self):
        for value in ('../local/a.json', '/local/a.json', 'local/../a.json', 'local\\a.json', 'local/a/b.json'):
            with self.subTest(value=value), self.assertRaises(c.LocalizationError):
                c.relative_path(value)

    def test_cli_build_select_status_restore_in_an_isolated_game(self):
        authored = self.path/'probe.json'
        authored.write_bytes(c.json_bytes(self.authored()))
        pack = self.path/'cli-pack'
        def cli(*arguments):
            result = subprocess.run([sys.executable, '-m', 'helltaker_localization', *arguments],
                                    cwd=c.PROJECT, text=True, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            return json.loads(result.stdout)
        self.assertEqual(cli('build', '--locale', 'ru', '--kind', 'probe', '--input', str(authored),
                             '--output', str(pack))['files'], 47)
        self.assertEqual(cli('verify', str(pack))['status'], 'passed')
        cli('select', '--game-root', str(self.root), '--pack', str(pack), '--allow-probe')
        self.assertEqual(cli('status', '--game-root', str(self.root))['locale'], 'ru')
        cli('restore', '--game-root', str(self.root))
        self.assert_original()

    def test_shared_catalog_snapshot_matches_canonical_source(self):
        catalog = c.read_json(c.PROJECT/'shared/site-locales.json')
        path = Path(catalog['provenance']['canonicalSource'])
        if not path.exists():
            self.skipTest('Canonical site checkout not present; shared snapshot retained')
        self.assertEqual(c.sha(path.read_bytes()), catalog['provenance']['sha256'])
        self.assertEqual(len(c.LOCALES), 31)

    def test_wrong_build_or_source_identity_is_rejected(self):
        p = self.pack()
        manifest = p/'pack.json'
        data = c.read_json(manifest)
        data['steamBuildId'] = 'unsupported'
        data['fingerprint'] = c.fingerprint({k: v for k, v in data.items() if k != 'fingerprint'})
        manifest.write_bytes(c.json_bytes(data))
        with self.assertRaises(c.LocalizationError):
            c.verify_pack(p)


if __name__ == '__main__':
    unittest.main()
