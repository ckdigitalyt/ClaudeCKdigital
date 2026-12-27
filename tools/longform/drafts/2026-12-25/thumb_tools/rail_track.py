import cv2,numpy as np
rng=np.random.default_rng(5)
SRC='tools/longform/thumbs/prothom_rail/colour_original.jpg'
K=1.25/2.714  # z units (the zoomed crop) -> source pixels
P=lambda x,y:(1.25*580+x*K,1.25*340+y*K)
im=cv2.imread(SRC).astype(np.float32); H,W=im.shape[:2]; SS=3
# --- gravel, quilted from the picture's own gravel
def crop(a,b,c,d):
    x0,y0=map(int,P(a,b)); x1,y1=map(int,P(c,d)); return im[y0:min(y1,H),x0:x1]
src=[crop(150,680,370,900),crop(0,930,190,1020),crop(230,790,375,900)]
g=np.zeros_like(im); w=np.zeros((H,W,1),np.float32)+1e-6
for _ in range(9000):
    s=src[rng.integers(3)]; p=int(rng.integers(20,34)); 
    if s.shape[0]<=p or s.shape[1]<=p: p=min(s.shape[:2])-1
    y=rng.integers(0,s.shape[0]-p); x=rng.integers(0,s.shape[1]-p); q=s[y:y+p,x:x+p]
    if rng.random()<.5:q=q[:,::-1]
    Y=int(rng.integers(425,H)); X=int(rng.integers(560,W)); q=q[:H-Y,:W-X]
    yy,xx=np.mgrid[0:q.shape[0],0:q.shape[1]]; r=np.clip(1.25-np.hypot(yy-p/2,xx-p/2)/(p/2),0,1)[...,None]**.5
    r=(r>.45).astype(np.float32)*.98+.0
    g[Y:Y+q.shape[0],X:X+q.shape[1]]=g[Y:Y+q.shape[0],X:X+q.shape[1]]*(1-r)+q*r
g[g.sum(2)==0]=src[0].reshape(-1,3).mean(0)
g=cv2.GaussianBlur(g,(0,0),.7)
yy0=((np.mgrid[0:H,0:W][0]-1.25*340)/K).astype(np.float32)
far=np.clip((560-yy0)/330,0,1)[...,None]
g=g*(1-far*.85)+cv2.GaussianBlur(g,(0,0),5)*far*.85
# --- perspective: vanishing point (0,230) in z units
VX,HY=0,230; UL,UR=1.063,2.195
pt=lambda u,y:P(VX+u*(y-HY),y)
def poly(img,pts,col,a=1):
    m=np.zeros((H*SS,W*SS),np.uint8); cv2.fillPoly(m,[np.int32(np.array(pts)*SS)],255,cv2.LINE_AA)
    m=cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)[...,None]/255*a
    c=col if isinstance(col,np.ndarray) and col.ndim==3 else np.float32(col)
    img[:]=img*(1-m)+c*m
wood=crop(690,945,1300,982); wood2=crop(690,978,1300,990)
F=3800*1.38
z=F/(1075-HY)
ys=[]
while z<F/14: ys.append((HY+F/(z+.52),HY+F/z)); z+=1.25
for yt,yb in ys[::-1]:
    a,b=UL-.36,UR+.36; j=rng.uniform(-.07,.07,2); a+=j[0]; b+=j[1]
    q=np.float32([pt(a,yt),pt(b,yt),pt(b,yb),pt(a,yb)])
    M=cv2.getPerspectiveTransform(np.float32([[0,0],[wood.shape[1],0],[wood.shape[1],wood.shape[0]],[0,wood.shape[0]]]),q)
    t=cv2.warpPerspective(wood*rng.uniform(.85,1.08),M,(W,H),borderMode=cv2.BORDER_REFLECT,flags=cv2.INTER_LINEAR)
    th=(yb-HY)*.012
    poly(g,[P(VX+a*(yb-HY),yb),P(VX+b*(yb-HY),yb),P(VX+b*(yb-HY),yb+th*1.7),P(VX+a*(yb-HY),yb+th*1.7)],(16,26,40),.9)
    poly(g,q,t); 
# rails
Y0,Y1=238,1250
def strip(u0,u1,lift0,lift1,col,a=1,y0=Y0,y1=Y1):
    n=HY+np.geomspace(y0-HY,y1-HY,60); s=n-HY
    A=[P(VX+u0*k,y-lift0*k) for k,y in zip(s,n)]; B=[P(VX+u1*k,y-lift1*k) for k,y in zip(s,n)]
    poly(g,A+B[::-1],col,a)
