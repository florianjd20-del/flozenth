"""Synthesises the soundtrack: 120 BPM, 24 s. usage: beat.py out.wav envelope.json"""
import numpy as np, sys, json, wave
SR=48000; D=24; N=SR*D; rng=np.random.default_rng(56)
L=np.zeros(N); R=np.zeros(N); music=np.zeros((2,N))
def add(buf,t,s,g=1,pan=0):
    i=int(t*SR); s=s[:max(0,N-i)]
    buf[0][i:i+len(s)]+=s*g*(1-max(0,pan)); buf[1][i:i+len(s)]+=s*g*(1+min(0,pan))
def T(d): return np.arange(int(d*SR))/SR
def lp(x,fc):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); return np.fft.irfft(X/(1+(f/fc)**4),len(x))
def hp(x,fc): return x-lp(x,fc)
def fade(x,a=.004,r=.02):
    n=len(x);e=np.ones(n);A=int(a*SR);Q=int(r*SR);e[:A]=np.linspace(0,1,A);e[-Q:]*=np.linspace(1,0,Q);return x*e
drums=np.zeros((2,N))
def kick():
    t=T(.38);return np.tanh(2*np.sin(2*np.pi*(46*t+16*(1-np.exp(-t*32))/3))*np.exp(-t*8))*.9
def clap():
    t=T(.28);n=hp(rng.normal(size=len(t)),900);e=np.exp(-t*20)+.6*np.exp(-((t-.012)/.004)**2);return lp(n*e,9000)*.3
def hat(d): t=T(.12);return hp(rng.normal(size=len(t)),7500)*np.exp(-t*d)*.16
def click(): t=T(.05);return (hp(rng.normal(size=len(t)),1800)*np.exp(-t*190)+.5*np.sin(2*np.pi*210*t)*np.exp(-t*110))*.3
def saw(f,d,k=14): t=T(d);return sum(np.sin(2*np.pi*f*h*t+h)/h for h in range(1,k))
# typing, same schedule as edit.html
TY=[(.6,"make an edit about yourself",.07),(3.2,"ok.",.1),(20.8,"your turn.",.08),(23.05,"x"*10,.045)]
for s,txt,st in TY:
    for i,c in enumerate(txt): add(drums,s+i*st,click()*(.8+.4*rng.random()),.75,rng.uniform(-.3,.3))
add(drums,2.8,click(),1.3)
K,C=kick(),clap()
for b in range(8,40):
    t=b*.5; bar=(b-8)//4
    if b%4==0: add(drums,t,K)
    if b%4==1: add(drums,t+.25,K,.8)
    if b%4==2: add(drums,t,C,1); add(drums,t,K,.55)
    if b%8==7: add(drums,t+.25,K,.7)
    for q in range(4): add(drums,t+q*.125,hat(32 if q!=2 else 15),[.9,.4,1,.5][q],.25*(-1)**q)
    if b%8==7:
        for q in range(8): add(drums,t+q*.0625,hat(50),.3+.07*q,-.2)
roots=[43.65,34.65,51.91,38.89]
chords=[[349.2,415.3,523.3],[349.2,415.3,554.4],[311.1,415.3,523.3],[311.1,392,466.2]]
for bar in range(12):
    t0=bar*2; r=roots[bar%4]; ch=chords[bar%4]
    drop=2<=bar<10
    pad=sum(saw(f*d,2.3,9) for f in ch for d in(.5,.5025,.4977)); 
    add(music,t0,fade(lp(pad,1500 if drop else 500),.15,.35),.028 if drop else .03)
    if drop:
        for o,d in((0,.7),(.75,.6),(1.5,.42)):
            t=T(d);x=np.tanh(2.6*np.sin(2*np.pi*r*t)+.5*np.sin(4*np.pi*r*t))*np.exp(-t*1.6);add(music,t0+o,fade(x,.004,.05),.36)
        seq=[0,2,1,2,0,2,1,0,2,1,2,0,1,2,0,2]
        for q,n in enumerate(seq):
            t=T(.4);f=ch[n]*(2 if q%5==0 else 1);x=(np.sin(2*np.pi*f*t+1.6*np.exp(-t*14)*np.sin(4*np.pi*f*t)))*np.exp(-t*11)
            for e in range(3): add(music,t0+q*.125+e*.1875,fade(x),.1*.42**e,[-.3,.6,-.6][e])
# risers into the transitions, boom on arrivals
def riser(d):
    t=T(d);u=t/d;n=rng.normal(size=len(t));return fade((lp(n,2500)*(1-u)+hp(n,3000)*u*.6)*u**2.5,.01,.01)
for t,d,g in((3,1,.3),(7,1,.15),(11,1,.15),(15,1,.2),(19,.9,.15)): add(music,t,riser(d),g)
for t,g in((4,1),(8,.5),(12,.5),(16,.8),(20,.7)):
    x=T(1.6);add(drums,t,fade(np.sin(2*np.pi*(38*x+5*(1-np.exp(-x*9))))*np.exp(-x*2.6)),.5*g); add(drums,t,lp(rng.normal(size=len(x)),3500)*np.exp(-x*5),.13*g)
# reading ticks while the counter runs, rising tones per effort bar
for i in range(5):
    t=T(.7);f=[174.6,207.7,261.6,311.1,349.2][i]*2;add(music,12.5+i*.5,fade(np.sin(2*np.pi*f*t+2*np.exp(-t*8)*np.sin(2*np.pi*f*t))*np.exp(-t*5)),.17)
duck=np.ones(N)
for b in range(8,40):
    for o,c in((0,b%4 in(0,2)),(.25,b%4==1)):
        if c:
            i=int((b*.5+o)*SR);n=int(.26*SR);n=min(n,N-i);duck[i:i+n]=np.minimum(duck[i:i+n],.35+.65*np.linspace(0,1,n)**1.5)
m=np.tanh(1.15*(drums*.8+music*duck)); m*=.89/np.abs(m).max()
m[:,-int(.02*SR):]*=np.linspace(1,0,int(.02*SR))
with wave.open(sys.argv[1],'wb') as w: w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((m.T*32767).astype('<i2').tobytes())
e=np.abs(m).mean(0)[:N//400*400].reshape(-1,400).max(1); json.dump([round(float(x),3) for x in e],open(sys.argv[2],'w'))
