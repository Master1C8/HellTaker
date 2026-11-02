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
ap.add_argument('--composed-bundle',type=Path,help='Verified Russian draft bundle; applies all payload files temporarily')
ap.add_argument('--dialogue-pair',type=Path,help='Verified appended-row opening diagnostic; optional bound single advance')
ap.add_argument('--dialogue-pair-guard',help='Reviewed pair opening guard; required for one advance')
ap.add_argument('--test-failure-after-dialogue-write',action='store_true')
ap.add_argument('--test-failure-after-bundle-writes',type=int,help='Inject failure after this many bundle writes; never launches')
ap.add_argument('--advance-once',action='store_true')
ap.add_argument('--advance-reviewed-sample',help='Exact registered probe locale; one guarded Return after the sample dialogue')
ap.add_argument('--enter-sample-game',action='store_true',help='Enter New Game after the verified English sample menu')
ap.add_argument('--enter-sample-chapter',action='store_true',help='Enter chapter II through guarded English menu and chapter strip')
ap.add_argument('--opening-reviewed-sample',help='Exact font/pack-bound opening guard locale')
ap.add_argument('--initial-screen',choices=['opening-prompt','beelzebub-intro','auto'],default='opening-prompt')
ap.add_argument('--opening-reference-locale',choices=['en','ru','uk-probe'],default='en')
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
if args.composed_bundle and (args.font_patch or args.phase1_repair or args.secret_path_repair):
    raise ValueError('Composed bundle cannot be mixed with individual native layers')
if (args.enter_sample_game or args.enter_sample_chapter) and not args.advance_reviewed_sample:
    raise ValueError('Game entry requires reviewed sample continuation')
if args.dialogue_pair and (args.composed_bundle or args.font_patch or args.phase1_repair or args.secret_path_repair or args.advance_to_main_menu or args.advance_reviewed_sample or args.opening_reviewed_sample or args.capture_backend!='native-window' or args.initial_screen!='opening-prompt' or (args.advance_once and not args.dialogue_pair_guard)):
    raise ValueError('Dialogue pair requires isolated native capture and its reviewed guard for one advance')
if args.dialogue_pair_guard and (not args.dialogue_pair or not args.advance_once):
    raise ValueError('Pair guard requires a dialogue pair and one advance')
if args.test_failure_after_dialogue_write and not args.dialogue_pair:
    raise ValueError('Dialogue failure injection requires a dialogue pair')
if args.opening_reviewed_sample and (not args.advance_once or not args.font_patch or args.composed_bundle or args.advance_to_main_menu or args.opening_reference_locale!='en' or args.initial_screen!='opening-prompt' or args.capture_backend!='native-window'):
    raise ValueError('Bound opening requires an isolated native font probe with one advance')
if args.advance_reviewed_sample and (not args.advance_once or not args.font_patch or args.composed_bundle or args.advance_to_main_menu or args.initial_screen!='opening-prompt' or args.opening_reference_locale!='en' or args.capture_backend!='native-window'):
    raise ValueError('Sample continuation requires an isolated font probe and the guarded English opening only')
if args.test_failure_after_bundle_writes is not None and (not args.composed_bundle or not 1 <= args.test_failure_after_bundle_writes <= 50):
    raise ValueError('Bundle failure injection requires a draft bundle and a write index from 1 to 50')
if args.advance_to_main_menu and (not args.advance_once or args.opening_reference_locale!='ru' or args.capture_backend!='native-window'):
    raise ValueError('Main-menu route requires Russian guarded native-window progression')
if args.initial_screen!='opening-prompt' and not args.advance_to_main_menu:
    raise ValueError('Direct intro entry requires the guarded Russian main-menu route')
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
bundle_swap=bundle_verification=None
pair_swap=pair_verification=None
if args.dialogue_pair:
    from tools.dialogue_scene_runtime import prepare as prepare_pair
    pair_swap,pair_verification=prepare_pair(args.dialogue_pair,runtime,run/'dialogue-backup')
    core.require(pair_verification['scene']=='level0' and pair_verification['table']=='local/m1.json','Capture-only pair must target the opening scene/table')
    probe=next(after for name,path,before,after in pair_swap.rows if name=='local/m1.json')
