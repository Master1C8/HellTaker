"""Plan supported Latin dialogue against original font 358, without changing game resources."""
import argparse
from io import BytesIO
from pathlib import Path
import UnityPy
from fontTools.ttLib import TTFont
from helltaker_localization import core
from helltaker_localization.display_layout import LayoutBudget, LayoutOverflow, fit_block, measure
from helltaker_localization.display_shaping import shape_runs
from tools.build_dialogue_scope import load_scope, scope_translation

SUPPORTED_LOCALES = ('fr', 'es', 'es-419', 'de', 'it', 'pt-BR', 'nl', 'pl', 'cs', 'ro', 'hu', 'tr')

ROOT = Path('/Users/antonkrutov/Library/Application Support/Steam/steamapps/common/Helltaker/helltaker_osx.app/Contents/Resources/Data')


def plan(corpus_path):
    source, scope = load_scope()
    corpus = core.read_json(corpus_path)
    locale = corpus['locale']
    core.require(locale in SUPPORTED_LOCALES, 'Explicit supported original-font locale required')
    core.require(corpus == scope_translation(source,scope,corpus), 'Expected complete scoped corpus')
    manifest_path = core.PROJECT/'evidence/unity-discovery-v2/source-files.json'
    blob = (ROOT/'sharedassets0.assets').read_bytes()
    core.require(core.sha(blob)==core.read_json(manifest_path)['sharedassets0.assets']['sha256'], 'Original font asset changed')
    native = next(o.assets_file for o in UnityPy.load(blob).objects)
    font_bytes = bytes(native.objects[358].read_typetree()['m_FontData'])
    font = TTFont(BytesIO(font_bytes)); cmap = font.getBestCmap()
    for key in scope['included']:
        core.require(set(map(ord,corpus['translations'][key]['text'])) <= set(cmap), 'Missing original-font glyph: '+key)
    bindings_path = core.PROJECT/'evidence/display-consumer-bindings-04.json'
    inventory_path = core.PROJECT/'evidence/native-layout-inventory-01.json'
    bindings = core.read_json(bindings_path)
    inventory = {r['id']:r for r in core.read_json(inventory_path)['rows']}
    layouts, failures, preserved, controls = {}, {}, {}, []
    missing = {r['origin'] for r in bindings['originalMissingSourceReferences']}
    for block in bindings['dialogueBlocks']:
        ids = block['sourceIdsInOrder']; node = block['id']
        if not ids:
            controls.append(node); continue
        if None in ids:
            core.require(node in missing and all(k is None for k in ids),'Changed missing-source node')
            preserved[node]='Original missing-source reference'; continue
        core.require(set(ids)<=set(scope['included'])|set(scope['protectedRows']),'Excluded dialogue source')
        if not set(ids)&set(scope['included']):
            preserved[node]='Protected-only original node'; continue
        row = inventory[block['renderer']]
        core.require(row['font']=='sharedassets0.assets:358' and row['fontData']['fontSize']==36
                     and row['serializedLocalSize']=={'x':960.0,'y':120.0}, 'Changed body contract')
        records = [{'id':k,'text':corpus['translations'][k]['text'] if k in scope['included'] else source['records'][k]['text']} for k in ids]
        try:
            result=fit_block(records,font_bytes,locale,[LayoutBudget(960,120,60,n) for n in (36,34,32,30,28)],max_lines=2)
            result.update(renderer=block['renderer'],bodyStyleOverride=block['bodyStyleOverride'])
            layouts[node]=result
        except LayoutOverflow as error:
            failures[node]={'sourceIds':ids,'reason':str(error)}
    others=[]
    for key, row in scope['included'].items():
        for consumer in row['runtimeBindings']:
            if consumer['role']=='dialogue-body':continue
            native=inventory[consumer['renderer']]
            metrics=measure(shape_runs(corpus['translations'][key]['text'],font_bytes,locale),font_bytes,native['fontData']['fontSize'])
            others.append({'sourceId':key,**consumer,'metrics':metrics,'status':'measurement only; visible budget and native bold acceptance pending'})
    return {'locale':locale,'status':'static full-corpus plan; no native acceptance','sourceFingerprint':source['fingerprint'],
            'inputs':{str(p.relative_to(core.PROJECT)):core.sha(p.read_bytes()) for p in
                      [corpus_path,manifest_path,bindings_path,inventory_path,core.SOURCE,core.PROJECT/'resources/dialogue-scope.json',Path(__file__).resolve(),
                       core.PROJECT/'helltaker_localization/display_shaping.py',core.PROJECT/'helltaker_localization/display_layout.py']},
            'originalFontAssetSha256':core.sha(blob),'fontSha256':core.sha(font_bytes),'fontObject':358,
            'counts':{'records':len(scope['included']),'bodyBlocks':len(layouts)+len(failures),'planned':len(layouts),'overflow':len(failures),'otherConsumers':len(others)},
            'layouts':layouts,'overflow':failures,'preservedNodes':preserved,'controlOnlyNodes':controls,'otherConsumers':others,
            'limits':['Native body size floor 28; no wording discarded or merged across original record boundaries.',
                      'Headers and choices use overflowing rectangles; measurements do not establish visible fit.',
                      'Original font retained; native kerning, bold, line height and progression remain unverified.']}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--corpus',required=True,type=Path)
    parser.add_argument('--output',required=True,type=Path)
    args=parser.parse_args()
    core.require(not args.output.exists(),'Choose a new plan output')
    report=plan(args.corpus.resolve());core.atomic_write(args.output,core.json_bytes(report));print(report['counts'])
