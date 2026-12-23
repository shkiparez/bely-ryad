# Кадры поворота зуба -> листы webp: img/hero-*.webp (компьютер, 49 ракурсов) и img/hero-*-m.webp (телефон, 25)
import sys,json
from PIL import Image
o=sys.argv[1]; N=49; H=['hero-crown','hero-mid','hero-root']; out={}
F={n:[Image.open(f'{o}/{n}-{i:02d}.png').convert('RGBA') for i in range(N)] for n in H}
B=[i.getbbox() for n in H for i in F[n]]
X0,Y0,X1,Y1=min(b[0] for b in B),min(b[1] for b in B),max(b[2] for b in B),max(b[3] for b in B); W,HT=X1-X0,Y1-Y0
gl=[round(255*(v/255)**1.02) for v in range(256)]; rl=[round(v*(.80+.20*(v/255)**2)) for v in range(256)]
for suf,S,step,C in (('',.8,1,7),('-m',.62,2,5)):
    w=round(W*S); info={}
    for n in H:
        t=min(i.getbbox()[1] for i in F[n]); b=max(i.getbbox()[3] for i in F[n]); h=round((b-t)*S); fr=F[n][::step]
        sh=Image.new('RGBA',(w*C,h*-(-len(fr)//C)))
        for k,i in enumerate(fr): sh.paste(i.crop((X0,t,X1,b)).resize((w,h),Image.LANCZOS),(k%C*w,k//C*h))
        R,G,Bl,A=sh.split(); Image.merge('RGBA',(R.point(rl),G.point(gl),Bl,A)).save(f'img/{n}{suf}.webp',quality=80,method=6)
        info[n[5:]]=dict(w=w,h=h,top=round((t-Y0)/HT,4),part=round((b-t)/HT,4))
    out[suf]=dict(n=len(fr),cols=C,suf=suf,parts=info)
open('js/tooth.js','w',encoding='utf-8').write('/* размеры кадров зуба, создаёт render/pack_hero.py */\nconst T3 = '+json.dumps(dict(desk=out[''],phone=out['-m']))+f';\ndocument.documentElement.style.setProperty("--ar", "{W}/{HT}");\n')
print(W,HT)
