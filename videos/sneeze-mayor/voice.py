# voice.py <parts dir> <out dir>: joins the narration lines (<i>.mp3 + <i>.json word times from the Edge voices, see fetch_voice.py), writes voice.wav + words.json
import sys,os,re,json,subprocess,numpy as np
P,O=sys.argv[1:3];SR=48000;LEAD=.12;PAUSE={21:{3:.35,4:.45}}
L=[('N','In this town, if you sneeze... you become the mayor.',.25),('N',"That's it. No votes. Just snot.",.25),('N','You stay mayor until somebody else sneezes.',.3),
('N',"I'm Nico, and this is my best friend, Puff.",.2),('N',"He's tiny, he's fluffy... and I'm super allergic to him.",.25),('N','So every time I sneeze, he screams...',.1),('P','Bless you, boss!',.35),
('N','On Monday, my teacher sneezed... and made homework illegal.',.25),('N','On Tuesday, a baby sneezed... and nap time lasted nine hours.',.25),('N','On Wednesday, a goat sneezed.',.6),('N','Honestly... best mayor we ever had.',.5),
('N','Then the sky went dark... and Baron Drywell walked in.',.35),('N','He sniffed one tiny flower... and sneezed.',.3),('N','Puff whispered...',.1),('P','Bless you, boss?',.45),
('N','The Baron smiled... and banned everything that tickles.',.25),('N','No pepper. No flowers. No dust.',.25),('N','No sneezes... so he could be mayor forever.',.35),('N','Then he pointed at Puff. Too fluffy, he said. Lock him up.',.45),
('N','That was his big mistake.',.35),('N','Because I ran up... and hugged Puff with my whole face.',.35),('N','My nose twitched... once... twice...',.6),('N','Achoo!',.5),('N','I sneezed so hard, the Baron flew into next Thursday.',.3),
('N','And the whole town yelled...',.1),('P','Bless you, boss!',.4),('N','So I was mayor again, and everybody got cake.',.5),('N','But that night, right behind us...',.4),('N','the old stone statue... sneezed.',.8)]
def load(f):
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True).stdout,np.float32).copy()
def rms(x,h=480,w=960):
    c=np.concatenate([[0],np.cumsum(x.astype(float)**2)]);i=np.arange(0,max(1,len(x)-w),h);return np.sqrt((c[i+w]-c[i])/w)
norm=lambda s:re.sub(r'[^a-z0-9]','',s.lower())
out=[np.zeros(int(LEAD*SR),np.float32)];t=LEAD;words=[];lines=[];rep=[]
for i,(s,txt,gap) in enumerate(L):
    x=load(f'{P}/{i}.mp3');r=rms(x);on=np.where(r>.006)[0];a=max(0,on[0]*480-960);b=min(len(x),on[-1]*480+3400);x=x[a:b]
    pk=np.sqrt(np.mean(x[np.abs(x)>.01]**2));x=x*(.13/pk if s=='N' else .125/pk);n=len(x);x[:240]*=np.linspace(0,1,240);x[-960:]*=np.linspace(1,0,960)
    J=json.load(open(f'{P}/{i}.json'));W=txt.split();assert [norm(j[0]) for j in J]==[norm(w) for w in W],(i,J)
    d=n/SR;T=[[max(.02,j[1]-a/SR),min(d,j[2]-a/SR)] for j in J];rr=rms(x);miss=''
    for k,add in sorted(PAUSE.get(i,{}).items(),reverse=True):  # longer dramatic pauses, cut at the quietest point before the word
        a0,a1=int((T[k][0]-.16)*100),int((T[k][0]+.03)*100);q=a0+int(np.argmin(rr[a0:a1]));c=q*480+480;z=int(add*SR)
        l,r=x[:c].copy(),x[c:].copy();l[-480:]*=np.linspace(1,0,480);r[:480]*=np.linspace(0,1,480);x=np.concatenate([l,np.zeros(z,np.float32),r]);n=len(x);d=n/SR
        T[k][0]=max(T[k][0],q/100+.01);T[k-1][1]=min(T[k-1][1],q/100)
        for m in range(k,len(W)):T[m][0]+=add;T[m][1]+=add
    for k in range(len(W)):
        if k and T[k][0]<T[k-1][0]+.05:T[k][0]=T[k-1][0]+.05
        words.append(dict(w=W[k],t=round(t+T[k][0],3),e=round(t+max(T[k][1],T[k][0]+.06),3),line=i,s=s))
    lines.append(dict(t=round(t,3),e=round(t+d,3)));rep.append((i,round(t,2),miss,' '.join(f"{w}@{T[k][0]:.2f}" for k,w in enumerate(W))))
    out+=[x,np.zeros(int(gap*SR),np.float32)];t+=(n+int(gap*SR))/SR
v=np.concatenate(out);import scipy.io.wavfile as wf;wf.write(O+'/voice.wav',SR,np.clip(v,-1,1).astype(np.float32))
rr=rms(v,1600,1600);env=np.minimum(1,rr/np.percentile(rr[rr>.02],90))
json.dump(dict(dur=round(len(v)/SR,3),lines=lines,words=words,env=[round(float(e),2) for e in env]),open(O+'/words.json','w'))
for r in rep:print(*r)
print('dur',len(v)/SR,'peak',abs(v).max())
