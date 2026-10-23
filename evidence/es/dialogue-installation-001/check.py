"""Verify a rebuild, then exercise preview writes and handled rollback without launch."""
from pathlib import Path
from helltaker_localization import core
from tools.dialogue_corpus_runtime import prepare

out=Path(__file__).resolve().parent
candidate=core.PROJECT/'build/es-dialogue-native-001'
swap,verification=prepare(candidate,core.PROJECT/'build/ru-runtime',out/'backup')
cases=[]
for limit in (1,28,75,None):
    injected=False
    try:
        swap.apply(fail_after=limit)
    except RuntimeError as error:
        if str(error)!='Injected bundle failure between writes': raise
        injected=True
    finally:
        restored=swap.restore()
        core.require(restored,'Restoration incomplete; inspect backup and preview')
    core.require(injected==(limit is not None),'Wrong failure-injection boundary')
    core.require(all(target.read_bytes()==before for _,target,before,_ in swap.rows),'Restoration readback differs')
    cases.append({'failAfterWrite':limit,'injected':injected,'allFilesRestored':True,'gameLaunched':False})
report={'verification':verification,'cases':cases,'receipt':swap.receipt,
        'recipeSha256':core.sha(Path(__file__).read_bytes()),
        'limits':['Handled rollback only; no crash-atomic or native runtime acceptance.']}
core.atomic_write(out/'report.json',core.json_bytes(report))
print('Verified reproducible candidate and four installation/restoration cases.',flush=True)
