#!/usr/bin/env python3
"""Compose a Russian draft/probe bundle without installing it or editing wording.

Native layers are compared against one original, then merged by object identity.
The result is not a release: native UI wording and runtime/editorial gates remain
explicit. A synthetic initial-text input can only produce a probe bundle.
"""
import argparse
import os
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import UnityPy
from helltaker_localization import core
from tools.inventory_unity_assets import ui_text
from tools.verify_unity_roundtrip import metadata
from tools.classify_initial_text import validate_preserved
from tools.build_secret_path_patch import patch as secret_patch

DATA = 'helltaker_osx.app/Contents/Resources/Data/'
require = core.require


def asset(raw):
    env = UnityPy.load(raw)
    assets = {id(o.assets_file): o.assets_file for o in env.objects}
    require(len(assets) == 1, 'Expected one serialized native file')
    return next(iter(assets.values()))


def differences(before, after):
    require(metadata(before) == metadata(after), 'Native metadata changed')
    require(set(before.objects) == set(after.objects), 'Native object set changed')
    changed = set()
    for pid, old in before.objects.items():
        new = after.objects[pid]
        require((old.class_id,old.type_id) == (new.class_id,new.type_id), 'Native object identity changed')
        if old.get_raw_data() != new.get_raw_data():
            require(old.type.name != 'Texture2D', 'Texture mutation is forbidden')
            changed.add(pid)
    return changed


def merge_asset(original, layers):
    before = asset(original)
    original_objects = {pid:o.get_raw_data() for pid,o in before.objects.items()}
    selected, owners = {}, {}
    for label, payload, allowed in layers:
        candidate = asset(payload)
        changed = differences(before,candidate)
        require(changed == set(allowed), 'Layer changed unexpected objects: ' + label)
        for pid in changed:
            require(pid not in selected, 'Conflicting native layers for object ' + str(pid))
            selected[pid] = candidate.objects[pid].get_raw_data()
            owners[str(pid)] = label
    for pid, raw in selected.items():
        before.objects[pid].set_raw_data(raw)
    payload = before.save()
    reopened = asset(payload)
    require(metadata(reopened) == metadata(before), 'Merged metadata changed')
    require(set(reopened.objects) == set(original_objects), 'Merged object set changed')
    for pid,obj in reopened.objects.items():
        require(obj.get_raw_data() == selected.get(pid,original_objects[pid]), 'Merged object payload mismatch')
    return payload, dict(changedObjects=sorted(selected), objectLayers=owners,
                         verifiedObjects=len(reopened.objects), allOtherObjectsByteExact=True)


def initial_changes(target):
    if target is None:
        return {}
    manifest = core.read_json(core.PROJECT / 'resources/initial-text-classification.json')
    require(target['locale'] == 'ru' and target['kind'] in ('probe','draft'), 'Unsupported initial-text input')
    require(target['sourceManifestSha256'] == core.sha((core.PROJECT / 'resources/initial-text-classification.json').read_bytes()),
            'Stale initial-text manifest')
    validate_preserved(manifest,target['values'])
    changes = {}
    for row in manifest['records']:
        value = target['values'][row['id']]
        if value != row['source']:
            name,pid,field = row['id'].split(':')
            require(field == 'm_Text' and row['role']=='localize-display', 'Initial-text scope changed')
            changes.setdefault(name,{})[int(pid)] = (row,value)
    return changes


