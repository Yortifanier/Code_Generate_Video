"""The lighthouse's gravitational mirage, from a numerical Schwarzschild lens.

The CPU integrator in geodesic.cpp compiles itself at first use with a C++17
compiler. Its orbit table depends only on impact parameter. Each frame rotates
the camera, follows rays to disk crossings, and samples a bent celestial sphere.
"""
from functools import lru_cache
from pathlib import Path
import ctypes as ct
import os
import subprocess
import math
import numpy as np
import skia as s
from scipy.ndimage import map_coordinates, gaussian_filter1d
from cosmos import tex, stars
from ink import blit, ADD

@lru_cache(None)
def _lens():
    build=Path('cache')
    build.mkdir(exist_ok=True)
    src=Path(__file__).resolve().with_name('geodesic.cpp')
    dest=(build/'geodesic.so').resolve()
    if not dest.exists() or src.stat().st_mtime_ns>dest.stat().st_mtime_ns:
        tmp=dest.with_suffix('.%s.so'%os.getpid())
        subprocess.run([os.environ.get('CXX','g++'),'-std=c++17','-march=native','-O3','-ffast-math','-fPIC','-shared',str(src),'-o',str(tmp)],check=True)
        tmp.replace(dest)
    lib=ct.CDLL(str(dest))
    lib.trace.argtypes=[ct.c_void_p,ct.c_int,ct.c_int,ct.c_void_p,ct.c_void_p]+[ct.c_float]*5
    lib.trace.restype=None
    return lib.trace

@lru_cache(None)
def _sky():
    # Wrap the edges by reflection to give the lens a continuous sky.
    surf=s.Surface(2048,1024)
    c=surf.getCanvas()
    c.clear(0xff030715)
    blit(c,tex('sky',0),0,0,2048,1024,a=.78)
    blit(c,stars(),0,0,2048,1024,a=1,mode=ADD)
    img=surf.makeImageSnapshot().toarray(colorType=s.kBGRA_8888_ColorType)
    m=np.concatenate([img,img[:,::-1]],axis=1)
    m=np.concatenate([m,m[::-1]],axis=0)
    return np.pad(m,((0,1),(0,1),(0,0)),mode='wrap')

@lru_cache(None)
def _plasma():
    rng=np.random.default_rng(893)
    # A logarithmic radius texture with turbulent, elongated orbital filaments.
    a=np.zeros((2048,1024),np.float32)
    yy,xx=np.mgrid[:2048,:1024].astype(np.float32)
    for ky,kx,weight in [(24,11,.16),(80,13,.12),(95,61,.09),(320,20,.18),(690,38,.13),(1100,110,.15),(1770,73,.1),(1460,310,.07)]:
        b=rng.standard_normal((ky,kx),dtype='f')
        a+=weight*map_coordinates(b,[yy*(ky/2048.0),xx*(kx/1024.0)],mode='grid-wrap',order=1)
    a+=.09*np.sin(.57*yy+.51*np.sin(xx*.0122718)+a*.92)
    a+=.08*np.cos(.15*yy+1.13*np.sin(xx*.0061359))
    a=.66+a
    def mip(sig):
        m=gaussian_filter1d(a,sig,axis=0,mode='wrap')
        return np.pad(m,((0,1),(0,1)),mode='wrap')
    return np.ascontiguousarray(np.stack([mip(1.2),mip(6.5)]),dtype='f')

def singularity(c,t,x,y,r,spin=0):
    """Fill the 1600 × 900 logical frame. r is shadow radius; spin is roll in degrees."""
    w,h=1280,720
    buf=np.empty((h,w,4),np.uint8)
    sky=_sky()
    disk=_plasma()
    _lens()(buf.ctypes.data,w,h,sky.ctypes.data,disk.ctypes.data,t,x*.8,y*.8,r*.8,math.radians(spin))
    img=s.Image.fromarray(buf,colorType=s.kBGRA_8888_ColorType,alphaType=s.kOpaque_AlphaType,copy=False)
    blit(c,img,0,0,1600,900)
