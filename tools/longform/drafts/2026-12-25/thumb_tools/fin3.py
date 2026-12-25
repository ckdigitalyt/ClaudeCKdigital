BR2=[(596,299,7,13,-8),(552,321,6,5,0)];BR3=[]
import json,subprocess,numpy as np,cv2
from PIL import Image,ImageFilter
S='/tmp/claude-0/s/380597085091/scratchpad/cand/'; N=S+'n5/sheets/'
src=open(S+'samp.py').read(); exec(src[src.index('def sepia'):src.index("sepia(S+'n4")])
def faded(im):
    a=np.asarray(im.convert('RGB').resize((1280,720),Image.LANCZOS)).astype(float); g=(a@[.3,.55,.15])[...,None]
    o=g+(a-g)*1.12; o=(o-118)*1.08+122; o=o*[1.04,.985,.86]+[6,4,4]; o+=np.random.default_rng(1).normal(0,3,g.shape[:2])[...,None]
    return Image.fromarray(np.clip(o,0,255).astype('uint8'))
def shift(im,n,g=50):
    a=np.asarray(im.convert('RGB').resize((1280,720),Image.LANCZOS)); return Image.fromarray(np.hstack([cv2.resize(a[:,:g],(n+g,720),interpolation=cv2.INTER_CUBIC),a[:,g:1280-n]])) if n else Image.fromarray(a)
def patch(f,E):
    a=cv2.imread(f); H,W=a.shape[:2]; m=np.zeros((H,W),'uint8'); k=W/800
    for x,y,rx,ry,an in E: cv2.ellipse(m,(int(x*k),int(y*k)),(int(rx*k),int(ry*k)),an,0,360,255,-1)
    return Image.fromarray(cv2.cvtColor(cv2.inpaint(a,m,4,cv2.INPAINT_TELEA),cv2.COLOR_BGR2RGB))
sepia(S+'n8/sheets/saban_shampoo/umc1.jpg').save(S+'fin/1.jpg',quality=96); sepia(S+'n8/sheets/saban_shampoo/umd3.jpg').save(S+'fin/2.jpg',quality=96)
faded(Image.open(S+'n6/sheets/choruibhati/uc3.jpg')).save(S+'fin/3.jpg',quality=96); faded(Image.open(S+'n6/sheets/choruibhati/uc1.jpg')).save(S+'fin/4.jpg',quality=96)
def v(n,l1,l2,strip,y): return dict(art=S+f'fin/{n}.jpg',focus=[.5,.5],grade='soft',badge=None,title='x',blocks=[dict(t=l1,at=[30,24],w=540,h=140,c='white'),dict(t=l2,at=[30,172],w=560,h=180,c='yellow'),dict(t=strip,at=[32,y],w=330,h=80,c='white',bg='red')])
for tag,vs in(('s',[v(1,'সাবান ছাড়া','স্নান!','১৫০ বছর আগে',372),v(2,'সাবান ছাড়া','স্নান!','১৫০ বছর আগে',372)]),('p',[v(3,'শীতের','পিকনিক!','৫০ বছর আগে',352),v(4,'শীতের','পিকনিক!','৫০ বছর আগে',352)])):
    json.dump(dict(badge='',variants=vs),open(S+'f2.json','w'),ensure_ascii=False)
    print(subprocess.run(['python3','tools/longform/thumbnail.py',S+'f2.json',S+'fin/'+tag],cwd='/home/user/ClaudeCKdigital',capture_output=True,text=True).stderr[-300:])
o=Image.new('RGB',(2000,1130))
for i,f in enumerate(('s/thumb_a','s/thumb_b','p/thumb_a','p/thumb_b')): o.paste(Image.open(S+f'fin/{f}.jpg').resize((1000,562)),(i%2*1000,i//2*566))
o.save(S+'f4.jpg',quality=92)
