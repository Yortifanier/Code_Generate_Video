"""The Fourth Note / 第四声. The timeline, negative and final print."""
from pathlib import Path
import os, sys, subprocess as sp, argparse, time
os.chdir(Path(__file__).resolve().parent)
os.environ.setdefault('XDG_CACHE_HOME',str(Path.cwd()/'cache'))
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
from ink import *
from radio import radio
from cosmos import sky,planet,sun,shooting
from ice import plains,abyss,gravel
from craft import ship
from memory import memory

SHOTS=[0,16,25,38.5,42,46,48,54,59,65,72,79.5,88.5,96,114,121.5,126,130,135,144,150,157,164,174,180]
DIARY=[
 (4.55,7.95,'每次，都只响三声。'),
 (18.6,23.65,'我追着这串铃声，飞了七年。'),
 (26.25,30.85,'今天，终于找到了那颗星球。'),
 (33.1,37.3,'声音是从冰层下面传来的。'),
 (49.12,53.84,'我又回到了收到信号的那一刻。'),
 (55.18,58.85,'这次，我知道该往哪儿飞了。'),
 (73.65,78.15,'整座城，连一盏灯都没亮。'),
 (80.24,83.8,'只有那座钟还在走。'),
 (89.1,94.12,'我把铃声放慢了一千倍。'),
 (114.9,120.7,'他们把最后一个夏天，藏在了钟里。'),
 (126.08,129.93,'钟一次次拨回时间……'),
 (131.1,135.1,'是在等谁回答吗？'),
 (138.34,141.78,'「我听见了。」'),
 (150.35,155.82,'这一次，时间没有倒流。'),
 (164.12,168.4,'七年后，地球轨道。'),
]
def subtitles(c,t):
 for a,b,txt in DIARY:
  if a<t<b:
   f=window(t,a,b,.45)
   rect(c,0,662,W,238,linear(0,660,0,905,[(0x010714,0),(0x010714,.60)]),f)
   for d,k,bri in [(7,0x010714,.34),(3,0x010714,.75),(0,0xfff9ee,1)]:
    label(c,txt,800,818,36,k,bri*f,'sans',2.5,d=d)
def title(c,t):
 u=window(t,8.62,15.88,1.47)
 if not u:return
 x=409;y=392
 glow(c,x,y,622,0x010619,.83*u,.57,NORMAL)
 for j,ch in enumerate('第四声'):
  a=min(u,ease(t,8.7+.37*j,10.44+.37*j))
  x1=x+(j-1)*(153+1.5*(t-10))
  label(c,ch,x1,y+10*(1-u),108,0x050e1a,.25*a,'serif',d=6)
  label(c,ch,x1,y+10*(1-u),108,MILK,a,'serif')
 label(c,'THE FOURTH NOTE',x,461,19,0xffe2af,.96*u,'mono',7.1)
 for j in [-1,1]:
  ln(c,x+j*163,453,x+j*(166+43*u),453,GOLD,.7*u,1.4)
  circ(c,x+j*213,453,2.6,GOLD,u)
 for i in range(4):
  x1=x+(i-1.5)*32
  circ(c,x1,234,4.4,GOLD,u,1.5 if i==3 else 0)
  if i<3:glow(c,x1,234,21,GOLD,.55*u)
def overture(c,t):
 u=(t-8)/8
 sky(c,t,-35*u,-18*u,1+.1*u,1)
 planet(c,1235-83*u,405+11*u,226+89*u,-22+2*u,t)
 glow(c,1640,262,787,0xff8d55,.19)
 title(c,t)
 x=-70+688*u;y=740-110*u-36*sin(2.2*u)
 ship(c,t,x,y,64+81*u,-10+6*u,1.5)
def transit(c,t):
 from model import fly
 fast=t>=54
 u=(t-54)/5 if fast else (t-16)/9
 sky(c,t,-105*u,-60*u,1+u*.21,1)
 if fast:
  planet(c,1318-469*u,561+201*u,273+991*u*u,-24+15*u,t)
 else:planet(c,1490-795*u,977+412*u,642+318*u,-19+9*u,t)
 dist=(870*u+298*u*u)*(1.34 if fast else 1)
 gravel(c,t,dist,False,2)
 if fast:
  shooting(c,t,dist*5.7,1.3)
  fly(c,t,114+1231*u-146*sin(4*u),448-185*sin(pi*u)+342*u*u,229+322*sin(pi*u),-3+68*u*u,2,-11-33*u,18*sin(u*pi))
 else:
  v=ease(t,15.6,18.1);l=ease(t,18.1,25)
  fly(c,t,160+568*v+116*l,516-150*v+42*sin(u*7),215+405*v-305*l,-11+18*u,1.55,-8+37*v-65*l,-13+27*l)
 gravel(c,t,dist,True,2)
def noon(c,t):
 from blast import blast
 second=t>100
 f=(t-121.5)/4.5 if second else (t-38.5)/3.5
 sky(c,t,49*f,0,1.1,0)
 x=515+43*f;y=410-45*f;r=159+57*f
 sun(c,t,x,y,r)
 blast(c,t,x,y,r,f)
 planet(c,1393+93*f,683+61*f,212+47*f,-19,t)
 if second:glow(c,570,375,1301,0xff6a30,.16*f)
