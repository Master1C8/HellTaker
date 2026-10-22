#!/usr/bin/env python3
"""Probe Greek and Latin diacritics in dialogue header/body fields sharing font 358."""
import argparse
import json
import sys
import unicodedata
from io import BytesIO
from pathlib import Path
import UnityPy
from fontTools.ttLib import TTFont
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from helltaker_localization import core
from tools.build_cyrillic_font_patch import extend, sha

SAMPLES = {
    'vi': 'Ắắ Ấấ Ếế Ệệ Ộộ Ưư Đđ a\u0306\u0301',
    'ro': 'Ăă Ââ Îî Șș Țț',
    'el': 'Αα Εε Ηη Ιι Οο Υυ Ωω άέήίόύώ ΐΰ',
}
RANGES = ((0x0000, 0x024F), (0x0300, 0x03FF), (0x1E00, 0x1FFF))


def display_values(values, normalization):
    core.require(normalization in ('none', 'NFC'), 'Unknown display normalization')
    return {key: unicodedata.normalize('NFC', value) if normalization == 'NFC' else value
            for key, value in values.items()}


def build(locale, output, normalization='none'):
    core.require(locale in SAMPLES, 'Explicit supported alphabet probe locale required')
    output = Path(output)
    core.require(not output.exists(), 'Choose a new output directory')
    source = core.validate_source(core.read_json(core.SOURCE))
    sample = SAMPLES[locale]
    text = {'local/m1.json:L0001': '•  '+sample+'  •',
            'local/m1.json:L0002': sample,
            'local/m1.json:L0003': 'Helltaker — café Åå Čč Őő'}
    logical_text = dict(text)
    text = display_values(text, normalization)
    for key, value in text.items():
        core.validate_text(source['records'][key], value)
    vendor = core.PROJECT/'resources/fonts/vendor/noto-serif'
    provenance = core.read_json(vendor/'provenance.json')
    donor = (vendor/'NotoSerif-variable.ttf').read_bytes()
    core.require(sha(donor) == provenance['files']['NotoSerif-variable.ttf']['sha256'], 'Donor changed')
    game = Path('/Users/antonkrutov/Library/Application Support/Steam/steamapps/common/Helltaker')
    asset_name = 'sharedassets0.assets'
    original = (game/'helltaker_osx.app/Contents/Resources/Data'/asset_name).read_bytes()
    core.require(sha(original) == core.read_json(core.PROJECT/'evidence/unity-discovery-v2/source-files.json')[asset_name]['sha256'], 'Original font source changed')
    required = {ord(c) for c in ''.join(SAMPLES.values())+'Helltaker — café Åå Čč Őő •'}
    required.update(map(ord, 'ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩαβγδεζηθικλμνξοπρσςτυφχψω'))
    matrix = core.read_json(core.PROJECT/'evidence/feasibility-matrix.json')
    latin_codes = ['es','es-419','pt-BR','de','fr','tr','pl','it','vi','id','cs','hu','nl','ro','fil','sw']
    for row in matrix['locales']:
        if row['locale'] in latin_codes:
            required.update(map(ord, row['sample']))
    env = UnityPy.load(original)
    asset = next(o.assets_file for o in env.objects)
    before = {key:sha(obj.get_raw_data()) for key,obj in asset.objects.items()}
    reports = []
    for path_id, family in [(358,'VN Revival Serif Alphabet Probe'),(359,'VN Revival Display Alphabet Probe')]:
        obj=asset.objects[path_id];tree=obj.read_typetree();raw=bytes(tree['m_FontData'])
        cmap=TTFont(BytesIO(raw)).getBestCmap()
        payload,report=extend(raw,donor,required,family,allowed_ranges=RANGES,glyph_prefix='vnAlphabet')
        report.update(pathId=path_id,baselineMissing=''.join(chr(cp) for cp in sorted(required-set(cmap))))
        tree['m_FontData']=list(payload);tree['m_Name']=family.replace(' ','');tree['m_FontNames']=[family]
        obj.save_typetree(tree);reports.append(report)
    rebuilt=asset.save();after_env=UnityPy.load(rebuilt);after=next(o.assets_file for o in after_env.objects)
    core.require(set(after.objects)==set(before),'Native object inventory changed')
    changed=[k for k,o in after.objects.items() if sha(o.get_raw_data())!=before[k]]
    core.require(changed==[358,359],'Unexpected native mutation')
    for report in reports:
        core.require(sha(bytes(after.objects[report['pathId']].read_typetree()['m_FontData']))==report['fontSha256'],'Font read-back mismatch')
    output.mkdir(parents=True)
    authored=dict(locale=locale,sourceFingerprint=source['fingerprint'],translations={key:dict(sourceSha256=source['records'][key]['sourceSha256'],text=value) for key,value in text.items()})
    core.build_pack(source,locale,output/'pack',authored,'probe');core.verify_pack(output/'pack')
    (output/asset_name).write_bytes(rebuilt)
    report=dict(status='static-sample-coverage-passed; runtime pending',locale=locale,samples=text,
                logicalSamples=logical_text,displayNormalization=normalization,
                unicodeVersion=unicodedata.unidata_version,
                asset=asset_name,sourceSha256=sha(original),patchSha256=sha(rebuilt),sourceFingerprint=source['fingerprint'],
                fonts=reports,changedObjects=changed,verifiedNativeObjects=len(before),requiredCodepoints=sorted(required),
                donorProvenance=provenance,matrixSha256=sha((core.PROJECT/'evidence/feasibility-matrix.json').read_bytes()),
                builderSha256=sha(Path(__file__).read_bytes()),extensionRecipeSha256=sha((core.PROJECT/'tools/build_cyrillic_font_patch.py').read_bytes()),
                limits=['Diagnostic glyph pairs only; no target translation or final corpus font.',
                        'Original opening remains unchanged; one guarded advance exposes font 358 regular body and bold header; font 359 remains static-only.',
                        'No imported donor kerning or shaping tables; combining-mark placement needs runtime review.',
                        'No game writes or texture changes. Existing Cyrillic candidate remains separate.'])
    (output/'patch.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    return dict(locale=locale,output=str(output),addedGlyphs=[len(x['added']) for x in reports])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--locale',choices=sorted(SAMPLES),required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--normalization',choices=['none','NFC'],default='none')
    args=parser.parse_args();print(json.dumps(build(args.locale,args.output,args.normalization)))
