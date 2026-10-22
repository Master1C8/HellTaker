"""Read-only audio/resource bindings and bounded dialogue timing review."""
import argparse
import json
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import UnityPy
from helltaker_localization import core
from tools.inspect_scene_entrypoints import references


def methods(il):
    result={}
    for block in il.split('\nMETHOD ')[1:]:
        name,_,body=block.partition('\n')
        core.require(name not in result,'Duplicate qualified method')
        result[name]=body
    return result


def timing_contract(il):
    bodies=methods(il)
    name='GoalSprite+<Dialogue>d__58::MoveNext'
    body=bodies[name]
    core.require('stfld waitingForInput' in body and 'stfld waitingForChoice' in body,
                 'Dialogue completion contract changed')
    core.require('ldfld animationTime' in body and 'WaitForSeconds::.ctor' in body,
                 'Animation timing contract changed')
    audio_calls={k:[line for line in v.splitlines() if 'AudioSource::' in line or 'AudioClip::' in line]
                 for k,v in bodies.items() if 'AudioSource::' in v or 'AudioClip::' in v}
    forbidden=('AudioClip::get_length','AudioSource::get_time','AudioSource::get_timeSamples')
    core.require(not any(token in il for token in forbidden),'Audio duration/cursor consumer requires renewed review')
    playing={k for k,v in bodies.items() if 'AudioSource::get_isPlaying' in v}
    core.require(playing=={'Manager::SinMuter'},'Audio completion consumer scope changed')
    return dict(dialogueMethod=name,dialogueMethodSha256=core.sha(body.encode()),
                dialogueTiming='Fixed 0.2/0.4 second UI waits and serialized animationTime; then waitingForInput or waitingForChoice. No audio-length or cursor dependency in this assembly.',
                audioPlaybackStateConsumer='Manager::SinMuter only: pause/unpause effects when muting the machine.',
                audioCalls=audio_calls,
                reviewBoundary='Full Dialogue coroutine and audio manager paths inspected. No listening or lyric/voice-content classification is claimed.')


def inspect(root):
    root=Path(root)
    files=core.read_json(core.PROJECT/'evidence/unity-discovery-v2/source-files.json')
    for name,row in files.items():
        core.require(core.sha(core.checked_path(root,name).read_bytes())==row['sha256'],'Native source changed: '+name)
    il_path=core.PROJECT/'evidence/scene-fields-v2/all-game-qualified-v2.il.txt'
    literals=core.read_json(core.PROJECT/'resources/managed-literals.json')
    core.require(core.sha(il_path.read_bytes())==literals['ilSha256'],'IL/source binding changed')
    timing=timing_contract(il_path.read_text())
    env=UnityPy.load(str(root))
    objects={f'{Path(o.assets_file.name).name}:{o.path_id}':o for o in env.objects}
    core.require(len(objects)==len(env.objects),'Duplicate native object identity')
    def resolve(obj,file_id,path_id):
        name=Path(obj.assets_file.name).name
        if file_id:
            core.require(0<file_id<=len(obj.assets_file.externals),'Invalid external reference')
            name=Path(obj.assets_file.externals[file_id-1].path.replace('\\','/')).name
        return f'{name}:{path_id}'
    clips={}
    for key,obj in sorted(objects.items()):
        if obj.type.name!='AudioClip':continue
        tree=obj.read_typetree();resource=tree['m_Resource'];name=resource['m_Source']
        core.require(name in files,'Unmanifested audio resource: '+name)
        raw=core.checked_path(root,name).read_bytes();start=resource['m_Offset'];size=resource['m_Size']
        core.require(start>=0 and size>0 and start+size<=len(raw),'Invalid streamed audio range')
        clips[key]=dict(name=tree['m_Name'],objectSha256=core.sha(obj.get_raw_data()),
                        durationSeconds=tree['m_Length'],channels=tree['m_Channels'],frequency=tree['m_Frequency'],
                        resource=dict(path=name,offset=start,size=size,fileSha256=files[name]['sha256'],
                                      payloadSha256=core.sha(raw[start:start+size])))
    audio_sources=[]
    for key,obj in sorted(objects.items()):
        if obj.type.name!='AudioSource':continue
        tree=obj.read_typetree();ref=tree['m_audioClip']
        target=resolve(obj,ref['m_FileID'],ref['m_PathID']) if ref['m_PathID'] else None
        core.require(target is None or target in clips,'Unresolved AudioSource clip')
        audio_sources.append(dict(id=key,sha256=core.sha(obj.get_raw_data()),clip=target,
                                  loop=tree['Loop'],playOnAwake=tree['m_PlayOnAwake']))
    decoded_path=core.PROJECT/'evidence/scene-fields-v2/objects.json'
    decoded=core.read_json(decoded_path);custom=[]
    for row in decoded:
        obj=objects[row['id']]
        core.require(core.sha(obj.get_raw_data())==row['sha256'],'Decoded component changed')
        for field,ref in references(row['fields']):
            if not ref['pathId']:continue
            target=resolve(obj,ref['fileId'],ref['pathId'])
            if target in clips:custom.append(dict(id=row['id'],className=row['class'],field=field,clip=target))
    return dict(schemaVersion=1,status='static-audio-binding-and-dialogue-timing-reviewed',
                inputSha256={str(p.relative_to(core.PROJECT)):core.sha(p.read_bytes()) for p in
                             [il_path,decoded_path,core.PROJECT/'evidence/unity-discovery-v2/source-files.json']},
                recipeSha256=core.sha(Path(__file__).read_bytes()),verifiedNativeFiles=len(files),
                clips=clips,audioSources=audio_sources,customClipReferences=custom,timing=timing,
                videoObjects=[k for k,o in objects.items() if o.type.name in ('VideoClip','MovieTexture')],
                policy='Preserve original audio objects, streamed bytes, references and timing fields. No dubbing or audio replacement is introduced.',
                limits=['Clip names are metadata, not proof of absence of speech or lyrics.',
                        'Runtime audibility and listening review not performed; no synchronized subtitle/dubbing claim.',
                        'No additional media outside the supported native source manifest is certified by this report.'],gameWrites=False)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--data-root',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();core.require(not a.output.exists() and a.data_root.resolve() not in a.output.resolve().parents,'Choose a new report outside game data')
    report=inspect(a.data_root);core.atomic_write(a.output,core.json_bytes(report))
    print(json.dumps(dict(clips=len(report['clips']),audioSources=len(report['audioSources']),
                          customReferences=len(report['customClipReferences']),videoObjects=len(report['videoObjects']),gameWrites=False)))
