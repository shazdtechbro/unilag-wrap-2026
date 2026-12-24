# UNILAG WRAPPED: GPU render, runs once.
import bpy,os,sys,time
UWD=os.path.expanduser('~/Downloads/UnilagWrap/work/'); sys.argv=['x']
exec(compile(open(UWD+'real.py').read(),'real.py','exec'))
p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='METAL'; p.get_devices()
for d in p.devices: d.use=(d.type=='METAL')
sc.cycles.device='GPU'; D=UWD+'out/'
WIN=[(-96,-6,0,58),(-6,84,0,58),(-96,-6,-58,0),(-6,84,-58,0)]
mode('day')
for i in(1,0,3,2): master('day%d.jpg'%i,48,72,WIN[i])
for i in range(4): mask('mask%d.png'%i,48,WIN[i])
mode('night'); master('night_test.jpg',11,48)
