"""Render an editable chord/lyric JSON arrangement as a vector A4 songbook."""
import json,sys,math,collections
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from pathlib import Path
from xml.sax.saxutils import escape
d=json.loads(Path(sys.argv[1]).read_text())
from language import prepare
en=prepare(d)
bars=d['measures'];ch=d['chords'];pages=d['pages']
assert d['meter']=='4/4' and all(len(b['strings'])==8 and len(b['chords'])==2 for b in bars)
assert [i for p in pages for sec in p for r in sec['rows'] for i in range(r['start'],r['end']+1)]==list(range(1,len(bars)+1))
for k,n,i in [('cn','STHeiti Light.ttc',1),('cb','STHeiti Medium.ttc',1),('en','Avenir Next.ttc',5),('bold','Avenir Next.ttc',2),('it','Supplemental/Georgia Italic.ttf',0),('sym','Supplemental/Arial Unicode.ttf',0)]:
 pdfmetrics.registerFont(TTFont(k,'/System/Library/Fonts/'+n,subfontIndex=i))
W,H=A4;L=33;R=W-L;A=R-L
c=canvas.Canvas(sys.argv[2],pagesize=A4,pageCompression=1)
c.setTitle(d['title']+(' · Guitar tab' if en else ' · 吉他弹唱谱'));c.setAuthor(d['brand']);c.setSubject(('Guitar arrangement with chords and tablature' if en else '吉他教学简编 · 歌词和弦谱与六线谱'))
ink='#28292B';mut='#656963';faint='#858987';coral='#BC4741';fog='#F3F4F3';rule='#DDDFDD';white='#FFFFFF';brand=d['brand']
def rect(x,y,w,h,col):c.setFillColor(HexColor(col));c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def line(x,y,x2,y2,col=ink,w=.6):
 c.setStrokeColor(HexColor(col));c.setLineWidth(w);c.line(x,H-y,x2,H-y2)
def dot(x,y,r,col=ink,fill=1):
 c.setLineWidth(.65);c.setFillColor(HexColor(col));c.setStrokeColor(HexColor(col));c.circle(x,H-y,r,fill=fill,stroke=not fill)
def text(x,y,st,size=10,k='cn',col=ink,a='l',cap=1000):
 st=str(st)
 if k in ('en','it','bold','sym') and any('\u3400'<=letter<='\u9fff' for letter in st):k='cb'
 if k=='it' and any('\u3400'<=letter<='\u9fff' for letter in d['title']):k='cb'
 fw=pdfmetrics.stringWidth(st,k,size)
 if fw>cap:size*=cap/fw
 assert size>=6.35,(st,size)
 c.setFont(k,size);c.setFillColor(HexColor(col));{'l':c.drawString,'c':c.drawCentredString,'r':c.drawRightString}[a](x,H-y,st)
def badge():
 for n in range(6):
  u=n*math.pi/3;dot(L+6+math.sin(u)*4.4,30+math.cos(u)*4.4,2.7,coral)
 dot(L+6,30,1.95,white)
 text(L+19,34,brand,11.3,'cb',ink,'l',102)
def diagram(x,y,name,unit=5.6,large=False):
 if name=='休止':
  text(x,y+12,'Rest' if en else '休止',10,'cb',mut,'c');return
 fre=ch[name]['frets'];fin=ch[name]['fingers']
 assert len(fre)==len(fin)==6 and max(fre)<=4
 text(x,y+1,name,13 if large else 10.2,'bold',coral,'c')
 left=x-unit*2.5;Y=y+unit*1.75
 for i in range(5):line(left,Y+i*unit,left+5*unit,Y+i*unit,ink,1.28 if not i else .52)
 for j,(val,num) in enumerate(zip(fre,fin)):
  xx=left+unit*j
  line(xx,Y,xx,Y+4*unit,ink,.54)
  r=unit*.273
  if val==0:dot(xx,Y-unit*.68,r,ink,0)
  elif val<0:
   for side in (-1,1):line(xx-r,Y-unit*.68-side*r,xx+r,Y-unit*.68+side*r,ink,.68)
  else:
   yy=Y+(val-.5)*unit
   dot(xx,yy,unit*(.441 if large else .40))
   if large:text(xx,yy+2.25,num,6.8,'bold',white,'c')
