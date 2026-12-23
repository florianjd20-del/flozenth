import sys,os; sys.path.insert(0,'.')
import kit as K, bpy, json
bpy.ops.wm.open_mainfile(filepath='Grundschule.blend'); bpy.ops.preferences.addon_enable(module='cycles')
V=dict(
 front=dict(cam=(-20,-190,48),look=(-4,0,20),lens=30,sun=3,sky_power=.9),
 oben=dict(cam=(-20,-125,190),look=(-12,-4,0),lens=26,sun=3,sky_power=.9),
 flur1=dict(cam=(-56,-1,6.5),look=(0,0,5),lens=22),
 halle=dict(cam=(0,-38,7),look=(0,-8,6),lens=20),
 kantine=dict(cam=(18.5,-37.5,9),look=(46,-15,4),lens=20),
 klasse1b=dict(cam=(2,38,9),look=(-18,14,3.5),lens=20),
 bib=dict(cam=(-18,-38,25),look=(-45,-15,20),lens=20),
 labor=dict(cam=(-26,11,25.5),look=(-48,32,20),lens=20),
 flur3=dict(cam=(-57,1,39),look=(0,0,37),lens=22),
 wild=dict(cam=(5.5,-37.5,42),look=(-14,-20,37),lens=19),
 direktor=dict(cam=(31,-37,41),look=(47,-22,37.5),lens=19),
 geheim=dict(cam=(20.8,9.5,9),look=(29,30,4),lens=20),
 geheim2=dict(cam=(-15,-38.5,25),look=(-6,-14,20),lens=20),
 story=dict(cam=(-103,-8,7),look=(-98,14,7),lens=26,sun=3,sky_power=.9))
P={'s1':['SHELL_CEIL1','SHELL_F2','F2','SHELL_CORRIDOR2','SHELL_CHARS_2','SHELL_STAIRS_2'],}
for n in sys.argv[1].split(','):
    v=V[n]; K.render('previews/final_%s.png'%n,res=(1280,800),samples=int(os.environ.get('SMP','20')),**v); print('ok',n,flush=True)