elif args.composed_bundle:
    from tools.composed_bundle_runtime import prepare
    bundle_swap,bundle_verification=prepare(args.composed_bundle,runtime,run/'bundle-backup')
    probe=next(after for name,path,before,after in bundle_swap.rows if name=='local/m1.json')
else:
    core.verify_pack(args.probe_pack)
    probe=(args.probe_pack/'files/local/m1.json').read_bytes()
state={'status':'prepared','beforeSha256':sha(original),'probeSha256':sha(probe),'probePack':str(args.probe_pack.resolve()),'target':str(target),'backup':str(backup),'restoration':'pending'}
if pair_swap:
    state['dialoguePair']={'path':str(args.dialogue_pair.resolve()),'verification':pair_verification,'files':pair_swap.receipt}
    state['probePack']=None
state['arguments']=sys.argv[1:]
if bundle_swap:
    state['composedBundle']={'path':str(args.composed_bundle.resolve()),'verification':bundle_verification,'files':bundle_swap.receipt}
    state['probePack']=None
state['recipes']={name:sha((ROOT/'tools'/name).read_bytes()) for name in ['run_guarded_renderer_probe.py','probe_advance_opening.swift','probe_start_configuration.swift','probe_window_inventory.swift','probe_opening_guard.py','probe_menu_guard.py','probe_chapter_guard.py','probe_examtaker_intro_guard.py','probe_phase1_guard.py']}
if pair_swap:
    state['recipes'].update({name:sha((ROOT/'tools'/name).read_bytes()) for name in ['dialogue_scene_runtime.py','build_dialogue_scene_plan.py','composed_bundle_runtime.py']})
if bundle_swap:
    state['recipes'].update({name:sha((ROOT/'tools'/name).read_bytes()) for name in ['composed_bundle_runtime.py','compose_native_bundle.py','verify_unity_roundtrip.py']})
font_target=font_original=font_payload=None
settings_swap=None
if args.font_patch:
    patch=json.loads((args.font_patch/'patch.json').read_text())
    if patch['asset']!='sharedassets0.assets':raise RuntimeError('Unsupported probe asset')
    if (args.font_patch/'pack/files/local/m1.json').read_bytes()!=probe:raise RuntimeError('Font and table probe mismatch')
    font_target=runtime/'helltaker_osx.app/Contents/Resources/Data'/patch['asset']
    font_original=font_target.read_bytes();font_payload=(args.font_patch/patch['asset']).read_bytes()
    if sha(font_original)!=patch['sourceSha256'] or sha(font_payload)!=patch['patchSha256']:raise RuntimeError('Font patch hash mismatch')
    (run/'original-sharedassets0.assets').write_bytes(font_original)
    state['fontPatch']={'sourceSha256':sha(font_original),'patchSha256':sha(font_payload),'restoration':'pending'}
    if patch.get('additionalTables'):
        core.require(patch['additionalTables']==['local/m.json'] and 'settingsProbe' in patch,
                     'Only the explicit settings-table diagnostic is supported')
        from tools.composed_bundle_runtime import PreparedSwap
        settings_swap=PreparedSwap(runtime,run/'settings-backup',
            {'local/m.json':(args.probe_pack/'files/local/m.json').read_bytes()},
            {'local/m.json':reference['payloadHashes']['local/m.json']})
        state['settingsTable']=settings_swap.receipt
sample_binding=opening_binding=pair_binding=None
if args.dialogue_pair_guard:
    from tools.probe_dialogue_pair_guard import binding as bind_pair, inspect as inspect_pair
    pair_binding=bind_pair(args.dialogue_pair_guard,pair_verification)
    state['dialoguePairGuard']=pair_binding
    state['recipes']['probe_dialogue_pair_guard.py']=sha((ROOT/'tools/probe_dialogue_pair_guard.py').read_bytes())
    state['pairGuardRegistrySha256']=sha((ROOT/'resources/dialogue-pair-guards.json').read_bytes())
