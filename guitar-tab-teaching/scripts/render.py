from hands import *
from countdown import resolve_countdown
from time import time
import json
pr=sys.argv[1]=='drill'
assert sys.argv[1] in ['drill','song']
base=Path(sys.argv[3]);base.mkdir(exist_ok=True,parents=True)
dur=7+len(order)*10 if pr else float(book['audio_duration'])+4
frames=round(dur*30)
key='drill' if pr else 'song'
dst=base/(key+'.mp4')
meta=base/(key+'-chapters.txt')
cues=[];chapters=[]
def cu(t,b,i,mode='full',count=0):
 cues.append((round(t*30),b,i,mode,count))
if pr:
 for j in range(5):cu(j,1,0,'intro',5-j)
 for n,b in enumerate(order):
  st=5+n*10
  chapters.append((0 if n==0 else st-2,('%02d · Bar %d · ' if en else '%02d · 第%d小节 · ')%(n+1,b)+tips[b][0]))
  if n:
   for j in range(2):cu(st-2+j,b,0,'ready',2-j)
  for r in range(2):
   for i in range(8):cu(st+r*4+i/2,b,i,'solo' if r else 'demo')
 cu(dur-4,N,7,'credits')
else:
 chapters=[(0 if b==1 else timing(b,0),name+(f' · Bar {b}' if en else f' · 第 {b} 小节')) for b,name in groups]
 for j in range(5):cu(j,1,0,'full',5-j)
 for b in range(1,N+1):
  for i in range(8):

   cu(timing(b,i),b,i)
 cu(dur-4,N,7,'credits')
assert all(t[0]-s[0]>=2 for s,t in zip(cues,cues[1:]))
with open(meta,'w') as f:
 f.write(';FFMETADATA1\n')
 for n,(ts,title) in enumerate(chapters):
  endt=chapters[n+1][0] if n+1<len(chapters) else dur
  f.write('[CHAPTER]\nTIMEBASE=1/1000\nSTART=%d\nEND=%d\ntitle=%s\n'%(round(ts*1000),round(endt*1000),title))
