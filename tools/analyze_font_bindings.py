#!/usr/bin/env python3
"""Resolve renderer font pointers and inspect embedded cmaps without game writes.

This is static evidence only. Missing embedded glyphs may still render via OS
fallback; a cmap match does not establish shaping, layout or progression.
"""
from pathlib import Path
from io import BytesIO
import argparse,json,hashlib
import UnityPy
from fontTools.ttLib import TTFont
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from inventory_unity_assets import ui_text
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('--data-root',type=Path,required=True)
ap.add_argument('--output',type=Path,required=True)
args=ap.parse_args()
if args.output.exists():raise ValueError('Retain previous evidence; choose a new output')
root=args.data_root.resolve()
if root==args.output.resolve() or root in args.output.resolve().parents:raise ValueError('Output must be outside game data')
env=UnityPy.load(str(root))
fonts={};bindings=[];failures=[]
for o in env.objects:
 if o.type.name=='Font':
  t=o.read_typetree();raw=bytes(t['m_FontData']);f=TTFont(BytesIO(raw));cmap=f.getBestCmap() or {};key=Path(o.assets_file.name).name+':'+str(o.path_id)
  fonts[key]={'name':t['m_Name'],'fontNames':t['m_FontNames'],'fallbackFonts':t['m_FallbackFonts'],'embeddedSha256':hashlib.sha256(raw).hexdigest(),'unicodeCoverage':set(cmap),'bindings':0}
for o in env.objects:
 try:
  font=None;renderer=o.type.name
  if renderer=='MonoBehaviour':
   head=o.parse_monobehaviour_head();s=head.m_Script.deref().read()
   if (s.m_Namespace,s.m_ClassName)!=('UnityEngine.UI','Text'):continue
   renderer='UnityEngine.UI.Text';field=ui_text(o.get_raw_data());ref=field['font'];fid,pid=ref['fileId'],ref['pathId']
  elif renderer=='TextMesh':
   t=o.read_typetree();ref=t['m_Font'];fid,pid=ref['m_FileID'],ref['m_PathID']
  else:continue
  if pid:
   asset=Path(o.assets_file.name).name if fid==0 else Path(o.assets_file.externals[fid-1].path).name
   font=asset+':'+str(pid)
   assert font in fonts,font
   fonts[font]['bindings']+=1
  bindings.append({'id':Path(o.assets_file.name).name+':'+str(o.path_id),'renderer':renderer,'font':font})
 except Exception as err:failures.append({'asset':o.assets_file.name,'pathId':o.path_id,'error':str(err)})
probes=json.loads(Path('evidence/feasibility-matrix.json').read_text())['locales']
ru=json.loads(Path('translations/ru/translation.json').read_text());ru_text=''.join(x['text'] for x in ru['translations'].values())
for font in fonts.values():
 covered=font.pop('unicodeCoverage');font['unicodeCount']=len(covered)
 font['syntheticProbeGlyphs']=[{'locale':p['locale'],'missingCharacters':''.join(sorted({c for c in p['sample'] if not c.isspace() and ord(c) not in covered})), 'boundary':'Embedded cmap coverage only; not runtime/fallback/shaping acceptance'} for p in probes]
 font['russianDraftMissingCharacters']=''.join(sorted({c for c in ru_text if not c.isspace() and ord(c) not in covered}))
result={'schemaVersion':1,'status':'static binding and embedded cmap analysis; no overall script feasibility claim','fonts':fonts,'bindings':bindings,'failures':failures,'renderers':len(bindings),'russianRuntimeEvidence':'evidence/ru/launch-fixed.json','fallbackBoundary':'Russian glyphs visibly render despite embedded cmap gaps; actual OS fallback face not instrumented. No extrapolation to other locales.'}
result['scriptSha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
result['gameWrites']=False
args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'fonts':{k:{'name':v['name'],'bindings':v['bindings'],'unicodeCount':v['unicodeCount']} for k,v in fonts.items()},'renderers':len(bindings),'failures':failures}))
