import json,subprocess,numpy as np,cv2
from PIL import Image
S='/tmp/claude-0/s/380597085091/scratchpad/'; K=S+'kfix/'; U=K+'n/sheets/purono_rannaghar/'
src=open(S+'cand/samp.py').read(); exec(src[src.index('def sepia'):src.index("sepia(S+'n4")])
def tone(f,food,fire,spots,box):
    a=cv2.imread(U+f+'.jpg'); H,W=a.shape[:2]; k=W/800
    for x,y,rx,ry,dx,dy in spots:   # cover a spot with nearby skin/wall
        m=np.zeros((H,W),'uint8'); cv2.ellipse(m,(int(x*k),int(y*k)),(int(rx*k),int(ry*k)),0,0,360,255,-1)
        s=cv2.warpAffine(a,np.float32([[1,0,-dx*k],[0,1,-dy*k]]),(W,H)); mm=(cv2.GaussianBlur(m,(0,0),2)/255.)[...,None]; a=(a*(1-mm)+s*mm).astype('uint8')
    M=np.zeros((H,W),'float32'); cv2.fillPoly(M,[np.int32(np.array(food)*k)],.55); M=cv2.GaussianBlur(M,(0,0),5)
    b=a.astype(float); hot=((b[...,2]-b[...,0]>70)&(b[...,2]>150)).astype('float32'); F=np.zeros((H,W),'float32'); x,y,X,Y=[int(v*k) for v in fire]; F[y:Y,x:X]=1; F=cv2.GaussianBlur(cv2.dilate(hot*F,np.ones((9,9))),(0,0),4)
    M=np.maximum(M,F*.95)
    x,y,X,Y=[int(v*k) for v in box]; c=Image.fromarray(cv2.cvtColor(a,cv2.COLOR_BGR2RGB)).crop((x,y,X,Y)); m=cv2.resize(M[y:Y,x:X],(1280,720))[...,None]
    c.save(K+'c.png'); s=np.asarray(sepia(K+'c.png').convert('RGB').resize((1280,720))).astype(float); o=np.asarray(c.resize((1280,720),Image.LANCZOS)).astype(float)*[1.06,1.0,.86]
    return Image.fromarray(np.clip(s*(1-m)+o*m,0,255).astype('uint8'))
tone('u1',[(125,372),(250,366),(455,362),(580,436),(560,448),(135,448)],(255,275,370,370),[(548,68,5,8,9,0)],(50,12,800,434)).save(K+'a1.jpg',quality=97)
tone('u2',[(140,420),(290,356),(420,335),(560,425),(590,448),(200,448)],(215,265,350,372),[],(50,12,800,434)).save(K+'a2.jpg',quality=97)
B=lambda n:dict(art=K+f'a{n}.jpg',focus=[.5,.5],grade='soft',badge=None,title='x',blocks=[dict(t='১০০ বছর আগের',at=[30,24],w=560,h=130,c='white'),dict(t='রান্নাঘর!',at=[30,160],w=600,h=180,c='yellow'),dict(t='গ্যাস-ফ্রিজ নেই',at=[32,346],w=330,h=80,c='white',bg='red')])
json.dump(dict(badge='',variants=[B(1),B(2)]),open(K+'t.json','w'),ensure_ascii=False)
print(subprocess.run(['python3','tools/longform/thumbnail.py',K+'t.json',K+'th'],cwd='/home/user/ClaudeCKdigital',capture_output=True,text=True).stderr[-300:])
o=Image.new('RGB',(1800,1720)); o.paste(Image.open(K+'th/thumb_a.jpg').resize((900,506)),(0,0)); o.paste(Image.open(K+'th/thumb_b.jpg').resize((900,506)),(900,0))
for i,(f,b) in enumerate((('u1',(400,15,680,205)),('u2',(400,15,680,205)),('u1',(390,190,690,393)),('u2',(400,180,700,383)))):
    im=Image.open(U+f+'.jpg'); k=im.width/800; o.paste(im.crop([int(v*k) for v in b]).resize((900,605)),(i%2*900,510+i//2*605))
o.save(K+'u5.jpg',quality=92)
