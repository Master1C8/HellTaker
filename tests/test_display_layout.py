import unittest
from unittest.mock import patch
from tests import test_display_shaping as fixtures
from helltaker_localization.display_shaping import IcuBidi
from helltaker_localization.display_layout import LayoutBudget, LayoutOverflow, layout_block, line_breaks, fit_block, measure
from helltaker_localization.display_shaping import shape_runs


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
        with patch('helltaker_localization.display_layout.shape_runs', side_effect=fake_shape), \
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

    def test_fit_uses_whole_block_and_native_slot_limit(self):
        text = 'العربية ١٢٣ Helltaker العربية ٤٥٦ Helltaker'
        width = measure(shape_runs(text, self.font, 'ar'), self.font, 30)['widthPx'] * 1.01
        records = [{'id': 'long', 'text': text}, {'id': 'tail', 'text': 'END'}]
        budgets = [LayoutBudget(width, 400, size * 2, size) for size in (36, 30, 28)]
        result = fit_block(records, self.font, 'ar', budgets, max_lines=2)
        self.assertEqual(result['budget']['font_size_px'], 30)
        self.assertEqual([x['sourceId'] for x in result['lines']], ['long', 'tail'])
        self.assertEqual([x['logical'] for x in result['lines']], [text, 'END'])
        self.assertIn('explicit line limit', result['fitting']['attempts'][0]['reason'])
        with self.assertRaisesRegex(LayoutOverflow, 'No permitted size fits'):
            fit_block(records, self.font, 'ar', budgets[:1], max_lines=2)

    def test_fit_rejects_bad_configuration_and_does_not_hide_text_errors(self):
        records = [{'id': 'a', 'text': 'A'}]
        budget = LayoutBudget(300, 120, 60, 30)
        for budgets, limit, reason in [([], 2, 'nonempty'), ([budget], True, 'integer'),
                ([budget, budget], 2, 'strictly descending'),
                ([LayoutBudget(301, 120, 60, 36), budget], 2, 'same consumer')]:
            with self.assertRaisesRegex(ValueError, reason):
                fit_block(records, self.font, 'ar', budgets, max_lines=limit)
        with self.assertRaisesRegex(ValueError, 'paragraph separator') as raised:
            fit_block([{'id': 'a', 'text': 'A\nB'}], self.font, 'ar', [budget], max_lines=2)
        self.assertNotIsInstance(raised.exception, LayoutOverflow)


if __name__ == '__main__':
    unittest.main()
