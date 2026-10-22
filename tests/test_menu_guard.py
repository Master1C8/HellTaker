import unittest
from PIL import Image
from tools.probe_menu_guard import compare_menu, REFERENCE, LABELS
from tools.probe_chapter_guard import compare_chapters


class MenuGuardTests(unittest.TestCase):
    def test_selected_examtaker_is_distinct_from_inactive_ex_tile(self):
        path = REFERENCE.parents[1] / 'cyrillic-font-runtime-07-ru-titles-reverse/chapter-title-10.png'
        with Image.open(path) as frame:
            compare_chapters(frame, 10)
            with self.assertRaisesRegex(ValueError, 'Unexpected active chapter'):
                compare_chapters(frame, 0)

    def test_chapter_strip_wrong_index_and_missing_box(self):
        path = REFERENCE.parents[1] / 'cyrillic-font-runtime-05-ru-chapters/chapter-selection.png'
        with Image.open(path) as frame:
            compare_chapters(frame, 0)
            with self.assertRaisesRegex(ValueError, 'Unexpected active chapter'):
                compare_chapters(frame, 1)
            with self.assertRaisesRegex(ValueError, 'Unexpected active chapter'):
                compare_chapters(frame, 10)
            altered = frame.convert('RGB')
            altered.paste((0, 0, 0), (1056, 607, 1128, 659))
            with self.assertRaisesRegex(ValueError, 'Complete chapter strip not visible'):
                compare_chapters(altered, 0)

    def test_expected_selection_and_wrong_selection(self):
        with Image.open(REFERENCE) as reference:
            compare_menu(reference.copy(), reference, 0)
            with self.assertRaisesRegex(ValueError, 'highlighted menu row'):
                compare_menu(reference.copy(), reference, 1)

    def test_missing_label_rejected_even_with_correct_highlight(self):
        with Image.open(REFERENCE) as reference:
            changed = reference.convert('RGB')
            changed.paste((0, 0, 0), LABELS[1])
            with self.assertRaisesRegex(ValueError, 'Menu label lacks text contrast'):
                compare_menu(changed, reference, 0)


if __name__ == '__main__':
    unittest.main()
