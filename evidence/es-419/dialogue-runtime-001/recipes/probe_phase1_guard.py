"""Recognize the reviewed phase-one starting board before one right move."""
import argparse
import hashlib
import json
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.probe_opening_guard import compare

REFERENCE = ROOT / 'evidence/original-repair-runtime-05-phase1-start/examtaker-after-2.png'
REFERENCE_SHA256 = '99f4cbcc7f6726b1120144e444a2e1f8fab53dec71f5fbaf10ecf241b8b3ef8c'
CROPS = {'counter': (620, 140, 730, 205), 'phase': (590, 245, 745, 267),
         'restart': (530, 727, 760, 760)}


def compare_phase1(frame, reference):
    errors = {name: compare(frame, reference, crop) for name, crop in CROPS.items()}
    # Idle sprite frames can differ; require the white helmet/body at the known start.
    pixels = list(frame.convert('RGB').crop((440, 632, 503, 705)).getdata())
    white = sum(min(r, g, b) > 200 for r, g, b in pixels)
    if white < 400:
        raise ValueError('Phase-one player is not at the starting cell')
    return dict(meanPixelDifferences=errors, playerWhitePixels=white)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('frame', type=Path)
    parser.add_argument('--pid', type=int, required=True)
    args = parser.parse_args()
    expected = REFERENCE_SHA256
    if hashlib.sha256(REFERENCE.read_bytes()).hexdigest() != expected:
        raise ValueError('Reviewed phase-one reference changed')
    with Image.open(args.frame) as frame, Image.open(REFERENCE) as reference:
        metrics = compare_phase1(frame, reference)
    print(json.dumps(dict(status='passed', stateKey='phase1-start', pid=args.pid,
                         frameSha256=hashlib.sha256(args.frame.read_bytes()).hexdigest(),
                         referenceSha256=expected, **metrics)))
