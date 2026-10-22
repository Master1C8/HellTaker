#!/usr/bin/env python3
"""One isolated synthetic probe; restore the preview on success or failure."""
from pathlib import Path
import argparse,hashlib,json,subprocess,time,os,sys
ROOT=Path(__file__).resolve().parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest()
ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--output',type=Path,required=True)
ap.add_argument('--capture-backend',choices=['oculix','native-window'],default='oculix')
ap.add_argument('--probe-pack',type=Path,default=ROOT/'evidence/renderer-probe-01/pack')
ap.add_argument('--font-patch',type=Path)
ap.add_argument('--advance-once',action='store_true')
ap.add_argument('--opening-reference-locale',choices=['en','ru'],default='en')
ap.add_argument('--advance-to-main-menu',action='store_true',help='One additional guarded Return after the reviewed Russian introduction')
ap.add_argument('--open-chapter-selection',action='store_true')
ap.add_argument('--review-chapter-titles',action='store_true')
ap.add_argument('--chapter-title-direction',choices=['right','left'],default='right')
ap.add_argument('--chapter-title-steps',type=int,choices=range(1,11),default=10)
ap.add_argument('--enter-selected-chapter',action='store_true')
ap.add_argument('--examtaker-intro-steps',type=int,choices=[0,1,2],default=0)
ap.add_argument('--phase1-first-move',action='store_true')
ap.add_argument('--phase1-repair',type=Path,help='Isolated original-scene repair candidate directory')
ap.add_argument('--secret-path-repair',type=Path,help='Isolated original-assembly repair candidate directory')
ap.add_argument('--test-failure-after-repairs',action='store_true',help='Exercise restoration after candidate writes without launching')
ap.add_argument('--test-failure-after-first-repair',action='store_true',help='Exercise failure between two original-repair writes')
ap.add_argument('--test-failure-after-table',action='store_true',help='Exercise cleanup between temporary writes; never starts the game')
ap.add_argument('--start-from-configuration',action='store_true');args=ap.parse_args()
if args.advance_to_main_menu and (not args.advance_once or args.opening_reference_locale!='ru' or args.capture_backend!='native-window'):
    raise ValueError('Main-menu route requires Russian guarded native-window progression')
if args.open_chapter_selection and not args.advance_to_main_menu:
    raise ValueError('Chapter selection requires guarded main-menu route')
if args.review_chapter_titles and not args.open_chapter_selection:
    raise ValueError('Chapter titles require chapter-selection route')
if args.enter_selected_chapter and not args.review_chapter_titles:
    raise ValueError('Chapter entry requires guarded chapter-title route')
if args.examtaker_intro_steps and (not args.enter_selected_chapter or (args.chapter_title_steps*(1 if args.chapter_title_direction=='right' else -1))%11!=10):
    raise ValueError('Examtaker intro progression requires guarded EX chapter entry')
if args.phase1_first_move and args.examtaker_intro_steps!=2:
    raise ValueError('Phase-one move requires both guarded introduction pages')
