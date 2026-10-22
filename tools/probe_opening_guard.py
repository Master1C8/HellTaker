"""Match the reviewed English opening prompt before sending one Return key."""
from pathlib import Path
import argparse
import hashlib
import json
from PIL import Image, ImageChops, ImageStat

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / 'evidence/renderer-probe-07/native-window.png'
REFERENCE_SHA256 = 'c089ea4a465b0ac09200f800f2623c99c0e53bb29a4314b639b3f0f3c8ca2307'
PROMPT = (480, 614, 802, 640)  # Reviewed physical pixels at 2x, 1280x776 window.


def compare(frame, reference):
    if frame.size != (1280, 776) or reference.size != frame.size:
        raise ValueError('Unexpected capture scale or dimensions')
    actual = frame.convert('RGB').crop(PROMPT)
    expected = reference.convert('RGB').crop(PROMPT)
    difference = ImageStat.Stat(ImageChops.difference(actual, expected))
    error = sum(difference.mean) / 3
    if error > 1.0:
        raise ValueError('Opening prompt mismatch: mean pixel difference ' + str(error))
    return error


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('frame', type=Path)
    parser.add_argument('--pid', type=int, required=True)
    args = parser.parse_args()
    if hashlib.sha256(REFERENCE.read_bytes()).hexdigest() != REFERENCE_SHA256:
        raise ValueError('Reviewed opening reference changed')
    with Image.open(args.frame) as frame, Image.open(REFERENCE) as reference:
        error = compare(frame, reference)
    print(json.dumps({'status': 'passed', 'pid': args.pid,
                      'marker': 'Press [ENTER or A] to continue.',
                      'frameSha256': hashlib.sha256(args.frame.read_bytes()).hexdigest(),
                      'referenceSha256': hashlib.sha256(REFERENCE.read_bytes()).hexdigest(),
                      'meanPixelDifference': error, 'crop': PROMPT}))


if __name__ == '__main__':
    main()
