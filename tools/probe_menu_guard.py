"""Guard the Russian three-choice menu and its highlighted row before input."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
from PIL import Image, ImageChops, ImageStat
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.probe_opening_guard import content_crop

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / 'evidence/cyrillic-font-runtime-04-ru-menu/main-menu.png'
REFERENCE_HASH = '222d45595aafd8ad3886d7f38ac5e85341d739c33f4191981c68855dd7823849'
LABELS = [(540, 610, 744, 634), (540, 663, 744, 686), (580, 715, 700, 739)]
ROWS = [(320, 590, 960, 649), (320, 650, 960, 703), (320, 704, 960, 752)]


def label_mask(frame, box):
    red = content_crop(frame, box).getchannel('R')
    low, high = red.getextrema()
    if high - low < 50:
        raise ValueError('Menu label lacks text contrast')
    return red.point(lambda v: 255 if v > (low + high) / 2 else 0)


def compare_menu(frame, reference, selection):
    if frame.size not in ((1280, 776), (1280, 748)) or reference.size not in ((1280, 776), (1280, 748)):
        raise ValueError('Unexpected menu dimensions')
    if selection not in (0, 1):
        raise ValueError('Unsupported menu selection')
    errors = []
    for box in LABELS:
        diff = ImageChops.difference(label_mask(frame, box), label_mask(reference, box))
        error = ImageStat.Stat(diff).mean[0] / 255
        if error > 0.02:
            raise ValueError('Menu label shape mismatch')
        errors.append(error)
    counts = [sum(r > 200 and g < 130 and r > 1.5*g
                  for r, g, b in content_crop(frame, box).getdata()) for box in ROWS]
    if counts[selection] < 500 or any(n > 50 for i, n in enumerate(counts) if i != selection):
        raise ValueError('Unexpected highlighted menu row')
    return {'labelMaskErrors': errors, 'redBorderPixels': counts}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('frame', type=Path)
    parser.add_argument('--pid', type=int, required=True)
    parser.add_argument('--selection', type=int, choices=[0, 1], required=True)
    args = parser.parse_args()
    if hashlib.sha256(REFERENCE.read_bytes()).hexdigest() != REFERENCE_HASH:
        raise ValueError('Reviewed menu reference changed')
    with Image.open(args.frame) as frame, Image.open(REFERENCE) as reference:
        metrics = compare_menu(frame, reference, args.selection)
    print(json.dumps({'status': 'passed', 'pid': args.pid,
                      'stateKey': ['ru-menu-newgame', 'ru-menu-chapters'][args.selection],
                      'referenceSha256': REFERENCE_HASH,
                      'frameSha256': hashlib.sha256(args.frame.read_bytes()).hexdigest(), **metrics}))
