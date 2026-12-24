# Полный оборот зуба для экрана загрузки -> img/spin.webp и SPIN в js/tooth.js
# TURN=360 FR=36 blender -b -P render/scene.py -- <папка> .5 96 hero-crown hero-mid hero-root
# python render/pack_spin.py <папка>   (после pack_hero.py)
import sys,json,re
from PIL import Image
o=sys.argv[1]; N=36; C=6; HT=440
def comp(i):
    b=None
    for n in ('root','mid','crown'):
        f=Image.open(f'{o}/hero-{n}-{i:02d}.png').convert('RGBA'); b=f if b is None else Image.alpha_composite(b,f)
    return b
F=[comp(i) for i in range(N)]
src=open('js/tooth.js',encoding='utf-8').read(); T=json.loads(re.search(r'const T3 = (.*);',src).group(1))['desk']
# собираем прямой ракурс из кадров первого экрана и совмещаем с ним оборот
W0=T['parts']['crown']['w']; H0=round(sum(p['h'] for p in T['parts'].values())/sum(p['part'] for p in T['parts'].values())); ref=Image.new('RGBA',(W0,H0))
k=(T['n']-1)//2
for n in ('root','mid','crown'):
    p=T['parts'][n]; s=Image.open(f'img/hero-{n}.webp').convert('RGBA').crop((k%T['cols']*p['w'],k//T['cols']*p['h'],(k%T['cols']+1)*p['w'],(k//T['cols']+1)*p['h']))
    ref.alpha_composite(s,(0,min(round(p['top']*H0),H0-p['h'])))
box=lambda im:im.getchannel('A').point(lambda v:255*(v>40)).getbbox()
r,q=box(ref),box(F[0]); z=(q[3]-q[1])/(r[3]-r[1]); cx=(q[0]+q[2])/2-((r[0]+r[2])/2-W0/2)*z; cy=(q[1]+q[3])/2-((r[1]+r[3])/2-H0/2)*z
B=[box(i) for i in F]; hw=max(max(cx-b[0],b[2]-cx) for b in B)+3; hh=max(max(cy-b[1],b[3]-cy) for b in B)+3
h=HT; w=round(HT*hw/hh); sh=Image.new('RGBA',(w*C,h*-(-N//C)))
for i,f in enumerate(F): sh.paste(f.transform((w,h),Image.Transform.AFFINE,(2*hw/w,0,cx-hw,0,2*hh/h,cy-hh),Image.Resampling.BICUBIC),(i%C*w,i//C*h))
gl=[round(255*(v/255)**1.02) for v in range(256)]; rl=[round(v*(.80+.20*(v/255)**2)) for v in range(256)]
R,G,Bl,A=sh.split(); Image.merge('RGBA',(R.point(rl),G.point(gl),Bl,A)).save('img/spin.webp',quality=58,method=6)
d=dict(n=N,cols=C,w=w,h=h,kw=round(2*hw/z/W0,4),kh=round(2*hh/z/H0,4))
src=re.sub(r'\n?const SPIN = .*;','',src).rstrip('\n'); open('js/tooth.js','w',encoding='utf-8',newline='\n').write(src+'\nconst SPIN = '+json.dumps(d)+';\n')
print(d,'ref',r,'spin',q,'масштаб',round(z,4))
