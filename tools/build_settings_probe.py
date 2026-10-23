"""Compose verified body diagnostics with shaped values for actual font-359 settings."""
import argparse
from io import BytesIO
from pathlib import Path
import UnityPy
from fontTools.ttLib import TTFont
from helltaker_localization import core
from helltaker_localization.display_layout import LayoutBudget, layout_block
from helltaker_localization.display_baking import ClusterPool, bake_clusters, raster_width_bound
from tools.build_shaped_dialogue_probe import outlines

SAMPLES={'ar':'عَرَبِيّ A1','fa':'می\u200cبینم A1','he':'שָׁלוֹם A1','hi':'क्षि श्री A1','th':'น้ำ กิ่ A1'}
VERSIONS={'ar':'03','fa':'02','he':'02','hi':'02','th':'02'}

def build(locale,output):
    core.require(locale in SAMPLES,'Explicit supported settings locale required')
    output=Path(output);core.require(not output.exists(),'Output exists')
    base=core.PROJECT/f'build/fitted-long-{locale}-{VERSIONS[locale]}'
    patch=core.read_json(base/'patch.json');raw=(base/'sharedassets0.assets').read_bytes()
    core.require(core.sha(raw)==patch['patchSha256'],'Body candidate changed')
    asset=next(o.assets_file for o in UnityPy.load(raw).objects)
    before={pid:o.get_raw_data() for pid,o in asset.objects.items()}
    tree=asset.objects[359].read_typetree();target_bytes=bytes(tree['m_FontData']);donor_bytes=target_bytes
    if locale in ('he','hi','th'):
        vendor=core.PROJECT/'resources/fonts/vendor/noto-complex'
        name='NotoSans'+{'he':'Hebrew','hi':'Devanagari','th':'Thai'}[locale]+'Latin-Regular.ttf'
        donor_bytes=(vendor/name).read_bytes()
        core.require(core.sha(donor_bytes)==core.read_json(vendor/'provenance.json')['outputs'][name]['sha256'],'Donor changed')
    target=TTFont(BytesIO(target_bytes));donor=TTFont(BytesIO(donor_bytes))
    old_outlines=outlines(target);old_metrics=dict(target['hmtx'].metrics);old_cmap=dict(target.getBestCmap())
    # Bind the actual settings fields, not a body/header surrogate.
    inventory=core.read_json(core.PROJECT/'evidence/native-layout-inventory-01.json')
    fields=[r for r in inventory['rows'] if r['id'] in ('level0:481','level0:482')]
    core.require(len(fields)==2 and all(r['font']=='sharedassets0.assets:359' and r['fontData']['fontSize']==30 and r['serializedLocalSize']=={'x':160.0,'y':30.0} for r in fields),'Settings consumer contract changed')
    layout=layout_block([{'id':'settings-value','text':SAMPLES[locale]}],donor_bytes,locale,LayoutBudget(160,1000,1000,30))
    core.require(len(layout['lines'])==1,'Settings sample must fit one line')
    parts=bake_clusters(target,donor,layout['lines'][0],0xE100,30,pool=ClusterPool(target))
    width=raster_width_bound(parts,target['head'].unitsPerEm,30)
    core.require(width<=160,'Settings raster width overflow')
    for part in parts:
        low,high=part['bounds'][1],part['bounds'][3]
        target['hhea'].ascent=max(target['hhea'].ascent,high);target['hhea'].descent=min(target['hhea'].descent,low)
        target['OS/2'].sTypoAscender=max(target['OS/2'].sTypoAscender,high);target['OS/2'].sTypoDescender=min(target['OS/2'].sTypoDescender,low)
        target['OS/2'].usWinAscent=max(target['OS/2'].usWinAscent,high);target['OS/2'].usWinDescent=max(target['OS/2'].usWinDescent,-low)
    family='VN Settings '+locale
    for record in target['name'].names:
        if record.nameID in (1,4,6,16):record.string=(family.replace(' ','') if record.nameID==6 else family).encode(record.getEncoding())
    if 'DSIG' in target:del target['DSIG']
    target['maxp'].recalc(target);target['hhea'].recalc(target);target.recalcTimestamp=False;target.recalcBBoxes=False
    buf=BytesIO();target.save(buf);payload=buf.getvalue();reread=TTFont(BytesIO(payload));new_outlines=outlines(reread)
    core.require(all(new_outlines[k]==v for k,v in old_outlines.items()),'Original settings outlines changed')
    core.require(all(reread['hmtx'][k]==v for k,v in old_metrics.items()),'Original settings metrics changed')
    core.require(all(reread.getBestCmap()[k]==v for k,v in old_cmap.items()),'Original settings cmap changed')
    scale=tree['m_FontSize']/reread['head'].unitsPerEm
    tree.update(m_FontData=list(payload),m_Name=family,m_FontNames=[family],m_Ascent=reread['hhea'].ascent*scale,m_Descent=reread['hhea'].descent*scale,m_LineSpacing=(reread['hhea'].ascent-reread['hhea'].descent+reread['hhea'].lineGap)*scale)
    asset.objects[359].save_typetree(tree);rebuilt=asset.save();after=next(o.assets_file for o in UnityPy.load(rebuilt).objects)
    core.require(set(after.objects)==set(before),'Native inventory changed')
    core.require([pid for pid,o in after.objects.items() if o.get_raw_data()!=before[pid]]==[359],'Unexpected settings native mutation')
    source=core.validate_source(core.read_json(core.SOURCE));translations={}
    for span in patch['spans']:
        sid=span['sourceId'];translations[sid]={'sourceSha256':source['records'][sid]['sourceSha256'],'text':span['encoded']}
    encoded=''.join(chr(p['codepoint']) for p in parts)
    ids=[f'local/m.json:L{i:04}' for i in range(15,19)]
    for sid in ids:translations[sid]={'sourceSha256':source['records'][sid]['sourceSha256'],'text':encoded}
    output.mkdir(parents=True)
    core.build_pack(source,locale,output/'pack',{'locale':locale,'sourceFingerprint':source['fingerprint'],'translations':translations},'probe')
    core.verify_pack(output/'pack');(output/'sharedassets0.assets').write_bytes(rebuilt)
    patch.update(patchSha256=core.sha(rebuilt),settingsProbe={'logical':SAMPLES[locale],'encoded':encoded,'font':359,'fontSize':30,'widthBound':width,'sourceIds':ids,'fields':[r['id'] for r in fields],'changedFromBodyCandidate':[359],'bodyCandidateSha256':core.sha(raw),'recipeSha256':core.sha(Path(__file__).read_bytes()),'status':'static-only; actual settings rendering pending'},additionalTables=['local/m.json'])
    (output/'patch.json').write_bytes(core.json_bytes(patch))
    return patch['settingsProbe']

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--locale',required=True,choices=SAMPLES);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();print(build(a.locale,a.output))
