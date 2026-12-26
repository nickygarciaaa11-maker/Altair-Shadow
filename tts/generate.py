#!/usr/bin/env python3
"""Altair Shadow offline narration candidate. No cloning, remote inference or paid API."""
import argparse, json, pathlib, subprocess, sys, tempfile, wave, zipfile, hashlib
import numpy as np

PROFILES = {
    'en': ('af_heart','en-us'), # North American proxy, NOT certified Canadian
    'es': ('ef_dora','es-419'), # Latin American phonemizer, voice accent unverified
    'fr': ('ff_siwis','fr-fr'), 'pt': ('pf_dora','pt-br'),
    'it': ('if_sara','it'), 'ja': ('jf_alpha','ja'), 'zh': ('zf_xiaoxiao','cmn'),
    'ko': ('ppaso','ko'),
}
def read_data(apk):
    with zipfile.ZipFile(apk) as z:
        raw=z.read('assets/read103-data.js').decode()
        extra='\n'.join(z.read('assets/'+n).decode() for n in ['learn106-data.js','learn107-data.js','realm105-data.js'])
        words=z.read('assets/read103-words.js').decode()
        names=set(z.namelist())
    # Evaluate ONLY trusted local Altair data files; no require, process or timers.
    js="const vm=require('node:vm');const fs=require('node:fs');const c=vm.createContext(Object.create(null),{codeGeneration:{strings:false,wasm:false}});console.log(vm.runInContext(fs.readFileSync(0,'utf8'),c,{timeout:1000}));"
    out=subprocess.check_output(['node','-e',js],input=(raw+'\n'+words+'\n'+extra+'\nJSON.stringify({raw:read103Raw,valley:valley104,es:valleyEs104,twist:twist103Raw,words:read103WordAudio,vocab:data106,grammar:gram106,fans:fans106,advanced:gram107,dialogs:dialogs107,realm:realmDialogue105})').encode())
    return json.loads(out),names

