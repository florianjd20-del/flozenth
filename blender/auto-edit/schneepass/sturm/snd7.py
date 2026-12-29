import numpy as np,wave
sr=44100;D=1575/60;N=int(sr*D);T=np.arange(N)/sr;rng=np.random.default_rng(1)
drop=200/60;bpm=144;b=60/bpm
def filt(x,lo=0,hi=1e9,k=1):
    X=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/sr);X*=1/(1+(f/hi)**4)*(1 if lo==0 else 1/(1+(lo/np.maximum(f,1e-3))**4));return np.fft.irfft(X,len(x))
m=np.zeros(N)
def add(s,t,g=1.):
    i=int(t*sr)
    if i<0 or i>=N:return
    s=s[:N-i];m[i:i+len(s)]+=s*g
def env(n,d): return np.exp(-np.arange(n)/sr/d)
def kick():
    n=int(.35*sr);t=np.arange(n)/sr;return np.sin(2*np.pi*(48*t+18*(1-np.exp(-t*28))/1))*env(n,.13)
def bass(f,l):
    n=int(l*sr);t=np.arange(n)/sr;x=np.tanh(2.6*np.sin(2*np.pi*f*t+1.2*np.exp(-t*20)));return x*np.minimum(1,(l-t)/.03)*np.exp(-t*1.1)
def bell(f):
    n=int(.32*sr);t=np.arange(n)/sr;x=np.sign(np.sin(2*np.pi*f*t))+np.sign(np.sin(2*np.pi*f*1.482*t));return filt(x*env(n,.085),350,5200)
hat=lambda d:filt(rng.normal(size=int(.12*sr)),7000)*env(int(.12*sr),d)
clap=filt(rng.normal(size=int(.25*sr)),900,7000)*env(int(.25*sr),.06)
root=43.65;semi=lambda s:2**(s/12)
bs=[0,0,3,-2];mel=[0,None,0,12,None,10,7,None,3,None,5,7,None,3,0,None]
start=drop-16*b
for i in range(int((D-start)/b*4)+1):
    t=start+i*b/4
    bar=(i-64)//16;st=(i-64)%16;r=bs[bar%4]
    if st in(0,6,10): add(kick(),t,1.0);add(bass(root*semi(r),b*(1.4 if st==0 else .9)),t,.42)
    if st in(4,12): add(clap,t,.45)
    if st%2==0: add(hat(.02),t,.16)
    if st in(3,7,15): add(hat(.015),t,.09)
    q=mel[st]
    if q is not None: add(bell(root*8*semi(r+q)),t,.13)
# lowpassed intro
i=int(drop*sr);intro=filt(m,0,420);x=np.where((T<drop)|((T>900/60)&(T<1000/60)),intro*.75,m);k=int(1000/60*sr)
rs=int(1.2*sr);ri=filt(rng.normal(size=rs),1500,9000)*np.linspace(0,1,rs)**3;x[i-rs:i]+=ri*.35
imp=filt(rng.normal(size=int(1.5*sr)),0,900)*env(int(1.5*sr),.35);x[i:i+len(imp)]+=imp*.9;x[k-rs:k]+=ri*.30;x[k:k+len(imp)]+=imp*.8
# engine + wet road
rpm=128+16*np.sin(T*.8)+30*np.clip((T-drop)/4,0,1);ph=2*np.pi*np.cumsum(rpm)/sr
eng=filt(np.tanh(1.5*(np.sin(ph)+.6*np.sin(2*ph)+.35*np.sin(3.02*ph)+.3*np.sin(.5*ph))),50,900)
road=filt(rng.normal(size=N),500,5000)*(1+.35*np.sin(T*1.7))
amb=(eng*.11+road*.05)*np.where(T<drop,.35,1)
def whoosh(t0,g,d=.9):
    n=int(d*sr);u=np.linspace(-1,1,n);w=filt(rng.normal(size=n),160,3000)*np.exp(-(u/.26)**2);a=max(0,int(t0*sr)-n//2);k=min(n,N-a);amb[a:a+k]+=w[:k]*.2*g
whoosh(212/60,1.3,.8);whoosh(450/60,.7,.5);whoosh(625/60,.6,.4);whoosh(700/60,.7,.5);whoosh((825+22)/60,1.2);whoosh((1400+78)/60,1.4)             # Welle, Vorbeifahrt am Portal
wd=np.clip((T-206/60)/1.25,0,1)*np.where(T<825/60,1,np.where(T<900/60,.8,np.where(T<1400/60,0,np.clip((T-1455/60)/.5,.1,1))));wd=np.convolve(wd,np.ones(2205)/2205,'same')   # Sturm: Wind mit Boeen und Heulen
bo=1+.35*np.sin(T*2.6+1)+.2*np.sin(T*6.1);w1=filt(rng.normal(size=N),180,1400);w2=filt(rng.normal(size=N),2500,8000)
hl=np.sin(2*np.pi*np.cumsum(430+90*np.sin(T*1.7)+50*np.sin(T*3.9+1))/sr)*filt(rng.normal(size=N),0,9);hl/=np.abs(hl).max()
amb=amb+wd*bo*(.16*w1/w1.std()*.32+.05*w2/w2.std()*.32+.030*hl)
L=int(1.1*sr);ir=rng.normal(size=L)*np.exp(-np.arange(L)/sr/.28);ir=filt(ir,120,3200);ir/=np.sqrt((ir**2).sum())   # Tunnelhall
tun=np.where(((T>900/60)&(T<1478/60)),amb,0);nf=2**21;wet=np.fft.irfft(np.fft.rfft(tun,nf)*np.fft.rfft(ir,nf),nf)[:N];amb=amb+.75*wet
for f0 in range(900,1478,12): whoosh(f0/60,.10,.16)                       # Lampen ziehen vorbei
fade=np.minimum(1,np.minimum(T/.15,(D-T)/.55))
def save(n,y):
    y=np.tanh(y*1.1)*fade;y=y/np.abs(y).max()*.89;s=np.stack([y,np.roll(y,int(.0004*sr))],1)
    w=wave.open(n,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((s*32767).astype('<i2').tobytes())
save('v7mix.wav',x*.8+amb);save('v7amb.wav',amb*3)
