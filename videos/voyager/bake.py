"""Procedural textures. usage: bake.py jupiter|saturn|rings|sky|moon|foil outdir"""
import numpy as np,sys
from scipy.ndimage import map_coordinates as mc,gaussian_filter as gf
from PIL import Image
what,out=sys.argv[1:3];rng=np.random.default_rng({'jupiter':5,'saturn':8,'rings':3,'sky':4,'moon':9,'foil':2}[what])
def noise(h,w,sx,sy,p=1.7,lo=0):
    f=np.fft.rfft2(rng.normal(size=(h,w)));ky=np.fft.fftfreq(h)[:,None]*h/sy;kx=np.fft.rfftfreq(w)[None]*w/sx
    k=np.hypot(kx,ky);a=1/(1+k**2)**(p/1.0*.75)
    if lo:a=a*(k>lo)
    n=np.fft.irfft2(f*a,(h,w));return (n-n.mean())/n.std()
save=lambda a,n:Image.fromarray((np.clip(a,0,1)*255).astype('uint8')).save(f'{out}/{n}',quality=94)
def giant(name,stops,shear,swirl,spot,W=3072):
    H=W//2;Y,X=np.mgrid[0:H,0:W].astype('f4');lat=(.5-Y/H)*180
    u=shear*(np.sin(np.radians(lat*11))*.6+np.sin(np.radians(lat*23+40))*.4)
    psi=(noise(H,W,60,60,2.4,1.1)+.8*noise(H,W,22,40,2.4,1.1))*(.35+np.abs(np.sin(np.radians(lat*11))))*np.exp(-(lat/62)**4)
    psi=gf(psi,(3.5,6),mode=('nearest','wrap'));psi*=swirl/psi.std()
    if spot:
        for lo,la,rx,ry,g in((.62,-22,125,68,260),(.30,-34,34,22,50),(.36,-34,30,20,45),(.42,-33.5,32,20,50),(.8,17,46,18,40)):
            sx,sy=lo*W,(.5-la/180)*H;psi+=g*np.exp(-(((X-sx)/rx)**2+((Y-sy)/ry)**2))
    gy,gx=np.gradient(psi);vx,vy=gy+u,-gx;px,py=X.copy(),Y.copy();st=lambda f,x,y:mc(f,[y,x],order=1,mode='grid-wrap')
    for i in range(30): dx,dy=st(vx,px,py),st(vy,px,py);px-=dx;py=np.clip(py-dy,0,H-1)
    L=(.5-py/H)*180;fine=st(gf(noise(H,W,14,170,1.3),(.6,3)).astype('f4'),px,py);med=st(gf(noise(H,W,10,55,1.7),(1.2,5)).astype('f4'),px,py)
    q=L+med*1.5*(1 if spot else .5)+fine*.75;ls=np.array([s[0] for s in stops]);cs=np.array([s[1] for s in stops])/255.
    C=np.stack([np.interp(q,ls,cs[:,i]) for i in range(3)],-1);C*=(1+(.075 if spot else .02)*fine+(.05 if spot else .015)*med)[...,None]
    if spot:
        d=((X-.62*W)/104)**2+((Y-(.5+22/180)*H)/56)**2;m=np.clip(1.25-d,0,1)[...,None]**.8;C=C*(1-m*.85)+m*.85*np.array([.74,.36,.22])*(1+.12*fine[...,None])
        ring=np.exp(-((np.sqrt(d)-1.32)/.16)**2)[...,None];C=C*(1-ring*.55)+ring*.55*np.array([.95,.9,.82])
    save(C,name)
if what=='jupiter':
    giant('jupiter.jpg',[(-90,(92,88,92)),(-62,(128,116,110)),(-50,(172,152,132)),(-42,(206,188,162)),(-36,(168,130,102)),(-31,(226,212,188)),(-24,(214,184,150)),(-19,(158,112,82)),(-12,(170,118,84)),(-8,(214,186,150)),(-3,(242,232,212)),(4,(240,228,204)),(7,(204,160,118)),(10,(146,98,70)),(17,(164,112,80)),(20,(222,202,172)),(27,(232,218,194)),(31,(176,134,104)),(37,(210,190,164)),(45,(160,140,124)),(60,(124,114,110)),(90,(88,86,92))],5.2,6.5,True)