run=args.output.resolve();run.mkdir(exist_ok=False)
runtime=ROOT/'build/ru-runtime';exe=runtime/'helltaker_osx.app/Contents/MacOS/Helltaker'
processes=subprocess.check_output(['ps','-axo','command='],text=True).splitlines()
if any(line.startswith(str(exe)+' ') or line==str(exe) for line in processes):raise RuntimeError('Preview already running')
reference=json.loads((ROOT/'evidence/ru/launch-fixed.json').read_text())
target=runtime/'local/m1.json';original=target.read_bytes()
if sha(original)!=reference['payloadHashes']['local/m1.json']:raise RuntimeError('Preview table changed')
backup=run/'original-m1.bin';backup.write_bytes(original)
sys.path.insert(0,str(ROOT))
from helltaker_localization import core
core.verify_pack(args.probe_pack)
probe=(args.probe_pack/'files/local/m1.json').read_bytes()
state={'status':'prepared','beforeSha256':sha(original),'probeSha256':sha(probe),'probePack':str(args.probe_pack.resolve()),'target':str(target),'backup':str(backup),'restoration':'pending'}
state['arguments']=sys.argv[1:]
state['recipes']={name:sha((ROOT/'tools'/name).read_bytes()) for name in ['run_guarded_renderer_probe.py','probe_advance_opening.swift','probe_start_configuration.swift','probe_window_inventory.swift','probe_opening_guard.py','probe_menu_guard.py','probe_chapter_guard.py','probe_examtaker_intro_guard.py','probe_phase1_guard.py']}
font_target=font_original=font_payload=None
if args.font_patch:
    patch=json.loads((args.font_patch/'patch.json').read_text())
    if patch['asset']!='sharedassets0.assets':raise RuntimeError('Unsupported probe asset')
    if (args.font_patch/'pack/files/local/m1.json').read_bytes()!=probe:raise RuntimeError('Font and table probe mismatch')
    font_target=runtime/'helltaker_osx.app/Contents/Resources/Data'/patch['asset']
    font_original=font_target.read_bytes();font_payload=(args.font_patch/patch['asset']).read_bytes()
    if sha(font_original)!=patch['sourceSha256'] or sha(font_payload)!=patch['patchSha256']:raise RuntimeError('Font patch hash mismatch')
    (run/'original-sharedassets0.assets').write_bytes(font_original)
    state['fontPatch']={'sourceSha256':sha(font_original),'patchSha256':sha(font_payload),'restoration':'pending'}
repairs=[]
for directory,relative in [(args.phase1_repair,'level21'),(args.secret_path_repair,'Managed/Assembly-CSharp.dll')]:
    if directory is None:continue
    repair=json.loads((directory/'report.json').read_text())
    candidate=directory/Path(relative).name
    repair_target=runtime/'helltaker_osx.app/Contents/Resources/Data'/relative
    before=repair_target.read_bytes();after=candidate.read_bytes()
    expected=repair['inputs']['level21'] if relative=='level21' else repair['sourceSha256']
    if sha(before)!=expected or sha(after)!=repair['outputSha256']:raise RuntimeError('Repair candidate fingerprint mismatch')
    if relative=='level21' and (repair['changedObject']!='level21:62' or repair['changedField']!='m_IsActive'):
        raise RuntimeError('Unexpected scene repair scope')
    if relative!='level21' and repair['consumers']!=['secret_V::Start','secret_VI::Start']:
        raise RuntimeError('Unexpected assembly repair scope')
    (run/('original-repair-'+Path(relative).name+'.bin')).write_bytes(before)
    item={'asset':relative,'beforeSha256':sha(before),'candidateSha256':sha(after),'reportSha256':sha((directory/'report.json').read_bytes()),'restoration':'pending'}
    repairs.append((repair_target,before,after,item))
state['originalRepairs']=[r[3] for r in repairs]
advance_helper=run/'advance-helper'
if args.advance_once:
    helper_source=ROOT/'tools/probe_advance_opening.swift'
    subprocess.run(['/usr/bin/swiftc',str(helper_source),'-o',str(advance_helper)],check=True,timeout=60)
    state['inputHelper']={'sourceSha256':sha(helper_source.read_bytes()),'executableSha256':sha(advance_helper.read_bytes()),'mode':'one immutable compiled helper per run'}
