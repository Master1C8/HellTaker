"""Require the complete native chapter strip before chapter-route input."""
from tools.probe_chapter_guard import compare_chapters

# EX uses a different animated border; retain its original reference guard.
STANDARD_CHAPTER_STEPS = {4: 0, 17: 0, 33: 0, 34: 1, 45: 0, 46: 1,
                          47: 2, 48: 3, 58: 0, 60: 9}


def chapter_readiness(image, step):
    if step not in STANDARD_CHAPTER_STEPS:
        return None
    try:
        metrics = compare_chapters(image, STANDARD_CHAPTER_STEPS[step])
    except ValueError as error:
        return {'ready': False, 'reason': str(error)}
    return {'ready': True, **metrics}
