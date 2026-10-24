"""Apply one explicitly adjudicated CLI finding batch; never author translations."""
import argparse
import copy
from pathlib import Path

from helltaker_localization import core
from tools.compile_translation import compile_wording
from tools.validate_cli_editorial_review import validate


def apply(decision_path):
    decision = core.read_json(decision_path)
    locale = decision['locale']
    job = core.PROJECT / decision['job']
    validate(job)
    core.require(core.sha((job / 'report.json').read_bytes()) == decision['reportSha256'], 'Adjudicated report changed')
    source = core.validate_source(core.read_json(core.SOURCE))
    core.require(decision['sourceFingerprint'] == source['fingerprint'], 'Adjudicated source changed')
    report = core.read_json(job / 'report.json')
    edits = decision['accepted']
    core.require(set(r['id'] for r in edits) == set(r['id'] for r in report['findings']) and
                 len(edits) == len(report['findings']), 'Adjudicate every finding once')
    target_path = core.PROJECT / f'translations/{locale}/translation.json'
    wording_path = core.PROJECT / f'translations/{locale}/wording.json'
    old, wording = core.read_json(target_path), core.read_json(wording_path)
    core.require(core.sha(target_path.read_bytes()) == decision['targetSha256'] and
                 old['glossarySha256'] == decision['glossarySha256'], 'Author review input changed')
    cycle = core.PROJECT / decision['cycle']
    core.require(not cycle.exists() and core.PROJECT / 'evidence' in cycle.parents, 'Choose a new evidence cycle')
    changed = {r['id'] for r in edits}
    new_wording = copy.deepcopy(wording)
    for edit in edits:
        key = edit['id']
        row = source['records'][key]
        core.require(row['role'] == 'visible-text' and old['translations'][key]['text'] == edit['before'],
                     'Adjudicated before wording changed')
        core.require(edit['source'] == row['text'] and bool(edit['reason'].strip()), 'Incomplete adjudication')
        core.validate_text(row, edit['after'])
        new_wording['files'].setdefault(row['path'], {})[str(row['line'])] = edit['after']
    compiled = compile_wording(source, new_wording, locale)
    core.require({k for k in old['translations'] if old['translations'][k] != compiled['translations'][k]} == changed,
                 'Compiled correction set differs')
    initial = core.read_json(core.PROJECT / 'resources/initial-text-classification.json')
    initial_target = core.read_json(core.PROJECT / f'translations/{locale}/initial-translation.json')
    rows = [{'id': k, 'source': r['text'], 'target': old['translations'][k]['text']}
            for k, r in source['records'].items() if r['role'] == 'visible-text']
    rows += [{'id': r['id'], 'source': r['source'], 'target': initial_target['values'][r['id']]}
             for r in initial['records'] if r['role'] == 'localize-display']
    core.require(len(rows) == 969, 'Incomplete author baseline')
    cases = core.read_json(core.PROJECT / 'resources/special-scenes.json')['cases']
    affected = [c for c in cases if changed & set(c['seedIds'])]
    concept = set(decision['reviewedSceneIds']) | {k for c in affected for k in c['seedIds']}
    # Protected blank fragments are context, never fabricated semantic IDs.
    protected = [k for k in source['records'] if k in concept and source['records'][k]['role'] != 'visible-text']
    semantic = [k for k in source['records'] if k in concept and source['records'][k]['role'] == 'visible-text']
    cycle.mkdir(parents=True)
    (cycle / 'prior-target.json').write_bytes(target_path.read_bytes())
    (cycle / 'prior-wording.json').write_bytes(wording_path.read_bytes())
    core.atomic_write(cycle / 'before-review-rows.json', core.json_bytes(rows))
    findings = {'locale': locale, 'reviewedRowsSha256': core.sha((cycle / 'before-review-rows.json').read_bytes()),
                'findings': edits, 'conceptContextIds': semantic, 'nontranslatableContextIds': protected,
                'affectedCases': [c['id'] for c in affected],
                'decision': str(decision_path.relative_to(core.PROJECT)), 'decisionSha256': core.sha(decision_path.read_bytes())}
    core.atomic_write(cycle / 'findings.json', core.json_bytes(findings))
    current = core.read_json(core.PROJECT / 'CHECKPOINT.json')['textLocalization']['locales'][locale]
    assignment = core.read_json(job / 'assignment.json')['inputs']
    prior = {'semanticReview': current['semanticReview'], 'closureManifest': assignment['closureManifest'],
             'independentReport': str((job / 'report.json').relative_to(core.PROJECT)),
             'translationSnapshot': str((cycle / 'prior-target.json').relative_to(core.PROJECT)),
             'wordingSnapshot': str((cycle / 'prior-wording.json').relative_to(core.PROJECT))}
    for key in list(prior):
        prior[key + 'Sha256'] = core.sha((core.PROJECT / prior[key]).read_bytes())
    core.atomic_write(cycle / 'prior-review-bindings.json', core.json_bytes(prior))
    try:
        core.atomic_write(wording_path, core.json_bytes(new_wording))
        core.atomic_write(target_path, core.json_bytes(compiled))
    except BaseException:
        core.atomic_write(wording_path, (cycle / 'prior-wording.json').read_bytes())
        core.atomic_write(target_path, (cycle / 'prior-target.json').read_bytes())
        raise
    core.require(compile_wording(source, core.read_json(wording_path), locale) == core.read_json(target_path),
                 'Authored pair postcondition differs; before images retained')
    core.atomic_write(cycle / 'author-adjudication.json', core.json_bytes(dict(
        decision, status='Explicit author corrections applied; independent delta pending', priorReview=prior,
        writeBoundary='Per-file atomic replacements, caught failures restore both originals. '
                      'Hard termination is not a transaction; exact before images retained. Pair recompiled after writes.')))
    return {'locale': locale, 'changed': len(changed), 'cycle': str(cycle.relative_to(core.PROJECT))}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--decision', required=True, type=Path)
    args = parser.parse_args()
    print(apply(args.decision.resolve()))
