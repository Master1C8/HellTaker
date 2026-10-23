import copy
import unittest
from helltaker_localization import core
from helltaker_localization.dialogue_rows import append_display_rows


class DialogueRowTests(unittest.TestCase):
    def setUp(self):
        self.table = core.join_table([('HEADER', '\r\n'), ('Original sentence', '\r\n'), ('NEXT', '\r\n')])
        self.block = {'nodeId': 'scene:component:dialogueArray[0]', 'indices': [1],
                      'expectedSourceRows': ['Original sentence'],
                      'records': [{'id': 'source:2', 'text': 'Alpha Beta'}],
                      'lines': [{'sourceId': 'source:2', 'startUtf16': 0, 'endUtf16': 6, 'logical': 'Alpha '},
                                {'sourceId': 'source:2', 'startUtf16': 6, 'endUtf16': 10, 'logical': 'Beta'}]}

    def run_plan(self, block):
        return append_display_rows(self.table, core.sha(self.table), [block])

    def test_append_keeps_every_existing_byte_and_index(self):
        payload, report = self.run_plan(self.block)
        self.assertTrue(payload.startswith(self.table))
        rows = core.split_table(payload)
        self.assertEqual(rows[:3], core.split_table(self.table))
        indices = report['remaps'][0]['compiledIndices']
        self.assertEqual(indices, [3, 4])
        # Model only the reviewed string-assembly boundary, not Unity rendering.
        self.assertEqual('\n'.join(rows[i][0] for i in indices), 'Alpha \nBeta')

    def test_more_than_two_lines_and_lost_suffix_are_rejected(self):
        block = copy.deepcopy(self.block)
        block['lines'].append(block['lines'][-1])
        with self.assertRaisesRegex(ValueError, 'at most two'):
            self.run_plan(block)
        block = copy.deepcopy(self.block)
        block['lines'].pop()
        with self.assertRaisesRegex(ValueError, 'Incomplete logical'):
            self.run_plan(block)

    def test_generated_size_preserves_logical_text_and_rejects_unsafe_inputs(self):
        block = copy.deepcopy(self.block)
        block['displayFontSize'] = 30
        payload, report = self.run_plan(block)
        self.assertEqual([r[0] for r in core.split_table(payload)[3:]],
                         ['<size=30>Alpha </size>', '<size=30>Beta</size>'])
        self.assertEqual(''.join(r['logical'] for r in report['remaps'][0]['lines']), 'Alpha Beta')
        for size in (27, 37, True, 30.0, '30'):
            block['displayFontSize'] = size
            with self.assertRaisesRegex(ValueError, 'Diagnostic font size'):
                self.run_plan(block)
        block['displayFontSize'] = 30
        block['records'][0]['text'] = 'Alpha <eta'
        block['lines'][1]['logical'] = '<eta'
        with self.assertRaisesRegex(ValueError, 'plain logical text'):
            self.run_plan(block)

    def test_unterminated_source_gets_boundary_without_shifting_original_rows(self):
        self.table = self.table[:-4]  # Remove final UTF-16LE CRLF only.
        original = core.split_table(self.table)
        payload, report = self.run_plan(self.block)
        self.assertTrue(payload.startswith(self.table))
        self.assertTrue(report['finalSourceRowTerminatorAdded'])
        self.assertEqual([row[0] for row in core.split_table(payload)[:3]], [row[0] for row in original])
        self.assertEqual(report['remaps'][0]['compiledIndices'], [3, 4])
        with self.assertRaisesRegex(ValueError, 'Source table changed'):
            append_display_rows(payload, core.sha(self.table), [self.block])

    def test_stale_source_and_choice_sentinel_are_rejected(self):
        block = copy.deepcopy(self.block)
        block['expectedSourceRows'] = ['Changed']
        with self.assertRaisesRegex(ValueError, 'Original speech values changed'):
            self.run_plan(block)
        block = copy.deepcopy(self.block)
        block['indices'] = [-1]
        with self.assertRaisesRegex(ValueError, 'choice sentinel'):
            self.run_plan(block)

    def test_record_boundary_is_preserved_and_delimiters_rejected(self):
        block = copy.deepcopy(self.block)
        block.update(indices=[1, 2], expectedSourceRows=['Original sentence', 'NEXT'],
                     records=[{'id': 'a', 'text': 'A'}, {'id': 'b', 'text': 'B'}],
                     lines=[{'sourceId': key, 'startUtf16': 0, 'endUtf16': 1, 'logical': value}
                            for key, value in [('a', 'A'), ('b', 'B')]])
        payload, _ = self.run_plan(block)
        self.assertEqual([row[0] for row in core.split_table(payload)[3:]], ['A', 'B'])
        block['records'][1]['text'] = '\n'
        block['lines'][1]['logical'] = '\n'
        with self.assertRaisesRegex(ValueError, 'Embedded row delimiter'):
            self.run_plan(block)


if __name__ == '__main__':
    unittest.main()
