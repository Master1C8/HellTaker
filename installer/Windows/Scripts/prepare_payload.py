#!/usr/bin/env python3
"""Transfer reviewed object deltas onto verified Windows originals, outside the game."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import stat
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

MAC_DATA = 'helltaker_osx.app/Contents/Resources/Data/'
WIN_DATA = 'Helltaker_Data/'
APP = ROOT / 'installer/Windows'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def load(path):
    return json.loads(path.read_text())


def asset(raw):
    import UnityPy
    return next(o.assets_file for o in UnityPy.load(raw).objects)


def patch_objects(mac_original, mac_localized, windows_original):
    from tools.verify_unity_roundtrip import metadata
    before, localized, target = map(asset, (mac_original, mac_localized, windows_original))
    assert set(before.objects) == set(localized.objects) == set(target.objects), 'Platform object inventories differ'
    assert metadata(before) == metadata(localized), 'Mac delta changes metadata'
    original_meta = metadata(target)
    original_platform = target.target_platform
    original = {pid: (o.class_id, o.type_id, o.get_raw_data()) for pid, o in target.objects.items()}
    selected = {}
    for pid, obj in before.objects.items():
        updated = localized.objects[pid]
        assert (obj.class_id, obj.type_id) == (updated.class_id, updated.type_id) == original[pid][:2]
        if obj.get_raw_data() == updated.get_raw_data():
            continue
        assert obj.type.name != 'Texture2D', 'Texture mutation is forbidden'
        assert original[pid][2] == obj.get_raw_data(), f'Changed source object differs across platforms: {pid}'
        selected[pid] = updated.get_raw_data()
        target.objects[pid].set_raw_data(selected[pid])
    result = target.save()
    reopened = asset(result)
    assert metadata(reopened) == original_meta and reopened.target_platform == original_platform
    assert set(reopened.objects) == set(original)
    for pid, obj in reopened.objects.items():
        assert (obj.class_id, obj.type_id) == original[pid][:2]
        assert obj.get_raw_data() == selected.get(pid, original[pid][2]), f'Unexpected Windows object change: {pid}'
    return result, dict(changedObjects=sorted(selected), verifiedObjects=len(original),
                        originalWindowsPlatform=int(original_platform),
                        unselectedObjectsByteExact=True, texturesByteExact=True)


def zip_bytes(entries):
    output = io.BytesIO()
    with zipfile.ZipFile(output, 'w') as z:
        for name, data in sorted(entries.items()):
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = (stat.S_IFREG | 0o644) << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, data, compresslevel=9)
    return output.getvalue()


def verify_pack(path, row):
    assert sha(path.read_bytes()) == row['sha256']
    with zipfile.ZipFile(path) as z:
        names=z.namelist()
        assert len(names)==len(set(names))
        manifest=json.loads(z.read('manifest.json'))
        assert manifest['platform']=='windows' and manifest['locale']==row['code']
        assert set(names)==set(manifest['files'])|{'manifest.json'}
        for name, descriptor in manifest['files'].items():
            assert sha(z.read(name))==descriptor['sha256']
        assert row['files']=={name[len('payload/'):]: d['sha256'] for name,d in manifest['files'].items() if name.startswith('payload/')}
        assert z.testzip() is None


def build(source_root):
    import UnityPy
    source_root=source_root.resolve()
    snapshot=load(source_root/'source.json')
    mac_config=load(ROOT/'installer/Resources/PackageConfig.json')
    baseline=ROOT/'build/ru-installed-backup-001'
    assert len(mac_config['originals'])==79
    def winpath(name): return WIN_DATA+name[len(MAC_DATA):] if name.startswith(MAC_DATA) else name
    originals={}
    mac_originals={}
    for name, expected in mac_config['originals'].items():
        old=(baseline/name).read_bytes()
        assert sha(old)==expected, 'Retained Mac original changed: '+name
        mac_originals[name]=old
        destination=winpath(name)
        raw=(source_root/destination).read_bytes()
        assert sha(raw)==snapshot['files'][destination]['sha256'], 'Windows snapshot changed'
        if not name.startswith(MAC_DATA):
            assert raw==old, 'Non-asset source differs across platforms: '+name
        originals[destination]=sha(raw)
    identity={name:snapshot['files'][name]['sha256'] for name in
              ['Helltaker.exe',WIN_DATA+'globalgamemanagers',WIN_DATA+'globalgamemanagers.assets']}
    config=dict(schemaVersion=1,packageID=mac_config['packageID'],version='0.1.0',steamAppID='1289310',
                steamBuildID=snapshot['steamBuildId'],platform='windows',releaseReady=False,
                originals=originals,identity=identity,languages=[])
    rows=[]
    for pack in mac_config['languages']:
        path=ROOT/'installer/Resources/Packs'/pack['archive']
        assert sha(path.read_bytes())==pack['sha256']
        entries={}
        changes={}
        with zipfile.ZipFile(path) as z:
            for name in z.namelist():
                if name.startswith(('logical/','licenses/')):
                    entries[name]=z.read(name)
                elif name.startswith('metadata/'):
                    entries['metadata/macos-origin/'+name[len('metadata/'):]]=z.read(name)
            for source_name, expected in pack['files'].items():
                localized=z.read('payload/'+source_name)
                assert sha(localized)==expected
                destination=winpath(source_name)
                if source_name.endswith('Managed/Assembly-CSharp.dll'):
                    # The Mac candidate changes only two directory separators to repair
                    # its Unix secret-scene paths. Windows retains its own native assembly.
                    before=mac_originals[source_name]
                    assert len(before)==len(localized)
                    diff=[(a,b) for a,b in zip(before,localized) if a!=b]
                    assert diff==[(92,47),(92,47)], 'Unexpected managed localization delta'
                    localized=(source_root/destination).read_bytes()
                    assert localized.count('\\local\\9.json'.encode('utf-16-le'))==1
                elif source_name.startswith(MAC_DATA):
                    localized,changes[destination]=patch_objects(mac_originals[source_name],localized,(source_root/destination).read_bytes())
                entries['payload/'+destination]=localized
        candidate=dict(format='helltaker-windows-object-delta-v1',locale=pack['code'],platform='windows',
                       steamBuildId=snapshot['steamBuildId'],macArchiveSha256=pack['sha256'],
                       sourceSnapshotSha256=sha((source_root/'source.json').read_bytes()),
                       assets=changes,gameLaunched=False,gameWrites=False,texturesChanged=False,releaseReady=False)
        entries['metadata/windows-candidate.json']=(json.dumps(candidate,indent=2)+'\n').encode()
        entries['README.txt']=(f'Helltaker + Examtaker Windows draft, locale {pack["code"]}.\n'
                              'Reviewed logical text and fonts retained from the pinned Mac package.\n'
                              'Only source-matched changed Unity objects were transferred onto Windows assets; all other Windows objects and metadata retained.\n'
                              'Final in-game acceptance is pending. Original textures are unchanged.\n').encode()
        manifest=dict(format='helltaker-windows-draft-archive-v1',locale=pack['code'],platform='windows',
                      steamBuildId=snapshot['steamBuildId'],releaseReady=False,texturesChanged=False,
                      files={n:dict(sha256=sha(d),bytes=len(d)) for n,d in entries.items()})
        entries['manifest.json']=(json.dumps(manifest,indent=2)+'\n').encode()
        raw=zip_bytes(entries)
        target=APP/'Resources/Packs'/pack['archive']
        assert not target.exists(), 'Existing Windows pack must be reconciled: '+str(target)
        target.write_bytes(raw)
        row=dict(code=pack['code'],nativeName=pack['nativeName'],archive=pack['archive'],sha256=sha(raw),
                 files={n[len('payload/'):]:sha(d) for n,d in entries.items() if n.startswith('payload/')})
        config['languages'].append(row)
        verify_pack(target,row)
        rows.append(dict(locale=pack['code'],archiveSha256=sha(raw),macArchiveSha256=pack['sha256'],assets=changes))
        print(pack['code'],'Windows object delta and all 79 payload files verified',flush=True)
    (APP/'Resources/PackageConfig.json').write_text(json.dumps(config,ensure_ascii=False,indent=2)+'\n')
    (APP/'payload-verification.json').write_text(json.dumps(dict(
        format='helltaker-windows-payload-verification-v1',sourceSnapshotSha256=sha((source_root/'source.json').read_bytes()),
        builderSha256=sha(Path(__file__).read_bytes()),UnityPy=UnityPy.__version__,locales=rows,
        texturesChanged=False,gameLaunched=False,gameWrites=False,releaseReady=False),indent=2)+'\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-root',type=Path)
    parser.add_argument('--verify',action='store_true')
    args=parser.parse_args()
    if args.verify:
        config=load(APP/'Resources/PackageConfig.json')
        assert len(config['languages'])==30 and len(config['originals'])==79
        for row in config['languages']: verify_pack(APP/'Resources/Packs'/row['archive'],row)
        print('All 30 Windows archives verified')
    else:
        assert args.source_root
        build(args.source_root)
