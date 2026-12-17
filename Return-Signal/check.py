import subprocess,sys
from PIL import Image,ImageDraw
sec=list(map(float,sys.argv[1:]))
c=Image.new('RGB',(1440,270*((len(sec)+2)//3)))
for i,t in enumerate(sec):
    buf=subprocess.check_output(['./lens',str(int(t*24)),str(int(t*24)+1)])
    pic=Image.frombytes('RGB',(1280,720),buf).resize((480,270))
    ImageDraw.Draw(pic).text((12,5),str(t),fill='white')
    c.paste(pic,(480*(i%3),270*(i//3)))
c.save('cache/sheet.jpg',quality=95)
