"""Build a complete shaped two-row scene/table/font diagnostic without launching."""
import argparse
import base64
from io import BytesIO
from pathlib import Path
import UnityPy
from fontTools.ttLib import TTFont
from helltaker_localization import core
from helltaker_localization.display_compiler import compile_carrier
from helltaker_localization.display_layout import LayoutBudget
from tools.build_shaped_dialogue_probe import SAMPLES
from tools.build_dialogue_scene_plan import build
from tools.build_scene_contract import trigger_entries


def create(locale,output,opening=False):
    output=Path(output).resolve()
    core.require(locale in SAMPLES,'Explicit supported shaped-carrier locale required')
    core.require(not output.exists() and core.PROJECT/'build' in output.parents,'Choose a new project build output')
    root=Path('/Users/antonkrutov/Library/Application Support/Steam/steamapps/common/Helltaker/helltaker_osx.app/Contents/Resources/Data')
    blob=(root/'sharedassets0.assets').read_bytes()
    manifest=core.read_json(core.PROJECT/'evidence/unity-discovery-v2/source-files.json')
    core.require(core.sha(blob)==manifest['sharedassets0.assets']['sha256'],'Original font asset changed')
    asset=next(o.assets_file for o in UnityPy.load(blob).objects)
    tree=asset.objects[358].read_typetree();target=bytes(tree['m_FontData'])
    donor=bytes(asset.objects[359].read_typetree()['m_FontData'])
    if locale in ('he','hi','th'):
        vendor=core.PROJECT/'resources/fonts/vendor/noto-complex'
        name='NotoSans'+{'he':'Hebrew','hi':'Devanagari','th':'Thai'}[locale]+'Latin-Regular.ttf'
        donor=(vendor/name).read_bytes()
        core.require(core.sha(donor)==core.read_json(vendor/'provenance.json')['outputs'][name]['sha256'],'Pinned donor changed')
    source=core.validate_source(core.read_json(core.SOURCE));sid='local/m1.json:L0009'
    original=base64.b64decode(source['files']['local/m1.json']['rawBase64'])
    text=' '.join([SAMPLES[locale][0]]*3+[SAMPLES[locale][1]])
    block={'nodeId':'level0:414:dialogueArray[2]','indices':[8],
           'expectedSourceRows':[source['records'][sid]['text']], 'records':[{'id':sid,'text':text}]}
    budgets={block['nodeId']:[LayoutBudget(960,120,60,size) for size in (36,34,32,30,28,26,24)]}
    carrier,font,plan=compile_carrier(original,core.sha(original),[block],target,donor,locale,budgets)
    core.require(len(plan['remaps'][0]['lines'])==2,'Diagnostic must exercise one logical record split over two rows')
    if opening:
        # Diagnostic entry alias: show the same compiled logical record in the
        # actual trigger entry, whose original source slots remain in the table.
        # This bypasses menu navigation, not the native two-slot renderer.
        objects=core.read_json(core.PROJECT/'evidence/scene-fields-v2/objects.json')
        fields=next(row['fields'] for row in objects if row['id']=='level0:414')
        entries=trigger_entries(fields['chapterNumber'])
        core.require(len(entries)==1,'Direct entry requires a single deterministic trigger route')
        entry=entries[0]
        node=f'level0:414:dialogueArray[{entry}]'
        plan['remaps'][0]['nodeId']=node
        plan['remaps'][0]['expectedIndices']=fields['dialogueArray'][entry]['talkText']
        plan['diagnosticEntryAlias']={'from':'level0:414:dialogueArray[2]',
            'to':node,'chapterNumber':fields['chapterNumber'],
            'reason':'Isolate native shaped rendering and one-step continuation from menu automation'}
    metrics=plan['fontMetrics'];scale=tree['m_FontSize']/TTFont(BytesIO(font))['head'].unitsPerEm
    family='VN Compiled '+locale
    tree.update(m_FontData=list(font),m_Name=family,m_FontNames=[family],m_Ascent=metrics['ascent']*scale,
                m_Descent=metrics['descent']*scale,m_LineSpacing=(metrics['ascent']-metrics['descent']+metrics['lineGap'])*scale)
    asset.objects[358].save_typetree(tree);native=asset.save()
    plan.update(sourceFingerprint=source['fingerprint'],sourceId=sid,compiledFontAssetSha256=core.sha(native),
                scope='Synthetic single logical story record split into two native slots; source text and all original table rows retained.',
                recipeHashes={str(p.relative_to(core.PROJECT)):core.sha(p.read_bytes()) for p in
                    [Path(__file__).resolve(),core.PROJECT/'helltaker_localization/display_compiler.py',core.PROJECT/'helltaker_localization/dialogue_rows.py',core.PROJECT/'tools/build_scene_contract.py']})
    directory=output/'plan';directory.mkdir(parents=True)
    (directory/'compiled-table.bin').write_bytes(carrier);(directory/'font-asset.bin').write_bytes(native)
    (directory/'font.ttf').write_bytes(font);(directory/'review.json').write_bytes(core.json_bytes(plan))
    return build(directory,output/'candidate')

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--locale',required=True,choices=SAMPLES);ap.add_argument('--output',type=Path,required=True);ap.add_argument('--opening',action='store_true')
    a=ap.parse_args();print(create(a.locale,a.output,a.opening))
