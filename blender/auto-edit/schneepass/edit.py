# LaFerrari Schneepass/Tunnel: 60 fps, Schnitte auf dem Takt (144 BPM = 25 Bilder je Schlag)
import cv2,numpy as np,subprocess,sys,os
from concurrent.futures import ProcessPoolExecutor
from post4 import develop
SEG=[('k','P',24,100),('k','E',8,50),('k','T',14,125),('k','S',14,50),('r','P',4,150),('r','E',0,75),('r','T',16,150),('r','S',6,75),('r','F',0,150)]
L=[(d,s,b+i) for d,s,b,n in SEG for i in range(n)]
path=lambda x:'v4/%s/%s/%04d.%s'%(x[0],x[1],x[2],'png' if x[0]=='k' else 'exr')
def fr(x):
    if x[0]=='k':
        a=cv2.resize(cv2.imread(path(x)),(1080,1920),interpolation=cv2.INTER_CUBIC);return cv2.addWeighted(a,1.5,cv2.GaussianBlur(a,(0,0),1.4),-.5,0)
    return develop(path(x),x[1],x[2])
if __name__=='__main__':
    miss=[x for x in L if not os.path.exists(path(x))]
    if miss: print('FEHLT',len(miss),miss[:3]);sys.exit(1)
    cmd='ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 60 -i - -i v4mix.wav -i v4amb.wav -filter_complex'.split()+['[0]format=yuv420p,split[a][b]']
    for v,n,o in(('[a]',1,'out/laferrari-schnee-60fps.mp4'),('[b]',2,'out/laferrari-schnee-60fps-ohne-musik.mp4')): cmd+=['-map',v,'-map',f'{n}:a','-af','volume=-1.5dB','-c:v','libx264','-crf','18','-maxrate','22M','-bufsize','44M','-preset','medium','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',o]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    with ProcessPoolExecutor(4) as ex:
        for k in range(0,len(L),24):
            for a in ex.map(fr,L[k:k+24]): p.stdin.write(a.tobytes())
    p.stdin.close();print('EXIT',p.wait(),len(L))
