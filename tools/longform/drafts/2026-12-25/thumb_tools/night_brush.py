import sys,math,random; sys.path.insert(0,'/home/user/ClaudeCKdigital/tools/longform')
from thumbnail import font
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
random.seed(4); Q='/tmp/claude-0/s/380597085091/scratchpad/wn9/'
def fit(t,w,h):
    s=260
    while True:
        f=font(s); b=f.getbbox(t)
        if b[2]-b[0]<=w and b[3]-b[1]<=h: return f,b
        s-=2
im=Image.open(Q+'t9-b.jpg').convert('RGB').crop((70,70,1370,801)).resize((1280,720),Image.LANCZOS)
a=(np.asarray(im)/255.)**0.76; H,W,_=a.shape; yy,xx=np.mgrid[0:H,0:W]
# cold night on the wall; people and pot keep their colours
people=Image.new('L',(W,H),0); d=ImageDraw.Draw(people)
d.ellipse((490,20,1080,420),fill=255); d.polygon([(320,720),(380,430),(470,240),(1090,240),(1240,480),(1280,720)],fill=255); d.ellipse((0,520,300,760),fill=255)
m=np.asarray(people.filter(ImageFilter.GaussianBlur(28)))[...,None]/255.
L=a.mean(2,keepdims=True); blue=np.clip(L*np.array([0.42,0.72,1.28])*0.95,0,1)
a=a*m+(blue*.85+a*.15)*(1-m)
rim=np.clip(a*np.array([.97,1.0,1.05]),0,1); im=Image.fromarray((np.clip(rim,0,1)*255).astype('uint8')).filter(ImageFilter.UnsharpMask(1.6,60,2)).convert('RGBA')
l=Image.new('RGBA',(W*2,H*2)); d=ImageDraw.Draw(l)
def shiver(cx,cy,r,a0,a1,n=2):
    for k in range(n):
        R=(r+k*13)*2; d.arc((cx*2-R,cy*2-R,cx*2+R,cy*2+R),a0+k*5,a1-k*5,fill=(255,255,255,235),width=7)
def brush(x,y,w,h,c):
    x,y,w,h=[v*2 for v in(x,y,w,h)]; n=22
    p=[(x+random.uniform(-26,10),y+h*i/n) for i in range(n+1)]
    top=[(x+w*i/40,y+random.uniform(-6,6)) for i in range(41)]; bot=[(x+w*i/40,y+h+random.uniform(-6,6)) for i in range(40,-1,-1)]
    right=[(x+w+random.uniform(-12,34),y+h*i/n) for i in range(n+1)]
    d.polygon(top+right+bot+p[::-1],fill=c)
shiver(612,170,122,196,248); shiver(985,160,122,292,345); shiver(790,120,138,205,240); shiver(790,120,138,300,335)
brush(26,40,330,104,(250,232,190,255)); brush(26,166,410,292,(200,14,22,255))
l=l.resize((W,H),Image.LANCZOS)
sh=l.split()[3].filter(ImageFilter.GaussianBlur(8)).point(lambda v:int(v*.7)); im.paste((0,0,0),(5,7),sh); im.alpha_composite(l)
d=ImageDraw.Draw(im)
for t,x,y,w,h,c,st in [('৩ জনের',44,54,300,76,(110,8,12),0),('একটাই',48,182,360,112,(255,255,255),7),('কাঁথা!',48,304,374,144,(255,216,0),8)]:
    f,b=fit(t,w,h); d.text((x-b[0],y-b[1]+(h-(b[3]-b[1]))/2),t,font=f,fill=c,stroke_width=st,stroke_fill=(20,0,0))
n=im.convert('RGB'); n.save(Q+'th_d.jpg',quality=95)
ref=Image.open(Q+'../big/t.jpg').convert('RGB').resize((640,360)); c=Image.new('RGB',(1280,1090)); c.paste(n,(0,0)); c.paste(n.resize((640,360)),(0,726)); c.paste(ref,(640,726)); c.save(Q+'cmp_d.jpg',quality=92)
