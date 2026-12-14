"""Append a chaptered silent score gallery to 1080x1920, 30fps H.264 / mono-AAC lessons."""
from language import language
import argparse,math,shutil,subprocess,tempfile,re
from pathlib import Path
import pypdfium2 as pdfium
from PIL import Image,ImageDraw,ImageFont
a=argparse.ArgumentParser()
a.add_argument('pdf',type=Path);a.add_argument('outdir',type=Path);a.add_argument('videos',type=Path,nargs='+')
a.add_argument('--ffmpeg',default=shutil.which('ffmpeg'));a.add_argument('--seconds',type=int,default=5)
a.add_argument('--lang', choices=['en','zh'], default=language())
opt=a.parse_args()
en=opt.lang=='en'
assert opt.ffmpeg and opt.seconds>0
opt.outdir.mkdir(exist_ok=True,parents=True)
def run(*parts):
 subprocess.run([opt.ffmpeg,'-v','error','-y',*parts],check=True)
def font(sz):return ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc',sz,index=1)
pdf=pdfium.PdfDocument(opt.pdf)
N=len(pdf);length=N*opt.seconds
with tempfile.TemporaryDirectory() as tmp:
 t=Path(tmp)
 for n,page in enumerate(pdf):
  w,h=page.get_size()
  im=page.render(scale=min(1056/w,1560/h)).to_pil().convert('RGB')
  slide=Image.new('RGB',(1080,1920),'#1a1919');draw=ImageDraw.Draw(slide)
  draw.text((42,90),'Full score' if en else '完整曲谱',font=font(49),fill='#fff0d8',anchor='lm')
  draw.text((1038,90),f'{n+1:02d}  /  {N:02d}',font=font(41),fill='#ffca7c',anchor='rm')
  slide.paste(im,((1080-im.width)//2,(1920-im.height)//2))
  for j in range(N):
   w0=996/N;left=42+j*w0
   draw.rounded_rectangle((left,1755,left+w0-9,1764),4,fill='#ffc36d' if j==n else '#55504d')
  draw.text((540,1826),f'Pause to read   ·   {opt.seconds} s per page' if en else '暂停看谱   ·   每页停留 '+str(opt.seconds)+' 秒',font=font(36),fill='#fff3dc',anchor='mm')
  slide.save(t/('%04d.png'%n))
 run('-framerate','1/'+str(opt.seconds),'-i',t/'%04d.png','-f','lavfi','-i','anullsrc=r=44100:cl=mono','-t',str(length),'-vf','fps=30,scale=out_range=full:out_color_matrix=bt601,format=yuvj420p,setsar=1','-c:v','libx264','-preset','veryfast','-crf','13','-threads','5','-colorspace','smpte170m','-color_range','pc','-g','150','-video_track_timescale','15360','-c:a','aac','-b:a','160k',t/'tail.mp4')
 for vid in opt.videos:
  # Work on a local copy. The source videos keep their original packet timing.
  meta=t/'chapters.txt'
  run('-i',vid,'-f','ffmetadata',meta)
  txt=meta.read_text()
  ends=re.findall(r'\nEND=(\d+)',txt)
  if ends and all(tb=='1/1000' for tb in re.findall(r'TIMEBASE=([^\n]+)',txt)):
   off=int(ends[-1])
  else:
   details=subprocess.run([opt.ffmpeg,'-hide_banner','-i',vid],stderr=subprocess.PIPE).stderr.decode()
   h,m,s=re.search(r'Duration: (\d+):(\d+):([\d.]+)',details).groups()
   off=round(1000*(int(h)*3600+int(m)*60+float(s)))
  for j in range(N):
   ms=off+1000*j*opt.seconds
   title=f'Full score · Page {j+1}' if en else f'完整曲谱 · 第 {j+1} 页'
   txt+=f'\n[CHAPTER]\nTIMEBASE=1/1000\nSTART={ms}\nEND={ms+1000*opt.seconds}\ntitle={title}\n'
  meta.write_text(txt)
  shutil.copyfile(vid,t/'source.mp4')
  (t/'join.txt').write_text('ffconcat version 1.0\nfile source.mp4\nduration %.6f\nfile tail.mp4\n'%(off/1000))
  dst=opt.outdir/(vid.stem+('-with-score.mp4' if en else '-含曲谱轮播.mp4'))
  # The AAC encoder priming packet commonly starts 1024 samples before the first video frame.
  log=subprocess.run([opt.ffmpeg,'-hide_banner','-f','concat','-safe','1','-i',t/'join.txt','-map','0:v:0','-vf','showinfo','-frames:v','1','-f','null','-'],stderr=subprocess.PIPE,check=True).stderr.decode()
  first=float(re.search(r'n:\s*0 .*?pts_time:([.0-9e+-]+)',log).group(1))
  run('-itsoffset',str(-first),'-f','concat','-safe','1','-i',t/'join.txt','-f','ffmetadata','-i',meta,'-map','0:v:0','-map','0:a:0','-map_metadata','1','-map_chapters','1','-c','copy','-movflags','+faststart',dst)
  print(dst)
