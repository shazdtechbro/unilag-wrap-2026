# Interiors, in metres
import bpy,math,random,os,sys,json
from mathutils import Vector,Matrix
PPD=globals().get('PPD','/home/claude/pp/'); KA=globals().get('KA','/home/claude/uw/kit_assets/'); exec(open(PPD+'people.py').read()); PI=math.pi; R_=random.Random(5)
hx=lambda h:tuple((int(h[i:i+2],16)/255)**2.2 for i in(1,3,5))
def fresh():
    global sc,cam; bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera=cam; LIB.clear(); return sc
LIB={}
def mat(n,c='#cccccc',r=.6,m=0,tex=None,sc_=1.,nor=1.,mul=None,e=0,al=1):
    M=bpy.data.materials.get(n)
    if M: return M
    M=bpy.data.materials.new(n); M.use_nodes=True; N,L=M.node_tree.nodes,M.node_tree.links; P=N['Principled BSDF']; P.inputs['Base Color'].default_value=(*hx(c),1); P.inputs['Roughness'].default_value=r; P.inputs['Metallic'].default_value=m
    if e: P.inputs['Emission Color'].default_value=(*hx(c),1); P.inputs['Emission Strength'].default_value=e
    if tex:
        g=N.new('ShaderNodeNewGeometry'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(sc_,)*3; L.new(g.outputs['Position'],mp.inputs[0]); t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(KA+f'tex/{tex}_diff.jpg',check_existing=True); t.projection='BOX'; t.projection_blend=.15; L.new(mp.outputs[0],t.inputs[0])
        if mul: x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; b=N.new('ShaderNodeRGBToBW'); L.new(t.outputs[0],b.inputs[0]); ra=N.new('ShaderNodeValToRGB'); ra.color_ramp.elements[0].position=.12; ra.color_ramp.elements[0].color=(.45,.45,.45,1); ra.color_ramp.elements[1].position=.62; ra.color_ramp.elements[1].color=(1.15,1.15,1.15,1); L.new(b.outputs[0],ra.inputs[0]); L.new(ra.outputs[0],x.inputs[6]); x.inputs[7].default_value=(*hx(mul),1); L.new(x.outputs[2],P.inputs['Base Color'])
        else: L.new(t.outputs[0],P.inputs['Base Color'])
        nf=KA+f'tex/{tex}_nor.jpg'
        if nor and os.path.exists(nf): bw=N.new('ShaderNodeRGBToBW'); L.new(t.outputs[0],bw.inputs[0]); bu=N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.25*nor; bu.inputs['Distance'].default_value=.01; L.new(bw.outputs[0],bu.inputs['Height']); L.new(bu.outputs[0],P.inputs['Normal'])
    return M
def add(V,F,m,name='s',sm=False,bev=0):
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],F); me.materials.append(m); o=bpy.data.objects.new(name,me); sc.collection.objects.link(o)
    if sm: [setattr(p,'use_smooth',True) for p in me.polygons]
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=2; b.limit_method='ANGLE'
    return o
def box(x,y,z,l,w,h,m,rz=0,bev=.004,tilt=0):
    o=add([(sx*l/2,sy*w/2,sz*h) for sz in(0,1) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,bev=bev); o.location=(x,y,z); o.rotation_euler=(tilt,0,rz); return o
def rod(p,q,r,m,n=12):
    p,q=Vector(p),Vector(q); d=q-p; z=d.normalized(); a=z.orthogonal().normalized(); b=z.cross(a); V=[tuple(c+a*r*math.cos(2*PI*i/n)+b*r*math.sin(2*PI*i/n)) for c in(p,q) for i in range(n)]; return add(V,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(reversed(range(n))),tuple(range(n,2*n))],m,sm=True)
def lathe(x,y,z,prof,m,n=28): V=[(r*math.cos(2*PI*i/n),r*math.sin(2*PI*i/n),h) for r,h in prof for i in range(n)]; o=add(V,[(k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i) for k in range(len(prof)-1) for i in range(n)],m,sm=True); o.location=(x,y,z); return o
def asset(n,x,y,z,rz=0,s=1.,pick=None,drop=()):
    k=(n,pick)
    if k not in LIB:
        with bpy.data.libraries.load(KA+f'models/{n}/{n}.blend') as (a,b): b.objects=[o for o in a.objects if (pick is None or pick in o) and not o.startswith('wdg') and 'Sphere_stash' not in o]
        LIB[k]=[o for o in b.objects if o and o.type in('MESH','EMPTY','ARMATURE')]; bpy.context.view_layer.update()
    out=[]; W=Matrix.Translation((x,y,z))@Matrix.Rotation(rz,4,'Z')@Matrix.Scale(s,4); mp={}
    for o in LIB[k]:
        if o.type!='MESH' or any(d in o.name for d in drop): continue
        c=bpy.data.objects.new(o.name+'_i',o.data); sc.collection.objects.link(c); c.matrix_world=W@o.matrix_world; out.append(c)
    return out
