"""Expose the original settings widget for isolated renderer diagnostics only.

This bypasses navigation, not font/layout consumers. Never ship this scene.
"""
from pathlib import Path
import UnityPy
import struct
from helltaker_localization import core


def build(original):
    manifest = core.read_json(core.PROJECT/'evidence/unity-discovery-v2/source-files.json')
    core.require(core.sha(original) == manifest['level0']['sha256'], 'Settings scene source changed')
    asset = next(o.assets_file for o in UnityPy.load(original).objects)
    before = {pid: obj.get_raw_data() for pid, obj in asset.objects.items()}
    widget = asset.objects[14].read_typetree()
    core.require(widget['m_Name'] == 'title' and widget['m_IsActive'] is False, 'Settings widget identity changed')
    inventory = core.read_json(core.PROJECT/'evidence/scene-fields-v2/objects.json')
    pause = next(row for row in inventory if row['id']=='level0:411')
    core.require(pause['class']=='pauseMenu' and pause['fields']['menu']['pathId']==14 and
                 [row['pathId'] for row in pause['fields']['volumeText']]==[481,482], 'Settings consumer binding changed')
    widget['m_IsActive'] = True
    asset.objects[14].save_typetree(widget)
    parent = asset.objects[24].read_typetree()
    core.require(parent['m_Name']=='pauseMenu' and parent['m_IsActive'] is False, 'Settings parent identity changed')
    parent['m_IsActive'] = True
    asset.objects[24].save_typetree(parent)
    # The normally dormant title-scene widget has two unbound button slots.
    # Its Start method iterates the whole array before loading volume values.
    # Remove only that null tail in this diagnostic; retain all five real buttons.
    buttons=pause['fields']['buttonText']
    core.require([r['pathId'] for r in buttons]==[476,477,475,430,474,0,0], 'Dormant button bindings changed')
    old=struct.pack('<i',7)+b''.join(struct.pack('<iq',r['fileId'],r['pathId']) for r in buttons)
    new=struct.pack('<i',5)+old[4:4+5*12]
    raw=asset.objects[411].get_raw_data()
    core.require(core.sha(raw)==pause['sha256'] and raw.count(old)==1,'Dormant button array not uniquely bound')
    asset.objects[411].set_raw_data(raw.replace(old,new))
    payload = asset.save()
    after = next(o.assets_file for o in UnityPy.load(payload).objects)
    core.require(set(before)==set(after.objects), 'Settings scene inventory changed')
    core.require(set(pid for pid,obj in after.objects.items() if obj.get_raw_data()!=before[pid])=={14,24,411}, 'Unexpected settings scene mutation')
    core.require(after.objects[14].read_typetree()==widget, 'Settings widget readback changed')
    core.require(after.objects[24].read_typetree()==parent, 'Settings parent readback changed')
    return payload
