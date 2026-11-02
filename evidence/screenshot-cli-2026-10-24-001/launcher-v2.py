"""Owner-authorized fresh per-locale CLI chats; serialized native preview leases.

Operational run snapshot, not an installed project helper. Never edit after dispatch.
"""
import fcntl
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone

RUN = Path(__file__).resolve().parent
ROOT = RUN.parent.parent

def now():
    return datetime.now(timezone.utc).isoformat()

def read(path):
    return json.loads(path.read_text())

def write(path, value):
    temporary = path.with_name(path.name + '.' + str(os.getpid()) + '.tmp')
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')
    os.replace(temporary, path)

def check_pins():
    for name, digest in read(RUN / 'pins.json').items():
        if hashlib.sha256((ROOT/name).read_bytes()).hexdigest() != digest:
            raise RuntimeError('Pinned helper changed: ' + name)

def stop(reason):
    try:
        with (RUN/'STOP-v2').open('x') as file:
            file.write(reason + '\n')
    except FileExistsError:
        pass

def lease(locale):
    job = RUN/locale
    receipt = job/('lease-attempt-002.json' if (job/'lease.json').exists() else 'lease.json')
    if receipt.exists():
        raise RuntimeError('Existing lease must be reconciled, not resubmitted')
    state = dict(status='waiting', locale=locale, wrapperPid=os.getpid(), createdAt=now())
    write(receipt, state)
    with (RUN/'native.lock').open('a+') as lock:
        deadline = time.monotonic()+10800
        while True:
            if (RUN/'STOP-v2').exists():
                state.update(status='cancelled-before-launch', reason=(RUN/'STOP-v2').read_text(), endedAt=now())
                write(receipt,state)
                return 1
            try:
                fcntl.flock(lock, fcntl.LOCK_EX|fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if time.monotonic()>deadline:
                    state.update(status='failed-before-launch', reason='Native lease wait deadline', endedAt=now())
                    write(receipt,state)
                    stop(locale+': native lease wait deadline')
                    return 1
                time.sleep(3)
        process = None
        try:
            if (RUN/'STOP-v2').exists():
                raise RuntimeError('Queue stopped before native launch')
            check_pins()
            executable = str(ROOT/'build/ru-runtime/helltaker_osx.app/Contents/MacOS/Helltaker')
            commands=subprocess.check_output(['ps','-axo','command='],text=True).splitlines()
            if any(x.startswith(executable) for x in commands):
                raise RuntimeError('Existing preview process must be reconciled before launch')
            if (job/'capture').exists():
                raise RuntimeError('Existing native capture directory must be reconciled')
            with (job/'capture-runner.log').open('x') as log:
                process=subprocess.Popen([sys.executable,'-m','tools.capture_locale_session',locale,'--run',str(job/'capture'),'--allow-foreground'],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
                state.update(status='running',runnerPid=process.pid,startedAt=now())
                write(receipt,state)
                code=process.wait()
            session_path=job/'capture/session.json'
            session=read(session_path) if session_path.exists() else {}
            ok=(code==0 and session.get('restoration')=='passed' and session.get('gameStopped') is True)
            state.update(status='finished' if ok else 'failed',exitCode=code,gameStopped=session.get('gameStopped'),restoration=session.get('restoration'),endedAt=now())
            if not ok:
                stop(locale+': native runner/restoration failure; inspect '+str(job))
            write(receipt,state)
            return 0 if ok else 1
        except BaseException as error:
            state.update(status='failed',error=str(error),endedAt=now())
            write(receipt,state)
            stop(locale+': '+str(error))
            raise

def worker(locale):
    job=RUN/locale
    prior=read(job/'job.json') if (job/'job.json').exists() else None
    receipt=job/('job-attempt-002.json' if prior else 'job.json')
    if receipt.exists():
        raise RuntimeError('Existing CLI attempt must be reconciled, not resubmitted')
    if prior and prior.get('status') not in ['failed','finished']:
        raise RuntimeError('Previous CLI still live or outcome unknown')
    check_pins()
    args=[shutil.which('codex'),'exec','-C',str(ROOT),'--sandbox','danger-full-access','-c','approval_policy="never"','--disable','multi_agent','--json','--color','never','--output-last-message',str(job/'final.txt'),'-']
    if prior:
        args=[shutil.which('codex'),'-a','never','-s','danger-full-access','exec','resume','--disable','multi_agent','--json','--output-last-message',str(job/'final-attempt-002.txt'),prior['sessionId'],'-']
    state=dict(status='preparing',locale=locale,wrapperPid=os.getpid(),createdAt=now(),freshSession=True,inheritedHistory=False,model='gpt-6.1-sol',reasoning='high',usage=None,command=args)
    write(receipt,state)
    env=os.environ.copy()
    for key in ['CODEX_THREAD_ID','CODEX_PARENT_THREAD_ID']:
        env.pop(key,None)
    with (job/('stderr-attempt-002.log' if prior else 'stderr.log')).open('x') as err,(job/('events-attempt-002.jsonl' if prior else 'events.jsonl')).open('x') as events:
        process=subprocess.Popen(args,cwd=ROOT,env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=err,text=True)
        state.update(status='running',cliPid=process.pid,startedAt=now())
        write(receipt,state)
        process.stdin.write((job/('recovery-prompt.txt' if prior else 'prompt.txt')).read_text())
        process.stdin.close()
        usages=[]
        for line in process.stdout:
            try:
                event=json.loads(line)
            except ValueError:
                event=dict(type='non-json-output',text=line.rstrip())
            if event.get('item',{}).get('type')=='reasoning':
                event['item']=dict(type='reasoning',content='[Reasoning omitted from operational log]')
            events.write(json.dumps(event,ensure_ascii=False)+'\n')
            events.flush()
            if event.get('type')=='thread.started':
                state['sessionId']=event.get('thread_id')
                write(receipt,state)
            if event.get('type')=='turn.completed':
                usages.append(event.get('usage',{}))
                state['usage']= {key:sum(item.get(key,0) for item in usages) for key in ['input_tokens','cached_input_tokens','output_tokens']}
                write(receipt,state)
        code=process.wait()
    result_path=job/'result.json'
    result=read(result_path) if result_path.exists() else {}
    ok=code==0 and result.get('result')=='pass'
    state.update(status='finished' if ok else 'failed',exitCode=code,endedAt=now(),result=result.get('result','missing'))
    if not ok:
        stop(locale+': CLI/check failure; inspect '+str(job))
    write(receipt,state)
    return 0 if ok else 1

def manager():
    receipt=RUN/'queue-v2.json'
    if receipt.exists():
        raise RuntimeError('Existing queue must be reconciled, not resubmitted')
    manifest=read(RUN/'manifest.json')
    pending=[]
    for locale in manifest['jobs']:
        old=RUN/locale/'job.json'
        if old.exists() and read(old).get('status')=='finished' and read(RUN/locale/'result.json').get('result')=='pass':
            continue
        pending.append(locale)
    active={}
    done=[]
    state=dict(status='running',pid=os.getpid(),startedAt=now(),maxCliConcurrency=3,maxNativeConcurrency=1)
    write(receipt,state)
    while pending or active:
        for locale,process in list(active.items()):
            if process.poll() is not None:
                done.append(locale)
                del active[locale]
                path=RUN/locale/('job-attempt-002.json' if (RUN/locale/'job-attempt-002.json').exists() else 'job.json')
                if not path.exists() or read(path).get('status')!='finished':
                    stop(locale+': worker failed or final receipt missing')
        if not (RUN/'STOP-v2').exists():
            while pending and len(active)<3:
                locale=pending.pop(0)
                if (RUN/locale/'job-attempt-002.json').exists():
                    stop(locale+': unresolved existing second attempt')
                    break
                with (RUN/locale/'wrapper-v2.log').open('x') as log:
                    active[locale]=subprocess.Popen([sys.executable,str(Path(__file__).resolve()),'worker',locale],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
        state.update(active=list(active),pending=pending,finished=done,updatedAt=now(),stopReason=(RUN/'STOP-v2').read_text() if (RUN/'STOP-v2').exists() else None)
        if (RUN/'STOP-v2').exists() and not active:
            state['status']='stopped-on-failure'
            write(receipt,state)
            return 1
        write(receipt,state)
        time.sleep(3)
    state.update(status='finished',endedAt=now())
    write(receipt,state)
    return 0

if __name__=='__main__':
    if sys.argv[1]=='wait-manager':
        while read(RUN/'queue.json').get('status')=='running':
            time.sleep(3)
        for locale in ['pt-BR','zh']:
            if read(RUN/locale/'job.json').get('status') not in ['failed','finished']:
                raise SystemExit('Unresolved prior CLI: '+locale)
        if read(RUN/'es-419/job.json').get('status')!='finished':
            raise SystemExit('Existing screenshot review failed; reconcile before recovery')
        raise SystemExit(manager())
    if sys.argv[1]=='manager':
        raise SystemExit(manager())
    if sys.argv[1]=='worker':
        raise SystemExit(worker(sys.argv[2]))
    if sys.argv[1]=='lease':
        raise SystemExit(lease(sys.argv[2]))
    raise SystemExit('Unknown command')
