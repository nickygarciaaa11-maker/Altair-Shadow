#!/usr/bin/env python3
"""Build unsigned version 10.11 from verified distribution 10.10 and neural overlay."""
import argparse, hashlib, pathlib, struct, zipfile, subprocess, copy, json
p=argparse.ArgumentParser()
p.add_argument('base',type=pathlib.Path);p.add_argument('overlay',type=pathlib.Path);p.add_argument('out',type=pathlib.Path)
a=p.parse_args()
def digest(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
assert digest(a.base)=='65e70cbbee07abe1f6ef474e1f488626040f203e327837009b5f9698e61e09f3'
assert digest(a.overlay)=='275ff0649b27b1dc7b5fdd846006861b9d99723c39647c5651717bebee652f25'
def manifest_update(b):
 # Known Android AXML string pool and typed attribute from the validated base.
 d=bytearray(b)
 old='10.10'.encode('utf-16-le');new='10.11'.encode('utf-16-le')
 assert d.count(old)==1 and struct.unpack_from('<I',d,2728)[0]==38
 pos=d.index(old);d[pos:pos+len(old)]=new
 struct.pack_into('<I',d,2728,39)
 return bytes(d)
def update_js(b):
 s=b.decode()
 assert s.count("const current74='10.10'")==1
 s=s.replace("const current74='10.10'","const current74='10.11'")
 old="panel74()+'</div>'+box('<h3>10.5"
 new="panel74()+'</div>'+neural1011Panel()+box('<h3>10.5"
 assert s.count(old)==1
 s=s.replace(old,new)
 s += """
const neural1011Languages=[['en','Inglés'],['es','Español'],['pt','Portugués'],['fr','Francés'],['it','Italiano'],['ja','Japonés'],['ko','Coreano'],['zh','Mandarín']]
function neural1011Panel(){
 return box('<h2>Voces neuronales</h2><p>Escucha las muestras sin internet. Primera fase: nuevas narraciones de El sendero del valle.</p>'+neural1011Languages.map(([id,label])=>b('▶ '+label,"playNeural1011('"+id+"')",'soft')).join('')+b('■ Detener','halt()','soft'))
}
function playNeural1011(id){
 if(!neural1011Languages.some(v=>v[0]===id))return;
 halt();const a=player=new Audio('tts-neural-samples/'+id+'.mp3');a.play().catch(()=>{if(player===a)msg('No se pudo reproducir la muestra.')})
}
"""
 return s.encode()
with zipfile.ZipFile(a.base) as base, zipfile.ZipFile(a.overlay) as over:
 assert base.testzip() is None and over.testzip() is None
 changes={n:over.read(n) for n in over.namelist()}
 assert all(n.startswith('assets/') for n in changes)
 assert len([n for n in changes if n.startswith('assets/read103/') and n.endswith('.mp3')])==28
 assert len([n for n in changes if n.startswith('assets/tts-neural-samples/') and n.endswith('.mp3')])==8
 changes['AndroidManifest.xml']=manifest_update(base.read('AndroidManifest.xml'))
 changes['assets/releases.js']=update_js(base.read('assets/releases.js'))
 for n in ['assets/read103.js','assets/releases.js']:
  subprocess.run(['node','--check','-'],input=changes[n],check=True)
 a.out.parent.mkdir(parents=True,exist_ok=True)
 with zipfile.ZipFile(a.out,'w') as out:
  def add(info,data):
   info=copy.copy(info);info.extra=b''
   # Align all stored entries to 4 bytes; a subsequent official zipalign check is still required.
   if info.compress_type==zipfile.ZIP_STORED:
    hdr=out.fp.tell()+30+len(info.filename.encode('utf-8'))
    pad=(-hdr)%4
    if pad:info.extra=struct.pack('<HH',0xd935,pad)+bytes(pad)
   out.writestr(info,data)
  for info in base.infolist():
   if info.filename.startswith('META-INF/'):continue
   add(info,changes.pop(info.filename,base.read(info.filename)))
  for name,data in sorted(changes.items()):
   info=zipfile.ZipInfo(name,date_time=(2026,12,26,18,0,0));info.compress_type=zipfile.ZIP_STORED
   add(info,data)
with zipfile.ZipFile(a.out) as z,zipfile.ZipFile(a.base) as orig,zipfile.ZipFile(a.overlay) as o:
 assert z.testzip() is None
 assert not any(n.startswith('META-INF/') for n in z.namelist())
 altered=[n for n in orig.namelist() if n in z.namelist() and orig.read(n)!=z.read(n)]
 assert set(altered)==({'AndroidManifest.xml','assets/releases.js'}|set(o.namelist())&set(orig.namelist()))
 assert all(z.read(n)==o.read(n) for n in o.namelist())
 assert struct.unpack_from('<I',z.read('AndroidManifest.xml'),2728)[0]==39
 assert '10.11'.encode('utf-16-le') in z.read('AndroidManifest.xml')
 assert b"const current74='10.11'" in z.read('assets/releases.js')
 with a.out.open('rb') as f:
  for i in z.infolist():
   if i.compress_type==0:
    f.seek(i.header_offset+26);fn,extra=struct.unpack('<HH',f.read(4))
    assert (i.header_offset+30+fn+extra)%4==0,i.filename
 print(json.dumps({'version':'10.11','versionCode':39,'package':'app.altair.nicky.plus5','existing_files_modified':len(altered),'new_files':len(set(z.namelist())-set(orig.namelist())),'replaced_mp3':28,'samples':8,'sha256':digest(a.out),'signed':False},indent=2))