(base/(key+'.json')).write_text(json.dumps(cues))
def yuv(im):
 y,cb,cr=im.convert('YCbCr').split()
 return (y.tobytes(),cb.resize((im.width//2,im.height//2),Image.Resampling.BOX).tobytes(),cr.resize((im.width//2,im.height//2),Image.Resampling.BOX).tobytes())
@functools.lru_cache(None)
def pane(s,ph,r,next_r):
 return yuv(panel(s,ph,r,next_r))
def audio():
 sr=44100
 a=np.zeros(frames*sr//30)
 rng=np.random.default_rng(98)
 def put(t,sig):
  i=round(t*sr);a[i:i+len(sig)]+=sig
 def click(t,accent=0,level=.18):
  tt=np.arange(3800)/sr
  sig=(np.sin((1450 if accent else 1000)*tt*2*np.pi)+rng.normal(0,.13,len(tt)))*np.exp(-tt*84)
  put(t,sig*level)
 def string(t,s,c,length,amp):
  m=[64,59,55,50,45,40][s-1]+book['capo']+l.frets[c][s-1]
  f=440*2**((m-69)/12)
  x=np.arange(int(length*sr))/sr
  y=np.zeros_like(x)
  for n in range(1,24):
   freq=f*n*(1+.000016*n*n)**.5
   y+=np.sin(.164*np.pi*n)/n**1.42*np.sin(2*np.pi*freq*x+rng.uniform(-.04,.04))*np.exp(-x*(1.45+n*.35))
  y+=rng.normal(0,.022,len(x))*np.exp(-x*118)
  y*=(1-np.exp(-x*1900))*np.clip((length-x)/.043,0,1)
  put(t,y*amp)
 for n,b in enumerate(order):
  start=5+n*10
  if n:click(start-2,1);click(start-1)
  for i in range(8):
   c,s=event(b,i)
   t=start+i*.5
   if not i%2:click(t,i==0,.098);click(t+4,i==0,.27)
   if s==0:
    for k,ss in enumerate(range(pats[c][0],0,-1)):string(t+k*.027,ss,c,3.6,.36)
   if s<=0:continue
   stop=next((j for j in range(i+1,8) if event(b,j)[0]!=c or event(b,j)[1] in (s,-1)),8)
   string(t,s,c,min((stop-i)*.5,2.0),.93 if s>3 else .78)

 a*=.85/max(1e-9,max(abs(a)))
 with wave.open(str(base/'coach.wav'),'wb') as w:
  w.setparams((1,2,sr,0,'NONE',''));w.writeframes((a*32767).astype('<i2').tobytes())
if pr:audio()
cmd=[ff,'-v','error','-y','-f','rawvideo','-pixel_format','yuvj420p','-video_size','1080x1920','-framerate','30','-i','pipe:0','-i',str(base/'coach.wav') if pr else sys.argv[4],'-f','ffmetadata','-i',str(meta),'-map','0:v','-map','1:a','-map_chapters','2','-metadata','title='+book['title']+' · '+book['brand']+' · '+(('Practice' if pr else 'Play along') if en else ('分节跟练' if pr else '双手原声跟弹')),'-metadata','artist='+book['artist'],'-c:v','libx264','-pix_fmt','yuvj420p','-colorspace','smpte170m','-color_range','pc','-crf','19','-threads','5','-preset','veryfast','-g','150','-c:a','aac','-b:a','160k','-af','anull' if pr else 'volume=-5.4dB','-movflags','+faststart',str(dst)]
count = resolve_countdown(base, ff, 'en' if en else 'zh')
if count is not None:
 # Replace only the existing five seconds of lead-in. Keep the source clock unchanged.
 at = cmd.index('-map')
 cmd[at:at] = ['-i', str(count)]
 gain = cmd[cmd.index('-af')+1]
 cmd[cmd.index('1:a')] = '[lesson]'
 at = cmd.index('-af')
 cmd[at:at+2] = ['-filter_complex', f'[1:a]atrim=start_sample=220500,asetpts=PTS-STARTPTS,{gain}[body];[3:a][body]concat=n=2:v=0:a=1[lesson]']
proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,bufsize=1024*1024)
tz=time()
for idx,(tick,b,i,mode,count) in enumerate(cues):
 nt=cues[idx+1][0] if idx+1<len(cues) else frames
 if mode=='credits':
  im=credits()
  if pr:
   l.D.rectangle((0,1450,1080,1920),fill='#191918')
   mid(540,1540,'Practice complete' if en else f'{len(order)} 种弹法练完了',52,teal,'s')
   mid(540,1660,'Now play along with the recording' if en else '回到原声版，试着连起来弹',43,white,'s')
   mid(540,1800,'Practice   /   Synth guitar and metronome' if en else '分节跟练   /   合成示范音与节拍',34,dull,'s')
  s=-3;rest=5
 else:im,s,rest=info(b,i,mode,count)

 planes=yuv(im)
 if s<0:
  raw=b''.join(planes)
  for fr in range(tick,nt):proc.stdin.write(raw)
 else:
  arr=[np.frombuffer(byte,dtype='u1').reshape(-1,1080 if j==0 else 540).copy() for j,byte in enumerate(planes)]
  next_r=None
  if idx+1<len(cues):
   _,bb,ii,mm,cc=cues[idx+1]
   if mm!='credits' and not cc and event(bb,ii)[1]>=4:next_r=event(bb,ii)[1]
  for fr in range(tick,nt):
   p=pane(s,round((fr-tick)*12/max(1,nt-tick-1)),rest,next_r)
   for j,plane in enumerate(arr):
    d=1 if j==0 else 2
    plane[1080//d:1384//d,56//d:694//d]=np.frombuffer(p[j],dtype='u1').reshape(-1,638//d)
    proc.stdin.write(plane.data)
 if idx%80==0:print(key,idx,len(cues),round(time()-tz,1),flush=True)
proc.stdin.close();assert proc.wait()==0
print(key,'done',time()-tz)
