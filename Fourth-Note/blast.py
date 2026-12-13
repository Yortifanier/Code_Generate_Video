"""Particle-driven stellar explosion. The native projector is built on first use."""
import ctypes
from pathlib import Path
import subprocess
import sys
from ink import *

@lru_cache(None)
def _projector():
    src = Path(__file__).resolve().with_suffix('.cpp')
    lib = src.with_name('_stellar_' + sys.platform + ('.dll' if os.name=='nt' else '.so'))
    if not lib.exists() or lib.stat().st_mtime_ns < src.stat().st_mtime_ns:
        tmp=lib.with_name(lib.name+'.'+str(os.getpid()))
        flags=['-std=c++17','-O3','-ffast-math','-march=native','-fPIC',
               '-dynamiclib' if sys.platform=='darwin' else '-shared']
        subprocess.run([os.environ.get('CXX','c++'),*flags,str(src),'-o',str(tmp)],check=True)
        tmp.replace(lib)
    project=ctypes.CDLL(str(lib)).project_blast
    project.argtypes=[ctypes.c_void_p]+[ctypes.c_float]*5
    project.restype=ctypes.c_int
    return project

def blast(c,t,x,y,r,phase):
    u=sat(phase)
    img=np.empty((720,1280,4),dtype='uint8')
    count=_projector()(img.ctypes.data,x,y,r,t,u)
    surface=s.Image.fromarray(img,colorType=s.ColorType.kRGBA_8888_ColorType,
                            alphaType=s.AlphaType.kPremul_AlphaType,copy=False)
    blit(c,surface,0,0,1600,900)
    return count
