import os,cv2,numpy as np
RT=.62 if os.environ.get('HERO')=='laferrari' else .25   # rotes Auto soll nicht selbst leuchten
yy,xx=np.mgrid[0:960,0:540].astype(np.float32);vig=1-.05*np.clip((((xx-270)/270)**2*.45+((yy-480)/480)**2*.55),0,1.2)[...,None]**1.6
def grade(a):
    g=cv2.GaussianBlur(np.clip((a-.8)/.2,0,1)*a,(0,0),10);a=1-(1-a)*(1-g*.22)
    r=np.clip((a[...,2:3]-a[...,1:2]*1.9-RT)*2,0,1)*a;a=1-(1-a)*(1-cv2.GaussianBlur(r,(0,0),8)*.7)
    a=np.clip(a*1.09-.018,0,1);a=np.clip(a+(a-.45)*a*(1-a)*1.15,0,1)          # S-Kurve
    l=(a@np.array([.114,.587,.299],np.float32))[...,None];a=l+(a-l)*1.04
    a=a+(1-l)**2*np.array([.028,.006,-.012],np.float32)+np.clip(l-.6,0,1)*np.array([.03,.015,-.02],np.float32)
    return np.clip(a*vig,0,1)
