#!/usr/bin/env python3
"""Build an explicit regional CJK CFF-to-glyf sample for both font assets; dialogue fields exercise font 358."""
import argparse
import json
import sys
from pathlib import Path
import UnityPy
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from helltaker_localization import core
from tools.build_cyrillic_font_patch import extend,sha

REGIONS={'ja':'jp','zh':'sc','zh-TW':'tc','ko':'kr'}
SAMPLES={
    'ja':['日本語 漢字 龍 髙','ひらがな カタカナ がぱヴァ','Helltaker「が・ぱ」、。'],
    'zh':['简体中文 汉字 龙 门','汉字 骨 直 令 门','Helltaker「汉字」，。'],
    'zh-TW':['繁體中文 漢字 龍 門','漢字 骨 直 令 門','Helltaker「漢字」，。'],
    'ko':['한국어 한글 가각 값 읽','가 각 값 읽 한글','Helltaker「한글」，。'],
}


def build(locale, output):
    core.require(locale in REGIONS,'Explicit supported regional CJK probe locale required')
    output=Path(output);core.require(not output.exists(),'Choose a new output directory')
    source=core.validate_source(core.read_json(core.SOURCE))
    header,body,mixed=SAMPLES[locale]
    samples={'local/m1.json:L0001':'•  '+header+'  •','local/m1.json:L0002':body,'local/m1.json:L0003':mixed}
    for key,value in samples.items():core.validate_text(source['records'][key],value)
    vendor=core.PROJECT/'resources/fonts/vendor/noto-cjk';provenance=core.read_json(vendor/'provenance.json')
    region=REGIONS[locale];donor_name='NotoSansCJK'+region+'-Regular.otf';donor=(vendor/donor_name).read_bytes()
    core.require(sha(donor)==provenance['files'][donor_name]['sha256'],'CJK donor changed')
    game=Path('/Users/antonkrutov/Library/Application Support/Steam/steamapps/common/Helltaker')
    asset_name='sharedassets0.assets';original=(game/'helltaker_osx.app/Contents/Resources/Data'/asset_name).read_bytes()
    core.require(sha(original)==core.read_json(core.PROJECT/'evidence/unity-discovery-v2/source-files.json')[asset_name]['sha256'],'Original font asset changed')
    required={ord(c) for c in ''.join(samples.values())}
    env=UnityPy.load(original);asset=next(o.assets_file for o in env.objects)
    before={k:sha(o.get_raw_data()) for k,o in asset.objects.items()};fonts=[]
    for path_id,family in [(358,'VN Revival Body '+region.upper()+' Probe'),(359,'VN Revival Display '+region.upper()+' Probe')]:
        obj=asset.objects[path_id];tree=obj.read_typetree()
        payload,report=extend(bytes(tree['m_FontData']),donor,required,family,
                              allowed_ranges=((0x3000,0x30FF),(0x3400,0x9FFF),(0xAC00,0xD7AF),(0xFF00,0xFFEF)),
                              glyph_prefix='vn'+region.upper(),allow_static_donor=True,cubic_error=1.0)
        report['pathId']=path_id;fonts.append(report)
        tree['m_FontData']=list(payload);tree['m_Name']=family.replace(' ','');tree['m_FontNames']=[family];obj.save_typetree(tree)
    rebuilt=asset.save();check=UnityPy.load(rebuilt);after=next(o.assets_file for o in check.objects)
    core.require(set(after.objects)==set(before),'Native object inventory changed')
    changed=[k for k,o in after.objects.items() if sha(o.get_raw_data())!=before[k]]
    core.require(changed==[358,359],'Unexpected native mutation')
    for report in fonts:
        core.require(sha(bytes(after.objects[report['pathId']].read_typetree()['m_FontData']))==report['fontSha256'],'Font read-back mismatch')
    output.mkdir(parents=True)
    authored=dict(locale=locale,sourceFingerprint=source['fingerprint'],translations={key:dict(sourceSha256=source['records'][key]['sourceSha256'],text=value) for key,value in samples.items()})
    core.build_pack(source,locale,output/'pack',authored,'probe');core.verify_pack(output/'pack')
    (output/asset_name).write_bytes(rebuilt)
    report=dict(status='static-sample-pass; runtime pending',locale=locale,region=region,donorFile=donor_name,samples=samples,asset=asset_name,
                sourceSha256=sha(original),patchSha256=sha(rebuilt),fonts=fonts,requiredCodepoints=sorted(required),
                changedObjects=changed,verifiedNativeObjects=len(before),donorProvenance=provenance,
                builderSha256=sha(Path(__file__).read_bytes()),extensionRecipeSha256=sha((core.PROJECT/'tools/build_cyrillic_font_patch.py').read_bytes()),
                limits=['Explicit regional face; no cross-region glyph equivalence claimed.',
                        'Static regular donor weight 400; body source weight 500 is not synthesized. Final style matching remains pending.',
                        'Cu2Qu requested error is one target font unit before integer glyf rounding, with contour reversal; this is not pixel parity proof.',
                        'No imported shaping/kerning or vertical layout tables; existing Latin glyphs and metrics preserved.',
                        'Bounded glyph sample, not full corpus, wrapping or final resource acceptance.',
                        'Dialogue header and body both use font 358; this route does not exercise added font 359 glyphs.',
                        'No game writes, translations or texture changes.'])
    (output/'patch.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    return dict(output=str(output),addedGlyphs=[len(f['added']) for f in fonts])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--locale',choices=sorted(REGIONS),required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();print(json.dumps(build(a.locale,a.output)))
