"""Verified named-file patch. No signing secrets; references only immutable-by-hash public bytes."""
import hashlib,gzip,struct,json,zipfile,pathlib,sys,urllib.request,concurrent.futures,time
MAGIC=b'ALTAIRNAMED2\n'
SITE='https://altair-shadow-nicky.resourcefulbegonia2048.chatgpt.site/'
def sha(b):return hashlib.sha256(b).hexdigest()
def literal(f,b):
 if b:f.write(b'L'+struct.pack('<Q',len(b))+b)
def ref(f,kind,n,b):
 q=json.dumps([n,len(b),sha(b)],separators=(',',':')).encode()
 f.write(kind+struct.pack('<I',len(q))+q)
def make(oldsource,new,site,base_sha,out):
 data=pathlib.Path(new).read_bytes()
 source=zipfile.ZipFile(oldsource);z=zipfile.ZipFile(new);count=[0,0,0];cursor=0
 with gzip.open(out,'wb',compresslevel=6) as f:
  f.write(MAGIC+bytes.fromhex(base_sha)+bytes.fromhex(sha(data))+struct.pack('<Q',len(data)))
  for e in sorted(z.infolist(),key=lambda e:e.header_offset):
   n=e.filename;off=e.header_offset;a,b=struct.unpack_from('<HH',data,off+26);pos=off+30+a+b;part=data[pos:pos+e.compress_size]
   if not n.startswith('assets/') or e.compress_type!=zipfile.ZIP_STORED or len(part)<1024:continue
   kind=None;path=n.removeprefix('assets/')
   if n in source.namelist() and not path.endswith(('.js','.html','.css','.json','.htm')) and source.read(n)==part:kind=b'D'
   elif path.startswith(('read103/','voices101/')) and path.endswith('.mp3') and (pathlib.Path(site)/path).read_bytes()==part:kind=b'U'
   if kind:
    literal(f,data[cursor:pos]);ref(f,kind,n if kind==b'D' else path,part);cursor=pos+len(part);count[kind==b'U']+=len(part)
  literal(f,data[cursor:]);f.write(b'E')
 print('Referenced prior media and new published MP3 bytes:',count,'patch bytes',pathlib.Path(out).stat().st_size)
def read(f,n):
 b=f.read(n)
 if len(b)!=n:raise ValueError('Truncated patch')
 return b
def prefetch(patch):
 refs={}
 with gzip.open(patch,'rb') as f:
  read(f,len(MAGIC)+32+32+8)
  while True:
   k=read(f,1)
   if k==b'E':break
   if k==b'L':read(f,struct.unpack('<Q',read(f,8))[0])
   elif k in (b'U',b'D'):
    name,n,d=json.loads(read(f,struct.unpack('<I',read(f,4))[0]))
    if k==b'U':
     assert name.startswith(('read103/','voices101/')) and name.endswith('.mp3') and '..' not in name and n<2000000
     refs[name]=(n,d)
   else:raise ValueError('Unknown patch reference')
 def get(item):
  name,(n,d)=item
  for attempt in range(3):
   try:
    with urllib.request.urlopen(SITE+name,timeout=20) as r:b=r.read(n+1)
    if len(b)!=n or sha(b)!=d:raise ValueError('Bad audio asset: '+name)
    return name,b
   except Exception:
    if attempt==2:raise
    time.sleep(1+attempt)
 with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:out=dict(pool.map(get,refs.items()))
 print('Verified published audio resources:',len(out))
 return out
def apply(base,patch,out,local_site=None,source_test=False):
 with gzip.open(patch,'rb') as f,zipfile.ZipFile(base) as z:
  if read(f,len(MAGIC))!=MAGIC:raise ValueError('Bad magic')
  expect_base=read(f,32).hex();expected=read(f,32).hex();size=struct.unpack('<Q',read(f,8))[0]
  if not source_test and hashlib.file_digest(open(base,'rb'),'sha256').hexdigest()!=expect_base:raise ValueError('Wrong prior release')
  assert size<500_000_000
  remote={} if local_site else prefetch(patch)
  h=hashlib.sha256();n=0
  with open(out,'wb') as w:
   while True:
    k=read(f,1)
    if k==b'E':break
    if k==b'L':b=read(f,struct.unpack('<Q',read(f,8))[0])
    elif k in (b'D',b'U'):
     length=struct.unpack('<I',read(f,4))[0];assert length<1000
     name,size_ref,digest=json.loads(read(f,length))
     if k==b'D':
      assert name.startswith('assets/') and '..' not in name
      b=z.read(name)
     else:
      assert name.startswith(('read103/','voices101/')) and name.endswith('.mp3') and '..' not in name
      if local_site:b=(pathlib.Path(local_site)/name).read_bytes()
      else:
       b=remote[name]
     if len(b)!=size_ref or sha(b)!=digest:raise ValueError('Reference mismatch: '+name)
    else:raise ValueError('Unknown patch operation')
    n+=len(b);assert n<=size;w.write(b);h.update(b)
   if n!=size or h.hexdigest()!=expected or f.read(1):raise ValueError('Mismatch')
 print('Verified APK',expected,n)
if __name__=='__main__':
 if sys.argv[1]=='make':make(*sys.argv[2:])
 elif sys.argv[1]=='apply':apply(*sys.argv[2:])
 elif sys.argv[1]=='test':apply(*sys.argv[2:],source_test=True)
