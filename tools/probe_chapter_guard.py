"""Recognize the complete chapter strip and its active standard chapter."""
import argparse
import hashlib
import json
from PIL import Image


def compare_chapters(frame, selection):
    if frame.size != (1280, 776) or selection not in range(11):
        raise ValueError('Unsupported chapter guard configuration')
    white, red, visible = [], [], []
    rgb = frame.convert('RGB')
    for index in range(11):
        x = 244 + index * 80 if index < 10 else 1056
        pixels = list(rgb.crop((x, 607, x + 72, 659)).getdata())
        white.append(sum(min(r, g, b) > 190 for r, g, b in pixels))
        red.append(sum(r > 200 and g < 130 and r > 1.5*g for r, g, b in pixels))
        visible.append(sum(max(r, g, b) > 35 for r, g, b in pixels))
    if min(visible) < 1000:
        raise ValueError('Complete chapter strip not visible')
    active = white[:10] + [max(white[10], red[10])]
    if active[selection] < 500 or any(n > 50 for i, n in enumerate(active) if i != selection):
        raise ValueError('Unexpected active chapter')
    return {'whitePixels': white, 'redPixels': red, 'visiblePixels': visible, 'selection': selection}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('frame')
    parser.add_argument('--pid', type=int, required=True)
    parser.add_argument('--selection', type=int, required=True)
    parser.add_argument('--direction', choices=['right', 'left', 'enter'], default='right')
    args = parser.parse_args()
    with Image.open(args.frame) as frame:
        metrics = compare_chapters(frame, args.selection)
    with open(args.frame, 'rb') as stream:
        digest = hashlib.sha256(stream.read()).hexdigest()
    print(json.dumps({'status': 'passed', 'pid': args.pid, 'stateKey': 'chapter-strip-' + args.direction,
                      'frameSha256': digest, **metrics}))