class Engine:
    def __init__(self, models):
        self.models=pathlib.Path(models);self.k=None;self.ko=None;self.ja=None;self.zh=None
    def render(self,text,lang,speed=.92):
        if lang=='ko':
            if self.ko is None:
                sys.path.insert(0,str((self.models/'ko').resolve()))
                from ppaso_tts import PpasoTTS
                self.ko=PpasoTTS(str(self.models/'ko'),backend='onnx')
            return np.asarray(self.ko.synthesize(text)).squeeze(),22050
        if self.k is None:
            from kokoro_onnx import Kokoro
            self.k=Kokoro(str(self.models/'kokoro-v1.0.int8.onnx'),str(self.models/'voices-v1.0.bin'))
        voice,locale=PROFILES[lang]
        if lang=='ja':
            from misaki.ja import JAG2P
            if self.ja is None:self.ja=JAG2P()
            phonemes,_=self.ja(text)
            return self.k.create(phonemes,voice,speed,lang=locale,is_phonemes=True)
        if lang=='zh':
            from misaki.zh import ZHG2P
            if self.zh is None:self.zh=ZHG2P(version='1.0')
            phonemes,_=self.zh(text)
            return self.k.create(phonemes,voice,speed,lang=locale,is_phonemes=True)
        return self.k.create(text,voice,speed,lang=locale)
    def mp3(self,text,lang,dest):
        a,sr=self.render(text,lang)
        a=np.asarray(a).squeeze()
        if a.ndim!=1 or len(a)<sr*.2 or not np.isfinite(a).all() or np.max(np.abs(a))<.005:
            raise ValueError('Invalid or silent synthesis')
        dest.parent.mkdir(parents=True,exist_ok=True)
        with tempfile.TemporaryDirectory() as td:
            wav=pathlib.Path(td)/'audio.wav'
            with wave.open(str(wav),'wb') as w:
                w.setparams((1,2,sr,0,'NONE','not compressed'))
                w.writeframes((np.clip(a,-1,1)*32767).astype('<i2').tobytes())
            tmp=pathlib.Path(td)/'out.mp3'
            subprocess.run(['ffmpeg','-v','error','-y','-i',str(wav),'-af','loudnorm=I=-19:TP=-2:LRA=9','-ar','24000','-ac','1','-codec:a','libmp3lame','-b:a','64k',str(tmp)],check=True)
            subprocess.run(['ffmpeg','-v','error','-i',str(tmp),'-f','null','-'],check=True)
            dest.write_bytes(tmp.read_bytes())
        return {'file':str(dest),'seconds':len(a)/sr,'sha256':hashlib.sha256(dest.read_bytes()).hexdigest()}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('apk',type=pathlib.Path);ap.add_argument('--models',default='models')
    ap.add_argument('--out',type=pathlib.Path,default=pathlib.Path('candidate'))
    ap.add_argument('--languages',default=','.join(PROFILES));ap.add_argument('--scope',choices=['valley','readings','all-reading','mapped'],default='valley')
    ap.add_argument('--plan',action='store_true',help='Enumerate exact paths and text without generating audio')
    opts=ap.parse_args();data,names=read_data(opts.apk);langs=opts.languages.split(',')
    if not set(langs)<=set(PROFILES):raise SystemExit('Unknown language')
    eng=Engine(opts.models);out=opts.out;out.mkdir(parents=True,exist_ok=True);report={'generated':[],'failed':[],'scope':opts.scope}
    def emit(t,l,p):
        dest=out/p
        if p=='assets/voice106/0330.mp3':t='zed' # Canadian letter name
        if any(x['file']==(p if opts.plan else str(dest)) for x in report['generated']):return
        if opts.plan:
            report['generated'].append({'file':p,'language':l,'text':t,'planned':True});return
        try:
            if dest.exists():
                subprocess.run(['ffmpeg','-v','error','-i',str(dest),'-f','null','-'],check=True)
                rec={'file':str(dest),'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'resumed':True}
            else:rec=eng.mp3(t,l,dest)
            report['generated'].append(rec|{'language':l,'text':t});print('OK',l,p,flush=True)
        except Exception as exc:
            report['failed'].append({'file':p,'language':l,'error':str(exc)});print('FAILED',l,p,exc,flush=True)
    for l in langs:
        if l=='es':
            emit(' '.join(data['es']),l,'samples/es.mp3');continue
        rows=data['raw'][l];indexes=[len(rows)-1] if opts.scope=='valley' else range(len(rows))
        for i in indexes:
            lines=[x.split('|',1)[0] for x in rows[i][3:]]
            if i==len(rows)-1:emit(' '.join(lines),l,'samples/'+l+'.mp3')
            for j,t in enumerate(lines):
                p=f'assets/read103/{l}-r{i}-{j}.mp3'
                if p in names:emit(t,l,p)
        if opts.scope in ('all-reading','mapped'):
            for i,row in enumerate(data['twist'][l]):
                p=f'assets/read103/{l}-t{i}.mp3'
                if p in names:emit(row[0],l,p)
            for word,id in data['words'].get(l,{}).items():
                p=f'assets/read103/{id}.mp3'
                if p in names:emit(word,l,p)
        if opts.scope=='mapped':
            for i,row in enumerate(data['realm'].get(l,[])):
                for j,t in enumerate(row[:3]):
                    p=f'assets/realm105-audio/{l}-{i}-{j}.mp3'
                    if p in names:emit(t,l,p)
            if l=='en':
                def mapped(folder,id,t):
                    p=f'assets/{folder}/{id}.mp3'
                    if p in names and isinstance(t,str) and t.strip():emit(t,l,p)
                for row in data['vocab']:
                    mapped('voice106',row['audio'],row['word']);mapped('voice106',row['sentence'],row['example'])
                for row in data['grammar']:
                    mapped('voice106',row['audio'],row['example']);mapped('voice106',row['question'],row['q'].replace('___','blank'));mapped('voice106',row['answer'],row['a'])
                for row in data['fans']:
                    for id,k in [('audio','example'),('titleAudio','title'),('wordAudio','word')]:mapped('voice106',row[id],row[k])
                for row in data['advanced']:
                    mapped('voice107',row['audio'],row['example'])
                    for t in row['tests']:
                        for id,k in [('audio','q'),('answer','a'),('example','full')]:mapped('voice107',t[id],t[k].replace('___','blank'))
                for row in data['dialogs']:
                    mapped('voice107',row['audio'],' '.join(t['en'] for t in row['turns'])+' '+row['q']);mapped('voice107',row['answer'],row['a'])
                    for t in row['turns']:mapped('voice107',t['audio'],t['en'])
    (out/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
    if report['failed']:raise SystemExit(2)
if __name__=='__main__':main()
