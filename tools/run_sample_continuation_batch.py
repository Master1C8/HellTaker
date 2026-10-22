"""Sequential registered sample checks; stop at the first unknown next state."""
import argparse
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image
from helltaker_localization import core
from tools.probe_menu_guard import compare_menu
from tools.probe_sample_guard import binding


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plan', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    plan = core.read_json(args.plan)
    reference = core.checked_path(core.PROJECT, plan['menuReference'])
    core.require(core.sha(reference.read_bytes()) == plan['menuReferenceSha256'], 'Menu reference changed')
    # Validate every immutable input and destination before starting a game.
    for row in plan['runs']:
        binding(row['locale'], core.PROJECT / row['build'] / 'pack', core.PROJECT / row['build'])
        core.require(not (core.PROJECT / row['output']).exists(), 'Run directory already exists')
    core.require(not args.output.exists(), 'Batch receipt already exists')
    receipt = {'planSha256': core.sha(args.plan.read_bytes()), 'runs': [], 'status': 'running'}

    def save():
        args.output.write_text(json.dumps(receipt, indent=2) + '\n')

    save()
    try:
        for row in plan['runs']:
            run = core.PROJECT / row['output']
            result = dict(row, status='running')
            receipt['runs'].append(result)
            save()
            command = [sys.executable, str(core.PROJECT / 'tools/run_guarded_renderer_probe.py'),
                       '--output', str(run), '--probe-pack', str(core.PROJECT / row['build'] / 'pack'),
                       '--font-patch', str(core.PROJECT / row['build']), '--capture-backend', 'native-window',
                       '--start-from-configuration', '--advance-once', '--opening-reference-locale', 'en',
                       '--advance-reviewed-sample', row['locale']]
            with args.output.with_name(args.output.stem + '-' + row['locale'] + '.log').open('x') as log:
                process = subprocess.run(command, cwd=core.PROJECT, stdout=log, stderr=subprocess.STDOUT)
            result['exitCode'] = process.returncode
            core.require(process.returncode == 0, 'Runtime runner failed: ' + row['locale'])
            state = core.read_json(run / 'state.json')
            core.require(state['restoration'] == 'passed' and state['fontPatch']['restoration'] == 'passed', 'Restoration failed')
            with Image.open(reference) as expected, Image.open(run / 'sample-menu.png') as actual:
                result['menuMetrics'] = compare_menu(actual, expected, 0)
            result['menuSha256'] = core.sha((run / 'sample-menu.png').read_bytes())
            result['stateSha256'] = core.sha((run / 'state.json').read_bytes())
            result['status'] = 'automated-pass-visual-review-pending'
            save()
            print(row['locale'] + ': menu verified; restored', flush=True)
        receipt['status'] = 'automated-pass-visual-review-pending'
    except Exception as error:
        receipt['status'] = 'stopped-on-first-failure'
        receipt['error'] = str(error)
        raise
    finally:
        save()


if __name__ == '__main__':
    main()
