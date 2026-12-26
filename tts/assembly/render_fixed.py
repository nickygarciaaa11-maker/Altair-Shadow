import os,json,sys, pathlib, hashlib, multiprocessing as mp, subprocess, traceback, time
os.environ['OMP_NUM_THREADS']='1';os.environ['OPENBLAS_NUM_THREADS']='1'
ROOT=pathlib.Path(os.environ.get('TTS_ROOT','overhaul')); OUT=ROOT/'assets'
VOICES={'en':('af_heart','en-us'),'es':('ef_dora','es-419'),'fr':('ff_siwis','fr-fr'),'pt':('pf_dora','pt-br'),'it':('if_sara','it'),'ja':('jf_alpha','ja'),'zh':('zf_xiaobei','cmn')}
def init():
 global k,ko,de,ru
 k=None;ko=None;de=None;ru=None
 import onnxruntime as rt
 original=rt.InferenceSession
 def sess(*a,**kw):
  opts=(a[1] if len(a)>1 else kw.get('sess_options')) or rt.SessionOptions();opts.intra_op_num_threads=1;opts.inter_op_num_threads=1
  if len(a)>1:a=(a[0],opts,*a[2:]);kw.pop('sess_options',None)
  else:kw['sess_options']=opts
  return original(*a,**kw)
 rt.InferenceSession=sess
 from kokoro_onnx import Kokoro

def run_once(job):
 global k,ko,de,ru
 l,t,paths=job
 try:
  import numpy as np
  if l=='ko':
   if ko is None:
    sys.path.insert(0,str((ROOT/'models/ko').resolve()))
    from ppaso_tts import PpasoTTS
    ko=PpasoTTS(str(ROOT/'models/ko'),backend='onnx')
   wav,sr=ko.synthesize(t),22050
  elif l=='de':
   if de is None:
    from piper_tts import PiperVoice
    de=PiperVoice.load(ROOT/'models/de/de_DE-thorsten-high.onnx')
   chunks=list(de.synthesize(t));wav=np.concatenate([c.audio_float_array for c in chunks]);sr=chunks[0].sample_rate
  elif l=='ru':
   if ru is None:
    from tiny_voca_ru import Synthesizer
    ru=Synthesizer.from_pretrained('egnch/tiny-voca-ru',backend='onnx',revision='406538817cc365e55b6571c12b81ca74e4cb878c',local_files_only=True)
   result=ru.synthesize(t,voice='F');wav,sr=result.audio,result.sample_rate
  else:
   if k is None:
    from kokoro_onnx import Kokoro
    k=Kokoro(str(ROOT/'models/kokoro-v1.0.int8.onnx'),str(ROOT/'models/voices-v1.0.bin'))
   voice,lang=VOICES[l]
  if l in {'ko','de','ru'}: pass
  elif l=='ja':
   from misaki import ja
   if not hasattr(run,'ja'): run.ja=ja.JAG2P()
   phonemes,_=run.ja(t)
   wav,sr=k.create(phonemes,voice=voice,speed=1.0,is_phonemes=True)
  elif l=='zh':
   from misaki import zh
   if not hasattr(run,'zh'): run.zh=zh.ZHG2P(version='1.0')
   phonemes,_=run.zh(t)
   wav,sr=k.create(phonemes,voice=voice,speed=1.0,is_phonemes=True)
  else: wav,sr=k.create(t,voice=voice,speed=1.0,lang=lang)
  if len(wav)<1000 or not np.isfinite(wav).all() or np.max(np.abs(wav))<.005: raise ValueError('invalid audio')
  wav=np.clip(wav*min(2.0,.88/np.max(np.abs(wav))),-1,1)
  dest=OUT/paths[0];dest.parent.mkdir(parents=True,exist_ok=True)
  tmp=dest.with_suffix('.tmp')
  subprocess.run(['ffmpeg','-nostdin','-v','error','-f','s16le','-ar',str(sr),'-ac','1','-i','pipe:0','-codec:a','libmp3lame','-b:a','48k','-f','mp3','-y',str(tmp)],input=(wav*32767).astype('<i2').tobytes(),check=True)
  tmp.replace(dest)
  for p in paths[1:]:
   d=OUT/p;d.parent.mkdir(parents=True,exist_ok=True)
   if not d.exists(): os.link(dest,d)
  return (len(paths),l,'')
 except Exception as e: return (0,l,repr(e)+' '+repr(paths)+' '+t[:100])
def run(job):
 result=run_once(job)
 if result[0]:return result
 l,t,paths=job
 alternative=t.rstrip() + ('。' if l in {'ja','zh'} else '.')
 if alternative!=t:
  retry=run_once((l,alternative,paths))
  if retry[0]:return retry
  result=retry
 return result
if __name__=='__main__':
 from collections import defaultdict,Counter
 m=json.loads((ROOT/'map.json').read_text()); group=defaultdict(list)
 for p,(l,t) in m.items():
  if l in set(VOICES)|{'ko','de','ru'} and not (OUT/p).exists(): group[(l,t)].append(p)
 order=lambda x: (0 if any(p.startswith('voice107/') for p in x[1]) else 1 if any(p.startswith('voice106/') for p in x[1]) else 2,0 if x[0][0]=='en' else 1)
 jobs=[(l,t,p) for (l,t),p in sorted(group.items(),key=order)]
 shards=int(os.environ.get('TTS_SHARDS','1'));idx=int(os.environ.get('TTS_SHARD','0'));jobs=[j for i,j in enumerate(jobs) if i%shards==idx]
 expected=sum(len(j[2]) for j in jobs)
 print('JOBS',len(jobs),flush=True)
 n=0;c=Counter();start=time.monotonic()
 with mp.Pool(int(os.environ.get('TTS_WORKERS','4')),initializer=init) as pool,open(ROOT/'render-errors.txt','a') as log:
  for i,(v,l,e) in enumerate(pool.imap_unordered(run,jobs,chunksize=1),1):
   n+=v;c[l]+=v
   if e:log.write(e+'\n');log.flush();print('FAILED',e,flush=True)
   if i%50==0:print(i,n,dict(c),round(time.monotonic()-start,1),flush=True)
 print('DONE',n,dict(c),flush=True)
 if n!=expected:raise SystemExit(f'Incomplete shard: {n}/{expected}')
