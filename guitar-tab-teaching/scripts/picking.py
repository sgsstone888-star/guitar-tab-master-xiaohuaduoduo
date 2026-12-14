"""Procedural guitar. Baked right-hand poses are projected from the audience side."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
import numpy as np, math,functools
from palette import font
W,H=638,304
assets=Path(__file__).parent/'poses'
K=2
def string_y(s):return 116.4+(6-s)*27.98
def paint(q):
 d=ImageDraw.Draw(q)
 def line(pts,col,w=1):d.line([(round(x*K),round(y*K)) for x,y in pts],fill=col,width=max(1,round(w*K)),joint='curve')
 def circle(x,y,r,col,w=0):
  p=((x-r)*K,(y-r)*K,(x+r)*K,(y+r)*K)
  if w:d.ellipse(p,outline=col,width=round(w*K))
  else:d.ellipse(p,fill=col)
 return d,line,circle
@functools.lru_cache(None)
def wood():
 y,x=np.mgrid[:H*K,:W*K]/K
 grain=np.random.default_rng(431).normal(0,1,(H*K,W*K))
 h=y+.001*x+np.sin(.02*y+x*.001)*4
 lum=(1-.16*(np.hypot(x-285,y-148)/340)**2)*(.98+.055*np.sin(h*.32)+.029*np.cos(h*1.42)+.026*np.cos(h*4.2)+.025*grain+.03*np.sin(.8*h))
 rgb=lum[:,:,None]*[175,100,47]+np.clip((x-220)/8,0,28)[:,:,None]
 q=Image.fromarray(np.uint8(np.clip(rgb,0,255)))
 d,line,circle=paint(q)
 for r,c in [(172,'#422411'),(170,'#e8b373'),(168,'#251710'),(165,'#e3b881'),(163,'#412417'),(155,'#d3a76d'),(153,'#40231c'),(150,'#d3974b'),(142,'#5d351d'),(140,'#21140f'),(134,'#0f0d0b')]:
  circle(312,182,r,c)
 for t in range(104):
  def rad(r,z):return (312+r*math.cos(z*math.pi/52),182+r*math.sin(z*math.pi/52))
  line([rad(156,t),rad(162,t+.5),rad(156,t+1)],'#bd834d',1)
 d.rounded_rectangle((486*K,86*K,650*K,289*K),radius=7*K,fill='#723e21')
 d.rounded_rectangle((486*K,80*K,650*K,284*K),radius=6*K,fill='#2a1915',outline='#c58e54',width=3)
 for j in range(84):
  u=85+j*2.28;line([(490,u),(638,u)],'#38251e',.5)
 for fx in [515,568,625]:
  for off,c,w in [(2,'#0f0b0a',6),(0,'#817365',5),(-1,'#f0e7ce',1.6)]:line([(fx+off,83),(fx+off,281)],c,w)
 circle(596,186,7,'#cbb89a')
 return q
@functools.lru_cache(120)
def pose(s,r,p):
 if not p:s=r
 if r!=round(r):s=7
 if r==round(r):r=int(r);s=int(s)
 h=Image.open(assets/f'{s}_{r}_{p}.webp').convert('RGBA')
 a=h.getchannel('A');sh=Image.new('L',(W,H));sh.paste(a,(5,12))
 sh=sh.filter(ImageFilter.GaussianBlur(10)).point(lambda x:x*.59)
 return h,sh
@functools.lru_cache(360)
def playing(s,phase,r,next_r=None):
 colors=['#ffbf62','#ff9579','#83c6ff','#81dfba','#ffbf62','#ffbf62','#ffbf62']
 if not r in (4,5,6):r=5
 move=[0,3,5,6,6,5,4,3,2,1,0,0,0][phase] if s>0 else 0
 if s==0:move=[0,1,3,5,6,6,6,5,4,3,2,1,0][phase]
 color=colors[max(0,s)]
 rr=r
 if s in (1,2,3) and next_r in (4,5,6) and next_r!=r and phase>=9:
  rr=round((r+(next_r-r)*(phase-8)/4)*4)/4;move=0
 hand,shade=pose(s if s<=3 else r,rr,move)
 q=wood().copy();d,line,circle=paint(q)
 for j in range(6,0,-1):
  hit=s==j or (s==0 and j<=r)
  y=string_y(j)
  vib=4.6*math.sin(phase*1.75)*math.exp(-phase*.22) if hit else 0
  a=[(0,y),(295,y+vib),(W,y)]
  line([(x,u+3) for x,u in a],'#1b100d',1.4+.43*j)
  line(a,color if hit else '#c08a50' if j>=4 else '#c4b59f',4.5 if hit else .9+.59*j)
  if not hit:line([(x,u-.24*j) for x,u in a],'#f5e4c2',.55+.10*j)
 q=q.resize((W,H),Image.Resampling.LANCZOS)
 q.paste((13,7,5),(0,0,W,H),shade)
 q.paste(hand,(0,0),hand)
 overlay=Image.new('RGBA',(W*K,H*K))
 d,line,circle=paint(overlay)
 for a in range(1,7):
  y=string_y(a);hot=a==s or (s==0 and a<=r)
  circle(20,y,13,color if hot else '#211912')
  d.text((40,y*2),str(a),anchor='mm',font=font(43,'b'),fill='#201912' if hot else '#f3ebdb')
 if s>=0:
  p=move/6
  ys=string_y(s) if s else string_y(r)*(1-p)+string_y(1)*p
  tx,ty={1:(295-8*p,249-14*p),2:(345-8*p,219-14*p),3:(396-8*p,187-14*p)}.get(s,(447,ys-3+10*p*(s!=0)))
  circle(tx,ty,21,'#281914',3.8);circle(tx,ty,20,color,2.7)
  dy=1 if s>=4 or s==0 else -1
  x=544
  circle(x,ys,18,'#191612')
  line([(x,ys-11*dy),(x,ys+10*dy)],color,3.1)
  line([(x-8,ys+2*dy),(x,ys+10*dy),(x+8,ys+2*dy)],color,3.1)
 d.rounded_rectangle((487*K,14*K,626*K,56*K),radius=13,fill='#291a11')
 line([(583,35),(614,35)],'#ffdc99',2.3)
 line([(606,28),(614,35),(606,42)],'#ffdc99',2.3)
 q.paste(overlay.resize((W,H),Image.Resampling.LANCZOS),(0,0),overlay.getchannel('A').resize((W,H),Image.Resampling.LANCZOS))
 return q
