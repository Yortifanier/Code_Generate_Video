#!/bin/bash
set -eu
cd "$(dirname "$0")"
export XDG_CACHE_HOME="$PWD/build"
python3 view.py 30 102 126 192 232 285 349 385 460 505 590 668
python3 - <<'PY'
from PIL import Image
c=Image.new('RGB',(1536,1152))
for n,i in enumerate([30,102,126,192,232,285,349,385,460,505,590,668]):
    c.paste(Image.open('build/test%d.jpg'%i).resize((512,288)),(n%3*512,n//3*288))
c.save('build/contact.jpg',quality=94)
PY