def verify_bundle(bundle, game):
    bundle, game = Path(bundle), Path(game)
    require(not bundle.is_symlink(), 'Bundle directory must not be a symlink')
    info = core.read_json(core.checked_path(bundle,'bundle.json'))
    require(info.get('schemaVersion')==1 and info.get('format')=='helltaker-composed-draft', 'Wrong bundle format')
    require(info.get('locale')=='ru' and info.get('kind') in ('draft','probe') and info.get('releaseReady') is False,
            'Unsupported/release bundle')
    require(info['fingerprint']==core.fingerprint({k:v for k,v in info.items() if k!='fingerprint'}), 'Bundle fingerprint mismatch')
    native = core.read_json(core.PROJECT / 'evidence/unity-discovery-v2/source-files.json')
    ledger = core.read_json(core.PROJECT / 'resources/original-findings-review.json')
    require(info['findingReviewSha256']==core.sha((core.PROJECT / 'resources/original-findings-review.json').read_bytes()),
            'Stale original-finding review')
    repair_map = {r['asset']:r for r in ledger['nativeRepairExceptions']}
    target = info['initialTarget']
    ui = initial_changes(target)
    if target and target['kind']=='probe':
        require(info['kind']=='probe', 'Synthetic initial text cannot be a draft bundle')
    expected_native = {'sharedassets0.assets','level21','Managed/Assembly-CSharp.dll'} | set(ui)
    source = core.validate_source(core.read_json(core.SOURCE))
    expected = set(source['files']) | {DATA+n for n in expected_native}
    require(set(info['files'])==expected, 'Bundle payload scope mismatch')
    actual = {p.relative_to(bundle/'files').as_posix() for p in (bundle/'files').rglob('*') if p.is_file()}
    require(actual==expected, 'Bundle payload has missing/extra files')
    payload = {}
    for name,row in info['files'].items():
        raw = core.checked_path(bundle,'files/'+name).read_bytes()
        require(core.sha(raw)==row['sha256'], 'Bundle payload hash mismatch: '+name)
        payload[name] = raw
    external = {name:payload[name] for name in source['files']}
    core.verify_pack_payload(info['externalPack'],external)
    require(info['externalPack']['locale']=='ru' and info['externalPack']['kind']=='draft', 'Expected existing Russian draft tables')
    for name,row in source['files'].items():
        require(core.sha((game/name).read_bytes())==row['sha256'], 'Original table changed: '+name)
        require(info['files'][name]['sourceSha256']==row['sha256'], 'Table source binding mismatch')
    for name,row in native.items():
        require(core.sha((game/DATA/name).read_bytes())==row['sha256'], 'Original native source changed: '+name)
    font = info['reports']['font']
    require(font['asset']=='sharedassets0.assets' and font['changedObjects']==[358,359], 'Unexpected font scope')
    require(font['corpusSha256']==core.sha((core.PROJECT/'translations/ru/translation.json').read_bytes()) and
            font['glossarySha256']==core.sha((core.PROJECT/'data/games/helltaker/locales/ru.json').read_bytes()), 'Font corpus changed')
    require(core.sha(payload[DATA+'sharedassets0.assets'])==font['patchSha256'], 'Font candidate changed during composition')
    corpus = core.read_json(core.PROJECT/'translations/ru/translation.json')
    for name,raw in external.items():
        for number,(value,ending) in enumerate(core.split_table(raw),1):
            key=f'{name}:L{number:04d}'
            if key in corpus['translations']:
                require(value==corpus['translations'][key]['text'], 'Bundle differs from current authored Russian draft: '+key)
    native_reports = {}
    for name in sorted(expected_native):
        old = (game/DATA/name).read_bytes()
        new = payload[DATA+name]
        require(info['files'][DATA+name]['sourceSha256']==native[name]['sha256'], 'Native source binding mismatch')
        if name=='Managed/Assembly-CSharp.dll':
            require(new==secret_patch(old)[0] and core.sha(new)==repair_map[name]['candidateSha256'], 'Secret path repair mismatch')
            native_reports[name] = dict(changedBytes=2)
            continue
        before,after = asset(old),asset(new)
        changed = differences(before,after)
        allowed = set(ui.get(name,{}))
        if name=='level21': allowed.add(62)
        if name=='sharedassets0.assets': allowed.update([358,359])
        require(changed==allowed, 'Composed native change scope mismatch: '+name)
        for pid,(row,value) in ui.get(name,{}).items():
            a,b = before.objects[pid].get_raw_data(),after.objects[pid].get_raw_data()
            require(core.sha(a)==row['rawSha256'], 'Initial-text object source mismatch')
            require(ui_text(a)['text']==row['source'] and ui_text(b)['text']==value, 'Initial-text target mismatch')
            require(ui_text(a)['protectedPrefixSha256']==ui_text(b)['protectedPrefixSha256'], 'Initial-text prefix changed')
        if name=='level21':
            expected_tree=before.objects[62].read_typetree()
            require(expected_tree['m_IsActive']==1, 'Unexpected original hint state')
            expected_tree['m_IsActive']=0
            require(after.objects[62].read_typetree()==expected_tree, 'Hint repair changed another field')
            require(native[name]['sha256']==repair_map[name]['sourceSha256'], 'Hint repair source changed')
        if name=='sharedassets0.assets':
            for f in font['fonts']:
                a,b=before.objects[f['pathId']].read_typetree(),after.objects[f['pathId']].read_typetree()
                require(core.sha(bytes(a['m_FontData']))==f['sourceSha256'] and core.sha(bytes(b['m_FontData']))==f['fontSha256'],
                        'Embedded font identity mismatch')
                require({k for k in a.keys()|b.keys() if a.get(k)!=b.get(k)} <= {'m_FontData','m_FontNames','m_Name'},
                        'Unrelated font property changed')
        native_reports[name] = dict(changedObjects=sorted(changed),verifiedObjects=len(before.objects),allOtherObjectsByteExact=True)
    notice = core.checked_path(bundle,'licenses/NotoSerif-OFL.txt')
    require(core.sha(notice.read_bytes())==info['licenseSha256'], 'Font license changed')
    return dict(status='composed payload verified; not release acceptance', kind=info['kind'],
                files=len(payload), native=native_reports, sourceWrites=False, textureChanges=False,
                initialFieldsIncluded=sum(len(x) for x in ui.values()), fingerprint=info['fingerprint'])


