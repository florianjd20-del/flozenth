"""Per-frame low/mid/high loudness of the song. usage: envelope.py song.mp3 env.json (needs ffmpeg, numpy)"""
import numpy as np,subprocess,sys,json
SR=48000;y=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,'<f4')
N=6000;n=2048;w=np.hanning(n);y=np.pad(y,(n//2,n+SR));f=np.fft.rfftfreq(n,1/SR);o={}
F=np.array([np.abs(np.fft.rfft(y[i*800:i*800+n]*w)) for i in range(N)])
for k,a,b in(('low',30,130),('mid',300,3000),('high',5000,12000)):
    v=np.sqrt((F[:,(f>=a)&(f<b)]**2).mean(1));v/=np.percentile(v,99);o[k]=[round(float(min(1,q)),3) for q in v]
json.dump(o,open(sys.argv[2],'w'))
