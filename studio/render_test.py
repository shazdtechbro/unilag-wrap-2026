# UNILAG WRAP: GPU test render of the campus map. Runs once.
import bpy,os,sys
UWD=os.path.expanduser('~/Downloads/UnilagWrap/work/'); sys.argv=['x']
exec(compile(open(UWD+'real.py').read(),'real.py','exec'))
p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='METAL'; p.get_devices()
for d in p.devices: d.use=(d.type=='METAL')
sc.cycles.device='GPU'; D=UWD+'out/'; mode('day'); master('t1.jpg',22,64)
