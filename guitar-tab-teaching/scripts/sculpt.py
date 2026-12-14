import numpy as np, math
from PIL import Image,ImageDraw,ImageFilter
from pathlib import Path
W,H=842,402
def blend(a,b,k):
 return np.maximum(a,b)+np.maximum(0,k-np.abs(a-b))**2/(4*k)
def path(pts):
 p=np.array(pts,dtype='f');q=np.vstack([p[0],p,p[-1]])
 for j in range(len(p)-1):
  a,b,c,d=q[j:j+4]
  for t in np.linspace(0,1,max(2,int(np.linalg.norm(b[:2]-c[:2])/1.35))):
   yield b+.5*t*((c-a)+t*((2*a-5*b+4*c-d)+t*(3*(b-c)+d-a)))
def sculpt(act=0,r=5,p=0,k=1):
 h,w=H*k,W*k;Y,X=np.mgrid[:h,:w].astype('f')/k;X-=156;Y-=88;Y-=p*97 if act==0 else 0
 def fresh():return np.full((h,w),-150,dtype='f')
 def tube(seq,depth=.91):
  z=fresh()
  for x,y,m,r in path(seq):
   x+=156;y+=88+(p*97 if act==0 else 0);a=max(0,int((x-r)*k));b=min(w,math.ceil((x+r)*k));c=max(0,int((y-r)*k));d=min(h,math.ceil((y+r)*k))
   if d<=c or b<=a:continue
   u=np.s_[c:d,a:b];x-=156;y-=88+(p*97 if act==0 else 0);sq=r*r-(X[u]-x)**2-(Y[u]-y)**2
   z[u]=np.maximum(z[u],np.where(sq>0,m+depth*np.sqrt(np.maximum(0,sq)),-150))
  return z
 def blur(x,r):
  a=np.pad(x,((4*k,4*k),(4*k,4*k)),mode='edge')
  for j in range(3):
   for axis in (0,1):
    a=(a*2+np.roll(a,k,axis=axis)+np.roll(a,-k,axis=axis))*.25
  return a[4*k:-4*k,4*k:-4*k]
 def patch(x,y,rx,ry,a):
  u=X-x;v=Y-y;co=math.cos(a);si=math.sin(a)
  return (u*co+v*si)/rx,(-u*si+v*co)/ry
 def spot(x,y,rx,ry,a=0):
  u,v=patch(x,y,rx,ry,a);return np.exp(-u*u-v*v)
 t=(r-5)*37;down=(p*14 if act>3 else 0);sweep=p if act==0 else 0
 ty=103-t+down
 if act==0:ty=ty*(1-p)+154*p
 tx=445+max(0,ty-104)*.20-(ty-95)**2*.0014
 # Thumb originates beneath the metacarpals and passes on the neck side.
 thumb=tube([(213,10,102,66),(282,5+.15*t*-1,86,48),(350,ty*.45-9,70,33),(tx-58,ty-18,44,27),(tx-21,ty-6,25,23),(tx,ty,21,20)])
 palm=tube([(-218,-126,136,108),(-104,-92,137,90),(-5,-46,142,87),(92,-3,145,112),(143,18,144,119),(162,31,142,114)],.42)
 z=blend(thumb,palm,25)
 # MCP, proximal and distal interphalangeal joints, then pad; depth measured out from the soundboard.
 fingers=[[(266,19,162,34),(347,98,108,27),(370,143,67,21),(366,170,24,18)],
 [(223,75,164,35),(292,156,115,28),(305,191,62,22),(296,210,23,19)],
 [(173,120,161,33),(227,200,111,26),(241,230,62,21),(230,249,22,18)],
 [(130,142,150,28),(164,198,112,21),(167,221,84,17),(160,235,61,15)]]
 masks=[];creases=np.zeros_like(z);bumps=creases.copy();nails=[]
 for i,seq in enumerate(fingers):
  flex=p if act==3-i and i!=3 else 0
  seq=np.array(seq,dtype='f')
  seq[1:,:3]+= np.array([[-2,-4,3],[-6,-12,10],[-13,-22,16]])*flex
  seq[1:,:3]+= np.array([[0,-2,4],[-2,-5,13],[-3,-6,20]])*sweep
  if i==3:seq[1:,0]-=p*3 if act==1 else 0
  (ax,ay,az,aw),(bx,by,bz,bw),(cx,cy,cz,cw),(dx,dy,dz,dw)=seq
  arm=[(ax-84+26*(i==3),ay-82,140,aw+12),(ax-32,ay-30,151,aw+7),seq[0],(ax*.4+bx*.6,ay*.4+by*.6,az*.4+bz*.6,aw*.87),seq[1],(bx*.44+cx*.56,by*.44+cy*.56,bz*.44+cz*.56,bw*.83),seq[2],seq[3]]
  f=tube(arm);masks.append(f)
  z=blend(z,f,12+26*spot(ax-40,ay-38,114,114))
  bumps+=spot(ax-14,ay-14,33,30)*4.5+spot(ax-59,ay-67,96,10,.80)*1.3
  for x,y,rr,a in [(bx-1,by,bw,-.48),(cx,cy,cw,.06),(ax,ay,aw,-.64)]:
   u,v=patch(x,y,rr,rr,a)
   for off,lv in [(-.13,.09),(0, .13),(.126,.075)]:
    creases+=lv*np.exp(-((v+.12*u*u-off)/.037)**2-3.2*u*u)
  nails.append((cx*.51+dx*.49,cy*.36+dy*.64,cw*.61,cw*.5,.07+.14*i))
 # Nails sit on the dorsal face, little finger folds away behind the hand.
 nails.append((tx-9,ty-4,16,11,.26+.002*(ty-60)))
 raw=z.copy();mask=raw>0
 z=blur(z,1.35)+bumps
 dy,dx=np.gradient(z);dx*=k;dy*=k
 n=1/np.sqrt(1+dx*dx+dy*dy);nx=-dx*n;ny=-dy*n
 L=np.clip(-.45*nx-.65*ny+.61*n,0,1)
 spec=np.clip(-.25*nx-.38*ny+.89*n,0,1)**22
 edge=np.clip(.86*nx-.42*ny+.05*n,0,1)**5
 ao=0.
 for d in (6,14,27,49):
  c=0
  for a in np.arange(8)*np.pi/4:
   hh=np.roll(z,(round(d*k*np.sin(a)),round(d*k*np.cos(a))),axis=(0,1))-z
   hh[(Y<d*np.sin(a)-88)|(X<d*np.cos(a)-156)]=-300
   c+=np.clip((hh*n/d+nx*np.cos(a)+ny*np.sin(a))*.62-.04,0,1)
  ao+=c/32
 grain=np.random.default_rng(29).normal(0,1,(h,w)).astype('f')
 shade=(1-np.minimum(ao*.66,.57))*(1-.56*creases)
 rgb=np.stack([162+90*L,88+113*L,56+111*L],axis=-1)*shade[:,:,None]+(spec*16+grain*1.03+edge*37)[:,:,None]
 for j,(x,y,rx,ry,a) in enumerate(nails):
  u,v=patch(x,y,rx,ry,a)
  if j==4:u,v=v,-u
  m=np.abs(u)**2.9+np.abs(v)**2.4
  amt=np.clip((1.11-m)*6,0,1)*((raw<96) if j==4 else (raw<151))
  rgb*=1-.18*np.exp(-((m-1.03)/.18)**2)[:,:,None]
  color=np.array([217,145,123])+(12*v+28*np.exp(-((u+.45)/.23)**2-2*v*v)+np.where(v>.65-.14*u*u,29,0))[:,:,None]
  rgb+=amt[:,:,None]*(color-rgb)*.77
 rgba=np.concatenate([rgb,(mask*255)[:,:,None]],axis=2)
 return Image.fromarray(np.clip(rgba,0,255).astype('uint8')).resize((638,304),Image.Resampling.LANCZOS)
