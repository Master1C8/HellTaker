#!/usr/bin/env python3
"""Verify the delivered Windows app and archives statically; never execute the game."""
import hashlib
import json
from pathlib import Path, PurePosixPath
import stat
import struct
import zipfile

ROOT=Path(__file__).resolve().parents[3]
APP=ROOT/'installer/Windows'
release=ROOT/'dist/helltaker-localization-installer-0.1.0-windows'
archive=release/'Helltaker-Languages-0.1.0-Windows.zip'
stage=release/'Helltaker Languages'
sha=lambda b:hashlib.sha256(b).hexdigest()
config=json.loads((APP/'Resources/PackageConfig.json').read_text())
assert archive.stat().st_size<=100_000_000
expected={'Helltaker Languages/'+str(p.relative_to(stage)):p for p in stage.rglob('*') if p.is_file()}
with zipfile.ZipFile(archive) as z:
    names=z.namelist()
    assert len(names)==len(set(n.casefold() for n in names))
    assert set(names)==set(expected)
    for item in z.infolist():
        path=PurePosixPath(item.filename)
        assert not path.is_absolute() and '..' not in path.parts and '\\' not in item.filename
        assert stat.S_IFMT(item.external_attr>>16)==stat.S_IFREG
        assert z.read(item.filename)==expected[item.filename].read_bytes()
    assert z.testzip() is None
exe=(stage/'Helltaker Languages.exe').read_bytes()
assert exe[:2]==b'MZ'
offset=struct.unpack_from('<I',exe,0x3c)[0]
assert exe[offset:offset+4]==b'PE\0\0'
assert struct.unpack_from('<H',exe,offset+4)[0]==0x8664
assert struct.unpack_from('<H',exe,offset+24)[0]==0x20b
assert struct.unpack_from('<H',exe,offset+24+68)[0]==2 # Windows GUI subsystem
for source,name in [(APP/'InstallerCore.psm1','InstallerCore.psm1'),(APP/'install.ps1','install.ps1'),
                    (APP/'Resources/PackageConfig.json','PackageConfig.json')]:
    assert source.read_bytes()==(stage/'Resources'/name).read_bytes()
assert len(config['languages'])==30 and len(config['originals'])==79
for row in config['languages']:
    path=stage/'Resources/Packs'/row['archive']
    assert sha(path.read_bytes())==row['sha256']
    assert path.read_bytes()==(APP/'Resources/Packs'/row['archive']).read_bytes()
    with zipfile.ZipFile(path) as z:
        manifest=json.loads(z.read('manifest.json'))
        assert manifest['locale']==row['code'] and manifest['platform']=='windows'
        assert {n[8:]:r['sha256'] for n,r in manifest['files'].items() if n.startswith('payload/')}==row['files']
        for n,r in manifest['files'].items(): assert sha(z.read(n))==r['sha256']
        assert z.testzip() is None
record=dict(format='helltaker-windows-static-delivery-verification-v1',archive=archive.name,
            bytes=archive.stat().st_size,sha256=sha(archive.read_bytes()),exeSha256=sha(exe),architecture='x86_64',
            subsystem='Windows GUI',localeCount=30,payloadFilesPerLocale=79,
            appAndZipParity='passed',archiveAndPayloadHashes='passed',
            sourceBindings={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in [APP/'HelltakerInstaller.c',APP/'Locales.generated.h',APP/'InstallerCore.psm1',APP/'install.ps1',APP/'Scripts/build-app.sh']},
            authenticode='not-signed',gameLaunched=False,installedGameWrites=False,finalRuntimeAcceptance='pending',releaseReady=False)
(release/'verification.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps(record,indent=2))
