"""Uso local. Solo publica la clave pública, la web y la firma."""
import sys,hashlib,base64,zipfile,json
from pathlib import Path
from cryptography.hazmat.primitives.serialization import pkcs12,Encoding,PublicFormat
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
vault,password,out,apk,html,tag=sys.argv[1:]
key,cert,_=pkcs12.load_key_and_certificates(Path(vault).read_bytes(),Path(password).read_bytes().strip())
assert cert.fingerprint(hashes.SHA256()).hex()=='41625a9597d361de984c219a2d1d1738c6777cb44da9b8d633980cdcb8eb6c29'
dest=Path(out)
dest.mkdir(exist_ok=True)
dest.joinpath('altair.pem').write_bytes(cert.public_key().public_bytes(Encoding.PEM,PublicFormat.SubjectPublicKeyInfo))
if html=='-':sys.exit()
page=Path(html).read_bytes()
marker=("const current74='"+tag[1:]+"'").encode()
assert marker in page and marker in zipfile.ZipFile(apk).read('assets/releases.js')
assert len(page)<4000000
sig=key.sign(b'Altair-Web/1\n'+tag.encode()+b'\n'+page,padding.PKCS1v15(),hashes.SHA256())
dest.joinpath('web.html').write_bytes(page)
dest.joinpath('web.sig').write_text(base64.b64encode(sig).decode()+'\n')
dest.joinpath('sha256.txt').write_text(hashlib.sha256(Path(apk).read_bytes()).hexdigest()+'  Altair.apk\n')
