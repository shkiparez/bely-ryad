# PNG из Blender -> лёгкие webp в ../img
import sys,glob,os
from PIL import Image
o=sys.argv[1]; bx=None
H=['hero-crown','hero-mid','hero-root']
for n in H:
    b=Image.open(f'{o}/{n}.png').getbbox(); bx=b if bx is None else (min(bx[0],b[0]),min(bx[1],b[1]),max(bx[2],b[2]),max(bx[3],b[3]))
for f in glob.glob(o+'/*.png'):
    n=os.path.basename(f)[:-4]; i=Image.open(f).convert('RGBA')
    if n in H: i=i.crop(bx)
    elif not n.startswith(('t-','about')): i=i.crop(i.getbbox())
    i.save(f'../img/{n}.webp',quality=88,method=6); print(n,i.size,os.path.getsize(f'../img/{n}.webp')//1024,'KB')
