import bpy, math, sys, time, json
import numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
import town as T, daylight as D
from mathutils import Matrix, Vector
import cv2
cv2.imread
sc=bpy.context.scene
# town
T.B.acc=T.Acc()
for i,f in enumerate((T.home,T.study,T.calls,T.eat,T.market,T.court,T.fun)): T.B.M=T.frame(i); f()
T.B.M=Matrix(); clockz=T.tower(); T.surroundings(); print('clock z',clockz)
town=T.mesh_of(T.B.acc,'Town')
print('verts',len(town.data.vertices),'tris',sum(len(p.vertices)-2 for p in town.data.polygons))
# ground
n=190;W=48.;a=T.Acc()
xs=[-W/2+W*i/n for i in range(n+1)]
a.v=[(x,y,T.height(x,y)) for y in xs for x in xs]; a.f=[[j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i] for j in range(n) for i in range(n) if math.hypot(xs[i]+.12,xs[j]+.12)<23]
m=len(a.f);a.c=[(.8,.8,.8)]*m;a.g=[0]*m;a.s=[True]*m;a.sw=[0]*len(a.v); ground=T.mesh_of(a,'Ground')
uv=ground.data.uv_layers.new(name='Light')
for l in ground.data.loops: c=ground.data.vertices[l.vertex_index].co; uv.data[l.index].uv=((c.x+W/2)/W,(c.y+W/2)/W)
def mat(name,tex=None):
    M=bpy.data.materials.new(name); M.use_nodes=True; N=M.node_tree.nodes; L=M.node_tree.links; N.clear()
    o=N.new('ShaderNodeOutputMaterial'); d=N.new('ShaderNodeBsdfDiffuse'); e=N.new('ShaderNodeEmission'); add=N.new('ShaderNodeAddShader')
    if tex: c=N.new('ShaderNodeTexImage'); c.image=bpy.data.images.load(tex); c.image.pack(); L.new(c.outputs[0],d.inputs[0])
    else:
        c=N.new('ShaderNodeVertexColor'); c.layer_name='Col'; L.new(c.outputs[0],d.inputs[0])
    g=N.new('ShaderNodeAttribute'); g.attribute_name='Glow'; v=N.new('ShaderNodeValue'); v.name='GlowAmt'; mu=N.new('ShaderNodeMath'); mu.operation='MULTIPLY'
    L.new(g.outputs['Fac'],mu.inputs[0]); L.new(v.outputs[0],mu.inputs[1]); L.new(mu.outputs[0],e.inputs[1]); e.inputs[0].default_value=(*T.WARM,1)
    L.new(d.outputs[0],add.inputs[0]);L.new(e.outputs[0],add.inputs[1]);L.new(add.outputs[0],o.inputs[0])
    b=N.new('ShaderNodeTexImage'); b.name='BakeTarget'; b.location=(0,-400); return M
paint=mat('Paint'); town.data.materials.append(paint); ground.data.materials.append(mat('GroundPaint','/home/claude/bl/ground.png'))
# dynamic things, shown for the picture only
def dyn(fn,name,loc,rot=0,sc_=1,M=paint):
    a,_=T.build(fn); o=T.mesh_of(a,name); o.location=loc; o.rotation_euler[2]=rot; o.scale=(sc_,)*3; o.data.materials.append(M); o['dynamic']=1; return o
t=T.STOP[0]+.3; dyn(T.bus,'Bus',T.polar(t,T.road_r(t)-.42,.6),t-math.pi/2)
t=T.STOP[6]+.62; dyn(T.canoe,'Canoe',T.polar(t,21.4,-.12),t+1)
for k,(t,r,z,s) in enumerate(((1.9,24,11.5,1.5),(2.9,27,13,1.9),(4.4,24,10.5,1.3))): dyn(T.cloud,'Cloud%d'%k,(r*math.cos(t),r*math.sin(t),z),t,s)
for k in range(4):
    for h,l,w in((10.15,.4,.075),(2,.58,.055)):
        ang=(h/12 if l<.5 else h/12)*2*math.pi
        def hand(): T.beam((0,0,0),(l*math.sin(-ang),0,l*math.cos(ang)),w/2,'black',8)
        o=dyn(hand,'Hand',(0,0,0)); o.matrix_world=Matrix.Rotation(k*math.pi/2,4,'Z')@Matrix.Translation((0,1.1,clockz))
