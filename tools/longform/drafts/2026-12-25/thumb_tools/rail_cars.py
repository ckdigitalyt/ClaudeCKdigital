import cv2,numpy as np,sys
K=1.25/2.714; P=lambda x,y:(1.25*580+x*K,1.25*340+y*K); HY=230; F=3800*1.38
im=cv2.imread('rough.png').astype(np.float32); H,W=im.shape[:2]; SS=4
def pr(u,z,h): k=F/z; return P(u*k,HY+k*(1-h/1.38))
lay=np.zeros((H,W,3),np.float32); A=np.zeros((H,W),np.float32)
def mask(pts):
    m=np.zeros((H*SS,W*SS),np.uint8); cv2.fillPoly(m,[np.int32(np.array(pts)*SS)],255,cv2.LINE_AA); return cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255
def put(pts,col):
    global lay,A
    m=mask(pts); a=m[...,None]; lay=lay*(1-a)+(col if getattr(col,'ndim',0)==3 else np.float32(col))*a; A=np.maximum(A,m)
def tex(t,q,f=1):
    M=cv2.getPerspectiveTransform(np.float32([[0,0],[t.shape[1],0],[t.shape[1],t.shape[0]],[0,t.shape[0]]]),np.float32(q))
    s=cv2.GaussianBlur(t,(0,0),2.2); put(q,cv2.warpPerspective(s*f,M,(W,H),borderMode=cv2.BORDER_REPLICATE,flags=cv2.INTER_LINEAR))
U0,U1=.80,2.42; FL,EV,CR=.78,2.62,2.95; Lc=7.4; z=14.6; cars=[]
for i in range(4): cars.append((z,z+Lc)); z+=Lc+1.1
for n,(a,b) in list(enumerate(cars))[::-1]:
    hz=min(.5,.09*n)
    lay_before=lay.copy(); Ab=A.copy()
    um=(U0+U1)/2; t=np.linspace(0,1,24); arc=lambda zz,o:[pr(U0-.07+(U1-U0+.14)*x,zz,EV+o+(CR-EV)*np.sin(np.pi*x)) for x in t]
    put([p for p in arc(b,0)[:13]]+[p for p in arc(a-.12,.0)[:13]][::-1],(70,84,98))                # roof slope
    put([pr(1.0,a+.1,FL),pr(1.0,b-.1,FL),pr(1.0,b-.1,.34),pr(1.0,a+.1,.34)],(14,17,23))
    put([pr(1.0,a+.1,FL),pr(U1-.1,a+.1,FL),pr(U1-.1,a+.1,.34),pr(1.0,a+.1,.34)],(12,14,20))
    for zc in (b-1.3,a+1.3):
        t=np.linspace(0,2*np.pi,40); R=.5
        put([pr(1.17,zc+R*np.cos(x),R+R*np.sin(x)) for x in t[:20]]+[pr(1.03,zc+R*np.cos(x),R+R*np.sin(x)) for x in t[20:]],(18,24,34))
        put([pr(1.17,zc-R*.6,R*.2),pr(1.03,zc-R*.6,R*.2),pr(1.03,zc-R*.6,R*1.8),pr(1.17,zc-R*.6,R*1.8)],(30,42,60))
        put([pr(1.03,zc+R*np.cos(x),R+R*np.sin(x)) for x in t],(24,32,46))
        put([pr(1.02,zc+R*.8*np.cos(x),R+R*.8*np.sin(x)) for x in t],(46,62,84))
        for s in range(8):
            x=s*np.pi/4; put([pr(1.01,zc+R*.8*np.cos(x-.07),R+R*.8*np.sin(x-.07)),pr(1.01,zc+R*.8*np.cos(x+.07),R+R*.8*np.sin(x+.07)),pr(1.01,zc,R)],(20,28,40))
    E=lambda u0,u1,h0,h1,c: put([pr(u0,a,h1),pr(u1,a,h1),pr(u1,a,h0),pr(u0,a,h0)],c)
    S=lambda z0,z1,h0,h1,c: put([pr(U0,z1,h1),pr(U0,z0,h1),pr(U0,z0,h0),pr(U0,z1,h0)],c)
    E(U0,U1,FL,EV,(30,30,92))
    for u in np.arange(U0+.12,U1,.12): E(u,u+.012,FL,EV,(20,20,66))
    E(U0,U1,1.6,1.66,(60,96,138)); E(U0,U0+.03,FL,EV,(44,60,120))
    S(a,b,FL,EV,(38,40,150)); S(a,b,FL,1.2,(32,34,128))
    S(a,b,1.52,1.60,(96,158,196)); S(a,b,FL,FL+.09,(24,26,84)); S(a,b,EV-.1,EV,(30,32,104))
    nw=5; w=(b-a)/nw
    for i in range(nw):
        x0=a+i*w; S(x0+w*.14,x0+w*.86,1.70,2.42,(120,178,208)); S(x0+w*.23,x0+w*.77,1.77,2.35,(34,38,44))
        S(x0-.03,x0+.03,FL,EV,(24,26,88))
    put(arc(a,0)+[pr(U1,a,EV-.05),pr(U0,a,EV-.05)],(30,38,60))
    put([pr(U0-.07,b,EV-.06),pr(U0-.07,a-.12,EV-.06),pr(U0-.07,a-.12,EV+.05),pr(U0-.07,b,EV+.05)],(40,52,70))
    new=(np.abs(lay-lay_before).sum(2)>0)[...,None]*hz
    lay=lay*(1-new)+np.float32([165,205,215])*new
rng=np.random.default_rng(2); lay*=(1+.5*cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32),(0,0),5)[...,None]); lay+=cv2.GaussianBlur(rng.normal(0,11,(H,W)).astype(np.float32),(0,0),1)[...,None]
yy,xx=np.mgrid[0:H,0:W]; zx=(xx-1.25*580)/K; zy=(yy-1.25*340)/K
lim=np.where(zy<392,331,np.where(zy<462,361,np.where(zy<548,402,455)))
vis=cv2.GaussianBlur((zx<lim).astype(np.float32),(0,0),.6)
lum=cv2.cvtColor(im.astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32)
win=np.array([P(*p) for p in [(329,-330),(434,-330),(434,88),(404,112),(402,350),(329,392)]])
vis=np.maximum(vis,mask(win)*np.where((zx<402)&(zy>98),1,np.clip((lum-105)/60,0,1)))
sd=mask([P(.62*k,HY+k) for k in (375,125)]+[P(2.5*k,HY+k) for k in (125,375)])*cv2.GaussianBlur((zx<lim).astype(np.float32),(0,0),.6)
sd=cv2.GaussianBlur(sd,(0,0),2.5)*(zx<lim); base=im*(1-.62*sd[...,None])
a=(A*vis)[...,None]; o=base*(1-a)+lay*a
rl=np.zeros((H*4,W*4),np.uint8); Q=lambda x,y:(int((430+x/2.5)*4),int((230+y/2.5)*4))
for p in ([(1133,893),(1133,625),(1138,612),(1148,628),(1154,690),(1155,868)],[(1187,868),(1187,640)],[(1133,700),(1200,700)]):
    cv2.polylines(rl,[np.int32([Q(*q) for q in p])],False,255,7,cv2.LINE_AA)
r_=cv2.resize(rl,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)[...,None]/255
o=np.clip(o*(1-r_)+np.float32([26,40,48])*r_,0,255)
cv2.imwrite('rough2.png',o.astype(np.uint8)); cv2.imwrite('rz.jpg',cv2.resize(o[230:760,430:1130].astype(np.uint8),None,fx=2.5,fy=2.5,interpolation=cv2.INTER_CUBIC))
