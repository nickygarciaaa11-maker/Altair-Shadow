"""Rebuild the exact signed APK from public previous APK + bounded binary patch.
Usage: delta.py make old.apk new.apk patch.gz | delta.py apply old.apk patch.gz output.apk
"""
import gzip, hashlib, struct, sys, zipfile
from pathlib import Path
MAGIC=b'ALTAIRDELTA1'
def digest(b): return hashlib.sha256(b).digest()
def ranges(p, data):
    with zipfile.ZipFile(p) as f:
        for e in sorted(f.infolist(),key=lambda x:x.header_offset):
            off=e.header_offset
            a,b=struct.unpack_from('<HH',data,off+26)
            pos=off+30+a+b
            yield e.filename,pos,e.compress_size
def make(old,new,out):
    a=Path(old).read_bytes();b=Path(new).read_bytes()
    idx={name:(pos,n) for name,pos,n in ranges(old,a)}
    cursor=0;copies=0
    with gzip.open(out,'wb',compresslevel=9) as f:
        f.write(MAGIC+digest(a)+digest(b)+struct.pack('<Q',len(b)))
        for name,pos,n in ranges(new,b):
            oldpos,oldn=idx.get(name,(-1,-1))
            if n and oldn==n and a[oldpos:oldpos+n]==b[pos:pos+n]:
                if cursor<pos:
                    f.write(b'L'+struct.pack('<Q',pos-cursor)+b[cursor:pos])
                f.write(b'C'+struct.pack('<QQ',oldpos,n))
                cursor=pos+n;copies+=n
        if cursor<len(b):f.write(b'L'+struct.pack('<Q',len(b)-cursor)+b[cursor:])
        f.write(b'E')
    print('Reused',copies,'of',len(b),'bytes, patch',Path(out).stat().st_size)
def readexact(f,n):
    b=f.read(n)
    if len(b)!=n:raise ValueError('Truncated patch')
    return b
def apply(old,patch,out):
    a=Path(old).read_bytes()
    with gzip.open(patch,'rb') as f:
        if readexact(f,len(MAGIC))!=MAGIC or readexact(f,32)!=digest(a):raise ValueError('Wrong base APK')
        expect=readexact(f,32);length=struct.unpack('<Q',readexact(f,8))[0]
        if length>2_000_000_000:raise ValueError('Oversize output')
        h=hashlib.sha256();written=0
        with open(out,'wb') as w:
            while True:
                kind=readexact(f,1)
                if kind==b'E':break
                if kind==b'C':
                    pos,n=struct.unpack('<QQ',readexact(f,16))
                    if pos+n>len(a):raise ValueError('Invalid copy range')
                    data=a[pos:pos+n]
                elif kind==b'L':
                    n=struct.unpack('<Q',readexact(f,8))[0]
                    if n>length-written:raise ValueError('Invalid literal range')
                    data=readexact(f,n)
                else:raise ValueError('Unknown operation')
                if written+len(data)>length:raise ValueError('Invalid length')
                w.write(data);h.update(data);written+=len(data)
        if written!=length or h.digest()!=expect or f.read(1):raise ValueError('Bad output')
    print('Verified exact APK:',h.hexdigest())
if __name__=='__main__':
    if sys.argv[1]=='apply' and Path(sys.argv[3]).read_bytes().startswith(b'ALTAIRPARTS1\n'):
        import json,tempfile,delta_named
        manifest=json.loads(Path(sys.argv[3]).read_bytes().split(b'\n',1)[1])
        with tempfile.NamedTemporaryFile() as joined:
            for name in manifest['parts']:
                if not name.startswith('patch.part.') or not name[11:].isdigit():raise ValueError('Invalid patch part')
                joined.write(Path(sys.argv[3]).with_name(name).read_bytes())
            joined.flush()
            if hashlib.file_digest(open(joined.name,'rb'),'sha256').hexdigest()!=manifest['sha256']:raise ValueError('Patch parts mismatch')
            with gzip.open(joined.name,"rb") as check: magic=check.read(len(MAGIC))
            if magic==MAGIC: apply(sys.argv[2],joined.name,sys.argv[4])
            else: delta_named.apply(sys.argv[2],joined.name,sys.argv[4])
    else:
        {'make':make,'apply':apply}[sys.argv[1]](*sys.argv[2:])