bpy.ops.mesh.primitive_circle_add(vertices=96,radius=160,fill_type='NGON',location=(0,0,-.02)); w=bpy.context.object; w.name='Water'; w['dynamic']=1
M=bpy.data.materials.new('Water'); M.use_nodes=True; p=M.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=(*T.hexc('#1c8f93'),1); p.inputs['Roughness'].default_value=.12; p.inputs['Alpha'].default_value=.82; w.data.materials.append(M)
# lights
s=bpy.data.objects.new('Sun',bpy.data.lights.new('Sun','SUN')); sc.collection.objects.link(s); s.location=(0,0,30)
for i,l in enumerate(T.LAMPS):
    d=bpy.data.lights.new('Lamp%02d'%i,'POINT'); d.color=(1,.62,.28); d.shadow_soft_size=.12; o=bpy.data.objects.new(d.name,d); o.location=l; sc.collection.objects.link(o)
wd=bpy.data.worlds.new('Sky'); sc.world=wd; wd.use_nodes=True; N=wd.node_tree.nodes; L=wd.node_tree.links; bg=N['Background']
tc=N.new('ShaderNodeTexCoord'); sx=N.new('ShaderNodeSeparateXYZ'); r=N.new('ShaderNodeValToRGB'); r.name='Sky'; r.color_ramp.elements[1].position=.6
L.new(tc.outputs['Generated'],sx.inputs[0]); L.new(sx.outputs[2],r.inputs[0]); L.new(r.outputs[0],bg.inputs[0])
cam=bpy.data.objects.new('Camera',bpy.data.cameras.new('Camera')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=42; cam.data.clip_end=400
def look(p,q): cam.location=p; cam.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler()
look((37,17,22),(0,0,1.6)); sc.render.resolution_x,sc.render.resolution_y=1600,1000; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast' if True else 'None'
D.set_time('dusk')
tx=bpy.data.texts.new('bake_gpu.py'); tx.write(open('daylight.py').read())
if 'uv' in sys.argv:
    t0=time.time(); town.data.uv_layers.new(name='Light'); bpy.context.view_layer.objects.active=town; bpy.ops.object.select_all(action='DESELECT'); town.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=.0006,area_weight=0,correct_aspect=False,scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin_method='FRACTION',margin=.0006,rotate=True); bpy.ops.object.mode_set(mode='OBJECT'); print('uv',time.time()-t0)
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/bl/daytown.blend',compress=True)
def shot(p,q,k,name,x=960,y=600,s=24,lens=42):
    D.set_time(k); look(p,q); cam.data.lens=lens; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=s; sc.cycles.use_denoising=True; sc.render.resolution_x,sc.render.resolution_y=x,y; sc.render.filepath=name; sc.render.image_settings.file_format='JPEG'; bpy.ops.render.render(write_still=True)
if __name__=='__main__' and 'shots' in sys.argv:
    shot((37,17,22),(0,0,1.6),'dusk','/home/claude/bl/p_over.jpg')
if __name__=='__main__' and 'close' in sys.argv:
    for i,k in ((0,'morning'),(1,'morning'),(2,'afternoon'),(3,'dusk'),(4,'afternoon'),(5,'dusk'),(6,'morning')):
        a=T.STOP[i]; c,s=math.cos(a),math.sin(a); R=26 if i<6 else 29
        shot((R*c-3*s,R*s+3*c,6.6),(8.5*c,8.5*s,2.0),k,'/home/claude/bl/c%d.jpg'%i,640,420,16,40)
