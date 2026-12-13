"""Shared drawing vocabulary for The Fourth Note. Logical frame 1600 × 900."""
from math import *
import random, os, functools
import skia as s
import numpy as np
from functools import lru_cache
W,H=1600,900
INK=0x060e1b
ICE=0x8afffc
GOLD=0xffbd67
MILK=0xfff6df
coral=0xff8061
SAMPLE=s.SamplingOptions(s.FilterMode.kLinear)
ADD=s.BlendMode.kPlus
NORMAL=s.BlendMode.kSrcOver
def sat(u):return max(0.,min(1.,u))
def sm(u):u=sat(u);return u*u*(3-2*u)
def ease(t,a=0,b=1):return sm((t-a)/(b-a))
def mix(a,b,u):return a+(b-a)*u
def window(t,a,b,fade=.45):return min(ease(t,a,a+fade),ease(t,b,b-fade))
def C(k,a=1):return (round(255*sat(a))<<24)|k
def blend(k,l,u):return sum(round(mix(k>>i&255,l>>i&255,sat(u)))<<i for i in (0,8,16))
def paint(k,a=1,w=0,mode=NORMAL,aa=True):
 p=s.Paint(AntiAlias=aa,BlendMode=mode)
 if isinstance(k,int):p.setColor(C(k,a))
 else:p.setShader(k);p.setAlphaf(sat(a))
 if w>0:p.setStyle(s.Paint.kStroke_Style);p.setStrokeWidth(w);p.setStrokeCap(s.Paint.kRound_Cap);p.setStrokeJoin(s.Paint.kRound_Join)
 return p
def colors(p):return [C(*x) if type(x)==tuple else C(x) for x in p]
def linear(x,y,u,v,p,pos=None):return s.GradientShader.MakeLinear([(x,y),(u,v)],colors(p),pos)
def rad(x,y,r,p,pos=None):return s.GradientShader.MakeRadial((x,y),max(0.01,r),colors(p),pos)
def rect(c,x,y,w,h,k,a=1,r=0,d=0,mode=NORMAL):
 box=s.Rect.MakeXYWH(x,y,w,h)
 if r:c.drawRoundRect(box,r,r,paint(k,a,d,mode))
 else:c.drawRect(box,paint(k,a,d,mode,d>0))
def circ(c,x,y,r,k,a=1,d=0,mode=NORMAL):
 if r>0 and a>0:c.drawCircle(x,y,r,paint(k,a,d,mode))
def oval(c,x,y,w,h,k,a=1,d=0,mode=NORMAL):c.drawOval(s.Rect.MakeLTRB(x-w,y-h,x+w,y+h),paint(k,a,d,mode))
def arc(c,x,y,r,start,sweep,k,a=1,d=1,mode=NORMAL):c.drawArc(s.Rect.MakeLTRB(x-r,y-r,x+r,y+r),start,sweep,False,paint(k,a,d,mode))
def ln(c,x,y,u,v,k,a=1,d=1,mode=NORMAL):c.drawLine(x,y,u,v,paint(k,a,d,mode))
def poly(c,pts,k,a=1,d=0,mode=NORMAL):c.drawPath(s.Path.Polygon(pts,not d),paint(k,a,d,mode))
def glow(c,x,y,r,k,a=1,squash=1,mode=ADD):
 if r<.01 or a<.003:return
 if squash!=1:c.save();c.translate(x,y);x=y=0;c.scale(1,squash)
 circ(c,x,y,r,rad(x,y,r,[(k,1),(k,.66),(k,.23),(k,.063),(k,0)],[0,.13,.39,.7,1]),a,0,mode)
 if squash!=1:c.restore()
def spark(c,x,y,r,k=GOLD,a=1,f=1):
 glow(c,x,y,r*9,k,.65*a)
 glow(c,x,y,r*15*f,k,.8*a,.038/f)
 circ(c,x,y,r,0xfffaee,a,0,ADD)
def wash(c,k,a=1,mode=NORMAL):
 if a>0:c.drawColor(C(k,a),mode)
def xy(x,y,r,a):return x+r*cos(a),y+r*sin(a)
@lru_cache(None)
def font(sz,face):
 if face in ('mono','bold'):
  p=os.getenv('MONO_FONT','/usr/share/fonts/truetype/dejavu/DejaVuSansMono'+('-Bold' if face=='bold' else '')+'.ttf')
  f=s.Typeface.MakeFromFile(p)
 else:
  nm=('Serif' if 'serif' in face else 'Sans')+'CJK-'+('Bold' if '+' in face else 'Regular')
  p=os.getenv('CJK_'+face.replace('+','_BOLD').upper(),'/usr/share/fonts/opentype/noto/Noto'+nm+'.ttc')
  f=s.Typeface.MakeFromFile(p,2 if p.endswith('ttc') else 0)
 if not f: raise ValueError('Missing font: '+p)
 ff=s.Font(f,sz);ff.setEdging(s.Font.Edging.kAntiAlias);ff.setSubpixel(True);ff.setHinting(s.FontHinting.kNone)
 return ff
def label(c,txt,x,y,sz,k=MILK,a=1,face='mono',space=0,align=.5,d=0):
 if a<=0:return
 f=font(sz,face);p=paint(k,a,d)
 x-=align*(f.measureText(txt)+space*(len(txt)-1))
 if space:
  for ch in txt:c.drawString(ch,x,y,f,p);x+=f.measureText(ch)+space
 else:c.drawString(txt,x,y,f,p)
def blit(c,img,x,y,w=None,h=None,a=1,mode=NORMAL):
 if w==None:w=img.width()
 if h==None:h=w*img.height()/img.width()
 c.drawImageRect(img,s.Rect.MakeXYWH(x,y,w,h),SAMPLE,s.Paint(Alphaf=sat(a),BlendMode=mode))
def raster(w,h,fn,scale=1):
 surf=s.Surface(round(w*scale),round(h*scale));c=surf.getCanvas();c.clear(0);c.scale(scale,scale);fn(c)
 return surf.makeImageSnapshot()
def test(fn,path='ex.jpg',w=1000,h=None):
 h=h or round(w*9/16); im=raster(1600,h*1600/w,fn,w/1600)
 im.save(path,s.kJPEG,96)
if __name__=='__main__':
 test(lambda c:(wash(c,INK),glow(c,800,450,400,ICE,.5),label(c,'第四声',800,450,86,face='serif',space=20),poly(c,[(1,1),(111,1),(122,122)],GOLD)))
