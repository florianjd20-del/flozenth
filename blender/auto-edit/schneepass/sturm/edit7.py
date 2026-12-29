# LaFerrari: Blender-Look -> Welle macht alles echt -> Schneesturm -> Tunnel. 60 fps, 25 Bilder je Schlag
import cv2,numpy as np,subprocess,sys,os
from concurrent.futures import ProcessPoolExecutor
import post4,post6
W0,W1=200,(230 if __import__('os').environ.get('WELLE') else 200)   # ohne WELLE=1: direkter Schnitt beim Drop
#                                 # Welle: Bild 200 bis 230
SEG=[('P',0,450),('V',0,175),('N',0,75),('H',13,125),('E',0,75),('T',16,150),('X',0,125),('S',6,75),('F',0,150),('A',0,175)]
L=[(s,b+i) for s,b,n in SEG for i in range(n)]
def clay(f):
    a=cv2.resize(cv2.imread('v6/k/P/%04d.png'%f),(1080,1920),interpolation=cv2.INTER_CUBIC);return cv2.addWeighted(a,1.5,cv2.GaussianBlur(a,(0,0),1.4),-.5,0)
def fr(x):
    s,f=x
    if s in 'TSF': return post4.develop('v4/r/%s/%04d.exr'%x,s,f)
    if s=='P' and f<W0: return clay(f)
    a=post6.develop('v6/r/%s/%04d.exr'%x,s,f)
    if s=='X': return a
    if s=='A': return (a*np.clip((174-f)/22,0,1)**1.3).astype(np.uint8) if f>150 else a      # Ausblenden
    if s=='P' and f<W1:                       # Welle laeuft von der Kamera bis zum Horizont
        from sturm import samp,N1
        c=clay(f).astype(np.float32);z=post6.tiefe('P',f,1080)*2000;z=np.where(z<=0,2000,z);t=(f-W0+1)/(W1-W0);h,w=z.shape;yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
        lz=np.log(np.clip(z,1.5,2000));himmel=np.clip((z-1500)/400,0,1);lz=lz+himmel*(1-yy/h)*1.2+(samp(N1,xx/1400,yy/1400)-.5)*1.1
        R=np.log(2.6)+(np.log(2000)+2.2-np.log(2.6))*t**1.15;m=np.clip((R-lz)/.10,0,1)[...,None]
        e=np.exp(-((lz-R)/.09)**2)+.35*np.exp(-np.clip(R-lz,0,9)/.35)*(lz<R);e=cv2.GaussianBlur(e.astype(np.float32),(0,0),2)+.5*cv2.GaussianBlur(e.astype(np.float32),(0,0),22)
        a=c*(1-m)+a*m;a=255-(255-a)*(1-np.clip(e,0,1)[...,None]*np.array((1.,.93,.82),np.float32)*.80);a=np.clip(a,0,255).astype(np.uint8)
    return a
if __name__=='__main__':
    ex=lambda x: os.path.exists('v4/r/%s/%04d.exr'%x) if x[0] in 'TSF' else (os.path.exists('v6/k/P/%04d.png'%x[1]) if x[0]=='P' and x[1]<W0 else os.path.exists('v6/r/%s/%04d.exr'%x) and (x[0]=='X' or os.path.exists('v6/z/%s/%04d.exr'%x)))
    miss=[x for x in L if not ex(x)]
    if miss: print('FEHLT',len(miss),miss[:3]);sys.exit(1)
    cmd='ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 60 -i - -i v7mix.wav -i v7amb.wav -filter_complex'.split()+['[0]format=yuv420p,split[a][b]']
    for v,n,o in(('[a]',1,'out/laferrari-schneesturm-lang.mp4'),('[b]',2,'out/laferrari-schneesturm-lang-ohne-musik.mp4')): cmd+=['-map',v,'-map',f'{n}:a','-af','volume=-1.5dB','-c:v','libx264','-crf','18','-maxrate','26M','-bufsize','52M','-preset','medium','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',o]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    with ProcessPoolExecutor(4) as ex_:
        for k in range(0,len(L),24):
            for a in ex_.map(fr,L[k:k+24]): p.stdin.write(a.tobytes())
    p.stdin.close();print('EXIT',p.wait(),len(L))