def record(): (run/'state.json').write_text(json.dumps(state,indent=2)+'\n')
record()
profile='(version 1)(allow default)(deny file-write*)(allow file-write* (literal '+json.dumps(str(run/'unity.log'))+'))(deny mach-lookup (global-name "com.apple.cfprefsd.agent") (global-name "com.apple.cfprefsd.daemon"))'
(run/'readonly.sb').write_text(profile)
proc=None
try:
    core.atomic_write(target,probe)
    if args.test_failure_after_table:raise RuntimeError('Injected failure after table write before font write')
    if font_target is not None:core.atomic_write(font_target,font_payload)
    for repair_index,(repair_target,before,after,item) in enumerate(repairs):
        core.atomic_write(repair_target,after)
        if args.test_failure_after_first_repair and repair_index==0:
            raise RuntimeError('Injected failure between original-repair writes')
    if args.test_failure_after_repairs:raise RuntimeError('Injected failure after original-repair writes')
    with (run/'launcher.log').open('wb') as launchlog:
        proc=subprocess.Popen(['/usr/bin/sandbox-exec','-p',profile,str(exe),'-show-screen-selector','0','-screen-fullscreen','0','-screen-width','1280','-screen-height','720','-logFile',str(run/'unity.log')],cwd=runtime,stdout=launchlog,stderr=subprocess.STDOUT)
        state['pid']=proc.pid;state['status']='running';record()
        time.sleep(5)
        if proc.poll() is not None:raise RuntimeError('Game exited before capture: '+str(proc.returncode))
        if args.start_from_configuration:
            action=subprocess.check_output(['/usr/bin/swift',str(ROOT/'tools/probe_start_configuration.swift'),str(proc.pid)],text=True,timeout=45)
            (run/'configuration-action.txt').write_text(action)
            time.sleep(10)
            if proc.poll() is not None:raise RuntimeError('Game exited after configuration: '+str(proc.returncode))
        state['captureBackend']=args.capture_backend
        if args.capture_backend=='native-window':
            # Oculix's startup cursor-position test is incompatible with concurrent
            # cursor movement. This fallback neither focuses nor sends input.
            raw=subprocess.check_output(['/usr/bin/swift',str(ROOT/'tools/probe_window_inventory.swift'),str(proc.pid)],text=True,timeout=45)
            (run/'windows.json').write_text(raw)
            windows=[w for w in json.loads(raw) if w.get('kCGWindowLayer')==0 and w.get('kCGWindowBounds',{}).get('Width',0)>=100 and w.get('kCGWindowBounds',{}).get('Height',0)>=100]
            if len(windows)!=1:raise RuntimeError('Expected one task-owned game window; found '+str(len(windows)))
            window=windows[0]
            subprocess.run(['/usr/sbin/screencapture','-x','-o','-l',str(window['kCGWindowNumber']),str(run/'native-window.png')],check=True,timeout=10)
            (run/'capture.json').write_text(json.dumps({'pid':proc.pid,'window':window,'visualReview':'pending','inputActions':'guarded AXPress Play! in configuration' if args.start_from_configuration else 'none','method':'native window-ID capture; Oculix cursor startup incompatible'},indent=2)+'\n')
            state['captureExitCode']=0
            if args.advance_once:
                guard=subprocess.check_output(['/Users/antonkrutov/Desktop/This is police/.venv-localization/bin/python',str(ROOT/'tools/probe_opening_guard.py'),str(run/'native-window.png'),'--pid',str(proc.pid),'--reference-locale',args.opening_reference_locale],text=True,timeout=10)
                (run/'opening-guard.json').write_text(guard)
                action=subprocess.check_output([str(advance_helper),str(proc.pid),str(run/'opening-guard.json')],text=True,timeout=45)
                (run/'advance-action.json').write_text(action)
                time.sleep(3)
                if proc.poll() is not None:raise RuntimeError('Game exited during progression probe')
                subprocess.run(['/usr/sbin/screencapture','-x','-o','-l',str(window['kCGWindowNumber']),str(run/'after-advance.png')],check=True,timeout=10)
                state['progression']='next-state capture pending visual review'
                if args.advance_to_main_menu:
                    guard=subprocess.check_output(['/Users/antonkrutov/Desktop/This is police/.venv-localization/bin/python',str(ROOT/'tools/probe_opening_guard.py'),str(run/'after-advance.png'),'--pid',str(proc.pid),'--reference-locale','ru','--state','beelzebub-intro'],text=True,timeout=10)
                    (run/'intro-guard.json').write_text(guard)
                    action=subprocess.check_output([str(advance_helper),str(proc.pid),str(run/'intro-guard.json')],text=True,timeout=45)
                    (run/'intro-advance-action.json').write_text(action)
                    time.sleep(3)
                    if proc.poll() is not None:raise RuntimeError('Game exited during menu progression')
                    subprocess.run(['/usr/sbin/screencapture','-x','-o','-l',str(window['kCGWindowNumber']),str(run/'main-menu.png')],check=True,timeout=10)
                    state['menuProgression']='menu capture pending visual review'
                    if args.open_chapter_selection:
                        for selection, frame_name, output_name in [(0,'main-menu.png','chapters-highlighted.png'),(1,'chapters-highlighted.png','chapter-selection.png')]:
                            guard=subprocess.check_output(['/Users/antonkrutov/Desktop/This is police/.venv-localization/bin/python',str(ROOT/'tools/probe_menu_guard.py'),str(run/frame_name),'--pid',str(proc.pid),'--selection',str(selection)],text=True,timeout=10)
                            receipt=run/f'menu-guard-{selection}.json';receipt.write_text(guard)
                            action=subprocess.check_output([str(advance_helper),str(proc.pid),str(receipt)],text=True,timeout=45)
                            (run/f'menu-action-{selection}.json').write_text(action)
                            time.sleep(3)
                            if proc.poll() is not None:raise RuntimeError('Game exited during chapter navigation')
                            subprocess.run(['/usr/sbin/screencapture','-x','-o','-l',str(window['kCGWindowNumber']),str(run/output_name)],check=True,timeout=10)
                        state['chapterSelection']='capture pending visual review'
                        if args.review_chapter_titles:
                            previous=run/'chapter-selection.png'
                            delta=1 if args.chapter_title_direction=='right' else -1
                            for step in range(args.chapter_title_steps):
                                index=(step*delta)%11
                                guard=subprocess.check_output(['/Users/antonkrutov/Desktop/This is police/.venv-localization/bin/python',str(ROOT/'tools/probe_chapter_guard.py'),str(previous),'--pid',str(proc.pid),'--selection',str(index),'--direction',args.chapter_title_direction],text=True,timeout=10)
                                receipt=run/f'chapter-guard-{index}.json';receipt.write_text(guard)
                                action=subprocess.check_output([str(advance_helper),str(proc.pid),str(receipt)],text=True,timeout=45)
                                (run/f'chapter-action-{index}.json').write_text(action)
                                time.sleep(2)
                                if proc.poll() is not None:raise RuntimeError('Game exited during title review')
                                previous=run/f'chapter-title-{(index+delta)%11:02}.png'
                                subprocess.run(['/usr/sbin/screencapture','-x','-o','-l',str(window['kCGWindowNumber']),str(previous)],check=True,timeout=10)
                            state['chapterTitles']={'captures':args.chapter_title_steps+1,'direction':args.chapter_title_direction,'status':'pending visual review; title captures do not establish chapter entry'}
                            if args.enter_selected_chapter:
                                selected=(args.chapter_title_steps*delta)%11
                                guard=subprocess.check_output(['/Users/antonkrutov/Desktop/This is police/.venv-localization/bin/python',str(ROOT/'tools/probe_chapter_guard.py'),str(previous),'--pid',str(proc.pid),'--selection',str(selected),'--direction','enter'],text=True,timeout=10)
                                receipt=run/'chapter-entry-guard.json';receipt.write_text(guard)
                                action=subprocess.check_output([str(advance_helper),str(proc.pid),str(receipt)],text=True,timeout=45)
                                (run/'chapter-entry-action.json').write_text(action)
                                time.sleep(6)
                                if proc.poll() is not None:raise RuntimeError('Game exited during chapter entry')
                                subprocess.run(['/usr/sbin/screencapture','-x','-o','-l',str(window['kCGWindowNumber']),str(run/'chapter-entered.png')],check=True,timeout=10)
                                state['chapterEntry']={'selection':selected,'status':'capture pending semantic and visual review'}
                                previous=run/'chapter-entered.png'
                                for page in range(args.examtaker_intro_steps):
                                    guard=subprocess.check_output(['/Users/antonkrutov/Desktop/This is police/.venv-localization/bin/python',str(ROOT/'tools/probe_examtaker_intro_guard.py'),str(previous),'--pid',str(proc.pid),'--page',str(page)],text=True,timeout=10)
                                    receipt=run/f'examtaker-intro-guard-{page}.json';receipt.write_text(guard)
                                    action=subprocess.check_output([str(advance_helper),str(proc.pid),str(receipt)],text=True,timeout=45)
                                    (run/f'examtaker-intro-action-{page}.json').write_text(action)
                                    time.sleep(6)
                                    if proc.poll() is not None:raise RuntimeError('Game exited during Examtaker intro')
                                    previous=run/f'examtaker-after-{page+1}.png'
                                    subprocess.run(['/usr/sbin/screencapture','-x','-o','-l',str(window['kCGWindowNumber']),str(previous)],check=True,timeout=10)
                                state['examtakerIntro']={'steps':args.examtaker_intro_steps,'status':'capture pending semantic and visual review'}
                                if args.phase1_first_move:
                                    guard=subprocess.check_output(['/Users/antonkrutov/Desktop/This is police/.venv-localization/bin/python',str(ROOT/'tools/probe_phase1_guard.py'),str(previous),'--pid',str(proc.pid)],text=True,timeout=10)
                                    receipt=run/'phase1-move-guard.json';receipt.write_text(guard)
                                    action=subprocess.check_output([str(advance_helper),str(proc.pid),str(receipt)],text=True,timeout=45)
                                    (run/'phase1-move-action.json').write_text(action)
                                    time.sleep(2)
                                    if proc.poll() is not None:raise RuntimeError('Game exited during phase-one movement')
                                    subprocess.run(['/usr/sbin/screencapture','-x','-o','-l',str(window['kCGWindowNumber']),str(run/'phase1-after-move.png')],check=True,timeout=10)
                                    state['phase1Move']='capture pending semantic and visual review'
        else:
            with (run/'oculix.log').open('wb') as log:
                result=subprocess.run(['/opt/homebrew/opt/openjdk@17/bin/java','-jar','/Users/antonkrutov/Applications/Oculix/oculixide-4.0.0-macos.jar','-c','-r',str(ROOT/'tools/renderer_probe.sikuli'),'--',str(proc.pid),str(run)],stdout=log,stderr=subprocess.STDOUT,timeout=45)
            state['captureExitCode']=result.returncode
        state['status']='capture-pending-review' if state['captureExitCode']==0 and (run/'capture.json').exists() else 'capture-failed'
