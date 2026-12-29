# Schneesturm: echte 3D-Flocken, wehender Bodenschnee und Gischt in der Nachbearbeitung, richtig verdeckt durch die Tiefe
import json,math,os,numpy as np,cv2
KAM={}
def kam(s):
    if s not in KAM: KAM[s]=json.load(open('v6/k%s.json'%s))
    return KAM[s]
ss=lambda t:float(np.clip(t,0,1)**2*(3-2*np.clip(t,0,1)))
def staerke(shot,f):                        # 0 ruhig .. 1 voller Sturm, mit Boeen
    if shot=='E': return .85
    if shot in 'VHNAG': return .95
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
    ps=shot in 'PVHNAG'
    F_=kam(shot)['frames'];j=min(f,len(F_)-2);tempo=1. if shot!='A' else float(np.clip((F_[j]['cam'][1][3]-F_[j+1]['cam'][1][3])*60/58,.12,1))
    H,W=a.shape[:2];K=kam(shot);D=K['frames'][f];M=np.array(D['cam']);rig=np.array(D['rig']);st=staerke(shot,f);t=f/60
    boe=1+.35*math.sin(t*2.6+1)+.2*math.sin(t*6.1)
    fo=K['lens']/36*W*(16/9);                # sensor passt auf die Hoehe
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32);dx=(xx-W/2)/fo;dy=-(yy-H/2)/fo;ln=np.sqrt(dx*dx+dy*dy+1)
    zz=z*2000;zz=np.where(zz<=0,1e4,zz);dep=zz/ln
    ray=np.stack([dx,dy,-np.ones_like(dx)],-1)@M[:3,:3].T.astype(np.float32);Pw=M[:3,3].astype(np.float32)+ray*dep[...,None]
    if shot=='V':                            # Scheinwerfer-Spiegelung auf der Strasse nicht ausbrennen lassen
        g_=cv2.GaussianBlur(((np.abs(Pw[...,2])<.012+.0006*zz)&(zz<60)).astype(np.float32),(0,0),3)[...,None];l_=a.max(2,keepdims=True);k_=.22;n_=np.where(l_>k_,k_+.17*np.log1p(np.maximum(l_-k_,0)/.9),l_);a=a*(1-g_+g_*n_/np.maximum(l_,1e-4))
    IN=(np.abs(Pw[...,0])<5.6)&(Pw[...,2]<6.6)&(Pw[...,1]<0) if shot=='G' else None   # Tunnel
    if shot=='G':                            # Glitzerpunkte der Spiegelungen auf der Strasse glaetten
        q_=np.ascontiguousarray(cv2.resize(a.astype(np.float32),(W//2,H//2),interpolation=cv2.INTER_AREA));q_=cv2.GaussianBlur(cv2.medianBlur(cv2.medianBlur(q_,5),5),(0,0),1.2);q_=cv2.resize(q_,(W,H),interpolation=cv2.INTER_LINEAR)
        g_=cv2.GaussianBlur(cv2.erode(((np.abs(Pw[...,2])<.012+.0006*zz)&(zz<75)).astype(np.float32),np.ones((5,5),np.uint8)),(0,0),1.5)[...,None];a=a*(1-g_)+np.minimum(a,q_*1.12+.004)*g_
    # dichter werdendes Schneetreiben in der Ferne
    fc=np.array((.25,.30,.37) if ps else (.45,.53,.64),np.float32);tur=samp(N1,dx*.35+t*.21,dy*.30+t*.10)
    DD=(85 if ps else 130)/max(st,.02);zd=zz if shot!='A' else zz*np.clip((min(M[1,3],0.)-Pw[...,1])/np.maximum(M[1,3]-Pw[...,1],.1),0,1);zd=np.where(IN,zz*np.clip(max(M[1,3],0)/np.maximum(M[1,3]-Pw[...,1],.1),0,1),zz) if shot=='G' else zd;fg=(1-np.exp(-np.maximum(zd-(3 if shot!='H' else 7),0)/DD*(.55+.9*tur)))*(.85 if ps else .45)*min(1,st*1.5);a=a*(1-fg[...,None])+fc*fg[...,None]
    # Schneeschlangen ueber der Strasse
    if st>.06:
        gr=(np.abs(Pw[...,2])<.012+.0006*zz)&(np.abs(Pw[...,0])<5.2)&(zz<160)&((Pw[...,1]<-1)|(shot!='A'))&((Pw[...,1]>-24)|(shot!='G'))
        gr=cv2.morphologyEx(gr.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
        w=0
        for b_ in np.linspace(-.27,.27,7)*tempo:       # Bewegungsunschaerfe entlang der Fahrt
            Y=Pw[...,1]+b_;X=Pw[...,0];u=X*.028-t*.13+.10*samp(N2,Y*.006,X*.01);s=samp(N1,u,Y*.0042+t*.03);s2=samp(N2,X*.085-t*.35,Y*.010+.4);w=w+np.clip((s*.62+s2*.38-.47)/.20,0,1)**1.5/7
        w=cv2.GaussianBlur((w*gr).astype(np.float32),(0,0),2.2 if shot in 'PEAG' else 1.2)*cv2.erode(gr.astype(np.float32),np.ones((3,3),np.uint8))*(np.clip((5.2-np.abs(Pw[...,0]))/.9,0,1) if shot!='P' else 1)*np.clip((zz-2.0)/4,0,1)*(np.clip((-1-Pw[...,1])/9,0,1) if shot=='A' else np.clip((Pw[...,1]+24)/28,0,1) if shot=='G' else 1)*.62*st;he=D['hero'];hin=np.clip((Pw[...,1]-he[1]-1.5)/.6,0,1)*np.exp(-np.maximum(Pw[...,1]-he[1]-1.5,0)/30);w=w*(1-.75*hin*np.maximum(*[np.clip((.24-np.abs(Pw[...,0]-he[0]-q_*.83))/.10,0,1) for q_ in(-1,1)]));w=w*(1-.92*np.clip((1.22-np.abs(Pw[...,0]-he[0]))/.35,0,1)*np.clip((2.75-np.abs(Pw[...,1]-he[1]))/.6,0,1));a=a*(1-w[...,None])+np.array((.56,.64,.74),np.float32)*w[...,None]
    # Flocken: Kasten um die Kamera. Seitenwind +x in allen Szenen, Fahrtwind = echtes Tempo (58 m/s), Sinken ~1,5 m/s
    wx=7.0*boe;FW=58.;n=int(NMAX*st);dt=.30/60;org=rig;vel=np.array([wx,FW,-1.6]);weg=np.array([7.0*t-.7*math.cos(t*2.6+1),FW*t,-1.6*t])
    if shot in 'PG': lo=np.array([-9,-34,-.2]);hi=np.array([9,7.,9.5])
    if shot=='V': lo=np.array([-10,-7.5,-.2]);hi=np.array([10,28,9.5])
    if shot=='H': lo=np.array([-11,-32,-.2]);hi=np.array([11,10.5,9.])
    if shot=='N': lo=np.array([-9,-30,-.1]);hi=np.array([9,4.5,8.5])
    if shot=='A':                             # Kamera bremst: Fahrtwind nimmt ab
        cy=[K['frames'][j]['cam'][1][3] for j in(0,f,min(f+1,len(K['frames'])-1))];sp=(cy[1]-cy[2])*60 if f<len(K['frames'])-1 else 0
        lo=np.array([-10,-34,-.2]);hi=np.array([10,1.,9.5]);org=np.array([-1.85,cy[1],0]);vel=np.array([wx,sp,-1.6]);weg[1]=cy[0]-cy[1]
    if shot=='E': lo=np.array([-6,-6,-9]);hi=np.array([24,24,16]);org=np.zeros(3);n=int(NMAX*.9*st);dt=.45/60;vel=np.array([wx,-1.,-2.]);weg=np.array([weg[0],-1.*t,-2.*t])
    pos=(U*(hi-lo)+weg+.35*np.sin(PH+t*np.array([5,3,6])))
    pos=lo+np.mod(pos,hi-lo);P0=(pos+org)[:n];vv=(vel+2.0*np.cos(PH*3+t*4))[:n]
    c0=lage(P0-vv*dt/2,M);c1=lage(P0+vv*dt/2,M);d=-(c0[:,2]+c1[:,2])/2;sz=(.0045+.0085*SZ[:n])*(1 if ps else 1.5)
    ok=(c0[:,2]<-.22)&(c1[:,2]<-.22);
    if ps: ok&=~((np.abs(pos[:n,0]-(-0.0)-0)<.95)&(pos[:n,1]>-2.3)&(pos[:n,1]<2.3)&(pos[:n,2]<1.1))
    if shot=='A': ok&=P0[:,1]<-.6
    if shot=='G': ok&=P0[:,1]>.8
    if shot=='E': ok&=~((P0[:,1]<.6)&(np.abs(P0[:,0])<6)&(P0[:,2]<7))      # im Tunnel schneit es nicht
    pr=lambda c:(W/2+c[:,0]/-c[:,2]*fo,H/2-c[:,1]/-c[:,2]*fo)
    x0,y0=pr(c0);x1,y1=pr(c1);foc={'V':3.9,'H':9.5,'N':2.7,'A':5.2}.get(shot,4.6) if ps else 22;ap=.0085 if ps else .004
    coc=np.abs(1/np.maximum(d,.2)-1/foc)*ap*fo*.5;rad=sz*fo/np.maximum(d,.2)*.5
    ed=[.2,.5,.9,1.6,2.8,4.2,6.5,11,20,60]
    for lo_,hi_ in zip(ed[:-1],ed[1:]):
        i=np.nonzero(ok&(d>=lo_)&(d<hi_))[0]
        if not len(i): continue
        bl=float(np.median(coc[i]));sc=1 if bl<2.5 else (.5 if bl<7 else .25);w_,h_=int(W*sc),int(H*sc);L=np.zeros((h_,w_),np.float32)
        r=np.maximum(rad[i],.55);seg=np.hypot(x1[i]-x0[i],y1[i]-y0[i]);al=np.clip(rad[i]/.55,.35,1)*np.clip(14*r/(seg+4*r),.35,1)
        if bl>=2.5: r=np.maximum(r,bl*.55);al=al*np.clip((rad[i]/(rad[i]+bl*.8)),.05,1)*1.4
        al=al*np.clip(4.5/r,.30,1)        # nahe Flocken weich und durchsichtig
        zeichne(L,x0[i]*sc,y0[i]*sc,x1[i]*sc,y1[i]*sc,r*sc,np.clip(al,0,.9),w_,h_)
        L=cv2.GaussianBlur(L,(0,0),max(.65,(.55*float(np.percentile(r,80))*sc if shot!='E' else 0),min(bl,16)*.42*sc,.30*float(np.median(r))*sc))
        if sc<1: L=cv2.resize(L,(W,H),interpolation=cv2.INTER_LINEAR)
        m=np.clip((dep-lo_)/(max(hi_-lo_,.1)*.5),0,1)*L*np.exp(-lo_/45)*(1 if shot!='A' or M[1,3]<0 else (Pw[...,1]<-.3));a=a*(1-m[...,None])+np.array((.86,.93,1.0),np.float32)*(1.0 if ps else 1.15)*m[...,None]
    # Schneegischt hinter den Raedern
    if ps and st>.1:
        q=np.random.default_rng(77);k=2600;u=q.random((k,4));T_=.60;tau=.11;ag=np.mod(u[:,0]*T_+t,T_);s=np.where(np.arange(k)%2,1,-1);he=np.array(D['hero']);vorn=np.arange(k)%5==0
        br=1-np.exp(-ag/tau);zur=ag-tau*br;gz=.10+(1.2+4.6*u[:,1]**1.5)*tau*br*1.25-.55*np.maximum(ag-.12,0)+.10*np.sin(ag*17+u[:,2]*6.3)*br
        e=np.stack([s*(.80+.14*u[:,1])+s*(.3+2.2*u[:,2])*tau*br*2+wx*zur+.12*np.sin(ag*13+u[:,3]*6.3)*br,np.where(vorn,-1.0,1.70)+FW*zur+(u[:,3]-.5)*.5*br,np.maximum(gz,.04)],1)+[he[0],he[1],0];c=lage(e,M);d=-c[:,2];o=(d>.7)&((e[:,1]<-1)|(shot!='A'))&((e[:,1]>-22)|(shot!='G'))
        x,y=pr(c);R_=(.05+1.15*ag)*fo/np.maximum(d,.7)*.36;A=(.034 if shot!='N' else .05)*(1-ag/T_)**1.4*np.clip(ag/.03,0,1)*np.where(vorn,.45,1)*np.clip((d-.7)/1.5,0,1)
        G=[(0,1.6),(1.6,2.6),(2.6,4),(4,6.5),(6.5,9),(9,14),(14,300)]
        for g0,g1 in G[::-1]:
            I=np.nonzero(o&(d>=g0)&(d<g1))[0]
            if not len(I): continue
            L=np.zeros((H//4,W//4),np.float32)
            for i in I:
                r_=int(np.clip(R_[i]/4,1,110));X,Y=int(np.clip(x[i]/4,-999,999)),int(np.clip(y[i]/4,-999,999));y0_,y1_,x0_,x1_=max(0,Y-r_*2),min(H//4,Y+r_*2),max(0,X-r_*2),min(W//4,X+r_*2)
                if y1_<=y0_ or x1_<=x0_: continue
                gy,gx=np.mgrid[y0_:y1_,x0_:x1_];L[y0_:y1_,x0_:x1_]+=A[i]*np.exp(-((gx-X)**2+(gy-Y)**2)/(.9*r_*r_))
            mt=np.clip((dep-g0*.95)/(.5+.12*g0),0,1)
            L=cv2.resize(L,(W,H),interpolation=cv2.INTER_LINEAR)*(.55+.9*samp(N2,dx*.9+t*1.3,dy*.9-t));m=np.clip(1-np.exp(-L),0,.6)*st*mt;a=a*(1-m[...,None])+np.array((.60,.68,.78),np.float32)*m[...,None]
    return a.astype(np.float32)