for u in (UL,UR):
    strip(u-.005,u+.15,0,0,(12,14,20),.6)          # shadow on the sleepers
    strip(u-.05,u+.05,0,0,(24,38,58))            # foot
    strip(u-.028,u+.028,.0,.065,(20,32,52))          # web
    strip(u-.05,u-.03,.0,.0,(38,66,100))         # lit side
    strip(u-.036,u+.036,.062,.062,(30,40,54))
    strip(u-.036,u+.036,.08,.08,(96,122,142))   # head
    strip(u-.018,u+.02,.081,.081,(176,196,208),.85)
g+=cv2.GaussianBlur(rng.normal(0,14,(H,W,1)).astype(np.float32),(0,0),1.1)[...,None]
# shadow of the engine
sh=np.zeros((H,W),np.float32); cv2.fillPoly(sh,[np.int32([P(*p) for p in [(430,560),(520,690),(690,800),(800,850),(1420,850),(1620,800),(1420,560)]])],1)
sh=cv2.GaussianBlur(sh,(0,0),13)[...,None]; g*=1-.88*sh
haze=np.clip((400-yy0)/170,0,1)[...,None]**1.3
g=g*(1-.62*haze)+np.float32([120,205,222])*.62*haze
cs=np.zeros((H,W),np.float32)
for x,y in((512,694),(655,794),(1290,776)):
    cv2.ellipse(cs,tuple(map(int,P(x,y+6))),(20,6),0,0,360,1,-1)
g*=1-.6*cv2.GaussianBlur(cs,(0,0),4)[...,None]
g=cv2.bilateralFilter(np.clip(g,0,255).astype(np.uint8),5,28,3).astype(np.float32)
# --- where the new ground shows: everything below the engine's outline
keep=[(0,300),(300,520),(405,548),(462,552),(474,628),(492,676),(512,692),(535,688),(552,660),(566,640),(580,712),(602,770),(622,793),(645,790),(690,782),(708,730),(716,620),(730,560),(800,578),(1005,580),(1030,640),(1030,705),(1060,708),(1060,585),(1190,585),(1215,660),(1240,730),(1270,768),(1300,772),(1322,752),(1337,690),(1345,560),(1345,300)]
m=np.zeros((H*SS,W*SS),np.uint8)
ground=[(395,560)]+keep[2:-1]+[(1345,735),(1380,800),(1480,800),(1660,800),(1900,900),(2060,1100),(330,1100),(150,1030),(215,930),(330,800),(375,700)]
cv2.fillPoly(m,[np.int32(np.array([P(*p) for p in ground])*SS)],255,cv2.LINE_AA)
m=cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255
soft=cv2.GaussianBlur(m,(0,0),7); yy,xx=np.mgrid[0:H,0:W]; zx=(xx-1.25*580)/K; zy=(yy-1.25*340)/K
eng=(zx>455)&(zx<1322)&(zy<800); a=np.where(eng,cv2.GaussianBlur(m,(0,0),.7),np.minimum(1,np.clip(soft*1.6-.6,0,1)))[...,None]
# the track behind the engine, to the horizon
m2=np.zeros((H*SS,W*SS),np.uint8); L=[];R=[]
for y in np.linspace(236,700,60):
    e=331 if y<392 else 361 if y<462 else 402 if y<548 else 470
    wob=6*np.sin(y*.11)*min(1,(y-230)/200)
    l=.52*(y-HY)+wob; L.append(P(l,y)); R.append(P(max(l,min(2.62*(y-HY),e)),y))
cv2.fillPoly(m2,[np.int32(np.array(L+R[::-1])*SS)],255,cv2.LINE_AA)
m2=cv2.resize(m2,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255
edge=cv2.GaussianBlur(m2,(0,0),3.2); inner=cv2.GaussianBlur(m2,(0,0),.6)
nearleft=zx<(.52*(zy-HY)+34)
a2=np.where(nearleft,np.clip(edge*1.5-.25,0,1)*np.minimum(1,m2+.6),inner)[...,None]
a=np.maximum(a,a2)
# a little steam drifts over the far track again
st=np.zeros((H,W),np.float32)
for x,y,rx,ry,k in((330,400,38,24,.5),(300,350,30,20,.4),(350,470,34,30,.42),(270,310,24,14,.25)):
    t=np.zeros((H,W),np.float32); cv2.ellipse(t,tuple(map(int,P(x,y))),(rx,ry),-35,0,360,k,-1); st=np.maximum(st,cv2.GaussianBlur(t,(0,0),13))
n=cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32),(0,0),7); st=np.clip(st*(1+n*3.5),0,.8)[...,None]
g=g*(1-st)+np.float32([232,240,244])*st
o=np.clip(im*(1-a)+g*a,0,255).astype(np.uint8); cv2.imwrite('rough.png',o)
cv2.imwrite('rz.jpg',cv2.resize(o[380:,430:1230],None,fx=2.3,fy=2.3,interpolation=cv2.INTER_CUBIC))
