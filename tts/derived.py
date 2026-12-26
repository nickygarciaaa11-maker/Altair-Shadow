"""Generate synchronized demo tracks and continuous reading MP3s from exact neural lines."""
import json, pathlib, tempfile, subprocess
def derived(base,root,m,changes):
 with tempfile.TemporaryDirectory() as td:
  tmp=pathlib.Path(td)
  def duration(p):
   return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','default=nw=1:nk=1',str(p)]))
  def concat(paths,name):
   # Decode each MP3 into one PCM stream; exact segment intervals come from frame count.
   chunks=[];starts=[];clock=0
   for p in paths:
    raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(root/p),'-ac','1','-ar','24000','-f','s16le','pipe:1'])
    if not raw:raise ValueError(p)
    d=len(raw)/48000;starts.append([round(clock,4),round(clock+d,4)]);clock+=d;chunks.append(raw)
   dest=tmp/name
   subprocess.run(['ffmpeg','-v','error','-f','s16le','-ar','24000','-ac','1','-i','pipe:0','-c:a','libmp3lame','-b:a','64k','-y',str(dest)],input=b''.join(chunks),check=True)
   return dest,starts
  times=json.loads(base.read('assets/times.js').decode().split('=',1)[1].strip().rstrip(';'))
  align=json.loads(base.read('assets/align.js').decode().split('=',1)[1].strip().rstrip(';'))
  for l,oldtimes in times.items():
   paths=[f'convo/{l}/{i+1:03}.mp3' for i in range(len(oldtimes))]
   assert all(p in m for p in paths)
   dest,bounds=concat(paths,f'{l}.mp3');changes[f'assets/demo/{l}.mp3']=dest.read_bytes()
   # Keep original visuals; exact line boundaries, proportional word highlighting (not forced alignment).
   old=tmp/f'old-{l}.webm';old.write_bytes(base.read(f'assets/demo/{l}.webm'))
   new=tmp/f'new-{l}.webm'
   subprocess.run(['ffmpeg','-v','error','-stream_loop','-1','-i',str(old),'-i',str(dest),'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','libopus','-shortest','-y',str(new)],check=True)
   changes[f'assets/demo/{l}.webm']=new.read_bytes()
   for i,(a,b) in enumerate(oldtimes):
    x,y=bounds[i];span=max(.001,b-a)
    align[l][i]=[[w,round(x+max(0,min(1,(t-a)/span))*(y-x),4)] for w,t in align[l][i]]
   times[l]=bounds
  changes['assets/times.js']=('const times='+json.dumps(times,ensure_ascii=False,separators=(',',':'))+';').encode()
  changes['assets/align.js']=('const aligned='+json.dumps(align,ensure_ascii=False,separators=(',',':'))+';').encode()
  for i in range(13):
   paths=sorted([p for p in m if p.startswith(f'read103/en-r{i}-')],key=lambda p:int(p.rsplit('-',1)[1].split('.')[0]))
   assert paths
   dest,_=concat(paths,f'book-{i}.mp3');changes[f'assets/read103/book110-{i}.mp3']=dest.read_bytes()