if args.opening_reviewed_sample:
    from tools.probe_sample_guard import binding, inspect as inspect_sample
    opening_binding=binding(args.opening_reviewed_sample,args.probe_pack,args.font_patch,'opening-prompt')
    state['openingBinding']=opening_binding
    state['recipes']['probe_sample_guard.py']=sha((ROOT/'tools/probe_sample_guard.py').read_bytes())
    state['sampleRegistrySha256']=sha((ROOT/'resources/renderer-sample-guards.json').read_bytes())
if args.advance_reviewed_sample:
    from tools.probe_sample_guard import binding, inspect as inspect_sample
    sample_binding=binding(args.advance_reviewed_sample,args.probe_pack,args.font_patch)
    state['sampleBinding']=sample_binding
    state['recipes']['probe_sample_guard.py']=sha((ROOT/'tools/probe_sample_guard.py').read_bytes())
    state['sampleRegistrySha256']=sha((ROOT/'resources/renderer-sample-guards.json').read_bytes())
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
def capture_frame(destination):
    # Window IDs can change during native scene/Space transitions.
    raw=subprocess.check_output(['/usr/bin/swift',str(ROOT/'tools/probe_window_inventory.swift'),str(proc.pid)],text=True,timeout=45)
    (run/(destination.stem+'-windows.json')).write_text(raw)
    matches=[w for w in json.loads(raw) if w.get('kCGWindowOwnerPID')==proc.pid and w.get('kCGWindowName')=='Helltaker' and w.get('kCGWindowLayer')==0 and w.get('kCGWindowBounds',{}).get('Width',0)>=100 and w.get('kCGWindowBounds',{}).get('Height',0)>=100]
    if len(matches)!=1:raise RuntimeError('Expected exactly one current task-owned Helltaker window')
    subprocess.run(['/usr/sbin/screencapture','-x','-o','-l',str(matches[0]['kCGWindowNumber']),str(destination)],check=True,timeout=10)
