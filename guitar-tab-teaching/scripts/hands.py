from language import prepare
import palette as l
from palette import t,mid,line,box,dot,dull,gold,teal,ink,red,white,end,dark,font,math
from pathlib import Path
from PIL import Image, ImageDraw
import os,sys,json,shutil,functools,collections,subprocess,glob,wave,numpy as np
book=json.loads(Path(sys.argv[2]).read_text())
en=prepare(book)
ff=os.environ.get('FFMPEG') or shutil.which('ffmpeg')
assert ff,'Set FFMPEG to a local ffmpeg executable'
meas=book['measures']; N=len(meas);sh=list(book['chords']); bpm=book['bpm']
assert all(len(m['strings'])==8 for m in meas) and book['meter']=='4/4'
l.frets=[book['chords'][k]['frets'][::-1] for k in sh]
l.fingers=[book['chords'][k]['fingers'][::-1] for k in sh]
assert max(max(v) for v in l.frets)<=3
rh={1:'Ring',2:'Middle',3:'Index',4:'Thumb',5:'Thumb',6:'Thumb'} if en else {1:'无名指',2:'中指',3:'食指',4:'拇指',5:'拇指',6:'拇指'}
groups=[(sec['rows'][0]['start'],sec['name']) for page in book['pages'] for sec in page]
def chord(b,i):
 name=meas[b-1]['chords'][i//4]
 if name=='休止':name=meas[min(b,N-1)]['chords'][0] if i>=4 and b<N else meas[b-1]['chords'][1-i//4]
 return sh.index(name)
def event(b,i):
 return chord(b,i),meas[b-1]['strings'][i]
pats=[[next((j for j in (6,5,4) if f[j-1]>=0),4)] for f in l.frets]
def timing(b,i):
 return 5+meas[b-1]['times'][i]
def caption(b,i):
 prompts=meas[b-1]['captions']
 return prompts[0] if len(prompts)==1 else prompts[i]
def credits():
 l.im=l.base.copy();l.D=ImageDraw.Draw(l.im)
 flower()
 label(540,443,book['title'],940,75,white,'s')
 label(540,575,book['artist'],940,49,gold,'s')
 for j,credit in enumerate(book['credits']):
  label(540,850+112*j,credit,952,43,white,'m')
 mid(540,1440,'Guitar arrangement' if en else '吉他教学简编',45,teal,'s')
 return l.im
def label(x,y,s,maxw,fs,col,k='s',center=True):
 while font(fs,k).getlength(s)>maxw and fs>25:fs-=1
 (mid if center else t)(x,y,s,fs,col,k)
def flower():
 for a in range(6):
  u=a*math.pi/3
  dot(757+math.sin(u)*16,75+math.cos(u)*16,9.3,'#f8c982')
 dot(757,75,6,'#452f23')
 label(792,75,book['brand'],232,39,'#ffdfa6','s',False)
def drawtab(b,i):
 y=1422;left=142;w=108;top=1518
 for j in range(8):
  c,s=event(b,j);xx=left+w*(j+.5)
  if j==0 or j==4 and c!=chord(b,0):t(left+w*j+12,y,('Rest' if en else '休止') if all(event(b,k)[1]==-1 for k in range(j,j+4)) else sh[c],36 if s<0 else 39,teal,'s' if s<0 else 'b')
  if i==j:box(xx-39,y+29,xx+39,top+219,'#503b26',12)
  mid(xx,y+53,'&' if j%2 else str(1+j//2),33,gold if j==i else dull,'a')
 for a in range(6):
  yy=top+9+a*39
  end(110,yy,str(a+1),31,dull,'a')
  line(left,yy,left+w*8,yy,'#948e85',2)
 for j in (0,4,8):line(left+j*w,top+9,left+j*w,top+204,'#a69e8f' if j!=4 else '#625d55',4 if j!=4 else 2)
 for j in range(8):
  c,s=event(b,j);xx=left+w*(j+.5)
  if s<0:
   box(xx-31,top+79,xx+31,top+132,dark,7)
   mid(xx,top+105,('R' if en else '停') if s==-1 else ('—' if en else '延'),32,gold if i==j else dull,'s')
   continue
  for a in ([s] if s else [a for a in range(6,0,-1) if l.frets[c][a-1]>=0]):
   yy=top+9+(a-1)*39
   if i==j:box(xx-25,yy-19,xx+25,yy+19,gold,10)
   else:box(xx-19,yy-17,xx+19,yy+17,'#151818',5)
   mid(xx,yy,str(l.frets[c][a-1]),38 if i==j else 35,dark if i==j else white,'b')
units=collections.defaultdict(list)
for b in range(1,N+1):
 sig=tuple((c if s>=0 else None,s,l.frets[c][s-1] if s>0 else -1) for c,s in (event(b,i) for i in range(8)))
 units[sig].append(b)
order=[matches[0] for matches in units.values()]
# Uniform low-noise background for the mobile video encoder
from PIL import ImageFilter
l.base=l.base.filter(ImageFilter.GaussianBlur(3.5))
lookup={b:(order.index(vals[0])+1,vals) for vals in units.values() for b in vals}
assert len(units)==len(order)
tips={b:meas[b-1]['tip'] for b in order}
pal={'P':'#ffbf62','I':'#81dfba','M':'#83c6ff','A':'#ff9579'}
code={1:'A',2:'M',3:'I',4:'P',5:'P',6:'P',0:'P',-1:'',-2:'',-3:''}
# Right hand seen from in front of the instrument; tab stays treble-first.
@functools.lru_cache(None)
def panel(s,phase,rest):
 W,H=638,304
 k=2
 q=Image.new('RGB',(W*k,H*k),'#211e1b');d=ImageDraw.Draw(q)
 def pts(seq):return [(round(x*k),round(y*k)) for x,y in seq]
 def circ(x,y,r,fill):d.ellipse(((x-r)*k,(y-r)*k,(x+r)*k,(y+r)*k),fill=fill)
 def stroke(seq,col,w):d.line(pts(seq),fill=col,width=round(w*k),joint='curve')
 def tube(seq,col,w):
  stroke(seq,col,w)
  for x,y in seq:circ(x,y,w/2,col)
 def curve(a,b,c,e):
  return [tuple(sum(w*v for w,v in zip([(1-j/14)**3,3*(1-j/14)**2*j/14,3*(1-j/14)*(j/14)**2,(j/14)**3],vs)) for vs in zip(a,b,c,e)) for j in range(15)]
 def letter(x,y,v,col,sz=29):d.text((x*k,y*k),v,font=font(sz*k,'b'),anchor='mm',fill=col)
 for j in range(H):
  e=.4+.6*(1-abs(j-140)/180)+.06*math.sin(j*.7)+.04*math.sin(j*.23)
  stroke([(53,j),(W,j)],tuple(int(a*e) for a in [93,60,38]),1)
 for r,f in [(153,'#221910'),(151,'#bc8f5e'),(149,'#3e2a1b'),(144,'#cc9f71'),(141,'#37281b'),(134,'#b99061'),(131,'#291d16'),(125,'#0e1011')]:circ(275,152,r,f)
 y=lambda a:34+(6-a)*47
 ph=phase/12
 pull=math.sin(min(1,ph*1.55)*math.pi)**1.35
 col=pal.get(code[s],dull)
 for a in range(1,7):
  yy=y(a);active=a==s or (s==0 and a<=rest)
  vib=(math.sin(ph*math.pi*6)*6*(1-ph)) if active else 0
  stroke([(55,yy),(264,yy+vib),(W,yy)],col if active else '#c1b39b',6 if active else .6+a*.64)
  if active:circ(25,yy,20,col)
  letter(25,yy,str(a),dark if active else dull,28)
 # A face-on view of a right-handed player. The wrist is above
 # the strings. The thumb is on the neck side of the index finger.
 skin='#edb589';edge='#673b28';shade='#bc7655';lit='#ffd2ac'
 def tapered(seq,a,b,col):
  for j,(x,y0) in enumerate(seq):
   rr=(a+(b-a)*j/(len(seq)-1))/2;circ(x,y0,rr,col)
 def limb(path,w1,w2):
  tapered(path,w1+5,w2+5,edge)
  tapered(path,w1,w2,shade)
  tapered([(a+2,b-2) for a,b in path],w1-7,w2-6,skin)
 def outline(segments):
  path=[]
  for seg in segments:path.extend(curve(*seg))
  return path
 # The little finger curls clear of the sounding strings.
 limb(curve((146,132),(112,166),(116,189),(143,211)),45,34)
 stroke(curve((119,188),(124,183),(135,181),(139,182)),shade,2)
 targets={}
 for L,x0,y0,knx,kny,a in [('A',211,269,200,144,1),('M',283,222,267,102,2),('I',354,175,329,56,3)]:
  amt=pull if code[s]==L else 0
  tx=x0+amt*10;ty=y(a)-amt*19
  path=curve((knx,kny),(knx+28,kny+32),(tx+13+amt*10,ty-23),(tx,ty))
  limb(path,61,41)
  # Crease across the middle knuckle.
  xx,yy=path[7]
  stroke(curve((xx-15,yy+1),(xx-9,yy-2),(xx+9,yy-1),(xx+16,yy+3)),shade,1.6)
  targets[L]=(tx,ty)
 ty=y(rest)+(pull*15 if s in (4,5,6) else 0)
 if s==0:ty=y(rest)+min(1,ph*1.7)*(y(1)-y(rest))
 tx=476-(abs(ty-67)*.23)
 targets['P']=(tx,ty)
 path=curve((310,37),(382,43+(ty-68)*.47),(410,ty-16),(tx,ty))
 limb(path,84,48)
 # Hand silhouette. The back of the hand faces the viewer.
 palm=outline([((84,-16),(119,50),(92,117),(127,148)),
 ((127,148),(150,154),(171,155),(190,159)),
 ((190,159),(224,171),(237,131),(260,126)),
 ((260,126),(288,133),(302,75),(321,82)),
 ((321,82),(354,91),(357,79),(372,54)),
 ((372,54),(359,20),(322,4),(288,-16))])
 d.polygon(pts(palm),fill=skin)
 stroke(palm[:16],edge,2)
 for x0,y0 in [(147,128),(203,142),(266,97),(325,54)]:
  stroke(curve((x0-15,y0-4),(x0-6,y0-14),(x0+8,y0-14),(x0+14,y0-8)),shade,2)
  stroke(curve((x0-8,y0-20),(x0-17,y0-36),(x0-25,y0-59),(x0-36,y0-68)),lit,3)
 # Dots are centred on the exact contact points, not on neighbouring joints.
 for L,(tx,ty) in targets.items():
  hit=code[s]==L
  circ(tx,ty,25 if hit else 20,'#2c211d')
  if hit:circ(tx,ty,22,pal[L])
  letter(tx,ty,L,dark if hit else pal[L],29)
 if s>=0:
  # Direction on the front of the guitar: thumb down, fingers upwards.
  x0=575;dy=1 if s==0 or s>=4 else -1
  yy=max(36,min(268,targets[code[s]][1]))
  circ(x0,yy,23,'#231f1a')
  stroke([(x0,yy-13*dy),(x0,yy+12*dy)],col,4)
  stroke([(x0-10,yy+2*dy),(x0,yy+12*dy),(x0+10,yy+2*dy)],col,4)
 return q.resize((W,H),Image.Resampling.LANCZOS)
def board(c,s):
 for f,x in enumerate([174,348,613,880]):mid(x,672,('Open' if en else '空弦') if f==0 else (f'Fret {f}' if en else str(f)+' 品'),29,dull)
 box(220,704,1024,987,'#302a26',8)
 for x in [220,485,753,1010]:line(x,704,x,987,white if x==220 else '#8b8075',11 if x==220 else 4)
 for a in range(6):
  yy=728+a*47; f=l.frets[c][a]; active=a+1==s or s==0 and f>=0
  cc=gold if active else dull
  t(55,yy,f'S{a+1}' if en else f'{a+1} 弦',31,cc,'s')
  line(225,yy,1024,yy,cc if active else '#a79e94',6 if active else 1+a)
  if f==-1:mid(174,yy,'×',39,dull,'b');continue
  xx=[174,420,686,936][f]
  if f or active:
   dot(xx,yy,22,gold if active else teal)
   mid(xx,yy,l.fingers[c][a],31,dark,'b')
  else:l.D.ellipse((xx-15,yy-15,xx+15,yy+15),outline=dull,width=3)
def info(b,i,mode,count=0):
 practice=mode!='full';prep=bool(count)
 c,s=event(b,i)

 if prep:s=-3
 rest=next((event(b,j)[1] for j in range(i,-1,-1) if event(b,j)[1]>=4),pats[c][0])
 if s==0:rest=pats[c][0]
 if s<0:rest=pats[c][0]
 unit,refs=lookup[b]
 sec=[v for k,v in groups if b>=k][-1]
 l.im=l.base.copy();l.D=ImageDraw.Draw(l.im)
 if practice: title=('Practice' if en else '分节跟练')+f'   {unit:02d} / {len(order)}'
 else: title=('Play along   /   ' if en else '原声跟弹    /    ')+sec
 label(55,74,title,348 if practice else 655,36,gold,'s',False)
 flower()
 if practice:
  stage={'intro':'准备','demo':'听示范','solo':'你来弹','ready':'预备拍'}[mode]
  if en:stage={'intro':'Get ready','demo':'Listen','solo':'Your turn','ready':'Count in'}[mode]
  box(422,40,651,107,teal if mode=='solo' else gold if mode=='demo' else '#604333',17)
  mid(536,73,stage,40,ink if mode in ('demo','solo') else white,'s')
 line(55,118,1025,118,'#71533a')
 label(51,178,book['title'],672,62,white,'s',False)
 end(1022,175,(('Capo '+str(book['capo']) if book['capo'] else 'No capo') if en else ('变调夹第 '+str(book['capo'])+' 品' if book['capo'] else '不夹变调夹')),35,teal,'s')
 if practice:
  label(56,251,(f'Bar {b}   ·   ' if en else f'原曲第 {b} 小节   ·   ')+sec,565,34,dull,'s',False)
  end(1022,251,(f'Used {len(refs)} times' if len(refs)>1 else 'Used once') if en else '同一弹法出现 '+str(len(refs))+' 次',32,teal,'s')
  a,z=tips[b]
 else:
  label(56,251,book['artist'],570,35,dull,'s',False);end(1022,251,f'Bar {b}   ·   {bpm} BPM' if en else f'第 {b} 小节   ·   {bpm} BPM',32,dull,'s')
  a,z=caption(b,i)
 if count>0 and count<=5 and mode in ('full','intro'):
  if practice:a=f'{len(order)} 种弹法，每种只学一次';z='先听合成示范，再跟着节拍自己弹一遍'
  else:a='先按好 '+sh[c];z='标准调弦，等倒计时结束再弹'
  if en:
   if practice:a='One bar at a time';z='Listen first, then play with the clicks'
   else:a='Get ready for '+sh[c];z='Standard tuning · Start after the count'
 label(540,333,a,974,47,white,'a' if a.isascii() or '’' in a else 's')
 label(540,393,z,957,36,dull,'m')
 box(55,447,1025,586,'#f8ebd1',21)
 t(81,482,'Chord shape' if en else '左手准备' if s<0 else '左手指型',30,red,'s')
 t(79,542,sh[c],54,ink,'b')
 line(335,467,335,566,'#cebda3')
 if count:
  dot(420,516,56,red);mid(420,514,count,78,white,'b')
  t(513,489,'Count in' if en else '倒计时' if mode!='ready' else '预备拍',35,red,'s')
  first=event(b,0)[1]
  if en:t(514,542,'Light strum' if first==0 else 'Start with a rest' if first<0 else f'Start on string {first}',42,ink,'s')
  else:t(514,542,('准备轻扫' if event(b,0)[1]==0 else '从休止开始' if event(b,0)[1]<0 else '准备拨 '+str(event(b,0)[1])+' 弦'),42,ink,'s')
 else:
  if s>0:
   f=l.frets[c][s-1];h=l.fingers[c][s-1]
   verb=rh[s]+'拨 '+str(s)+' 弦'
   sub=f'{l.names[h]}按 {f} 品' if f else '空弦'
  elif s==-2:verb='保持延音';sub='按住不动'
  elif s==0:verb='拇指轻扫';sub=str(pats[c][0])+' 弦到 1 弦'
  else:verb='停一下';sub='轻触止音'
  if en:
   if s>0:
    verb=f'{rh[s]} · S{s}'
    finger=['Open','Index','Middle','Ring','Pinky'][h]
    sub=f'{finger} · fret {f}' if f else 'Open string'
   elif s==-2:verb='Let ring';sub='Hold shape'
   elif s==0:verb='Thumb strum';sub='Hold shape'
   else:verb='Rest';sub='Mute strings'
  t(367,482,'Right hand' if en else '右手动作',30,red,'s')
  label(367,542,verb,299,47,ink,'s',False)
  end(990,482,'Left hand' if en else '左手提示',30,red,'s')
  fs=41
  while font(fs,'s').getlength(sub)>303 and fs>24:fs-=1
  end(990,542,sub,fs,ink,'s')
 t(55,622,'Fretting hand' if en else '左手按弦',37,white,'s');end(1024,622,'1 Index    2 Middle    3 Ring    4 Pinky' if en else '1 食指    2 中指    3 无名指    4 小指',31,teal)
 board(c,s)
 t(55,1040,'Picking hand' if en else '右手拨弦',37,white,'s');end(1024,1040,'Front view   ·   String 6 on top' if en else '正面看琴身  ·  6 弦最粗，在上方',30,dull)
 l.im.paste(panel(s,0,rest),(56,1080))
 for j,(a,name,st) in enumerate([('P','拇指','4–6'),('I','食指','3'),('M','中指','2'),('A','无名指','1')]):
  yy=1118+j*76;hit=code[s]==a
  if hit:box(720,yy-34,1024,yy+34,pal[a],12)
  dot(760,yy,23,dark if hit else '#332e28')
  mid(760,yy,a,31,pal[a],'b')
  t(799,yy,rh[[6,3,2,1][j]] if en else name,29 if en else 31,dark if hit else white,'s')
  end(1007,yy,('All' if s==0 and hit else 'S'+(str(s) if hit else st)) if en else ('扫' if s==0 and hit else str(s) if hit else st)+' 弦',28,dark if hit else dull,'m')
 drawtab(b,-1 if prep else i)
 for j in range(8):
  cs,ss=event(b,j);p=code[ss]
  if p:mid(196+108*j,1779,p,35,pal[p],'b')
 line(55,1814,1025,1814,'#544b40')
 if practice:
  a={'intro':'慢速分节练习','demo':'听示范  ·  60 BPM','solo':'你来弹  ·  60 BPM','ready':'准备  ·  60 BPM'}[mode]
  if mode=='demo':q='下一轮只留节拍'
  elif mode=='solo':q='下一条  '+sh[chord(order[unit],0)] if unit<len(order) else '练习完成'
  else:q='每拍拨两下' if min(meas[b-1]['strings'])>0 else ('只扫一次' if event(b,0)[1]==0 else '注意休止位置')
 else:
  a='谱上数字是品位'
  if b==N and i>=4:q='收尾'
  else:
   nc,ns=event(b,4) if i<4 else event(b+1,0)
   q='准备停手' if ns<0 else ('保持 ' if nc==c else '准备换 ')+sh[nc]+'  ·  '+(str(ns)+' 弦起' if ns else '轻扫')
  if count:q='第 5 秒开始'
 if en:
  if practice:
   a={'intro':'Slow practice','demo':'Listen   ·   60 BPM','solo':'Play   ·   60 BPM','ready':'Ready   ·   60 BPM'}[mode]
   if mode=='demo':q='Next round: clicks only'
   elif mode=='solo':q='Next: '+sh[chord(order[unit],0)] if unit<len(order) else 'Last pattern'
   else:q='Two notes per beat' if min(meas[b-1]['strings'])>0 else ('Strum once' if event(b,0)[1]==0 else 'Watch the rests')
  else:
   a='TAB numbers = frets'
   if count:q='Start at 5 seconds'
   elif b==N and i>=4:q='Finish'
   else:q='Rest ahead' if ns<0 else ('Hold ' if nc==c else 'Next: ')+sh[nc]+('   ·   S'+str(ns) if ns else '   ·   Strum')
 t(55,1860,a,31,teal,'s');end(1024,1860,q,34,gold,'s')
 return l.im,s,rest
