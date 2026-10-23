"""Build one-scene diagnostic carrier/remap pair; never install it into the game."""
import argparse
import json
import re
from pathlib import Path
import UnityPy
from helltaker_localization import core
from helltaker_localization.dialogue_scene import patch_speech
from tools.extract_scene_fields import Decoder


def build(plan_directory, output):
    output = output.resolve()
    core.require(not output.exists() and core.PROJECT / 'build' in output.parents, 'Choose a new build output')
    plan = core.read_json(plan_directory / 'review.json')
    encoded = ['encodedLines' in row for row in plan['remaps']]
    core.require((bool(plan.get('displayFontSha256')) and all(encoded)) or
                 (not plan.get('displayFontSha256') and not any(encoded)),
                 'Encoded carrier requires a bound font and complete encoded rows')
    carrier = (plan_directory / 'compiled-table.bin').read_bytes()
    core.require(core.sha(carrier) == plan['compiledSha256'], 'Compiled table changed')
    source = core.validate_source(core.read_json(core.SOURCE))
    core.require(plan['sourceFingerprint'] == source['fingerprint'], 'Source inventory changed')
    table_name = plan['sourceId'].split(':L')[0]
    core.require(source['files'][table_name]['sha256'] == plan['sourceSha256'], 'Source table binding changed')
    import base64
    original_table = base64.b64decode(source['files'][table_name]['rawBase64'])
    original_values = [value for value, ending in core.split_table(original_table)]
    core.require(carrier.startswith(original_table) and
                 [value for value, ending in core.split_table(carrier)[:len(original_values)]] == original_values,
                 'Compiled table changed original rows')
    core.require(plan['originalRows'] == len(original_values), 'Original row count changed')
    core.require(len(core.split_table(carrier)) == plan['originalRows'] + plan['appendedRows'], 'Compiled row count changed')
    groups, scenes = {}, set()
    for remap in plan['remaps']:
        match = re.fullmatch(r'(level\d+):(\d+):dialogueArray\[(\d+)\]', remap['nodeId'])
        core.require(match is not None, 'Invalid scene node identity')
        scene, object_id, node = match.groups()
        scenes.add(scene)
        groups.setdefault(int(object_id), []).append({'nodeIndex': int(node),
            'expectedIndices': remap['expectedIndices'], 'compiledIndices': remap['compiledIndices']})
    core.require(len(scenes) == 1, 'Diagnostic builder requires exactly one scene')
    scene = next(iter(scenes))
    root = Path('/Users/antonkrutov/Library/Application Support/Steam/steamapps/common/Helltaker/helltaker_osx.app/Contents/Resources/Data')
    original = (root / scene).read_bytes()
    manifest = core.read_json(core.PROJECT / 'evidence/unity-discovery-v2/source-files.json')
    core.require(core.sha(original) == manifest[scene]['sha256'], 'Original scene changed')
    objects_path = core.PROJECT / 'evidence/scene-fields-v2/objects.json'
    objects = {r['id']: r for r in core.read_json(objects_path)}
    if plan.get('diagnosticEntryAlias'):
        from tools.build_scene_contract import trigger_entries
        alias=plan['diagnosticEntryAlias']
        core.require(len(plan['remaps'])==1,'Direct entry requires one remap')
        remap=plan['remaps'][0]
        object_key=remap['nodeId'].split(':dialogueArray[')[0]
        fields=objects[object_key]['fields']
        entries=trigger_entries(fields['chapterNumber'])
        core.require(len(entries)==1 and remap['nodeId']==f'{object_key}:dialogueArray[{entries[0]}]'
                     and alias['to']==remap['nodeId'],
                     'Diagnostic alias does not target the actual trigger entry')
    metadata_path = core.PROJECT / 'evidence/unity-discovery-v2/game-fields.json'
    decoder = Decoder(core.read_json(metadata_path))
    asset = next(o.assets_file for o in UnityPy.load(original).objects)
    before = {k: core.sha(o.get_raw_data()) for k, o in asset.objects.items()}
    expected_payloads = {}
    for object_id, remaps in groups.items():
        row = objects[f'{scene}:{object_id}']
        core.require(row['class'] == 'GoalSprite' and row['fields']['txtDir'] == '/' + table_name,
                     'Scene/table consumer mismatch')
        raw = asset.objects[object_id].get_raw_data()
        patched = patch_speech(raw, row['sha256'], decoder, remaps,
                               plan['originalRows'], plan['originalRows'] + plan['appendedRows'])
        asset.objects[object_id].set_raw_data(patched)
        expected_payloads[object_id] = patched
    rebuilt = asset.save()
    after = next(o.assets_file for o in UnityPy.load(rebuilt).objects)
    core.require(set(after.objects) == set(before), 'Scene object inventory changed')
    changed = [k for k, o in after.objects.items() if core.sha(o.get_raw_data()) != before[k]]
    core.require(set(changed) == set(groups), 'Unexpected scene mutations')
    for k in groups:
        core.require(after.objects[k].get_raw_data() == expected_payloads[k], 'Native object roundtrip changed')
    font_payload = None
    if plan.get('displayFontSha256'):
        from io import BytesIO
        from fontTools.ttLib import TTFont
        font_path = plan_directory / 'font-asset.bin'
        font_payload = font_path.read_bytes()
        core.require(core.sha(font_payload) == plan['compiledFontAssetSha256'], 'Compiled font asset changed')
        original_font_asset = (root / 'sharedassets0.assets').read_bytes()
        core.require(core.sha(original_font_asset) == manifest['sharedassets0.assets']['sha256'], 'Original font asset changed')
        original_fonts = next(o.assets_file for o in UnityPy.load(original_font_asset).objects)
        compiled_fonts = next(o.assets_file for o in UnityPy.load(font_payload).objects)
        core.require(set(compiled_fonts.objects) == set(original_fonts.objects), 'Font asset inventory changed')
        core.require([pid for pid in original_fonts.objects if original_fonts.objects[pid].get_raw_data() != compiled_fonts.objects[pid].get_raw_data()] == [358], 'Unexpected compiled font asset mutations')
        tree = compiled_fonts.objects[358].read_typetree()
        font_bytes = bytes(tree['m_FontData'])
        core.require(core.sha(font_bytes) == plan['displayFontSha256'], 'Carrier/font fingerprint mismatch')
        font = TTFont(BytesIO(font_bytes))
        scale = tree['m_FontSize'] / font['head'].unitsPerEm
        for field, expected in [('m_Ascent', font['hhea'].ascent * scale),
                                ('m_Descent', font['hhea'].descent * scale),
                                ('m_LineSpacing', (font['hhea'].ascent-font['hhea'].descent+font['hhea'].lineGap)*scale)]:
            core.require(abs(tree[field]-expected) < 1e-5, 'Native compiled font metric mismatch')
        values = core.split_table(carrier)
        for remap in plan['remaps']:
            actual = [values[i][0] for i in remap['compiledIndices']]
            core.require(actual == remap['encodedLines'], 'Carrier encoding differs from plan')
            core.require(all(ord(c) in font.getBestCmap() for value in actual for c in value), 'Carrier glyph missing from font')
    report = {'status': 'static paired carrier/scene verified; native runtime untested',
              'scene': scene, 'table': table_name, 'sourceSceneSha256': core.sha(original),
              'compiledSceneSha256': core.sha(rebuilt), 'compiledTableSha256': core.sha(carrier),
              'changedObjects': changed, 'verifiedObjects': len(before),
              'inputs': {str(p): core.sha(p.read_bytes()) for p in [plan_directory / 'review.json',
                  metadata_path, objects_path, Path(__file__), core.PROJECT / 'helltaker_localization/dialogue_scene.py']},
              'limits': ['Diagnostic source-English split only; no measured layout or shaped glyph encoding.',
                         'The scene and table must be applied together with rollback; no installer is implemented here.',
                         'Original installation, textures, engine and translations unchanged.']}
    if font_payload is not None:
        report['fontAsset'] = {'asset': 'sharedassets0.assets', 'sha256': core.sha(font_payload),
                               'fontSha256': plan['displayFontSha256']}
        report['inputs'][str(plan_directory / 'font-asset.bin')] = core.sha(font_payload)
        report['limits'] = ['Static shaped carrier/scene/font composition only; native rendering and progression unverified.',
                            'All three files must be applied with rollback; per-file replacement is not crash-atomic.',
                            'Original installation, textures, engine and authored translations unchanged.']
    output.mkdir(parents=True)
    (output / scene).write_bytes(rebuilt)
    if font_payload is not None:
        (output / 'sharedassets0.assets').write_bytes(font_payload)
    destination = output / table_name
    destination.parent.mkdir()
    destination.write_bytes(carrier)
    (output / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plan-directory', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(build(args.plan_directory, args.output), indent=2))