try:
    if pair_swap:
        pair_swap.apply(1 if args.test_failure_after_dialogue_write else None)
        state['dialoguePair']['installedPayloadVerified']=True
        record()
    elif bundle_swap:
        bundle_swap.apply(args.test_failure_after_bundle_writes)
        state['composedBundle']['installedPayloadVerified']=True
        record()
    else:core.atomic_write(target,probe)
    if args.test_failure_after_table:raise RuntimeError('Injected failure after table write before font write')
    if font_target is not None:core.atomic_write(font_target,font_payload)
    if settings_swap:settings_swap.apply()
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
            # Keep the failing helper's stderr too: its AX observation is the
            # evidence needed to distinguish startup, activation and UI failures.
            with (run/'configuration-action.txt').open('w') as output, (run/'configuration-stderr.txt').open('w') as errors:
                subprocess.run(['/usr/bin/swift',str(ROOT/'tools/probe_start_configuration.swift'),str(proc.pid)],stdout=output,stderr=errors,check=True,timeout=45)
            time.sleep(10)
            if proc.poll() is not None:raise RuntimeError('Game exited after configuration: '+str(proc.returncode))
        state['captureBackend']=args.capture_backend
        if args.capture_backend=='native-window':
            # Oculix's startup cursor-position test is incompatible with concurrent
            # cursor movement. This fallback neither focuses nor sends input.
            raw=subprocess.check_output(['/usr/bin/swift',str(ROOT/'tools/probe_window_inventory.swift'),str(proc.pid)],text=True,timeout=45)
            (run/'windows.json').write_text(raw)
            windows=[w for w in json.loads(raw) if w.get('kCGWindowName')=='Helltaker' and w.get('kCGWindowLayer')==0 and w.get('kCGWindowBounds',{}).get('Width',0)>=100 and w.get('kCGWindowBounds',{}).get('Height',0)>=100]
            if len(windows)!=1:raise RuntimeError('Expected one task-owned game window; found '+str(len(windows)))
            window=windows[0]
            capture_frame(run/'native-window.png')
            (run/'capture.json').write_text(json.dumps({'pid':proc.pid,'window':window,'visualReview':'pending','inputActions':'guarded AXPress Play! in configuration' if args.start_from_configuration else 'none','method':'native window-ID capture; Oculix cursor startup incompatible'},indent=2)+'\n')
            state['captureExitCode']=0
            if args.advance_once:
                initial_screen=args.initial_screen
                if initial_screen=='auto':
                    from tools.probe_opening_guard import detect_russian_entry
                    initial_screen=detect_russian_entry(run/'native-window.png')
                state['detectedInitialScreen']=initial_screen
                if initial_screen=='opening-prompt':
                    if pair_binding:
                        guard=json.dumps(inspect_pair(run/'native-window.png',proc.pid,pair_binding,runtime))
                    elif opening_binding:
                        guard=json.dumps(inspect_sample(run/'native-window.png',proc.pid,opening_binding,runtime))
                    else:
                        guard=subprocess.check_output(['/Users/antonkrutov/Desktop/This is police/.venv-localization/bin/python',str(ROOT/'tools/probe_opening_guard.py'),str(run/'native-window.png'),'--pid',str(proc.pid),'--reference-locale',args.opening_reference_locale],text=True,timeout=10)
                    (run/'opening-guard.json').write_text(guard)
                    with (run/'advance-stderr.txt').open('w') as errors:
                        action=subprocess.check_output([str(advance_helper),str(proc.pid),str(run/'opening-guard.json')],stderr=errors,text=True,timeout=45)
                    (run/'advance-action.json').write_text(action)
                    time.sleep(3)
                    if proc.poll() is not None:raise RuntimeError('Game exited during progression probe')
                    capture_frame(run/'after-advance.png')
                else:
                    # No input here: the following intro guard must prove this exact state.
                    (run/'after-advance.png').write_bytes((run/'native-window.png').read_bytes())
                    state['openingTransition']='already at reviewed intro; no opening key sent'
                state['progression']='next-state capture pending visual review'
                if sample_binding:
                    guard=inspect_sample(run/'after-advance.png',proc.pid,sample_binding,runtime)
                    receipt=run/'sample-guard.json';receipt.write_text(json.dumps(guard,indent=2)+'\n')
                    action=subprocess.check_output([str(advance_helper),str(proc.pid),str(receipt)],text=True,timeout=45)
                    (run/'sample-advance-action.json').write_text(action)
                    time.sleep(3)
                    if proc.poll() is not None:raise RuntimeError('Game exited during sample continuation')
                    capture_frame(run/'sample-menu.png')
                    state['sampleContinuation']='menu capture pending visual review'
                    if args.enter_sample_game or args.enter_sample_chapter:
                        from PIL import Image
                        from tools.probe_menu_guard import compare_menu
                        reference=ROOT/sample_binding['menuReferenceFrame']
                        expected=sample_binding['menuReferenceSha256']
                        core.require(sha(reference.read_bytes())==expected,'Reviewed English menu reference changed')
                        with Image.open(run/'sample-menu.png') as frame,Image.open(reference) as ref:
                            metrics=compare_menu(frame,ref,0)
                        receipt=run/'sample-menu-guard.json'
                        receipt.write_text(json.dumps(dict(status='passed',pid=proc.pid,stateKey='ru-menu-newgame' if args.enter_sample_chapter else 'sample-menu-enter',referenceSha256=expected,**metrics)))
                        action=subprocess.check_output([str(advance_helper),str(proc.pid),str(receipt)],text=True,timeout=45)
                        (run/'sample-game-action.json').write_text(action)
                        time.sleep(5)
                        capture_frame(run/'sample-game.png')
                        state['sampleGameEntry']='capture pending visual review'
                        if args.enter_sample_chapter:
                            with Image.open(run/'sample-game.png') as frame,Image.open(reference) as ref:
                                metrics=compare_menu(frame,ref,1)
                            receipt=run/'sample-chapter-menu-guard.json'
                            receipt.write_text(json.dumps(dict(status='passed',pid=proc.pid,stateKey='sample-menu-enter',**metrics)))
                            action=subprocess.check_output([str(advance_helper),str(proc.pid),str(receipt)],text=True,timeout=45)
                            (run/'sample-chapter-menu-action.json').write_text(action)
                            time.sleep(3)
                            capture_frame(run/'sample-chapter-strip.png')
                            from tools.probe_chapter_guard import compare_chapters
                            with Image.open(run/'sample-chapter-strip.png') as frame:
                                metrics=compare_chapters(frame,0)
                            receipt=run/'sample-chapter-next-guard.json'
                            receipt.write_text(json.dumps(dict(status='passed',pid=proc.pid,stateKey='chapter-strip-right',**metrics)))
                            action=subprocess.check_output([str(advance_helper),str(proc.pid),str(receipt)],text=True,timeout=45)
                            (run/'sample-chapter-next-action.json').write_text(action)
                            time.sleep(2)
                            capture_frame(run/'sample-chapter-selected.png')
                            with Image.open(run/'sample-chapter-selected.png') as frame:
                                metrics=compare_chapters(frame,1)
                            receipt=run/'sample-chapter-guard.json'
                            receipt.write_text(json.dumps(dict(status='passed',pid=proc.pid,stateKey='chapter-strip-enter',**metrics)))
                            action=subprocess.check_output([str(advance_helper),str(proc.pid),str(receipt)],text=True,timeout=45)
                            (run/'sample-chapter-action.json').write_text(action)
                            time.sleep(5)
                            capture_frame(run/'sample-chapter.png')
                            state['sampleChapterEntry']='capture pending visual review'

                if args.advance_to_main_menu:
                    guard=subprocess.check_output(['/Users/antonkrutov/Desktop/This is police/.venv-localization/bin/python',str(ROOT/'tools/probe_opening_guard.py'),str(run/'after-advance.png'),'--pid',str(proc.pid),'--reference-locale','ru','--state','beelzebub-intro'],text=True,timeout=10)
                    (run/'intro-guard.json').write_text(guard)
                    action=subprocess.check_output([str(advance_helper),str(proc.pid),str(run/'intro-guard.json')],text=True,timeout=45)
                    (run/'intro-advance-action.json').write_text(action)
                    time.sleep(3)
                    if proc.poll() is not None:raise RuntimeError('Game exited during menu progression')
                    capture_frame(run/'main-menu.png')
                    state['menuProgression']='menu capture pending visual review'
                    if args.open_chapter_selection:
                        for selection, frame_name, output_name in [(0,'main-menu.png','chapters-highlighted.png'),(1,'chapters-highlighted.png','chapter-selection.png')]:
                            guard=subprocess.check_output(['/Users/antonkrutov/Desktop/This is police/.venv-localization/bin/python',str(ROOT/'tools/probe_menu_guard.py'),str(run/frame_name),'--pid',str(proc.pid),'--selection',str(selection)],text=True,timeout=10)
                            receipt=run/f'menu-guard-{selection}.json';receipt.write_text(guard)
                            action=subprocess.check_output([str(advance_helper),str(proc.pid),str(receipt)],text=True,timeout=45)
                            (run/f'menu-action-{selection}.json').write_text(action)
                            time.sleep(3)
                            if proc.poll() is not None:raise RuntimeError('Game exited during chapter navigation')
                            capture_frame(run/output_name)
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
                                capture_frame(previous)
                            state['chapterTitles']={'captures':args.chapter_title_steps+1,'direction':args.chapter_title_direction,'status':'pending visual review; title captures do not establish chapter entry'}
                            if args.enter_selected_chapter:
                                selected=(args.chapter_title_steps*delta)%11
                                guard=subprocess.check_output(['/Users/antonkrutov/Desktop/This is police/.venv-localization/bin/python',str(ROOT/'tools/probe_chapter_guard.py'),str(previous),'--pid',str(proc.pid),'--selection',str(selected),'--direction','enter'],text=True,timeout=10)
                                receipt=run/'chapter-entry-guard.json';receipt.write_text(guard)
                                action=subprocess.check_output([str(advance_helper),str(proc.pid),str(receipt)],text=True,timeout=45)
                                (run/'chapter-entry-action.json').write_text(action)
                                time.sleep(6)
                                if proc.poll() is not None:raise RuntimeError('Game exited during chapter entry')
                                capture_frame(run/'chapter-entered.png')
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
                                    capture_frame(previous)
                                state['examtakerIntro']={'steps':args.examtaker_intro_steps,'status':'capture pending semantic and visual review'}
                                if args.phase1_first_move:
                                    guard=subprocess.check_output(['/Users/antonkrutov/Desktop/This is police/.venv-localization/bin/python',str(ROOT/'tools/probe_phase1_guard.py'),str(previous),'--pid',str(proc.pid)],text=True,timeout=10)
                                    receipt=run/'phase1-move-guard.json';receipt.write_text(guard)
                                    action=subprocess.check_output([str(advance_helper),str(proc.pid),str(receipt)],text=True,timeout=45)
                                    (run/'phase1-move-action.json').write_text(action)
                                    time.sleep(2)
                                    if proc.poll() is not None:raise RuntimeError('Game exited during phase-one movement')
                                    capture_frame(run/'phase1-after-move.png')
                                    state['phase1Move']='capture pending semantic and visual review'
        else:
            with (run/'oculix.log').open('wb') as log:
                result=subprocess.run(['/opt/homebrew/opt/openjdk@17/bin/java','-jar','/Users/antonkrutov/Applications/Oculix/oculixide-4.0.0-macos.jar','-c','-r',str(ROOT/'tools/renderer_probe.sikuli'),'--',str(proc.pid),str(run)],stdout=log,stderr=subprocess.STDOUT,timeout=45)
            state['captureExitCode']=result.returncode
        state['status']='capture-pending-review' if state['captureExitCode']==0 and (run/'capture.json').exists() else 'capture-failed'