if what=='saturn':
    giant('saturn.jpg',[(-90,(140,122,92)),(-60,(186,164,122)),(-45,(214,192,148)),(-30,(200,172,124)),(-20,(228,206,162)),(-9,(236,216,174)),(0,(246,230,192)),(9,(232,208,160)),(18,(212,184,136)),(28,(226,202,156)),(40,(202,176,132)),(55,(180,162,126)),(70,(152,146,126)),(90,(120,124,118))],2.4,2,False,2048)
if what=='rings': # inner C ring .. outer A ring, in planet radii 1.24..2.27
    n=2048;r=np.linspace(1.24,2.27,n);g=sum(np.interp(np.arange(n),np.arange(0,n+s,s),rng.normal(size=len(np.arange(0,n+s,s))))*w for s,w in((3,.35),(9,.5),(30,.6),(110,.5)))
    S=lambda a,b,e=.006:1/(1+np.exp(-(r-a)/e))*1/(1+np.exp((r-b)/e));a=.16*S(1.25,1.525)+.92*S(1.525,1.95,.004)+.07*S(1.95,2.03)+.66*S(2.03,2.265,.004)
    a*=1+.2*g*np.where(r<1.525,1.3,np.where(r<1.95,.75,.35));a*=1-.95*np.exp(-((r-2.214)/.0035)**2);b=(.8+.09*g)[:,None]*np.array([1,.9,.74]);b=np.where((r<1.525)[:,None],b*.62,b)
    Image.fromarray((np.clip(np.concatenate([b,np.clip(a,0,1)[:,None]],1),0,1)*255).astype('uint8')[None].repeat(4,0)).save(out+'/rings.png')
if what=='sky':
    W,H=2048,1024;Y,X=np.mgrid[0:H,0:W];l=X/W*2*np.pi;b=np.pi*(.5-Y/H);bb=b+.16*np.sin(l+.6)
    n=noise(H,W,6,5,1.5);n2=noise(H,W,22,20,1.4);d=noise(H,W,9,16,1.45);core=np.exp(-((l-3.3)/1.0)**2)
    I=np.exp(-(bb/(.15+.12*core))**2)*(.42+.75*core)*np.exp(.35*n+.16*n2);dust=np.clip(1-1.0*np.exp(-((bb+.02)/.085)**2)*np.clip(.62+.55*d,0,1.25),.05,1);I*=dust
    w=np.clip(core+.15*n,0,1)[...,None];C=I[...,None]*((1-w)*np.array([.62,.74,1])+w*np.array([1,.8,.58]));C+=np.clip(gf(np.where(rng.random((H,W))>.9965,1.,0),.5),0,1)[...,None]*I[...,None]*1.6
    save((C*.5)**.75,'sky.jpg')
if what=='moon':
    W,H=2048,1024;Y,X=np.mgrid[0:H,0:W].astype('f4');h=noise(H,W,5,3,1.9)*.35+gf(noise(H,W,40,24,1.5),1)*.1;m=noise(H,W,3,2.4,2.2);alb=.62-.22*np.clip(m*.9-.1,0,1)
    for i in range(1500):
        r=2.2+1.6*rng.pareto(1.7);r=min(r,62);y=rng.uniform(.06,.94)*H;x=rng.uniform(0,W);c=max(.25,np.cos((y/H-.5)*np.pi));R=int(2.6*r)+2;ys=slice(max(0,int(y)-R),min(H,int(y)+R));xi=np.arange(int(x-R/c),int(x+R/c))%W
        d=np.hypot((np.arange(int(x-R/c),int(x+R/c))-x)*c,(np.arange(H)[ys]-y)[:,None])/r;p=np.where(d<1,d**2*1.2-1.2,0)*.5+np.exp(-((d-1.05)/.22)**2)*.42;h[np.ix_(np.arange(H)[ys],xi)]+=p*min(1.5,r/9)
        if r>14 and rng.random()<.5: alb[np.ix_(np.arange(H)[ys],xi)]+=.16*np.exp(-d*1.1)
    gy,gx=np.gradient(gf(h,.6));save(np.repeat((alb*(1+.09*noise(H,W,60,40,1.2)+.9*np.clip(gx*1.6,-.6,.6)))[...,None],3,2)*np.array([1,.97,.93]),'moon.jpg');save((h-h.min())/(h.max()-h.min()),'moonh.png')
if what=='foil':
    n=512;h=np.abs(noise(n,n,9,9,1.5))+.5*np.abs(noise(n,n,24,24,1.4));gy,gx=np.gradient(h*7);N=np.stack([-gx,-gy,np.ones_like(h)*1.1],-1);N/=np.linalg.norm(N,axis=-1,keepdims=True);save(N*.5+.5,'foil.png')