except Exception as error:
    state['status']='failed';state['error']=str(error)
finally:
    if proc is not None and proc.poll() is None:
        proc.terminate()
        try:proc.wait(timeout=10)
        except subprocess.TimeoutExpired:proc.kill();proc.wait(timeout=5)
    state['processExitCode']=None if proc is None else proc.poll()
    if target.read_bytes()==probe:
        core.atomic_write(target,original)
        state['restoration']='passed' if target.read_bytes()==original else 'failed'
    else:state['restoration']='blocked: preview changed externally; backup retained'
    if font_target is not None:
        if font_target.read_bytes() in (font_original,font_payload):
            core.atomic_write(font_target,font_original)
            state['fontPatch']['restoration']='passed' if font_target.read_bytes()==font_original else 'failed'
        else:state['fontPatch']['restoration']='blocked: font asset changed externally; backup retained'
    for repair_target,before,after,item in repairs:
        if repair_target.read_bytes() in (before,after):
            core.atomic_write(repair_target,before)
            item['restoration']='passed' if repair_target.read_bytes()==before else 'failed'
        else:item['restoration']='blocked: repair target changed externally; backup retained'
    record()
print(json.dumps(state))
raise SystemExit(0 if state['status']=='capture-pending-review' and state['restoration']=='passed' and state.get('fontPatch',{}).get('restoration','passed')=='passed' and all(r['restoration']=='passed' for r in state['originalRepairs']) else 1)
