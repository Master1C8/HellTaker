import unittest
from unittest.mock import patch
from tests import test_display_shaping as fixtures
from helltaker_localization.display_shaping import IcuBidi
from helltaker_localization.display_layout import LayoutBudget, layout_block, line_breaks


class DisplayLayoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fixtures.DisplayShapingTests.setUpClass()
        cls.font = fixtures.DisplayShapingTests.font

    def test_selected_line_retains_global_utf16_ranges_and_digit_direction(self):
        text = 'العربية ١٢٣ Helltaker'
        start = text.index('١')
        runs = IcuBidi().runs(text, 'rtl', (start, start + 3))
        self.assertEqual(runs, [{'startUtf16': start, 'endUtf16': start + 3,
                                 'direction': 'ltr', 'logical': '١٢٣'}])

    def test_wrapping_preserves_all_logical_content_and_numeric_order(self):
        text = 'العربية ١٢٣ Helltaker العربية ٤٥٦ Helltaker'
        result = layout_block([{'id': 'first', 'text': text}], self.font, 'ar', LayoutBudget(160, 400, 40, 24))
        self.assertGreater(len(result['lines']), 1)
        self.assertEqual(''.join(line['logical'] for line in result['lines']), text)
        for line in result['lines']:
            self.assertLessEqual(line['widthPx'], 160)
            for run in line['shaped']['runsInVisualOrder']:
                if any(digit in run['logical'] for digit in '١٢٣٤٥٦'):
                    self.assertEqual(run['direction'], 'ltr')
                    clusters = [g['sourceClusterUtf16'] for g in run['glyphs']]
                    self.assertEqual(clusters, sorted(clusters))

    def test_combined_block_rejects_lost_last_record_with_matching_positive_control(self):
        first = {'id': 'first', 'text': 'العربية العربية العربية العربية'}
        tail = {'id': 'tail', 'text': 'Helltaker END'}
        probe = layout_block([first], self.font, 'ar', LayoutBudget(130, 400, 40, 24))
        count = len(probe['lines'])
        self.assertGreater(count, 1)
        tail_count = len(layout_block([tail], self.font, 'ar', LayoutBudget(130, 400, 40, 24))['lines'])
        positive = layout_block([first, tail], self.font, 'ar', LayoutBudget(130, (count + tail_count) * 40, 40, 24))
        self.assertEqual(positive['lines'][-1]['sourceId'], 'tail')
        with self.assertRaisesRegex(ValueError, 'height budget at record: tail'):
            layout_block([first, tail], self.font, 'ar', LayoutBudget(130, (count + tail_count - 1) * 40, 40, 24))

    def test_unbreakable_word_and_nbsp_are_not_split(self):
        self.assertEqual(line_breaks('A\u00a0B', 'ar'), [0, 3])
        with self.assertRaisesRegex(ValueError, 'No legal line fits'):
            layout_block([{'id': 'word', 'text': 'Helltaker'}], self.font, 'ar', LayoutBudget(1, 400, 40, 24))

    def test_nonmonotonic_candidate_widths_do_not_force_greedy_overflow(self):
        # Replace shaping/metrics only to exercise the path-selection boundary.
        # Actual ICU breaks for this string are 0, 2, 4, 6, 7.
        allowed = {(0, 2), (0, 4), (2, 7), (4, 6), (6, 7)}
        def fake_shape(text, font, locale, span):
            return {'span': span}
        def fake_measure(shaped, font, size):
            return {'widthPx': 1 if shaped['span'] in allowed else 100,
                    'inkHeightPx': 1}
        with patch('helltaker_localization.display_layout.shape_arabic_runs', side_effect=fake_shape), \
             patch('helltaker_localization.display_layout.measure', side_effect=fake_measure):
            result = layout_block([{'id': 'record', 'text': 'A B C D'}], b'', 'ar', LayoutBudget(10, 20, 10, 10))
        self.assertEqual([(line['startUtf16'], line['endUtf16']) for line in result['lines']], [(0, 2), (2, 7)])

    def test_invalid_budget_duplicate_records_and_empty_line(self):
        with self.assertRaisesRegex(ValueError, 'finite positive'):
            layout_block([{'id': 'a', 'text': 'A'}], self.font, 'ar', LayoutBudget(float('nan'), 40, 40, 24))
        with self.assertRaisesRegex(ValueError, 'unique'):
            layout_block([{'id': 'a', 'text': 'A'}] * 2, self.font, 'ar', LayoutBudget(130, 80, 40, 24))
        with self.assertRaisesRegex(ValueError, 'height budget at record: blank'):
            layout_block([{'id': 'a', 'text': 'A'}, {'id': 'blank', 'text': ''}], self.font, 'ar', LayoutBudget(130, 40, 40, 24))


if __name__ == '__main__':
    unittest.main()
