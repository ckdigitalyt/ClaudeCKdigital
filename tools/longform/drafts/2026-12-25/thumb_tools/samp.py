import json,subprocess,numpy as np
from PIL import Image,ImageFilter
S='/tmp/claude-0/s/380597085091/scratchpad/cand/'
def sepia(p,keep=None):
    im=Image.open(p).convert('RGB').resize((1280,720),Image.LANCZOS); a=np.asarray(im).astype(float)
    g=a@[.35,.5,.15]; g=np.clip((g-g.mean())*1.08+g.mean(),0,255)/255
    o=np.stack([g**.80*250,g**.93*228,g**1.18*190],-1)+np.random.default_rng(1).normal(0,5,g.shape)[...,None]
    y,x=np.mgrid[0:720,0:1280]; o*=(1-.38*np.clip((((x-640)/760)**2+((y-360)/440)**2)-.55,0,1))[...,None]
    if keep:
        m=Image.new('L',(1280,720),0)
        from PIL import ImageDraw
        for e in keep: ImageDraw.Draw(m).ellipse(e,fill=255)
        m=np.asarray(m.filter(ImageFilter.GaussianBlur(9))).astype(float)[...,None]/255; o=o*(1-m)+np.clip(a*1.08,0,255)*m
    return Image.fromarray(np.clip(o,0,255).astype('uint8'))
sepia(S+'n4/sheets/saban_shampoo/ua1.jpg').save(S+'fin/s2.jpg',quality=95)
sepia(S+'fin/p.jpg').save(S+'fin/p2.jpg',quality=95)
def v(art,l1,l2,strip,y): return dict(art=art,focus=[.5,.5],grade='soft',badge=None,title='x',blocks=[dict(t=l1,at=[30,24],w=520,h=130,c='white'),dict(t=l2,at=[30,166],w=560,h=180,c='yellow'),dict(t=strip,at=[32,y],w=330,h=80,c='white',bg='red')])
json.dump(dict(badge='',variants=[v(S+'fin/s2.jpg','সাবান ছাড়া','স্নান!','১৫০ বছর আগে',360),v(S+'fin/p2.jpg','শীতের','পিকনিক!','৫০ বছর আগে',604)]),open(S+'samp.json','w'),ensure_ascii=False)
subprocess.run(['python3','tools/longform/thumbnail.py',S+'samp.json',S+'fin/samp'],cwd='/home/user/ClaudeCKdigital',capture_output=True)
o=Image.new('RGB',(1920,540))
for i,f in enumerate('ab'): o.paste(Image.open(S+f'fin/samp/thumb_{f}.jpg').resize((960,540)),(960*i,0))
o.save(S+'samp.jpg')