def lens(c,t):
 from blackhole import singularity
 if t<48:
  u=(t-46)/2
  singularity(c,t,800,450,494-415*sm(u),-39+53*u)
  wash(c,0x02030b,1-window(t,46,48,.44))
 else:
  u=(t-157)/7
  singularity(c,t,800+108*u,450,228-197*sm(u),11-41*u)
  wash(c,0xfff9dc,1-ease(u,0,.22))
  if u>.43:
   c.saveLayerAlpha(None,round(255*ease(u,.43,.83)))
   sky(c,t,-76*u,0,2.54-1.46*sm(u),2)
   c.restore()
   for j in range(4):
    f=(u-.44)*2-.112*j
    if f>0:circ(c,800-76*u,450,f*940,GOLD,.66*window(f,0,1,.32),1.3,ADD)
def ending(c,t):
 from orbs import earth
 from probe import probe
 u=(t-164)/16
 sky(c,t,42-74*u,-39+46*u,1.03,1,.49)
 v=ease(t,171,179)
 earth(c,1733-354*v,800-313*v,902-503*v,-18+15*u)
 glow(c,1210,118,651,0x89ebff,.39)
 x=427+252*ease(t,164,173)+56*v;y=479-118*u+106*v
 width=601+161*ease(t,164,171)-665*v
 for j,q in enumerate([166,167,168.5,171]):
  d=t-q
  if -.95<d<.2:
   r=980*(.2-d)
   circ(c,x,y,r,GOLD if j==3 else ICE,.48*window(d,-.95,.2,.13),1.6,ADD)
  if 0<d<2:
   glow(c,x,y,width*.76,GOLD if j==3 else ICE,.24*exp(-2*d))
 probe(c,t,x,y,width,-12+16*u,14+31*u,7+18*u)
 wash(c,0x02060d,ease(t,176.65,179.92))
def film(c,t):
 if t<8:radio(c,t)
 elif t<16:overture(c,t)
 elif t<25:transit(c,t)
 elif t<38.5:plains(c,t)
 elif t<42:noon(c,t)
 elif t<46:plains(c,t)
 elif t<48:lens(c,t)
 elif t<54:radio(c,t-48)
 elif t<59:transit(c,t)
 elif t<65:abyss(c,t)
 elif t<96 or 114<=t<121.5 or 126<=t<150:
  from vault import chamber
  chamber(c,t)
 elif t<114:
  memory(c,t-96)
  wash(c,0xbdffff,1-ease(t,96,96.69))
  wash(c,0xffd4a3,ease(t,113.43,114))
 elif t<126:noon(c,t)
 elif t<157:
  from vault import transmit
  transmit(c,t)
 elif t<164:lens(c,t)
 else:ending(c,t)
 # Corner shading and titles
 c.save();c.translate(800,450);c.scale(1,.68)
 rect(c,-801,-668,1602,1336,rad(0,0,1050,[(0x000718,0),(0x000715,0),(0x000712,.20),(0x00030e,.47)],[0,.49,.81,1]))
 c.restore()
 subtitles(c,t)
def still(t,w):
 test(lambda c:film(c,t),'still_%g.jpg'%t,w)
def reel(start,end,w,fps,folder):
 h=w*9//16
 frames=np.empty((h,w,4),dtype=np.uint8)
 surface=s.Surface(frames,colorType=s.kBGRA_8888_ColorType)
 c=surface.getCanvas();c.scale(w/1600,w/1600)
 target=folder/('%06d.mp4'%round(start*fps))
 tmp=folder/('partial-%d.mp4'%os.getpid())
 cmd=['ffmpeg','-nostdin','-hide_banner','-v','error','-y','-f','rawvideo','-pix_fmt','bgra','-r',str(fps),'-s',f'{w}x{h}','-i','pipe:0','-an','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-threads','2','-preset','veryfast','-crf','16','-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-g',str(fps*3),str(tmp)]
 p=sp.Popen(cmd,stdin=sp.PIPE)
 mark=time.monotonic()
 for i in range(round(start*fps),round(end*fps)):
  c.clear(C(INK));c.save();film(c,i/fps);c.restore();p.stdin.write(memoryview(frames))
  if i%(fps*4)==0:print('t=%g'%float(i/fps),'elapsed',round(time.monotonic()-mark,1),flush=True)
 p.stdin.close()
 if p.wait()!=0:raise RuntimeError('FFmpeg error')
 tmp.replace(target)
 print('Completed',start,end,round(time.monotonic()-mark,1),'s',flush=True)
def assemble(args,folder):
 files=[folder/('%06d.mp4'%round(t*args.fps)) for t in SHOTS[:-1]]
 for p in files:
  if not p.is_file():raise FileNotFoundError(p)
 cat=folder/'reels.txt';cat.write_text(''.join("file '"+p.name+"'\n" for p in files))
 if not Path('score.wav').exists():sp.run([sys.executable,'score.py'],check=True)
 sp.run(['ffmpeg','-nostdin','-v','error','-y','-f','concat','-safe','0','-i',str(cat),'-i','score.wav','-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart','-t','180','-metadata','title=第四声 | The Fourth Note',args.output],check=True)
if __name__=='__main__':
 parser=argparse.ArgumentParser()
 parser.add_argument('--width',type=int,default=1920)
 parser.add_argument('--fps',type=int,default=24)
 parser.add_argument('--output',default='The_Fourth_Note.mp4')
 parser.add_argument('--stills',type=float,nargs='+')
 parser.add_argument('--parts',type=int,nargs='+')
 parser.add_argument('--join',action='store_true')
 args=parser.parse_args()
 folder=Path('reels_%d_%d'%(args.width,args.fps));folder.mkdir(exist_ok=True)
 if args.stills:
  for t in args.stills:still(t,args.width)
 elif args.join:assemble(args,folder)
 else:
  for j in (args.parts or range(len(SHOTS)-1)):reel(SHOTS[j],SHOTS[j+1],args.width,args.fps,folder)
  if not args.parts:assemble(args,folder)
