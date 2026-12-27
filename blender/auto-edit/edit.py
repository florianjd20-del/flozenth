import cv2,numpy as np,subprocess,sys,os
W,H=1080,1920;FPS=24;BEAT=11.25;DROP=162;PRE='--test' in sys.argv
W0=os.path.dirname(os.path.abspath(__file__))
# (Ordner, erstes Bild, Startbeat, Endbeat, Tempo) nach dem Drop
SEG=[('final',162,0,8,1),('c1',300,8,12,1),('final',276,12,24,1),('c2',420,24,28,1),('final',411,28,36,.9),('c3',560,36,40,1),('final',492,40,52,1)]
END=DROP+int(round(52*BEAT));CUTS=[DROP+s[2]*BEAT for s in SEG]
last={}
def img(d,i):
    p=f'{W0}/{d}/{int(i):04d}.png'
    if not os.path.exists(p): return None
    if p not in last:
        if len(last)>6:last.pop(next(iter(last)))
        last[p]=cv2.imread(p).astype(np.float32)/255
    return last[p]
yy,xx=np.mgrid[0:960,0:540].astype(np.float32);vig=1-.38*np.clip((((xx-270)/270)**2*.45+((yy-480)/480)**2*.55),0,1.2)[...,None]**1.6
def grade(a):
    g=cv2.GaussianBlur(np.clip((a-.74)/.26,0,1)*a,(0,0),11);a=1-(1-a)*(1-g*.4)
    # Halo nur fuer rote Leuchten
    r=np.clip((a[...,2:3]-a[...,1:2]*1.9-.25)*2,0,1)*a;a=1-(1-a)*(1-cv2.GaussianBlur(r,(0,0),9)*.8)
    a=np.clip((a-.5)*1.18+.505,0,1);l=a@np.array([.114,.587,.299],np.float32);l=l[...,None];a=l+(a-l)*1.18
    sh=(1-l)**2;a=a+sh*np.array([.022,.004,-.012],np.float32);return np.clip(a*vig,0,1)
def zoom(a,z,dy=0):
    h,w=a.shape[:2];M=np.float32([[z,0,w/2*(1-z)],[0,z,h*(.56+dy)*(1-z)]]);return cv2.warpAffine(a,M,(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
def rblur(a,s):  # weicher Zoom-Blur
    return a if s<.004 else sum(zoom(a,1+s*k/19) for k in range(20))/20
def src(f):
    if f<DROP: return ('clay',f)
    b=(f-DROP)/BEAT
    for d,s0,b0,b1,sp in SEG:
        if b<b1: return (d,s0+int((f-DROP-b0*BEAT)*sp+1e-4))
    return None
def frame(f):
    d,i=src(f);a=img(d,i)
    if a is None: return None
    if d=='clay':
        t=f/DROP;z=1+.05*max(0,(f-DROP+24)/24)**2
        out=zoom(a,z)
        w=(f-(DROP-14))/14                      # Wisch in den Render
        if w>0 and i>=156:
            b=img('final',i)
            if b is not None:
                b=zoom(grade(b),z);x=int(540*(1-w*w*(3-2*w)));out=out.copy();out[:,x:]=b[:,x:];out[:,max(0,x-2):x+2]=out[:,max(0,x-2):x+2]*.3+.7
        return out
    if d[0]=='c': a=np.power(a,.66)*1.04
    a=grade(a);b=(f-DROP)/BEAT;ph=(b%2)*BEAT/FPS
    z=1.012+.028*np.exp(-ph/.13)              # sanfter Puls auf jeden 2. Beat
    if f-DROP<16: z+=.12*np.exp(-(f-DROP)/4.5)
    a=zoom(a,z)
    s=0
    for c in CUTS[1:]:
        dd=f-c
        if -4<=dd<0: s=max(s,.16*((dd+4.5)/4.5)**2)
        if 0<=dd<5: s=max(s,.16*(1-dd/5)**2)
    if f-DROP<5: s=max(s,.12*(1-(f-DROP)/5)**2)
    a=rblur(a,s)
    lift=.16*np.exp(-(f-DROP)/3.5) if f-DROP<14 else 0
    a=a+(1-a)*lift
    e=END-f
    return a*min(1,e/12) if e<12 else a
if __name__=='__main__':
    if PRE:
        fs=[int(x) for x in sys.argv[2].split(',')];r=[frame(f) for f in fs];r=[x if x is not None else np.zeros((960,540,3),np.float32) for x in r]
        cv2.imwrite(sys.argv[3],(np.hstack([cv2.resize(x,(270,480),interpolation=cv2.INTER_AREA) for x in r]).clip(0,1)*255).astype(np.uint8));sys.exit()
    miss=[f for f in range(END) if not os.path.exists('%s/%s/%04d.png'%(W0,*src(f)))]
    if miss: print('FEHLT',len(miss),miss[:5]);sys.exit(1)
    cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','540x960','-r','24','-i','-','-i','emix.wav','-i','eamb.wav','-filter_complex','[0]scale=1080:1920:flags=lanczos,unsharp=5:5:0.7,noise=alls=3:allf=t,format=yuv420p,split[a][b]']
    for v,n,o in(('[a]',1,'m3-edit.mp4'),('[b]',2,'m3-edit-ohne-musik.mp4')): cmd+=['-map',v,'-map',f'{n}:a','-c:v','libx264','-crf','17','-preset','medium','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',o]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE,cwd=W0)
    for f in range(END): p.stdin.write((frame(f).clip(0,1)*255+.5).astype(np.uint8).tobytes())
    p.stdin.close();print('EXIT',p.wait(),END)
