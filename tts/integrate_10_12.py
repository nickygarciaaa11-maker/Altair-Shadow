#!/usr/bin/env python3
"""Integrate validated replacement MP3s, preserve APK layout and original signature workflow.
Without --candidate, refuse an incomplete corpus. Never sign with a different key."""
import argparse,json,zipfile, pathlib,struct,subprocess,copy,hashlib,collections
P=argparse.ArgumentParser();P.add_argument('base',type=pathlib.Path);P.add_argument('audio',type=pathlib.Path);P.add_argument('map',type=pathlib.Path);P.add_argument('out',type=pathlib.Path);P.add_argument('--candidate',action='store_true');a=P.parse_args()
m=json.loads(a.map.read_text());available={p for p in m if (a.audio/p).is_file()};missing=set(m)-available
assert (a.candidate or not missing),f'missing {len(missing)} audio files'
assert {'voice107/a0009.mp3','voice107/a0353.mp3'}<=available
def normalized(t):return ' '.join(t.strip().split())
idx={}
for p in sorted(available):l,t=m[p];idx.setdefault(l,{})[normalized(t)]=p
jsregistry='\nconst neural121Files=new Set('+json.dumps(sorted(available))+');\nconst neural121Index='+json.dumps(idx,ensure_ascii=False,separators=(',',':'))+';\n'
jsregistry+="""
function neural121Find(t,l){return typeof t==='string'&&neural121Index[l]?.[t.trim().replace(/\\s+/g,' ')]||''}
function neural121Available(path){return neural121Files.has(path)}
function neural121Play(path,t,r,l,repeats=1){halt();const stamp=seq,a=player=new Audio(path);a.preservesPitch=true;a.webkitPreservesPitch=true;a.playbackRate=Math.max(.5,Math.min(2,r||1));let remaining=Math.max(1,repeats);a.onended=()=>{if(stamp===seq&&--remaining>0){a.currentTime=0;a.play().catch(()=>msg('No se pudo repetir el MP3.'))}};a.play().catch(()=>{if(stamp===seq)msg('No se pudo reproducir la grabación neuronal. Intenta nuevamente.')})}
"""
def replace(s,old,new):
 assert s.count(old)==1,old
 return s.replace(old,new)
changes={}
with zipfile.ZipFile(a.base) as base:
 assert hashlib.file_digest(a.base.open('rb'),'sha256').hexdigest()=='904091be963a566126a806e1e21b26e87644cbb45aea24db433076f294460cc9'
 manifest=bytearray(base.read('AndroidManifest.xml'));assert struct.unpack_from('<I',manifest,2728)[0]==39
 struct.pack_into('<I',manifest,2728,40 if a.candidate else 41)
 if not a.candidate:
  old='10.11'.encode('utf-16-le');new='10.12'.encode('utf-16-le');assert manifest.count(old)==1;manifest[manifest.index(old):manifest.index(old)+len(old)]=new
 changes['AndroidManifest.xml']=bytes(manifest)
 def js(f,editing):
  s=base.read('assets/'+f).decode();s=editing(s);subprocess.run(['node','--check','-'],input=s.encode(),check=True);changes['assets/'+f]=s.encode()
 js('v9.js',lambda s:replace(s," if(t&&custom78(lang))return speak6(t,r,lang)"," const neuralPath=neural121Available(path)?path:neural121Find(t,lang);if(neuralPath)return neural121Play(neuralPath,t,r,lang);\n if(t&&custom78(lang))return speak6(t,r,lang)")+jsregistry)
 js('lab.js',lambda s:replace(s," halt();if(!t)return\n let ca="," halt();if(!t)return\n const neuralPath=!force&&neural121Find(t,lang);if(neuralPath)return neural121Play(neuralPath,t,r,lang,repeats);\n let ca="))
 js('coach.js',lambda s:replace(s," if(custom78(L)){let t="," if(neural121Available(audioPath(n))){S.plays++;save();return neural121Play(audioPath(n),'',speed||S.speed||1,L,times)}\n if(custom78(L)){let t="))
 js('voice8.js',lambda s:replace(s," if(!item.path||custom78(item.lang))return speak6(item.text,rate,item.lang)"," const neuralPath=neural121Available(item.path)?item.path:neural121Find(item.text,item.lang);if(neuralPath)return neural121Play(neuralPath,item.text,rate,item.lang);\n if(!item.path||custom78(item.lang))return speak6(item.text,rate,item.lang)"))
 js('read103.js',lambda s:replace(replace(s,"if(path&&!phone110())mp3();else useDevice()","if(path&&(neural121Available(path)||!phone110()))mp3();else useDevice()"),"if(L!=='en'||phone110()||!c||[12].includes(r.i))return lineRead103(0,true);","if(L!=='en'||phone110()||!c||[12].includes(r.i)||x.lines.every((_,j)=>neural121Available(pathRead103(r.i,j))))return lineRead103(0,true);"))
 def rel(s):
  if not a.candidate:s=replace(s,"const current74='10.11'","const current74='10.12'")
  return s.replace('Primera fase: nuevas narraciones de El sendero del valle.',f"{'Prueba de voces (no es la actualización pública).' if a.candidate else 'Voces neuronales integradas.'} {len(available)} clips nuevos; inglés norteamericano. Los acentos dependen del modelo.")
 js('releases.js',rel)
 for p in available:changes['assets/'+p]=(a.audio/p).read_bytes()
 if not a.candidate:
  from derived import derived
  derived(base,a.audio,m,changes)
 with zipfile.ZipFile(a.out,'w') as out:
  def add(info,data):
   info=copy.copy(info);info.extra=b''
   if info.compress_type==zipfile.ZIP_STORED:
    hdr=out.fp.tell()+30+len(info.filename.encode('utf-8'));pad=(-hdr)%4
    if pad:info.extra=struct.pack('<HH',0xd935,pad)+bytes(pad)
   out.writestr(info,data)
  for info in base.infolist():
   if info.filename.startswith('META-INF/'):continue
   # Legacy 'audio/' was superseded by route/convo/words and has no playback references.
   if not a.candidate and (info.filename.startswith('assets/audio/') or info.filename in ['assets/voices/seoulen3.mp3','assets/voices/seoulen4.mp3','assets/voices/seoulen5.mp3']):continue
   add(info,changes.pop(info.filename,base.read(info.filename)))
  for name,data in sorted(changes.items()):
   info=zipfile.ZipInfo(name,date_time=(2026,12,26,18,0,0));info.compress_type=zipfile.ZIP_STORED;add(info,data)
with zipfile.ZipFile(a.out) as z:
 assert z.testzip() is None
 for p in available:assert z.read('assets/'+p)==(a.audio/p).read_bytes()
 print(json.dumps({'candidate':a.candidate,'audio_files':len(available),'remaining_mapped':len(missing),'by_language':collections.Counter(m[p][0] for p in available),'sha256':hashlib.file_digest(a.out.open('rb'),'sha256').hexdigest()}))