def build(game, pack, font_dir, phase1_dir, secret_dir, output, initial_dir=None, initial_target=None,
          allow_probe=False, fail_after_writes=None):
    game,output = Path(game).resolve(),Path(output).resolve()
    require(not output.exists() and core.PROJECT/'build' in output.parents and game not in output.parents,
            'Choose a new bundle output under project build/, outside game data')
    pack=Path(pack); external=core.verify_pack(pack)
    require(external['locale']=='ru' and external['kind']=='draft', 'Expected existing Russian draft pack')
    reports = {key:core.read_json(Path(path)/file) for key,path,file in
               [('font',font_dir,'patch.json'),('phase1',phase1_dir,'report.json'),('secret',secret_dir,'report.json')]}
    target = core.read_json(initial_target) if initial_target else None
    require(bool(initial_dir)==bool(initial_target), 'Initial patch and target must be supplied together')
    require(not target or target['kind']!='probe' or allow_probe, 'Synthetic initial text requires --allow-probe')
    ui = initial_changes(target)
    files=core.read_json(core.PROJECT/'evidence/unity-discovery-v2/source-files.json')
    ledger=core.read_json(core.PROJECT/'resources/original-findings-review.json')
    repairs={r['asset']:r for r in ledger['nativeRepairExceptions']}
    groups={}
    def add(name,label,path,expected,allowed):
        raw=Path(path).read_bytes()
        require(core.sha(raw)==expected, 'Layer payload fingerprint mismatch: '+label)
        groups.setdefault(name,[]).append((label,raw,set(allowed)))
    font=reports['font']
    require(font['asset']=='sharedassets0.assets' and font['sourceSha256']==files['sharedassets0.assets']['sha256'], 'Font source mismatch')
    add('sharedassets0.assets','fonts',Path(font_dir)/'sharedassets0.assets',font['patchSha256'],[358,359])
    require(reports['phase1']['outputSha256']==repairs['level21']['candidateSha256'], 'Unreviewed phase-one repair')
    add('level21','original-hint-repair',Path(phase1_dir)/'level21',repairs['level21']['candidateSha256'],[62])
    if initial_dir:
        reports['initial']=core.read_json(Path(initial_dir)/'report.json')
        require(reports['initial']['targetSha256']==core.sha(Path(initial_target).read_bytes()), 'Initial target/report mismatch')
        for row in reports['initial']['files']:
            name=row['asset']
            require(row['sourceSha256']==files[name]['sha256'], 'Initial scene source mismatch')
            require(set(row['changedObjectIds'])==set(ui.get(name,{})), 'Initial report object scope mismatch')
            if name in ui:
                add(name,'initial-ui',Path(initial_dir)/name,row['outputSha256'],ui[name])
        require(set(ui) <= {row['asset'] for row in reports['initial']['files']}, 'Missing initial patch scene')
    payload={name:(pack/'files'/name).read_bytes() for name in external['files']}
    composition={}
    for name,layers in sorted(groups.items()):
        original=(game/DATA/name).read_bytes()
        require(core.sha(original)==files[name]['sha256'], 'Original native source changed: '+name)
        payload[DATA+name],composition[name]=merge_asset(original,layers)
    assembly=Path(secret_dir)/'Assembly-CSharp.dll'
    require(core.sha(assembly.read_bytes())==repairs['Managed/Assembly-CSharp.dll']['candidateSha256'], 'Unreviewed secret repair')
    payload[DATA+'Managed/Assembly-CSharp.dll']=assembly.read_bytes()
    kind='probe' if target and target['kind']=='probe' else 'draft'
    notice=core.PROJECT/'resources/fonts/vendor/noto-serif/OFL.txt'
    info=dict(schemaVersion=1,format='helltaker-composed-draft',locale='ru',kind=kind,releaseReady=False,
              externalPack=external,initialTarget=target,reports=reports,composition=composition,
              findingReviewSha256=core.sha((core.PROJECT/'resources/original-findings-review.json').read_bytes()),
              licenseSha256=core.sha(notice.read_bytes()),recipeSha256=core.sha(Path(__file__).read_bytes()),
              files={name:dict(sha256=core.sha(raw),sourceSha256=(files[name[len(DATA):]]['sha256'] if name.startswith(DATA)
                                                             else external['files'][name]['sourceSha256'])) for name,raw in sorted(payload.items())},
              limits=['Existing Russian draft, not editorial release acceptance.',
                      'Initial display fields are a probe or remain original; no new translation authored here.',
                      'Combined bundle runtime validation remains required.',
                      'No installer is invoked; the original game is never modified.'])
    info['fingerprint']=core.fingerprint(info)
    output.parent.mkdir(parents=True,exist_ok=True)
    staging=Path(tempfile.mkdtemp(prefix='.helltaker-composed-',dir=output.parent))
    try:
        for i,(name,raw) in enumerate(sorted(payload.items()),1):
            core.atomic_write(staging/'files'/name,raw)
            if fail_after_writes==i:raise RuntimeError('Injected composed-build write failure')
        core.atomic_write(staging/'licenses/NotoSerif-OFL.txt',notice.read_bytes())
        core.atomic_write(staging/'bundle.json',core.json_bytes(info))
        verification=verify_bundle(staging,game)
        core.atomic_write(staging/'verification.json',core.json_bytes(verification))
        require(not output.exists(), 'Bundle destination appeared during build')
        os.rename(staging,output)
    finally:
        if staging.exists():shutil.rmtree(staging)
    return verification


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game-root',type=Path,required=True)
    parser.add_argument('--verify',type=Path)
    parser.add_argument('--pack',type=Path)
    parser.add_argument('--font-patch',type=Path)
    parser.add_argument('--phase1-repair',type=Path)
    parser.add_argument('--secret-path-repair',type=Path)
    parser.add_argument('--initial-patch',type=Path)
    parser.add_argument('--initial-target',type=Path)
    parser.add_argument('--allow-probe',action='store_true')
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    if args.verify:
        result=verify_bundle(args.verify,args.game_root)
    else:
        require(all([args.pack,args.font_patch,args.phase1_repair,args.secret_path_repair,args.output]), 'Missing composition inputs')
        result=build(args.game_root,args.pack,args.font_patch,args.phase1_repair,args.secret_path_repair,args.output,
                     args.initial_patch,args.initial_target,args.allow_probe)
    print(core.json_bytes(result).decode())
