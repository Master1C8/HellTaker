"""Sequential shaped-carrier capture; a reviewer supplies each fourth action.

Uses reviewed English route markers, then verifies the semantic next state.
Requires the same explicit foreground authorization as the underlying runner.
"""
import argparse
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path
from PIL import Image, ImageChops
from helltaker_localization import core
from tools.probe_opening_guard import compare


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--allow-foreground',action='store_true')
    parser.add_argument('--run-id',required=True)
    parser.add_argument('--opening',action='store_true',help='Capture entry alias directly; reviewer supplies command01')
    parser.add_argument('--locales',nargs='+',choices=['ar','fa','he','hi','th'],required=True)
    args=parser.parse_args()
    core.require(args.allow_foreground,'Explicit foreground authorization required')
    source=core.PROJECT/'evidence/shaped-carrier-live-02-ar'
    expected=core.PROJECT/'evidence/shaped-carrier-live-03-ar/after-04.png'
    if args.opening:expected=source/'after-01.png'
    for locale in args.locales:
        run=core.PROJECT/f'evidence/shaped-carrier-{args.run_id}-{locale}'
        core.require(not run.exists(),'Capture already exists')
        log=core.PROJECT/f'build/shaped-carrier-{args.run_id}-{locale}.log'
        with log.open('w') as output:
            child=subprocess.Popen([sys.executable,str(core.PROJECT/'tools/run_guarded_renderer_probe.py'),
                '--allow-foreground','--review-session','--output',str(run),'--capture-backend','native-window',
                '--dialogue-pair',str(core.PROJECT/('build/shaped-entry-01' if args.opening else 'build/shaped-carrier-02')/locale/'candidate'),
                '--start-from-configuration'],stdout=output,stderr=subprocess.STDOUT,cwd=core.PROJECT)
            while not run.exists() and child.poll() is None:time.sleep(.2)
            core.require(run.exists(),'Runner did not prepare capture')
            for index in ([] if args.opening else range(1,4)):
                request=core.read_json(source/f'command-{index:02}.json')
                name='reviewed-'+request['reference']
                shutil.copyfile(source/request['reference'],run/name)
                request.update(reference=name,verticalTolerance=8)
                if index<3:request['crops']=[[420,585,865,615]]
                else:request.update(crops=[[320,595,380,645]],verticalTolerance=0,
                    observedState='Reviewed red New Game selection marker; source menu labels retained by carrier')
                core.atomic_write(run/f'command-{index:02}.json',core.json_bytes(request))
            announced=False
            target='native-window.png' if args.opening else 'after-03.png'
            next_frame='after-01.png' if args.opening else 'after-04.png'
            command='command-01.json' if args.opening else 'command-04.json'
            while child.poll() is None and not (run/next_frame).exists():
                if (run/target).exists() and not announced:
                    print(f'{locale}: ready for visual review and {command}',flush=True);announced=True
                time.sleep(.3)
            if (run/next_frame).exists():
                matches=[]
                with Image.open(run/next_frame) as actual,Image.open(expected) as reference:
                    for shift in range(-8,9):
                        try:matches.append((compare(actual,ImageChops.offset(reference,0,shift),(430,585,850,615)),shift))
                        except ValueError:pass
                core.atomic_write(run/'continuation.json',core.json_bytes(dict(
                    status='passed' if matches else 'failed',expected='Beelzebub introduction' if args.opening else 'Narrator question',
                    referenceSha256=core.sha(expected.read_bytes()),matches=matches,
                    frameSha256=core.sha((run/next_frame).read_bytes()))))
                core.atomic_write(run/('command-02.json' if args.opening else 'command-05.json'),core.json_bytes(dict(action='finish')))
            code=child.wait()
        core.require(code==0,f'{locale}: runner failed; see {log}')
        core.require(core.read_json(run/'continuation.json')['status']=='passed','Semantic continuation failed')
        print(f'{locale}: continuation verified and restored',flush=True)


if __name__=='__main__':main()