except Exception as error:
    state['status']='failed';state['error']=str(error)
    # Observe only this live child before cleanup, without sending more input.
    # Diagnostic failures must never prevent restoration of the preview.
    if proc is not None and proc.poll() is None:
        state['failureDiagnostics']={}
        for name,command,timeout in [
            ('failure-windows',['/usr/bin/swift',str(ROOT/'tools/probe_window_inventory.swift'),str(proc.pid)],45),
            ('failure-sample',['/usr/bin/sample',str(proc.pid),'1','1','-file',str(run/'failure-stack.txt')],45),
        ]:
            try:
                with (run/(name+'.txt')).open('w') as output:
                    result=subprocess.run(command,stdout=output,stderr=subprocess.STDOUT,timeout=timeout)
                state['failureDiagnostics'][name]={'returncode':result.returncode}
            except Exception as diagnostic_error:
                state['failureDiagnostics'][name]={'error':str(diagnostic_error)}
finally:
    if proc is not None and proc.poll() is None:
        proc.terminate()
        try:proc.wait(timeout=10)
        except subprocess.TimeoutExpired:proc.kill();proc.wait(timeout=5)
    state['processExitCode']=None if proc is None else proc.poll()
    if pair_swap:
        state['restoration']='passed' if pair_swap.restore() else 'blocked: dialogue pair restoration incomplete; backups retained'
    elif bundle_swap:
        state['restoration']='passed' if bundle_swap.restore() else 'blocked: bundle restoration incomplete; backups retained'
    elif target.read_bytes()==probe:
        core.atomic_write(target,original)
        state['restoration']='passed' if target.read_bytes()==original else 'failed'
    else:state['restoration']='blocked: preview changed externally; backup retained'
    if font_target is not None:
        if font_target.read_bytes() in (font_original,font_payload):
            core.atomic_write(font_target,font_original)
            state['fontPatch']['restoration']='passed' if font_target.read_bytes()==font_original else 'failed'
        else:state['fontPatch']['restoration']='blocked: font asset changed externally; backup retained'
    if settings_swap:
        state['settingsRestoration']='passed' if settings_swap.restore() else 'blocked: settings restoration incomplete'
    for repair_target,before,after,item in repairs:
        if repair_target.read_bytes() in (before,after):
            core.atomic_write(repair_target,before)
            item['restoration']='passed' if repair_target.read_bytes()==before else 'failed'
        else:item['restoration']='blocked: repair target changed externally; backup retained'
    record()
print(json.dumps(state))
raise SystemExit(0 if state['status']=='capture-pending-review' and state['restoration']=='passed' and state.get('settingsRestoration','passed')=='passed' and state.get('fontPatch',{}).get('restoration','passed')=='passed' and all(r['restoration']=='passed' for r in state['originalRepairs']) else 1)
