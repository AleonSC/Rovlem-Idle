# python3 gif.py: frames/ -> entrance.gif (half size) and entrance-keyframes.png (4 moments side by side).
import glob,os
from PIL import Image
d=os.path.dirname(os.path.abspath(__file__));fs=sorted(glob.glob(d+'/frames/f*.png'))
im=[Image.open(f).convert('RGB').resize((720,450),Image.LANCZOS) for f in fs]
hold=[im[-1]]*30+[im[0]]*6
(im+hold)[0].save(d+'/entrance.gif',save_all=True,append_images=(im+hold)[1:],duration=50,loop=0,optimize=True)
ks=[4,9,17,30];W=720;strip=Image.new('RGB',(W*len(ks)+10*(len(ks)-1),450),(0,0,0))
for n,k in enumerate(ks):strip.paste(im[min(k,len(im)-1)],(n*(W+10),0))
strip.save(d+'/entrance-keyframes.png')
