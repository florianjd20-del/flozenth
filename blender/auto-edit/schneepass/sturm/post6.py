# Entwickeln: lineares EXR -> Nebel, Lichtschein, Filmkurve, Korn
import cv2,numpy as np,OpenEXR
from sturm import sturm
FOG={'G':(1,(0,0,0),0),'P':(210,(.48,.56,.664),.97),'E':(420,(.80,.94,1.12),.75),'T':(260,(.012,.014,.017),.9),'S':(400,(.012,.014,.017),.9),'F':(230,(.012,.014,.017),.9),'V':(1,(0,0,0),0),'H':(1,(0,0,0),0),'N':(1,(0,0,0),0),'A':(1,(0,0,0),0),'X':(300,(.012,.014,.017),.9)}
EXPO={'G':1.2,'P':1.2,'E':1.2,'T':1.25,'S':1.9,'F':1.35,'V':1.2,'H':1.2,'N':1.3,'X':1.45,'A':1.2}
def load(p):
    f=OpenEXR.File(p);c={k:v.pixels for q in f.parts for k,v in q.channels.items()};g=lambda t:np.asarray(next(v for k,v in c.items() if t in k),np.float32)
    a=g('Combined')[...,:3];a=a+.06*np.clip(g('Noisy')[...,:3]-a,-.25,.25);z=g('Mist')
    return np.nan_to_num(a[...,:3]),z.reshape(z.shape[:2])
def tiefe(shot,f,W):
    q=OpenEXR.File('v6/z/%s/%04d.exr'%(shot,f));z=next(v.pixels for c in q.parts for k,v in c.channels.items() if 'Mist' in k);z=np.asarray(z,np.float32);return cv2.resize(z.reshape(z.shape[:2]),(W,W*16//9),interpolation=cv2.INTER_NEAREST)
def curve(x):                               # Filmkurve (Hable-Fit), Schwarz leicht angehoben
    x=np.maximum(x,0)*.62;return np.clip((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0,1)
def develop(p,shot,f,W=1080):
    a,z=load(p);D,fc,mx=FOG[shot];fc=np.array(fc,np.float32);fog=(1-np.exp(-z*2000/D))[...,None];fog=np.minimum(fog,mx) if shot in 'TSFX' else fog*0;a=a*(1-fog)+fc*fog
    a=cv2.resize(a,(W,W*16//9),interpolation=cv2.INTER_CUBIC).clip(0,None)
    if shot in 'PEVHNAG': a=sturm(a,tiefe(shot,f,W),shot,f)
    hi=np.minimum(a,14)*np.clip((a.max(2,keepdims=True)-1.0)/1.5,0,1);b=0;q=cv2.resize(hi,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA)
    for s,w in((2.5,.075),(8,.045),(26,.030),(70,.016)): b=b+w*cv2.GaussianBlur(q,(0,0),s)
    a=a+cv2.resize(b.astype(np.float32),(a.shape[1],a.shape[0]),interpolation=cv2.INTER_LINEAR)
    a=curve(a*EXPO[shot]);a=np.where(a<=.0031308,a*12.92,1.055*np.maximum(a,1e-6)**(1/2.4)-.055)
    l=(a@np.array([.2126,.7152,.0722],np.float32))[...,None];red=np.clip((a[...,:1]-a[...,1:2])*3,0,1);a=l+(a-l)*(.96+.14*red)
    a=a+(1-l)**3*np.array([-.004,.002,.010],np.float32)*(1-red)
    h,w=a.shape[:2];yy,xx=np.mgrid[0:h,0:w].astype(np.float32);r2=((xx/w-.5)**2*.9+(yy/h-.5)**2*1.1);a=a*(1-.62*r2)[...,None]
    c=1.0011;M=lambda k:np.float32([[k,0,(1-k)*w/2],[0,k,(1-k)*h/2]]);a[...,0]=cv2.warpAffine(a[...,0],M(c),(w,h),borderMode=cv2.BORDER_REPLICATE);a[...,2]=cv2.warpAffine(a[...,2],M(1/c),(w,h),borderMode=cv2.BORDER_REPLICATE)
    a=a+.35*(a-cv2.GaussianBlur(a,(0,0),1.3))
    g=np.random.default_rng(f*7+ord(shot)).normal(0,1,(h,w)).astype(np.float32);g=cv2.GaussianBlur(g,(0,0),.75)*1.35;a=a+(g*(.010+.012*np.clip(1-abs(l[...,0]-.35)*1.8,0,1)))[...,None]
    return (np.clip(a[...,::-1],0,1)*255+.5).astype(np.uint8)
