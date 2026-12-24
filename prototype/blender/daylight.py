# Daytown: lighting + bake. Press the Run button (triangle) to bake on the GPU.
import bpy, math, os, time
from mathutils import Vector
TIMES={ # sun azimuth(deg), elevation, colour, strength, angle | sky zenith, horizon, strength | glow, lamps
 'dawn':(20,10,(1.0,.52,.30),3.0,4,(.22,.30,.62),(1.0,.62,.50),.75,.9,.55),
 'morning':(40,36,(1.0,.86,.66),4.2,2.5,(.22,.45,.95),(.75,.86,1.0),.95,0,0),
 'afternoon':(150,50,(1.0,.93,.80),4.4,2.5,(.20,.44,.98),(.72,.85,1.0),1.0,0,0),
 'dusk':(200,9,(1.0,.40,.20),3.2,4,(.26,.22,.55),(1.0,.50,.42),.7,1.2,.7),
 'night':(120,48,(.42,.55,1.0),.32,3,(.035,.06,.17),(.07,.10,.24),1.0,3.2,1.6)}
def set_time(k):
    az,el,c,s,ang,z,h,st,glow,lamps=TIMES[k]; a,e=math.radians(az),math.radians(el)
    sun=bpy.data.objects['Sun']; d=Vector((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e))); sun.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    sun.data.color=c; sun.data.energy=s; sun.data.angle=math.radians(ang)
    n=bpy.context.scene.world.node_tree.nodes; r=n['Sky'].color_ramp.elements; r[0].color=(*h,1); r[1].color=(*z,1); n['Background'].inputs[1].default_value=st
    for m in bpy.data.materials:
        if m.node_tree and 'GlowAmt' in m.node_tree.nodes: m.node_tree.nodes['GlowAmt'].outputs[0].default_value=glow
    for o in bpy.data.objects:
        if o.type=='LIGHT' and o.name.startswith('Lamp'): o.data.energy=lamps*22; o.hide_render=lamps==0
def bake_all(out,samples=256,size=2048,only=None,log=print):
    sc=bpy.context.scene; sc.render.engine='CYCLES'; cy=sc.cycles
    try:
        p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='METAL'; p.get_devices()
        for d in p.devices: d.use=d.type!='CPU'
        cy.device='GPU'; log('GPU:',[d.name for d in p.devices if d.use])
    except Exception as e: cy.device='CPU'; log('CPU bake:',e)
    cy.samples=samples; cy.use_adaptive_sampling=False; cy.max_bounces=5; cy.diffuse_bounces=4; cy.sample_clamp_indirect=3; cy.sample_clamp_direct=20
    b=sc.render.bake; b.use_pass_direct=b.use_pass_indirect=True; b.use_pass_color=False; b.margin=8; b.use_selected_to_active=False
    hid=[o for o in bpy.data.objects if o.get('dynamic')]; 
    for o in hid: o.hide_render=True
    for k in TIMES:
        if only and k not in only: continue
        set_time(k)
        for name in('Town','Ground'):
            t=time.time(); ob=bpy.data.objects[name]; im=bpy.data.images.new('bake',size,size,float_buffer=True,alpha=False)
            im.colorspace_settings.name='Non-Color'
            node=ob.active_material.node_tree.nodes['BakeTarget']; node.image=im; ob.active_material.node_tree.nodes.active=node
            bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active=ob; ob.data.uv_layers.active=ob.data.uv_layers['Light']
            bpy.ops.object.bake(type='DIFFUSE'); im.filepath_raw=os.path.join(out,f'{name}_{k}.exr'.lower()); im.file_format='OPEN_EXR'; im.save(); bpy.data.images.remove(im); log(name,k,round(time.time()-t,1),'s')
    for o in hid: o.hide_render=False
    open(os.path.join(out,'done.txt'),'w').write('ok')
if __name__=='__main__' and bpy.data.filepath:
    out=os.path.join(os.path.dirname(bpy.data.filepath),'baked'); os.makedirs(out,exist_ok=True); L=open(os.path.join(out,'log.txt'),'w')
    def log(*a): print(*a); L.write(' '.join(map(str,a))+'\n'); L.flush()
    try: bake_all(out,log=log)
    except Exception as e: log('ERROR',repr(e))
    set_time('dusk')