def text(s,x,y,z,size,m,rz=0,ex=.004,font=None,al='CENTER'): 
    cu=bpy.data.curves.new('t','FONT'); cu.body=s; cu.size=size; cu.align_x=al; cu.extrude=ex; f=font or KA+'anybody.ttf'
    if os.path.exists(f): cu.font=bpy.data.fonts.load(f,check_existing=True)
    o=bpy.data.objects.new('t',cu); sc.collection.objects.link(o); o.data.materials.append(m); o.location=(x,y,z); o.rotation_euler=(PI/2,0,rz); return o
def area(loc,to,size,e,col,sy=None): l=bpy.data.lights.new('a','AREA'); l.energy=e; l.color=col; l.size=size; l.shape='RECTANGLE'; l.size_y=sy or size; o=bpy.data.objects.new('a',l); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def bulb(loc,e,col=(1,.72,.42),r=.05): l=bpy.data.lights.new('p','POINT'); l.energy=e; l.color=col; l.shadow_soft_size=r; o=bpy.data.objects.new('p',l); sc.collection.objects.link(o); o.location=loc; return o
def sun(az,el,e,col=(1,.9,.74)): l=bpy.data.lights.new('S','SUN'); l.energy=e; l.color=col; l.angle=.012; o=bpy.data.objects.new('S',l); sc.collection.objects.link(o); a,b=math.radians(az),math.radians(el); o.rotation_euler=Vector((math.cos(a)*math.cos(b),math.sin(a)*math.cos(b),math.sin(b))).to_track_quat('Z','Y').to_euler(); return o
def sky(c,e): w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(*c,1); b.inputs[1].default_value=e
def look(p,q,lens,fstop=2.8,focus=None):
    cam.location=p; cam.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler(); cam.data.sensor_fit='VERTICAL'; cam.data.sensor_height=36; cam.data.lens=lens; cam.data.clip_start=.02
    if fstop: cam.data.dof.use_dof=True; cam.data.dof.aperture_fstop=fstop; cam.data.dof.focus_distance=(Vector(focus or q)-Vector(p)).length
def setup(ex=0.,look_='AgX - Medium High Contrast'): sc.render.engine='CYCLES'; sc.cycles.use_denoising=True; sc.cycles.max_bounces=6; sc.cycles.diffuse_bounces=4; sc.cycles.caustics_reflective=False; sc.cycles.caustics_refractive=False; sc.cycles.sample_clamp_indirect=6; sc.view_settings.view_transform='AgX'; sc.view_settings.look=look_; sc.view_settings.exposure=ex; sc.render.resolution_x,sc.render.resolution_y=720,1280; sc.render.use_persistent_data=True
# ---------- building blocks
def shell(w,d,h,wall='#e9dcb0',dado='#7a3a30',floor='terrazzo_tiles',wins=(),door=None):
    "room centred on x, y from 0 (back wall) to -d. Painted plaster, darker gloss paint below, louvre windows on the left"
    W=mat('wall',tex='painted_plaster_wall',sc_=.45,mul=wall,r=.8); D=mat('dado',tex='painted_plaster_wall',sc_=.45,mul=dado,r=.35); F=mat('floor',tex=floor,sc_=.5,r=.32); C=mat('ceil',tex='plywood',sc_=.4,mul='#f1ede2',r=.9); fr=mat('frame','#54422f',.5)
    box(0,-d/2,-.05,w,d,.05,F,bev=0); box(0,-d/2,h,w,d,.05,C,bev=0); box(0,.06,0,w,.12,1.15,D,bev=0); box(0,.06,1.15,w,.12,h-1.15,W,bev=0); box(w/2+.06,-d/2,0,.12,d,1.15,D,bev=0); box(w/2+.06,-d/2,1.15,.12,d,h-1.15,W,bev=0); x=-w/2-.06; e=sorted(wins); y0=0
    box(x,-d/2,0,.12,d,1.0,D,bev=0); box(x,-d/2,2.35,.12,d,h-2.35,W,bev=0); cur=0
    for y,ww in e: a=cur; b=y+ww/2; box(x,-(a+(y-ww/2))/2,1.0,.12,(y-ww/2)-a,1.35,W,bev=0) if y-ww/2-a>.01 else 0; cur=b; louvre(x,-y,1.0,ww,1.35,fr)
    if d-cur>.01: box(x,-(cur+d)/2,1.0,.12,d-cur,1.35,W,bev=0)
