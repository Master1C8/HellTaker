from pathlib import Path
import hashlib
import unittest

from tools.plan_native_body_fit import RasterAdvances, reflow, is_orphan_tail

ROOT = Path(__file__).resolve().parents[1]
FONT = ROOT / 'build/ja-full-text-font-001/font-358.ttf'
TEXT = 'みんな、あんたがサングラスを外すのを見たことがないってさ。どうして？'


class NativeBodyFitTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.font = FONT.read_bytes()
        cls.model = RasterAdvances(cls.font)

    def test_bound_scale_exposes_overflow_hidden_by_local_unit_metrics(self):
        self.assertLessEqual(self.model.width(TEXT, 36, 1), 960)
        self.assertEqual(self.model.width(TEXT, 36, 2/3), 646)
        self.assertGreater(self.model.width(TEXT, 36, 2/3), 960*2/3)

    def test_reflow_preserves_full_text_and_font_and_keeps_punctuation_attached(self):
        before = hashlib.sha256(self.font).hexdigest()
        lines, size = reflow([{'id': 'question', 'text': TEXT}], self.font, 'ja', self.model, 2/3)
        self.assertEqual(size, 36)
        self.assertEqual(len(lines), 2)
        self.assertEqual(''.join(x['logical'] for x in lines), TEXT)
        self.assertTrue(all(x['nativeRasterWidthPx'] <= 640 for x in lines))
        self.assertTrue(all(not x['logical'].startswith(('？', '?', '。', '！', '!', '、')) for x in lines))
        self.assertTrue(lines[0]['logical'].endswith('。'))
        self.assertEqual(lines[1]['logical'],'どうして？')
        self.assertEqual(hashlib.sha256(self.font).hexdigest(), before)

    def test_short_positive_and_unbreakable_negative_keep_same_model(self):
        lines, _ = reflow([{'id': 'short', 'text': 'どうして？'}], self.font, 'ja', self.model, 2/3)
        self.assertEqual(len(lines), 1)
        with self.assertRaisesRegex(ValueError, 'No permitted plain-text carrier fits'):
            reflow([{'id': 'long', 'text': 'X'*200}], self.font, 'ja', self.model, 2/3)


    def test_vietnamese_orphan_reflow_preserves_words_font_and_complete_sentence(self):
        font = (ROOT / 'build/vi-full-text-font-001/font-358.ttf').read_bytes()
        model = RasterAdvances(font)
        text = 'Lại một người tỉnh rồi! Mà còn là một mẫu vật đẹp trai thế này nữa.'
        split = text.index('nữa.')
        block = {'records': [{'id': 'localHM/hm_1.json:L0004', 'text': text}],
                 'lines': [{'logical': text[:split], 'endUtf16': split},
                           {'logical': text[split:]}]}
        self.assertTrue(is_orphan_tail(block, 'vi', model, 36, 2/3))
        before = hashlib.sha256(font).hexdigest()
        lines, size = reflow(block['records'], font, 'vi', model, 2/3)
        self.assertEqual(''.join(x['logical'] for x in lines), text)
        self.assertEqual(size, 36)
        self.assertFalse(is_orphan_tail({'records': block['records'], 'lines': lines}, 'vi', model, size, 2/3))
        self.assertTrue(lines[0]['logical'].rstrip().endswith('!'))
        self.assertTrue(lines[1]['logical'].endswith('nữa.'))
        self.assertGreater(len(lines[1]['logical'].split()), 1)
        self.assertEqual(hashlib.sha256(font).hexdigest(), before)

    def test_intentional_complete_short_sentence_is_not_an_orphan(self):
        lines, size = reflow([{'id': 'question', 'text': TEXT}], self.font, 'ja', self.model, 2/3)
        self.assertFalse(is_orphan_tail({'records': [{'id': 'question', 'text': TEXT}], 'lines': lines}, 'ja', self.model, size, 2/3))
