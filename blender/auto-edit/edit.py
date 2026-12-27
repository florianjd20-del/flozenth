# Schnitt wie im Referenzvideo: 5 Einstellungen, nur harte Schnitte, 30 fps
import cv2,numpy as np,subprocess,sys,os
from concurrent.futures import ThreadPoolExecutor
from gradelib import grade
P=os.environ.get('BILDER','.')+'/'
SEG=[('k0',0,102),('kA',31,105),('nA',0,150),('nB',0,301),('nC',0,150)]
NAME=os.environ.get('NAME','edit')
L=[(d,s+i) for d,s,n in SEG for i in range(n)]
def fr(x):
    d,i=x;a=cv2.imread(f'{P}{d}/{i:04d}.png').astype(np.float32)/255
    if d[0]=='n': a=grade(a)
    return (a.clip(0,1)*255+.5).astype(np.uint8)
miss=[x for x in L if not os.path.exists(P+'%s/%04d.png'%x)]
if miss: print('FEHLT',len(miss),miss[:3]);sys.exit(1)
cmd='ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 540x960 -r 30 -i - -i nmix.wav -i namb.wav -filter_complex'.split()+['[0]scale=1080:1920:flags=lanczos,unsharp=5:5:0.7,format=yuv420p,split[a][b]']
os.makedirs('out',exist_ok=True)
for v,n,o in(('[a]',1,f'out/{NAME}.mp4'),('[b]',2,f'out/{NAME}-ohne-musik.mp4')): cmd+=['-map',v,'-map',f'{n}:a','-af','volume=-1.5dB','-c:v','libx264','-crf','19','-maxrate','14M','-bufsize','28M','-preset','medium','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',o]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
with ThreadPoolExecutor(4) as ex:
    for k in range(0,len(L),32):
        for a in ex.map(fr,L[k:k+32]): p.stdin.write(a.tobytes())
p.stdin.close();print('EXIT',p.wait(),len(L))
