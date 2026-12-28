# Schneesturm: echte 3D-Flocken, wehender Bodenschnee und Gischt in der Nachbearbeitung, richtig verdeckt durch die Tiefe
import json,math,os,numpy as np,cv2
KAM={}
def kam(s):
    if s not in KAM: KAM[s]=json.load(open('v6/k%s.json'%s))
    return KAM[s]
ss=lambda t:float(np.clip(t,0,1)**2*(3-2*np.clip(t,0,1)))
def staerke(shot,f):                        # 0 ruhig .. 1 voller Sturm, mit Boeen
    if shot=='E': return .85
    return .05+.95*ss((f-206)/75)
R=np.random.default_rng(3);NMAX=60000
U=R.random((NMAX,3));SZ=R.random(NMAX)**2.2;PH=R.random((NMAX,3))*6.28;ORD=R.random(NMAX)
def noise2(seed,n=512):
    g=np.random.default_rng(seed).normal(size=(n,n));X=np.fft.fft2(g);fx=np.fft.fftfreq(n);k=np.hypot(*np.meshgrid(fx,fx));X*=1/np.maximum(k,1/n)**1.25;v=np.fft.ifft2(X).real;return ((v-v.min())/(v.max()-v.min())).astype(np.float32)
N1,N2=noise2(5),noise2(6)
def samp(N,u,v): n=N.shape[0];return cv2.remap(N,((u*n)%n).astype(np.float32),((v*n)%n).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
def lage(P,M):                              # Welt -> Kamera
    return (P-M[:3,3])@M[:3,:3]
def zeichne(L,x0,y0,x1,y1,r,al,W,H):        # Striche nach Dicke buendeln
    ok=(np.maximum(x0,x1)>-60)&(np.minimum(x0,x1)<W+60)&(np.maximum(y0,y1)>-60)&(np.minimum(y0,y1)<H+60)
    for i in np.nonzero(ok)[0]:
        t=max(1,int(round(2*r[i])));cv2.line(L,(int(x0[i]*16),int(y0[i]*16)),(int(x1[i]*16),int(y1[i]*16)),float(al[i]),t,cv2.LINE_AA,4)
def sturm(a,z,shot,f,wach=None):
    H,W=a.shape[:2];K=kam(shot);D=K['frames'][f];M=np.array(D['cam']);rig=np.array(D['rig']);st=staerke(shot,f);t=f/60
    boe=1+.35*math.sin(t*2.6+1)+.2*math.sin(t*6.1)
    fo=K['lens']/36*W*(16/9);                # sensor passt auf die Hoehe
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32);dx=(xx-W/2)/fo;dy=-(yy-H/2)/fo;ln=np.sqrt(dx*dx+dy*dy+1)
    zz=z*2000;zz=np.where(zz<=0,1e4,zz);dep=zz/ln
    ray=np.stack([dx,dy,-np.ones_like(dx)],-1)@M[:3,:3].T.astype(np.float32);Pw=M[:3,3].astype(np.float32)+ray*dep[...,None]
    # dichter werdendes Schneetreiben in der Ferne
    fc=np.array((.25,.30,.37) if shot=='P' else (.45,.53,.64),np.float32);tur=samp(N1,dx*.35+t*.21,dy*.30+t*.10)
    DD=(85 if shot=='P' else 130)/max(st,.02);fg=(1-np.exp(-np.maximum(zz-3,0)/DD*(.55+.9*tur)))*(.85 if shot=='P' else .45)*min(1,st*1.5);a=a*(1-fg[...,None])+fc*fg[...,None]
    # Schneeschlangen ueber der Strasse
    if st>.06:
        gr=(np.abs(Pw[...,2])<.07)&(np.abs(Pw[...,0])<5.2)&(zz<160)
        w=0
        for b_ in np.linspace(-.27,.27,7):       # Bewegungsunschaerfe entlang der Fahrt
            Y=Pw[...,1]+b_;X=Pw[...,0];u=X*.028+t*.12+.10*samp(N2,Y*.006,X*.01);s=samp(N1,u,Y*.0042+t*.03);s2=samp(N2,X*.085-t*.35,Y*.010+.4);w=w+np.clip((s*.62+s2*.38-.47)/.20,0,1)**1.5/7
        w=cv2.GaussianBlur((w*gr).astype(np.float32),(0,0),2.2)*np.clip((zz-2.0)/4,0,1)*.62*st;a=a*(1-w[...,None])+np.array((.56,.64,.74),np.float32)*w[...,None]
    # Flocken: Kasten um die Kamera, Wind + Fahrtwind
    if shot=='P': vel=np.array([7.0*boe,17.0,-3.0]);lo=np.array([-9,-34,-.2]);hi=np.array([9,2.2,9.5]);org=rig;n=int(NMAX*st);dt=.32/60
    else: vel=np.array([-6.5*boe,4.5,-3.6]);lo=np.array([-6,-6,-9]);hi=np.array([24,24,16]);org=np.zeros(3);n=int(NMAX*.9*st);dt=.45/60
    pos=(U*(hi-lo)+vel*t+.35*np.sin(PH+t*np.array([5,3,6])))
    pos=lo+np.mod(pos,hi-lo);P0=(pos+org)[:n];vv=(vel+2.0*np.cos(PH*3+t*4))[:n]
    c0=lage(P0-vv*dt/2,M);c1=lage(P0+vv*dt/2,M);d=-(c0[:,2]+c1[:,2])/2;sz=(.0045+.0085*SZ[:n])*(1 if shot=='P' else 1.5)
    ok=(c0[:,2]<-.22)&(c1[:,2]<-.22);
    if shot=='P': ok&=~((np.abs(pos[:n,0]-(-0.0)-0)<.95)&(pos[:n,1]>-2.3)&(pos[:n,1]<2.3)&(pos[:n,2]<1.1))
    pr=lambda c:(W/2+c[:,0]/-c[:,2]*fo,H/2-c[:,1]/-c[:,2]*fo)
    x0,y0=pr(c0);x1,y1=pr(c1);foc=4.6 if shot=='P' else 22;ap=.0085 if shot=='P' else .004
    coc=np.abs(1/np.maximum(d,.2)-1/foc)*ap*fo*.5;rad=sz*fo/np.maximum(d,.2)*.5
    ed=[.2,.5,.9,1.6,2.8,4.2,6.5,11,20,60]
    for lo_,hi_ in zip(ed[:-1],ed[1:]):
        i=np.nonzero(ok&(d>=lo_)&(d<hi_))[0]
        if not len(i): continue
        bl=float(np.median(coc[i]));sc=1 if bl<2.5 else (.5 if bl<7 else .25);w_,h_=int(W*sc),int(H*sc);L=np.zeros((h_,w_),np.float32)
        r=np.maximum(rad[i],.55);seg=np.hypot(x1[i]-x0[i],y1[i]-y0[i]);al=np.clip(rad[i]/.55,.35,1)*np.clip(14*r/(seg+4*r),.35,1)
        if bl>=2.5: r=np.maximum(r,bl*.55);al=al*np.clip((rad[i]/(rad[i]+bl*.8)),.05,1)*1.4
        zeichne(L,x0[i]*sc,y0[i]*sc,x1[i]*sc,y1[i]*sc,r*sc,np.clip(al,0,.9),w_,h_)
        L=cv2.GaussianBlur(L,(0,0),max(.65,min(bl,16)*.42*sc,.30*float(np.median(r))*sc))
        if sc<1: L=cv2.resize(L,(W,H),interpolation=cv2.INTER_LINEAR)
        m=np.clip((dep-lo_)/(max(hi_-lo_,.1)*.5),0,1)*L*np.exp(-lo_/45);a=a*(1-m[...,None])+np.array((.86,.93,1.0),np.float32)*(1.0 if shot=='P' else 1.15)*m[...,None]
    # Schneegischt hinter den Hinterraedern
    if shot=='P' and st>.1:
        q=np.random.default_rng(77);k=1500;u=q.random((k,4));T_=.42;ag=np.mod(u[:,0]*T_+t,T_);s=np.where(np.arange(k)%2,1,-1);he=np.array(D['hero'])
        e=np.stack([s*(.82+.1*u[:,1])+s*ag*(.2+1.5*u[:,2])+ag*1.8*boe,1.75+ag*(9+6*u[:,3]),.10+ag*(1.0+2.4*u[:,1])-3.2*ag**2],1)+[he[0],he[1],0];c=lage(e,M);d=-c[:,2];o=(d>.7)&(e[:,2]>.01)
        x,y=pr(c);L=np.zeros((H//4,W//4),np.float32);R_=(.05+.75*ag)*fo/np.maximum(d,.7)*.36;A=.045*(1-ag/T_)**1.3*np.clip(ag/.05,0,1)
        for i in np.nonzero(o)[0]:
            r_=int(max(2,R_[i]/4));X,Y=int(x[i]/4),int(y[i]/4);y0_,y1_,x0_,x1_=max(0,Y-r_*2),min(H//4,Y+r_*2),max(0,X-r_*2),min(W//4,X+r_*2)
            if y1_<=y0_ or x1_<=x0_: continue
            gy,gx=np.mgrid[y0_:y1_,x0_:x1_];L[y0_:y1_,x0_:x1_]+=A[i]*np.exp(-((gx-X)**2+(gy-Y)**2)/(.9*r_*r_))
        L=cv2.resize(L,(W,H),interpolation=cv2.INTER_LINEAR)*(.55+.9*samp(N2,dx*.9+t*1.3,dy*.9-t));m=np.clip(1-np.exp(-L),0,.6)*st*np.clip((dep-3.2)/1.2,0,1);a=a*(1-m[...,None])+np.array((.60,.68,.78),np.float32)*m[...,None]
    return a.astype(np.float32)
