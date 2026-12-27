"""Original score: 80 BPM, D minor, 45 s. usage: score.py out.wav"""
import numpy as np,sys,wave
SR=48000;D=48;N=SR*D;rng=np.random.default_rng(1977);dry=np.zeros((2,N));wet=np.zeros((2,N));T=lambda d:np.arange(int(d*SR))/SR
def add(t,s,g=1,pan=0,rv=.5):
    i=int(t*SR);s=s[:max(0,N-i)];l,r=np.cos((pan+1)*np.pi/4)*1.41,np.sin((pan+1)*np.pi/4)*1.41
    for b,k in((dry,1-rv*.5),(wet,rv)):b[0,i:i+len(s)]+=s*g*l*k;b[1,i:i+len(s)]+=s*g*r*k
def filt(x,lo=0,hi=1e9,o=4):
    n=len(x);X=np.fft.rfft(x,2*n);f=np.fft.rfftfreq(2*n,1/SR)+1e-9;return np.fft.irfft(X/(np.sqrt(1+(f/hi)**o)*np.sqrt(1+(lo/f)**o)),2*n)[:n]
hz=lambda m:440*2**((m-69)/12)
def env(n,a,r):
    e=np.ones(n);A,R=int(a*SR),int(r*SR);e[:A]=np.sin(np.linspace(0,np.pi/2,A))**2;e[-R:]*=np.cos(np.linspace(0,np.pi/2,R))**2;return e
def piano(m,v=1,d=4.5):
    t=T(d);f=hz(m);x=0
    for k in range(1,11):
        fk=f*k*np.sqrt(1+.0004*k*k)
        if fk<12000:x=x+np.sin(2*np.pi*fk*t+k)*np.exp(-t*(.55+.42*k)*(f/260)**.35)*k**(-1.5+.5*v)
    x+=filt(rng.normal(size=len(t)),200,1400)*np.exp(-t*60)*.25;return x*env(len(t),.004,.4)*v*.2
def strings(m,d,cut,g=1):
    t=T(d);x=0
    for det in(-.07,-.025,.02,.065):
        f=hz(m+det)*(1+.0022*np.sin(2*np.pi*(4.9+det*4)*t+det*50));ph=np.cumsum(f)/SR+rng.random();x=x+2*(ph%1)-1
    return filt(x,70,cut)*env(len(t),min(1.1,d*.35),min(1.3,d*.4))*.05*g
def boom(v=1):
    t=T(3.2);return (np.sin(2*np.pi*(31*t+9*(1-np.exp(-t*7))))*np.exp(-t*1.5)+filt(rng.normal(size=len(t)),40,420)*np.exp(-t*9)*.9)*v*.75
def tom(v=1): t=T(.9);return (np.sin(2*np.pi*(62*t+4*(1-np.exp(-t*16))))*np.exp(-t*6)+filt(rng.normal(size=len(t)),90,900)*np.exp(-t*22)*.6)*v*.42
def rise(d): t=T(d);u=t/d;return filt(rng.normal(size=len(t)),300,5000)*u**3*env(len(t),.05,.03)*.12
B=.75;bar=3.
CH=[[50,57,62,65],[46,53,58,62],[53,57,60,65],[48,55,60,64]] # Dm Bb F C
def arp(t0,ch,v,hi=12,pat=(0,1,2,3,2,1,3,2)):
    for i,p in enumerate(pat):add(t0+i*B/2,piano(ch[p]+hi,v*(1.12 if i%4==0 else .82)*rng.uniform(.93,1.06)),1,-.35+.1*p,.55)
for b in range(15):
    ch=CH[b%4];t0=b*bar;full=5<=b<9;quiet=9<=b<12;late=b>=12
    v=.55 if b<2 else .7 if b<5 else 1 if full else .5 if quiet else .8
    if quiet:
        for i,p in((0,0),(0,3),(3,2),(4,3),(6,1)):add(t0+i*B/2,piano(ch[p]+12,.6),1,.15*p-.2,.7)
    elif b<14:arp(t0,ch,v)
    else:
        for i,m in enumerate((50,57,62,69,74)):add(t0+i*.05,piano(m,.7,5),1,0,.8)
    if b>=1 and b<14:
        g=.55 if b<5 else 1.15 if full else .4 if quiet else .95
        for j,m in enumerate(ch):add(t0-.25,strings(m+(0 if j else -12),bar+1.3,650 if b<5 or quiet else 2300,g),1,(-.6,-.2,.25,.6)[j],.6)
        if full or late:add(t0-.2,strings(ch[2]+12,bar+1,3200,.7),1,.4,.7);add(t0-.2,strings(ch[3]+12,bar+1,3200,.6),1,-.4,.7)
    if full or b in(12,13):
        for o,g in((0,1),(1.5,.6),(1.875,.5),(2.25,.8),(2.625,.45)):add(t0+o,tom(g*(1 if full else .7)),1,rng.uniform(-.3,.3),.4)
for m,t,d,v in((74,15,2.2,1),(77,17.25,.75,.9),(76,18,1.5,1),(74,19.5,1.5,.9),(81,21,2.2,1),(79,23.25,.75,.9),(77,24,1.5,1),(76,25.5,1.6,.9),(81,36,2.2,.9),(82,38.25,.75,.8),(81,39,3,.9)):add(t-.08,strings(m,d+.9,3600,2.0*v),1,.1,.7)
for t,v in((6,.6),(12,.35),(15,1),(21,.95),(27,.7),(36,.8),(39,.5)):add(t,boom(v),1,0,.4)
for t,d in((6,1.6),(15,2.6),(21,1.5),(36,2.5)):add(t-d,rise(d),1,0,.6)
t=T(3.2);ir=np.stack([filt(rng.normal(size=len(t)),180,5200)*np.exp(-t*2.0)*np.minimum(1,t/.02) for _ in'ab']);ir/=np.sqrt((ir**2).sum(1,keepdims=True))
L=2*N;rev=np.stack([np.fft.irfft(np.fft.rfft(wet[c],L)*np.fft.rfft(ir[c],L),L)[:N] for c in(0,1)]);m=dry+.55*rev;m=np.tanh(m/np.percentile(np.abs(m),99.8)*.85);m=m[:,:45*SR];m[:,-int(2.4*SR):]*=np.cos(np.linspace(0,np.pi/2,int(2.4*SR)))**1.3;m*=.88/np.abs(m).max()
with wave.open(sys.argv[1],'wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((m.T*32767).astype('<i2').tobytes())
