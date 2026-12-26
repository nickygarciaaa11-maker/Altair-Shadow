#!/usr/bin/env python3
"""Create a verified assets-only overlay. Doesn't modify or sign the original APK."""
import argparse, pathlib, zipfile, json, re, subprocess, hashlib
p=argparse.ArgumentParser()
p.add_argument('apk',type=pathlib.Path);p.add_argument('generated',type=pathlib.Path)
p.add_argument('overlay',type=pathlib.Path)
a=p.parse_args()
with zipfile.ZipFile(a.apk) as base:
 names=set(base.namelist()); js=base.read('assets/read103.js').decode()
 assets={}
 for f in (a.generated/'assets').rglob('*.mp3'):
  name=f.relative_to(a.generated).as_posix()
  if name not in names:raise ValueError('Unknown original path: '+name)
  subprocess.run(['ffmpeg','-v','error','-i',str(f),'-f','null','-'],check=True)
  assets[name]=f.read_bytes()
 # Only bypass the old complete English-book MP3 when all four new lines exist.
 ids=sorted({int(m.group(1)) for name in assets if (m:=re.fullmatch(r'assets/read103/en-r(\d+)-[0-3]\.mp3',name)) and all(f'assets/read103/en-r{m.group(1)}-{j}.mp3' in assets for j in range(4))})
 old="if(L!=='en'||phone110()||!c)return lineRead103(0,true);"
 new="if(L!=='en'||phone110()||!c||"+json.dumps(ids)+".includes(r.i))return lineRead103(0,true);"
 if js.count(old)!=1:raise ValueError('Unsupported reading implementation')
 js=js.replace(old,new)
 subprocess.run(['node','--check','-'],input=js.encode(),check=True)
 assets['assets/read103.js']=js.encode()
 # Spanish is a sample, not a new course or an existing path.
 for f in (a.generated/'samples').glob('*.mp3'):
  assets['assets/tts-neural-samples/'+f.name]=f.read_bytes()
 assets['assets/tts-neural-samples/README.txt']=b'Experimental narration samples; not yet a course UI. No cloning. Accent and listening acceptance pending.\n'
 a.overlay.parent.mkdir(parents=True,exist_ok=True)
 with zipfile.ZipFile(a.overlay,'w',compression=zipfile.ZIP_DEFLATED) as out:
  for name,content in sorted(assets.items()):out.writestr(name,content)
 with zipfile.ZipFile(a.overlay) as out:
  assert out.testzip() is None and set(out.namelist())==set(assets)
 print(json.dumps({'overlay_files':len(assets),'replaced_mp3':sum(n in names and n.endswith('.mp3') for n in assets),'english_sequential_stories':ids,'sha256':hashlib.sha256(a.overlay.read_bytes()).hexdigest()},indent=2))
