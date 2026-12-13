import moderngl as m
import os
from functools import lru_cache
os.environ.setdefault('LP_NUM_THREADS','2')
os.environ.setdefault('MESA_SHADER_CACHE_DISABLE','true')
@lru_cache(None)
def gl():return m.create_standalone_context(backend='egl',require=330)
