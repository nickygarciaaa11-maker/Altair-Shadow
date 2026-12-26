#!/usr/bin/env python3
"""Download open models only, pin releases and verify Kokoro bytes."""
import concurrent.futures, hashlib, pathlib, urllib.request
BASE=pathlib.Path('models');BASE.mkdir(exist_ok=True)
K='https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/'
H='https://huggingface.co/akamotaco/ppaso-tts-v1/resolve/53d09664c4f636a5fb6f2ebe3ec22cd83ee249b9/'
FILES={
 'kokoro-v1.0.int8.onnx':(K+'kokoro-v1.0.int8.onnx','6e742170d309016e5891a994e1ce1559c702a2ccd0075e67ef7157974f6406cb'),
 'voices-v1.0.bin':(K+'voices-v1.0.bin','bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d'),
}
for p in ['LICENSE','config.json','runtime/data/__init__.py','runtime/data/g2p_mfa.py','runtime/data/ko_normalize.py','runtime/data/phoneme_mfa.py','runtime/data/phone_vocab.json','runtime/dict/korean_mfa.dict']+[f'onnx/{n}.onnx{s}' for n in ['text_encoder','variance','acoustic','vocoder'] for s in ['','.data']]:
 FILES['ko/'+p]=(H+p,None)
FILES['ko/ppaso_tts.py']=(H+'example/ppaso_tts.py',None)
def get(item):
 name,(url,digest)=item;path=BASE/name;path.parent.mkdir(parents=True,exist_ok=True)
 if not path.exists():
  tmp=path.with_suffix(path.suffix+'.part');urllib.request.urlretrieve(url,tmp);tmp.replace(path)
 if digest and hashlib.sha256(path.read_bytes()).hexdigest()!=digest:raise ValueError('SHA mismatch: '+name)
 print(name)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(max_workers=6) as p:list(p.map(get,FILES.items()))