def header(p,label):
 c.bookmarkPage('p%d'%p);c.addOutlineEntry(label,'p%d'%p)
 badge()
 if p>1:text(W/2,35,d['title'],16,'it',ink,'c',245)
 text(R,34,('Guitar   /   ' if en else '吉他弹唱谱    /    ')+label,9.3,'cb',mut,'r',155)
 line(L,46,R,46,rule)
def footer(p):
 line(L,797,R,797,rule)
 if en:text(L,814,f"Easy arrangement    ·    {d['shape']} shapes    ·    Capo {d['capo']}    ·    {d['bpm']} BPM    ·    {d['meter']}",9.3,'cb',mut)
 else:text(L,814,'教学简编    ·    '+d['shape']+' 调指型    ·    变调夹 '+str(d['capo'])+' 品    ·    '+str(d['bpm'])+' BPM    ·    '+d['meter'],9.3,'cb',mut)
 text(R,814,'%02d   /   %02d'%(p,total),10,'bold',coral,'r')
 c.showPage()
def heading(y,name,range_):
 rect(L,y,A,23,fog);rect(L,y,2.5,23,coral)
 text(L+11,y+15.8,name,11.2,'cb')
 text(R-9,y+15.4,range_,9.7,'cn',mut,'r')
def tab(x,y,w,idx,dy=6.5,letters=False):
 bar=bars[idx-1]; seq=bar['strings'];dx=w/8
 for j in range(6):line(x,y+j*dy,x+w,y+j*dy,'#545659',.54)
 for u in [x,x+w]:line(u,y,u,y+5*dy,ink,.78)
 if idx==len(bars):line(x+w-2.2,y,x+w-2.2,y+5*dy,ink,1.5)
 for j,s in enumerate(seq):
  name=bar['chords'][j//4]
  xx=x+(j+.5)*dx
  assert name in ch or s==-1
  if s<0:
   if s==-1:
    rect(xx-4.65,y+dy*1.6,9.3,dy*1.8,white)
    text(xx,y+2.5*dy+2.8,('R' if en else '停'),8,'cb',coral,'c')
   elif s==-2 and j==1:
    rect(xx-5,y+1.5*dy,w-2*dx+6,dy*2,white)
    text(x+w*.55,y+2.5*dy+3,('Let ring' if en else '延音'),9,'cn',mut,'c')
   continue
  strings=[s] if s else [a for a in range(6,0,-1) if ch[name]['frets'][6-a]>=0]
  for a in strings:
   val=ch[name]['frets'][6-a]
   assert val>=0
   yy=y+dy*(a-1);sz=min(9.5,dy*1.32)
   rect(xx-4.1,yy-dy*.48,8.2,dy*.96,white);text(xx,yy+sz*.34,val,sz,'bold',ink,'c')
  if letters:
   text(xx,y+dy*5+19,'P' if s>=4 or not s else {1:'A',2:'M',3:'I'}[s],8,'bold',mut,'c')
  if s>0:
   line(xx,y+5*dy+2,xx,y+5*dy+7,ink,.63)
   if j%2==0 and seq[j+1]>0:line(xx,y+5*dy+7,xx+dx,y+5*dy+7,ink,1.35)
   elif seq[j+1 if not j%2 else j-1]<0:line(xx,y+dy*5+7,xx+3,y+dy*5+4,ink,1)
def tabrow(r,y,h):
 b1,b2=r['start'],r['end'];num=b2-b1+1
 w=A/max(num,2);dy=7.35 if h>=115 else 6.2
 for k in range(num):
  b=b1+k;x=L+k*w;bs=bars[b-1]
  text(x+2,y+12,'%02d'%b,8,'bold',faint)
  for j,name in enumerate(bs['chords']):
   if j and name==bs['chords'][0]:continue
   diagram(x+w/2*j+min(w*.25,41),y+11,name,5.0 if num==4 else 5.5)
  tab(x,y+53,w,b,dy,h>=115)
 if num==1 and bs['strings']==[0]+[-2]*7:
  bass=next(6-i for i,v in enumerate(ch[bs['chords'][0]]['frets']) if v>=0)
  text(L+w+20,y+34,('Ending' if en else '收尾'),12,'cb',coral)
  text(L+w+20,y+57,f'Strum from string {bass} to 1.' if en else f'拇指从 {bass} 弦轻扫到 1 弦。',11,'cb')
  text(L+w+20,y+77,('Hold the shape and let the chord ring.' if en else '左手保持和弦，让琴声自然消失。'),10,'cn',mut)
def vocal(r,y,h):
 n=r['end']-r['start']+1; bw=A/n;slots=list(r['words'])
 for k,b in enumerate(range(r['start'],r['end']+1)):
  bar=bars[b-1];cs=bar['chords'];left=L+bw*k
  text(left+1,y+13,'%02d'%b,8.5,'bold',faint)
  if k:line(left-5,y+7,left-5,y+h-28,rule,.65)
  for j in range(1+(cs[0]!=cs[1])):
   name=cs[j];wid=bw/(2 if cs[0]!=cs[1] else 1)
   x=left+j*wid
   diagram(x+((31 if n==3 else 39) if not j else 22),y+12,name,6.1 if h>105 else 5.5)
   chordend=j*4+ (8 if cs[0]==cs[1] else 4)
   pattern=''.join({-1:'–',-2:'~',0:'S'}.get(s,str(s)) for s in bar['strings'][j*4:chordend])
   pattern=' '.join(pattern[t:t+4] for t in range(0,len(pattern),4))
   if wid>80:text(x+wid-11,y+33,pattern,8.6,'bold',mut,'r',wid-(64 if not j else 47))
   elif name!='休止':text(x+39,y+63,pattern,8.6,'bold',mut,'c')
   phrase=slots.pop(0)
   if phrase:text(x+2,y+(70 if h>105 else 63),phrase,13.3 if n<4 else 11.6,'en',ink,'l',wid-10)
   elif wid>80:text(x+2,y+(70 if h>105 else 63),('Instrumental' if en else '伴奏'),9.5,'cn',faint)
 assert not slots
 text(L+2,y+(90 if h>105 else 80),r.get('tr',''),10.1,'cn',mut,'l',A-5)
def section(y,s,h):
 heading(y,s['name'],('Bars %d–%d' if en else '第 %d 至 %d 小节')%(s['rows'][0]['start'],s['rows'][-1]['end']))
 y+=29
 for r in s['rows']:
  (vocal if 'words' in r else tabrow)(r,y,h)
  y+=h
 return y
patterns=collections.defaultdict(list)
for i,b in enumerate(bars,1):
 sig=tuple((s,b['chords'][j//4] if s>=0 else '') for j,s in enumerate(b['strings']))
 patterns[sig].append(i)
keys=[v[0] for v in patterns.values()]
total=len(pages)+math.ceil(len(keys)/14)
for p,secs in enumerate(pages,1):
 header(p,('Easy arrangement' if en else '全曲简编') if p==1 else '  /  '.join(s['name'] for s in secs))
 if p==1:
  text(W/2,92,d['title'],32,'it',ink,'c',A-20);text(W/2,117,d['artist'],13,'en',mut,'c')
  for j,(lab,val) in enumerate(zip([('Shapes' if en else '指型调'),('Capo' if en else '变调夹'),('Tempo' if en else '拍速'),('Meter' if en else '拍号'),('Key' if en else '原调')],[d['shape'],(str(d['capo']) if en else str(d['capo'])+' 品'),str(d['bpm'])+' BPM',d['meter'],d['key']])):
   x=L+A/5*(.5+j);text(x,145,lab,9.5,'cn',mut,'c')
   text(x,166,val,15,'sym' if j in (1,4) else 'bold',ink,'c')
   if j:line(x-A/10,135,x-A/10,167,rule)
  heading(184,('Chord shapes' if en else '左手指法'),('Standard tuning    E  A  D  G  B  E    ·    Low to high' if en else '标准调弦    E  A  D  G  B  E    ·    从粗弦到细弦'))
  for j,name in enumerate(ch):diagram(L+A/len(ch)*(.5+j),228,name,9.6,True)
  text(L,305,('Read strings 6 to 1 from left to right. Dots show fingers 1 index, 2 middle, 3 ring and 4 pinky.' if en else '指法图从左到右为 6 至 1 弦。圆点内 1、2、3、4 依次为食指、中指、无名指、小指。'),10.1,'cn',ink)
  text(L,323,('O = open, X = skip. In TAB the top line is string 1. Count frets from the capo.' if en else '○ 为空弦，× 不弹。品位从变调夹往琴身数。六线谱最上方是 1 弦，数字表示品位。'),9.9,'cn',mut)
  y=335
 else:y=58
 num=sum(len(s['rows']) for s in secs)
 h=(775-y-len(secs)*29-(len(secs)-1)*6)/num
 for s in secs:y=section(y,s,h)+6
 note=('Picking order appears next to the chords. Pick twice per beat. A dash means rest, S strums and ~ sustains.' if en else '和弦图右侧为拨弦顺序，每拍两下。拨弦数字中的横线表示休止，特殊节奏见谱末速查。')
 if p==1:note=('Picking hand    P thumb on bass strings    I index on 3    M middle on 2    A ring on 1. Pick twice per beat.' if en else '右手    P 拇指拨低音弦    I 食指拨 3 弦    M 中指拨 2 弦    A 无名指拨 1 弦。每拍拨两下。')
 if p==len(pages):note=d['credit']
 text(L,786,note,9.1,'cn',mut,'l',A)
 footer(p)
for start in range(0,len(keys),14):
 p=len(pages)+1+start//14;header(p,('Practice guide' if en else '分节跟练速查'))
 text(L,82,('Picking patterns' if en else '右手拨弦与休止'),20,'cb')
 text(R,81,('In order of first appearance' if en else '按弹法首次出现的顺序排列'),10.4,'cn',mut,'r')
 text(L,106,('Chords above, picking fingers below. Each column lasts half a beat. At R, mute the strings gently.' if en else '谱上方是和弦指型，谱下方是右手用指。每列占半拍，遇到「停」就轻触琴弦止音。'),10.2,'cn',ink)
 line(L,120,R,120,rule)
 for j,b in enumerate(keys[start:start+14]):
  x=L+j%2*(A/2+11);y=144+(j//2)*92;w=A/2-11
  text(x,y,'%02d'%(start+j+1),11,'bold',coral)
  text(x+25,y,('Bar %d' if en else '第 %d 小节')%b,9.3,'cb',mut)
  cs=bars[b-1]['chords']
  if en:cs=['Rest' if v=='休止' else v for v in cs]
  text(x+w,y,cs[0]+('  /  '+cs[1] if cs[1]!=cs[0] else ''),10.8,'cb',coral,'r')
  tab(x,y+15,w,b,6.85,True)
  line(x,y+79,x+w,y+79,rule,.55)
 if len(keys[start:start+14])%2:
  x=L+A/2+11
  text(x,y,('Try it yourself' if en else '从示范到独立跟弹'),11.5,'cb',ink)
  text(x,y+24,('Practice each bar at 60 BPM.' if en else '先用 60 BPM 练熟每个小节。'),10,'cn',mut)
  text(x,y+43,('Link the changes and rests at full speed.' if en else '再回到原速，把换和弦和停顿连起来。'),10,'cn',mut)
  text(x,y+63,('Strum from bass to treble with your thumb.' if en else '扫弦时，拇指从粗弦扫向细弦。'),10,'cn',mut)
 text(L,786,('P thumb    I index    M middle    A ring    /    0 = open string. Count frets from the capo.' if en else 'P 拇指    I 食指    M 中指    A 无名指     /     0 为空弦，按弦品位相对变调夹计算。'),9.3,'cn',mut)
 footer(p)
c.save();print(total,'pages',len(keys),'patterns')