def louvre(x,y,z,w,h,fr):
    g=mat('louv','#a9c4c0',.12); n=int(h/.12)
    for s in(-1,0,1): box(x,y+s*w/2,z,.10,.05,h,fr)
    box(x,y,z,.12,w,.04,fr); box(x,y,z+h-.04,.12,w,.04,fr)
    for i in range(n): o=box(x,y,z+.06+i*h/n,.10,w-.05,.006,g,bev=0); o.rotation_euler=(0,.55,0)
    for i in range(5): rod((x+.09,y-w/2+(i+.5)*w/5,z),(x+.09,y-w/2+(i+.5)*w/5,z+h),.006,mat('bar','#e8e4da',.5))
def bunk(x,y,rz=0,sheet=('#b8442e','#2f5f8a'),up=True):
    M=Matrix.Translation((x,y,0))@Matrix.Rotation(rz,4,'Z'); ir=mat('iron','#3d5a4c',.45,.3); o=[]; T=lambda p:tuple(M@Vector(p))
    for sx in(-1,1):
        for sy in(-1,1): rod(T((sx*.95,sy*.44,0)),T((sx*.95,sy*.44,1.75)),.022,ir)
    for k,z in enumerate((.42,1.38)):
        for sy in(-1,1): rod(T((-.95,sy*.44,z)),T((.95,sy*.44,z)),.02,ir)
        for sx in(-1,1): rod(T((sx*.95,-.44,z)),T((sx*.95,.44,z)),.02,ir); rod(T((sx*.95,-.44,z+.30)),T((sx*.95,.44,z+.30)),.014,ir)
        c=sheet[k]; m=mat('sheet'+c,tex='denim_fabric' if k==0 else 'denim_fabric',sc_=1.7,mul=c,r=.95); b=box(*T((0,0,z+.02)),1.86,.86,.14,m,rz,bev=.05); p=box(*T((-.70,0,z+.16)),.34,.58,.11,mat('pil','#e9e2d2',.95),rz,bev=.05)
    for i in range(5): rod(T((.97,.2,.42+i*.24)),T((.97,.44,.42+i*.24)),.012,ir)
def bag(x,y,z,c='#22324d',rz=0): m=mat('bag'+c,tex='denim_fabric',sc_=2.5,mul=c,r=.9); box(x,y,z,.34,.20,.44,m,rz,bev=.07); box(x+.12*math.sin(rz),y-.12*math.cos(rz),z+.05,.27,.08,.22,m,rz,bev=.035)
def bucket(x,y,c): m=mat('bk'+c,c,.35); lathe(x,y,0,[(.0,.0),(.115,.0),(.155,.29),(.165,.29),(.16,.305),(.147,.29),(.108,.012),(0,.012)],m)
def slippers(x,y,rz=0,c='#c23a2e'): [box(x+k*.12*math.cos(rz),y+k*.12*math.sin(rz),0,.10,.26,.022,mat('sl'+c,c,.7),rz,bev=.01) for k in(0,1)]
def plate(x,y,z,food='amala'):
    lathe(x,y,z,[(0,.006),(.075,.006),(.125,.028),(.13,.028),(.08,0),(0,0)],mat('plate','#f3f1ea',.2)); rr=R_.random
    if food=='amala': lathe(x-.03,y,z+.012,[(.062,0),(.058,.03),(.035,.05),(0,.055)],mat('amala','#3a2a22',.55)); lathe(x+.052,y+.01,z+.010,[(.052,0),(.045,.012),(0,.016)],mat('ewedu','#4f6b23',.25)); lathe(x+.045,y-.035,z+.016,[(.036,0),(.028,.012),(0,.014)],mat('stew','#a5300f',.22)); box(x+.05,y-.02,z+.028,.035,.028,.02,mat('meat','#5b2d1b',.5),.5,bev=.008)
    elif food=='spag':
        for i in range(70): a=rr()*6.28; r=.07*rr()**.6; b=a+rr()*2; rod((x+r*math.cos(a),y+r*math.sin(a),z+.015+.03*rr()),(x+r*math.cos(b)*.8,y+r*math.sin(b)*.8,z+.02+.035*rr()),.0032,mat('spag','#d98a3a',.4),6)
    else: 
        lathe(x,y,z+.01,[(.085,0),(.07,.022),(.03,.034),(0,.036)],mat('rice','#c65a22',.7)); [box(x+.06*math.cos(i*2.1),y+.055*math.sin(i*2.1),z+.03,.04,.03,.022,mat('meat','#5b2d1b',.5),i,bev=.008) for i in range(3)]
