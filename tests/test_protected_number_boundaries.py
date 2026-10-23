"""Numbers next to non-Latin prose remain protected without inserted spaces."""
import unittest
from helltaker_localization import core


class ProtectedNumberBoundaryTests(unittest.TestCase):
    def test_quantities_next_to_different_writing_systems(self):
        source = {'text': 'Subject 67.'}
        for target in ('实验体67。', '被験体67。', '피험체67.', 'विषय67।', 'موضوع67.', 'Объект67.'):
            with self.subTest(target=target):
                core.validate_text(source, target)
                with self.assertRaisesRegex(ValueError, 'Controls, URLs or numbers changed'):
                    core.validate_text(source, target.replace('67', '68'))

    def test_time_is_one_protected_value_in_contiguous_prose(self):
        source = {'text': 'Next one at 5:15pm.'}
        self.assertEqual(['5:15pm'], core.protected_display_values('下一杯是5:15pm。'))
        core.validate_text(source, '下一杯是5:15pm。')
        for target in ('下一杯是5:15am。', '下一杯是15pm。', '下一杯是5:16pm。'):
            with self.subTest(target=target), self.assertRaisesRegex(ValueError, 'Controls, URLs or numbers changed'):
                core.validate_text(source, target)

    def test_number_order_and_full_urls_are_not_relaxed(self):
        source = {'text': 'Subject 66 of the 6th experimental batch.'}
        core.validate_text(source, '实验体66，来自第6批实验。')
        with self.assertRaisesRegex(ValueError, 'Controls, URLs or numbers changed'):
            core.validate_text(source, '第6批实验的实验体66。')
        link = {'text': 'See https://example.com/6th'}
        core.validate_text(link, '参见 https://example.com/6th')
        with self.assertRaisesRegex(ValueError, 'Controls, URLs or numbers changed'):
            core.validate_text(link, '参见 https://example.com/6')

    def test_word_internal_digit_substitutions_stay_nonquantitative(self):
        self.assertEqual(['[R or RB]'], core.protected_display_values('REST4RT [R or RB]'))
        self.assertEqual([], core.protected_display_values('LIF3 ADVICE'))
        self.assertEqual([], core.protected_display_values('ЖИЗН3ННЫЙ'))
        self.assertEqual([], core.protected_display_values('З4НОВО'))

    def test_roman_chapter_marker_next_to_cjk_is_still_checked(self):
        source = {'text': 'Chapter II - The Lustful Demon'}
        core.validate_text(source, '第II章 - 好色恶魔')
        with self.assertRaisesRegex(ValueError, 'Chapter/phase Roman numeral changed'):
            core.validate_text(source, '第III章 - 好色恶魔')


if __name__ == '__main__': unittest.main()
