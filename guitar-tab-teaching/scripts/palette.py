import numpy as np, math,glob,wave,os,subprocess
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
fonts=glob.glob('/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/PingFang*.ttc') + glob.glob('/System/Library/Fonts/PingFang*.ttc')
P=fonts[0] if fonts else '/System/Library/Fonts/STHeiti Medium.ttc'
A='/System/Library/Fonts/Avenir Next.ttc'
I='/System/Library/Fonts/Supplemental/Georgia Italic.ttf'
W,H=1080,1920
gold='#ffbf62'; white='#fff3db'; dull='#bcb8af'; dark='#171818'; ink='#2c241e'; teal='#93d9c4'; red='#98402d'
@lru_cache(None)
def font(sz,k):
 f,n={'s':(P,11),'m':(P,7),'r':(P,3),'i':(I,0),'a':(A,2),'b':(A,0)}[k]
 return ImageFont.truetype(f,sz,index=1 if f==P and not fonts else n)
def t(x,y,v,sz,c=white,k='m',a='lm'):
 f=font(sz,k)
 D.text((x,y),str(v),font=f,anchor=a,fill=c)
def mid(x,y,*a): t(x,y,*a,a='mm')
def end(x,y,*a): t(x,y,*a,a='rm')
def line(x,y,x1,y1,c,w=2): D.line((x,y,x1,y1),fill=c,width=w)
def box(x,y,u,v,c,r=0): D.rounded_rectangle((x,y,u,v),radius=r,fill=c)
def dot(x,y,r,c): D.ellipse((x-r,y-r,x+r,y+r),fill=c)
Y,X=np.mgrid[:H,:W].astype('f')
shade=(np.exp(-((X-130)**2+(Y+40)**2)/420000)*.96+np.exp(-((X-875)**2+(Y-1970)**2)/250000)*.35)
base=Image.fromarray(np.clip(np.array([18,21,22])+shade[:,:,None]*[45,21,10]+np.random.default_rng(121).normal(0,1.55,(H,W,1)),0,255).astype('uint8'))
del X,Y,shade
names=['空弦','食指','中指','无名指','小指']
