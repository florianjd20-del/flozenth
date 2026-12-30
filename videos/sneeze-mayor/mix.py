# mix.py <workdir>: own music + sound effects (all synthesised) under voice.wav, timed on words.json -> mix.wav
import sys,json,re,subprocess,numpy as np,scipy.io.wavfile as wf
from scipy.signal import butter,sosfilt,fftconvolve
D=sys.argv[1];SR=48000;WD=json.load(open(D+'/words.json'));VO=WD['dur'];DUR=round((VO+3.4)*30)/30;N=int(DUR*SR)
R=np.random.default_rng(4);T=lambda d:np.arange(int(d*SR))/SR;hz=lambda m:440*2**((m-69)/12)
def at(l,s,n=0):return [w['t'] for w in WD['words'] if w['line']==l and re.sub(r"[^a-z']",'',w['w'].lower()).startswith(s)][n]
ls=lambda l:WD['lines'][l]['t'];le=lambda l:WD['lines'][l]['e']
bp=lambda x,a,b,o=2:sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x);lp=lambda x,f,o=2:sosfilt(butter(o,f,'low',fs=SR,output='sos'),x);hp=lambda x,f,o=2:sosfilt(butter(o,f,'high',fs=SR,output='sos'),x)
nz=lambda d:R.standard_normal(int(d*SR))
def fade(x,a=.004,r=.03):
    x=np.array(x,float);n=len(x);i=min(n//3,int(a*SR));j=min(n//2,int(r*SR));x[:i]*=np.linspace(0,1,i);x[-j:]*=np.linspace(1,0,j);return x
mus=np.zeros((N,2));fx=np.zeros((N,2))
def put(buf,x,t,g=1,pan=0):
    s=int(t*SR)
    if s<0 or s>=N:return
    e=min(N,s+len(x));buf[s:e,0]+=x[:e-s]*g*min(1,1-pan);buf[s:e,1]+=x[:e-s]*g*min(1,1+pan)
# --- instruments
def pluck(m,d=.5):t=T(d);f=hz(m);return fade(sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t*(5+3*k)) for k,a in((1,1),(2,.5),(3,.28),(4,.12),(5,.07))))
def marimba(m,d=.5):t=T(d);f=hz(m);return fade(np.sin(2*np.pi*f*t)*np.exp(-t*8)+.35*np.sin(2*np.pi*f*3.93*t)*np.exp(-t*26))
def bell(m,d=1.4):t=T(d);f=hz(m);return fade((np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*5))*np.exp(-t*3.2))
def bass(m,d=.4):t=T(d);f=hz(m);return fade(np.tanh(1.6*(np.sin(2*np.pi*f*t)+.35*np.sin(4*np.pi*f*t)))*np.exp(-t*3.2),.006,.05)
def brass(m,d=.5):t=T(d);f=hz(m)*(1+.004*np.sin(2*np.pi*5.5*t));p=2*np.pi*np.cumsum(f)/SR;return fade(lp(sum(np.sin(k*p)/k for k in range(1,9)),1500)*np.minimum(1,t/.03)*np.exp(-t*1.6),.01,.08)
def kick():t=T(.28);return fade(np.sin(2*np.pi*(48*t+9*(1-np.exp(-t*32))))*np.exp(-t*13))
def clap():n=nz(.2);t=T(.2);return fade(bp(n,900,3800)*(np.exp(-t*28)+.6*np.exp(-np.abs(t-.012)*400)))*.6
def shak():n=nz(.06);return fade(hp(n,6500)*np.exp(-T(.06)*70))*.22
CH=[[60,64,67],[67,71,74],[57,60,64],[65,69,72]];ME=[76,None,79,76,None,74,72,None, 74,None,79,74,None,71,74,None, 72,None,76,72,None,69,72,76, 77,76,74,72,74,None,79,None]
def happy(a,b,start=0,full=1,g=1):
    B=60/126;i=0;t=a
    while t<b-.02:
        s=(i+start*32)%64;bar=(s//8)%4;c=CH[bar];n=s%32;q=.035*0
        if s%8 in(0,4):put(mus,kick(),t,.5*g)
        if s%8 in(2,6) and full:put(mus,clap(),t,.34*g)
        if s%2 and full:put(mus,shak(),t,.8*g,.3)
        if s%8 in(0,3,4,6):put(mus,bass(c[0]-24+(12 if s%8==6 else 0)),t,.34*g)
        if s%8 in(1,2,3,5,7):
            for k,m in enumerate(c):put(mus,pluck(m,.35),t+k*.008,.11*g,-.35)
        m=ME[n]
        if m:put(mus,marimba(m,.6),t,.24*g,.2)
        if m and s>=32:put(mus,bell(m+12,.7),t,.05*g,.45)
        t+=B/2;i+=1
def villain(a,b,g=1):
    B=60/104;i=0;t=a;RT=[45,45,41,40];L=[69,None,68,69,None,72,71,68]
    while t<b-.02:
        s=i%8;r=RT[(i//8)%4]
        if s in(0,4):put(mus,brass(r,.45),t,.3*g);put(mus,kick(),t,.4*g)
        if s in(2,6):put(mus,brass(r+7,.3),t,.17*g);[put(mus,pluck(r+x,.25),t,.12*g,.3) for x in(12,15,19)]
        if L[s]:put(mus,marimba(L[s]-12,.4),t,.17*g,-.25)
        t+=B/2;i+=1
def run(a,b):
    B=60/150;i=0;t=a
    while t<b-.02:
        k=(t-a)/(b-a);put(mus,kick() if i%2==0 else clap()*.5,t,.4);put(mus,bass(33+[0,0,3,5][(i//4)%4]+(12 if i%4==3 else 0),.22),t,.36);[put(mus,pluck(m+[0,0,3,5][(i//4)%4],.2),t,.1*(1+k),.2) for m in(57,64)];t+=B/2;i+=1
def cut(t,r=.05):  # music really off
    s=int(t*SR);n=int(r*SR);mus[s-n:s]*=np.linspace(1,0,n)[:,None];mus[s:]=0
bl=at(25,'bless');z9=at(9,'goat')
happy(.12,z9-.05);cut(z9-.02);b10=at(10,'best')
happy(b10,at(11,'dark'),1);cut(at(11,'dark')+.05,.25)
villain(at(11,'drywell'),ls(13)-.05);cut(ls(13)-.06,.12)
villain(at(15,'smiled')+.25,ls(19)-.05);cut(ls(19)-.1,.08)
run(ls(20)-.02,at(20,'hugged')-.02);cut(at(20,'hugged'),.03)
[put(mus,pluck(m,1.2),at(20,'hugged')+.3+k*.07,.12) for k,m in enumerate((60,64,67,72,76))]
cut(ls(21)-.08,.1);cu=mus.copy()
happy(bl-.02,ls(27)-.15,1,1,1.12);cut(ls(27)-.05,.2)
for k,m in enumerate([81,77,76,72,81,77,75,72,81]):  # music box at night
    t=ls(27)+.05+k*.27
    if t<at(28,'sneezed')-.15:put(mus,bell(m,1.0),t,.11,(-1)**k*.3);
put(mus,fade(sum(np.sin(2*np.pi*hz(m)*T(3.2)) for m in(45,52,57)),.5,1),ls(27)-.05,.045);cut(at(28,'sneezed')-.05,.12)
happy(VO+.02,DUR-.5,1,1,.95);put(mus,sum(np.pad(bell(m,1.2),(0,0)) for m in(72,76,79,84)),DUR-.95,.07)
# --- effects
def sneeze(g=1,p=1,big=0):
    a=.34;t=T(a);ah=bp(nz(a),500*p,1500*p)*np.linspace(0,1,len(t))**2*.35;t2=T(.42+big*.6);f=(260*p)*np.exp(-t2*2.2)+90*p;v=sum(np.sin(k*2*np.pi*np.cumsum(f)/SR)/k for k in range(1,7));ch=(hp(nz(len(t2)/SR),2600)*np.exp(-t2*(26-big*12))*.9+bp(v,250,2200)*np.minimum(1,t2/.03)*np.exp(-np.maximum(0,t2-.05)*(9-big*5))*.7)[:len(t2)];return np.concatenate([fade(ah)*.8,fade(ch)])*g
def pop(f=700):t=T(.13);return fade(np.sin(2*np.pi*(f*t+f*2.2*t*t))*np.exp(-t*24))
def boing(f=170):t=T(.6);return fade(np.sin(2*np.pi*np.cumsum(f*(1+.45*np.exp(-t*4)*np.sin(2*np.pi*11*t)+.6*t))/SR)*np.exp(-t*6)+.0)
def boom(d=1.1,f=42):t=T(d);return fade(np.sin(2*np.pi*(f*t+7*(1-np.exp(-t*18))))*np.exp(-t*3.6)+lp(nz(d),240)*np.exp(-t*9)*1.6)
def thud():t=T(.35);return fade(np.sin(2*np.pi*(70*t+5*(1-np.exp(-t*30))))*np.exp(-t*12)+bp(nz(.35),200,1400)*np.exp(-t*45)*.9)
def whoosh(d=.45,a=300,b=2600):n=nz(d);t=T(d)/d;e=np.sin(np.pi*t)**2;lo=bp(n,a,a*3);hi=bp(n,b/2,b*1.6);return fade((lo*(1-t)+hi*t)*e)*1.3
def splat():t=T(.4);return fade(bp(nz(.4),300,2200)*np.exp(-t*20)*1.5+np.sin(2*np.pi*(180*t-120*t*t))*np.exp(-t*14)*.6+lp(nz(.4),700)*np.exp(-np.abs(t-.12)*30)*.8)
def clang():t=T(1.3);return fade(sum(a*np.sin(2*np.pi*f*t)*np.exp(-t*d) for f,a,d in((311,1,4),(523,.8,5),(842,.7,6),(1330,.5,8),(2210,.35,12)))*.5+hp(nz(1.3),2500)*np.exp(-t*40)*.8)
def tink(m=88):return bell(m,.9)
def flutter(d=.35):t=T(d);return fade(hp(nz(d),1500)*(.5+.5*np.sign(np.sin(2*np.pi*26*t)))*np.sin(np.pi*t/d))*.5
def crowd(d=1.6,p=1,g=1):
    t=T(d);o=np.zeros(len(t))
    for i in range(22):
        f0=R.uniform(170,430)*p;st=R.uniform(0,.18);f=f0*(1+.18*np.sin(np.pi*np.clip((t-st)/d,0,1))+.012*np.sin(2*np.pi*R.uniform(4,7)*t+R.uniform(0,6)));ph=2*np.pi*np.cumsum(f)/SR;o+=sum(np.sin(k*ph)/k**.9 for k in range(1,7))*np.clip((t-st)/.09,0,1)
    o=bp(o,500,1100)*1.2+bp(o,1800,3000)*.7;return fade(o/22+bp(nz(d),700,3200)*.06,.05,.6)*g
def baa():t=T(.8);f=310*(1+.05*np.sign(np.sin(2*np.pi*13*t))*1.0-.12*t);v=sum(np.sin(k*2*np.pi*np.cumsum(f)/SR)/k**.7 for k in range(1,14));return fade((bp(v,600,1100)+bp(v,1700,2700)*.8)*(.65+.35*np.sin(2*np.pi*13*t)),.03,.2)*.5
def snore():t=T(.9);return fade(bp(nz(.9),120,600)*(.5+.5*np.sin(2*np.pi*28*t))*np.sin(np.pi*t/.9)**2)*1.6
def slide(a,b,d):t=T(d);f=a*(b/a)**(t/d)*(1+.012*np.sin(2*np.pi*7*t));return fade(np.sin(2*np.pi*np.cumsum(f)/SR)+.2*np.sin(4*np.pi*np.cumsum(f)/SR),.03,.08)
def crack():x=np.zeros(int(.6*SR));[x.__setitem__(slice(s,s+1500),x[s:s+1500]+hp(R.standard_normal(1500),900)*np.exp(-np.arange(1500)/170)*R.uniform(.4,1)) for s in R.integers(0,int(.45*SR),12)];return fade(x)
def rumble(d):t=T(d);return fade(lp(nz(d),120,3)*9*(.8+.2*np.sin(2*np.pi*9*t)),.2,.3)
def rip():t=T(.5);return fade(hp(nz(.5),1200)*(.4+.6*R.random(len(t)).cumsum()%1)*np.exp(-t*7))*1.1
P=lambda x,t,g=1,pan=0:put(fx,x,t,g,pan)
sash=lambda t,g=.3:(P(whoosh(.35),t-.33,g*.7),P(boing(),t,g),P(tink(84),t,g*.35),P(tink(91),t+.07,g*.3))
SN=.34
P(sneeze(.35),at(0,'sneeze')+.22-SN);m=at(0,'mayor');P(slide(1400,500,.5),m-.5,.07);sash(m,.42);P(thud(),m,.5);P(crowd(1.0),m+.05,.16)
P(slide(400,1500,.3),at(1,'votes'),.13);P(whoosh(),at(1,'votes'),.25);P(splat(),at(1,'snot'),.55)
z=at(2,'sneezes');P(sneeze(.33,1.1),z+.1-SN);sash(z+.46)
p=at(3,'puff');P(pop(500),p,.45);P(boing(300),p+.02,.2)
a=at(4,'allergic');P(slide(300,900,.25),a-.12,.16);P(boing(420),a+.1,.22)
P(sneeze(.36),at(5,'sneeze')+.12-SN);P(whoosh(.3),at(6,'bless')-.15,.3);P(tink(86),at(6,'boss'),.12)
z=at(7,'sneezed');P(sneeze(.3,1.25),z+.12-SN);sash(z+.45,.26);i=at(7,'illegal');P(thud(),i,.45);[P(flutter(),i-.1+j*.09,.3,(j%3-1)*.4) for j in range(9)];[P(thud(),i+.32+j*.09,.13,.3) for j in range(9)];P(crowd(.8,1.5),i+.1,.16)
z=at(8,'sneezed');P(sneeze(.26,2.1),z+.1-SN);sash(z+.4,.24);n=at(8,'nine');P(slide(900,240,.5),n-.1,.12);[P(thud(),n+.34+i*.045,.24,(-1)**i*.4) for i in range(8)];P(snore(),n+.75,.3);P(snore(),min(n+1.5,ls(9)-.35),.2)
z=at(9,'sneezed');P(baa(),at(9,'goat')-.02,.16);P(sneeze(.3,1.4),z-SN+.02);sash(z+.3,.3);P(baa(),le(9)+.12,.42)
P(crowd(1.9),b10-.03,.3);P(pop(400),b10,.4);P(pop(520),b10+.1,.4)
d=at(11,'dark');P(rumble(1.5),d-.3,.3);P(slide(300,90,.8),d-.1,.13);y=at(11,'drywell');P(boom(),y,.75);P(thud(),at(11,'and')+.12,.25);P(thud(),at(11,'and')+.02+.28,.3)
f=at(12,'sniffed');P(bp(nz(.3),900,3000)*np.linspace(0,1,int(.3*SR))**1.5*.5,f,.4);P(tink(90),at(12,'tiny'),.14);z=at(12,'sneezed');P(sneeze(.42,.62),z+.1-SN);P(whoosh(.35),z+.1,.25);P(boom(.8,55),z+.42,.4);P(brass(45,.6)+brass(51,.6),z+.42,.12)
t=T(1.6);P(fade(sum(np.sin(2*np.pi*hz(m)*t)*(.5+.5*np.sin(2*np.pi*11*t)) for m in(76,)),.2,.4),ls(13),.02)
b=at(15,'banned');P(whoosh(.4),b-.38,.35);P(boom(.9,50),b,.75);P(thud(),b,.6)
for w,nn in(('pepper',200),('flowers',260),('dust',150)):
    w0=at(16,w);P(thud(),w0,.42);P(tink(70),w0,.08);pe=(at(16,'no',nn+1) if nn<2 else ls(17))-.3;P(pop(nn*2),pe+.04,.36);P(whoosh(.3),pe+.02,.22)
s0=at(17,'so')-.3;P(rumble(at(17,'forever')-s0+.1),s0,.42);P(boom(1.3,38),at(17,'forever')+.05,.6)
q=at(18,'pointed');P(whoosh(.3),q-.14,.35);P(brass(40,.5),q+.1,.16);k=at(18,'lock');P(whoosh(.32),k-.32,.3);P(clang(),k,.42);P(thud(),k,.5)
q=at(19,'mistake');P(boom(1.2,36),q,.38)
[P(thud(),ls(20)+j*.16,.14) for j in range(int((at(20,'hugged')-ls(20))/.16))];h=at(20,'hugged');P(whoosh(.35),h-.2,.3);P(clang(),h+.5,.2,.4);P(boing(240),h+.12,.2);P(tink(84),h+.2,.13);P(tink(88),h+.28,.13)
for w,g in(('twitched',.12),('once',.2),('twice',.26)):q=at(21,w);P(slide(650,1100,.09),q,g*.6);P(slide(1000,700,.09),q+.1,g*.5)
q=le(21);P(bp(nz(.62),400,1700)*np.linspace(0,1,int(.62*SR))**2,q,.35)
a=at(22,'achoo');P(sneeze(.75,.85,1)[int(.34*SR):],a+.02);P(boom(2.0,34),a+.05,1.0);P(whoosh(1.0,150,3200),a+.02,.7);P(crowd(1.0,1.2),a+.25,.17);P(rumble(1.0),a+.1,.4)
s=at(23,'sneezed');P(whoosh(.8,200,2000),s-.1,.4);P(whoosh(.7,250,2400),s+.4,.32);fl=at(23,'flew');th=at(23,'thursday');P(slide(420,1500,th-fl),fl,.16);P(rip(),th+.02,.6);P(boom(.7,60),th+.02,.42);P(slide(1500,500,.6),th+.12,.06)
P(slide(300,1200,bl-ls(24)-.1),ls(24)+.05,.045);P(crowd(1.9),bl-.02,.4);P(boom(.8,50),bl-.02,.5);P(tink(91),at(25,'boss'),.14);P(crowd(1.0,1.2),at(25,'boss'),.25)
c=at(26,'cake');[P(splat(),at(26,'and')+.55+j*.16,.12,(-1)**j*.5) for j in range(7)];P(slide(1500,600,.42),c-.43,.09);P(splat(),c,.7);P(boing(200),c+.05,.22)
st=at(28,'statue');P(crack(),st-.05,.7);P(crack(),st+.12,.45);z=at(28,'sneezed');P(sneeze(.5,.5),z+.12-SN);P(boom(1.2,40),z+.12,.6);P(whoosh(.35),z+.16,.3);P(boing(130),z+.5,.32);P(brass(45,.8)+brass(51,.8)+brass(54,.8),z+.5,.1)
P(pop(500),VO+.05,.4);P(pop(650),VO+.4,.4);P(tink(84),VO+.4,.14)
# --- mix: the voice leads, music ducks, small shared room on the effects
v=wf.read(D+'/voice.wav')[1].astype(float);v=np.pad(v,(0,max(0,N-len(v))))[:N];v=hp(v,75)
h=1600;e=np.sqrt(np.convolve(v**2,np.ones(h)/h,'same'));e=np.minimum(1,e/.06);k=int(.09*SR);e=np.convolve(e,np.ones(k)/k,'same')
ir=R.standard_normal((int(.5*SR),2))*np.exp(-T(.5)*11)[:,None]*.012
wet=np.stack([fftconvolve(fx[:,c]+.4*mus[:,c]*0,ir[:,c])[:N] for c in(0,1)],1)
for l in(9,13,21):s=int((ls(l)+.6)*SR);print('music rms line',l,np.sqrt(np.mean(mus[int(le(l)*SR):int((le(l)+.3)*SR)]**2)))
out=v[:,None]*1.0+mus*.5*(1-.5*e)[:,None]+(fx+wet)*.62*(1-.32*e)[:,None]
out=np.tanh(out*1.15)/1.15;fo=int(.35*SR);out[-fo:]*=np.linspace(1,0,fo)[:,None];wf.write(D+'/raw.wav',SR,out.astype(np.float32));wf.write(D+'/music.wav',SR,mus.astype(np.float32))
f='loudnorm=I=-14:TP=-1.8:LRA=11';j=subprocess.run(['ffmpeg','-hide_banner','-i',D+'/raw.wav','-af',f+':print_format=json','-f','null','-'],capture_output=True,text=True).stderr;j=json.loads(j[j.rindex('{'):j.rindex('}')+1])
subprocess.run(['ffmpeg','-y','-v','error','-i',D+'/raw.wav','-af',f"{f}:linear=true:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}",'-ar','48000',D+'/mix.wav'],check=True);print('mix',DUR,j['input_i'],j['input_tp'])
