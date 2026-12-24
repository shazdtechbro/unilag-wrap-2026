# Shuttle and cars, 32 headings each, seen exactly as the map camera sees them.
import bpy,math,sys,os,random
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; PI=math.pi
hx=lambda h:tuple((int(h[i:i+2],16)/255)**2.2 for i in(1,3,5))
def M(n,c,r=.4,m=0,e=0,ec=None):
    x=bpy.data.materials.get(n)
    if x: return x
    x=bpy.data.materials.new(n); x.use_nodes=True; p=x.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=(*hx(c),1); p.inputs['Roughness'].default_value=r; p.inputs['Metallic'].default_value=m
    if ec: p.inputs['Emission Color'].default_value=(*hx(ec),1); x['e']=e
    return x
def mesh(n,V,F,mats,mi,smooth=False,bev=0):
    m=bpy.data.meshes.new(n); m.from_pydata(V,[],F); [m.materials.append(a) for a in mats]; m.polygons.foreach_set('material_index',mi); o=bpy.data.objects.new(n,m); sc.collection.objects.link(o)
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=3; b.limit_method='ANGLE'
    if smooth: [setattr(p,'use_smooth',True) for p in m.polygons]
    return o
def box(x,y,z,l,w,h,mat,bev=0): V=[(x+sx*l/2,y+sy*w/2,z+sz*h) for sz in(0,1) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]; return mesh('b',V,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],[mat],[0]*6,bev=bev)
def loft(sec,mat,sm=True):
    n=len(sec[0]); V=[p for s in sec for p in s]; F=[(k*n+j,k*n+(j+1)%n,(k+1)*n+(j+1)%n,(k+1)*n+j) for k in range(len(sec)-1) for j in range(n)]+[tuple(reversed(range(n))),tuple((len(sec)-1)*n+j for j in range(n))]; return mesh('l',V,F,[mat],[0]*len(F),sm)
def wheel(x,y,r): bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=.022,vertices=24,location=(x,y,r),rotation=(PI/2,0,0)); o=bpy.context.object; o.data.materials.append(M('tyre','#141416',.85)); bpy.ops.mesh.primitive_cylinder_add(radius=r*.55,depth=.025,vertices=18,location=(x,y,r),rotation=(PI/2,0,0)); bpy.context.object.data.materials.append(M('rim','#9ea3a6',.3,.8))
def bus():
    w=M('white','#eef0ec',.28); gl=M('glass','#0d1418',.05,0,1.6,'#ffd9a0'); gr=M('green','#1f8a3f',.4); hl=M('head','#fff6dc',.2,0,14,'#fff0cf'); tl=M('tail','#b01712',.3,0,7,'#ff2a18'); o_=M('amber','#f08a1c',.3,0,2,'#ff8a1c'); dk=M('dark','#23272a',.6)
    def s(x,hw,z0,z1,rd=.02): return [(x,-hw,z0),(x,hw,z0),(x,hw,z1-rd),(x,hw-rd,z1),(x,-hw+rd,z1),(x,-hw,z1-rd)]
    loft([s(-.335,.105,.045,.235,.035),s(-.322,.118,.035,.252),s(-.2,.121,.032,.258),s(.2,.121,.032,.258),s(.285,.119,.035,.250),s(.325,.108,.040,.205,.03),s(.342,.092,.050,.150,.02)],w)
    for sd in(-1,1):
        for x,l in((-.255,.10),(-.135,.115),(-.005,.115),(.125,.115),(.232,.07)): box(x,sd*.1215,.128,l,.004,.088,gl,.002)
        box(-.02,sd*.1218,.070,.56,.004,.026,gr); box(-.20,sd*.1222,.098,.16,.004,.012,gr)
        for x in(-.07,.06,.185): box(x,sd*.1225,.045,.005,.003,.19,dk)
        wheel(-.215,sd*.108,.043); wheel(.215,sd*.108,.043); box(.336,sd*.068,.075,.012,.034,.022,hl,.003); box(-.334,sd*.088,.085,.008,.024,.040,tl,.002); box(.318,sd*.092,.102,.02,.02,.010,o_); beam=box(.30,sd*.135,.165,.018,.022,.034,dk,.003)
    V=[(.292,-.098,.243),(.292,.098,.243),(.345,.086,.142),(.345,-.086,.142)]; mesh('ws',V,[(0,3,2,1)],[gl],[0]); box(-.337,0,.140,.004,.17,.075,gl,.002); box(-.05,0,.257,.22,.13,.018,M('ac','#d9dcd8',.5),.006); box(.322,0,.228,.03,.12,.016,gr,.003)
def car(c):
    p=M('p'+c,c,.22,.35); gl=M('glass','#0d1418',.05,0,1.6,'#ffd9a0'); hl=M('head','#fff6dc',.2,0,14,'#fff0cf'); tl=M('tail','#b01712',.3,0,7,'#ff2a18')
    def s(x,hw,z0,z1): return [(x,-hw,z0),(x,hw,z0),(x,hw*1.02,(z0+z1)/2),(x,hw*.92,z1),(x,-hw*.92,z1),(x,-hw*1.02,(z0+z1)/2)]
    loft([s(-.225,.074,.032,.080),s(-.214,.088,.022,.096),s(-.1,.092,.020,.101),s(.1,.092,.020,.098),s(.2,.088,.022,.082),s(.228,.072,.032,.060)],p); loft([s(-.168,.080,.095,.099),s(-.118,.073,.095,.144),s(.02,.073,.095,.148),s(.10,.080,.095,.099)],gl); loft([s(-.112,.067,.142,.1515),s(.016,.067,.142,.1535)],p)
    for sd in(-1,1): wheel(-.138,sd*.082,.034); wheel(.140,sd*.082,.034); box(.216,sd*.060,.050,.014,.028,.016,hl,.002); box(-.220,sd*.066,.062,.010,.026,.018,tl,.002); box(-.045,sd*.0715,.098,.012,.008,.046,p)
TH,PH=math.radians(130),math.radians(42); FW=Vector((math.cos(TH)*math.cos(PH),math.sin(TH)*math.cos(PH),-math.sin(PH))); PPU=150; SZ=192
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.type='ORTHO'; cam.data.ortho_scale=SZ/PPU; cam.location=Vector((0,0,.09))-FW*20; cam.rotation_euler=FW.to_track_quat('-Z','Y').to_euler()
s=bpy.data.objects.new('S',bpy.data.lights.new('S','SUN')); sc.collection.objects.link(s); a_,e_=math.radians(222),math.radians(46); s.rotation_euler=Vector((math.cos(a_)*math.cos(e_),math.sin(a_)*math.cos(e_),math.sin(e_))).to_track_quat('Z','Y').to_euler(); s.data.angle=.02
wd=bpy.data.worlds.new('W'); sc.world=wd; wd.use_nodes=True; bg=wd.node_tree.nodes['Background']
bpy.ops.mesh.primitive_plane_add(size=8); g=bpy.context.object; g.is_shadow_catcher=True
sc.render.engine='CYCLES'; sc.cycles.samples=28; sc.cycles.use_denoising=True; sc.render.film_transparent=True; sc.render.resolution_x=sc.render.resolution_y=SZ; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - High Contrast'; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'; sc.render.use_persistent_data=True
os.makedirs('spr',exist_ok=True); keep=set(o.name for o in sc.objects)
KIND=[('bus',lambda:bus())]+[('car%d'%i,(lambda c:lambda:car(c))(c)) for i,c in enumerate(['#d9dadb','#17191c','#7a171a','#21406e','#e0a812'])]
for name,f in KIND:
    if len(sys.argv)>1 and name not in sys.argv[1:]: continue
    f(); piv=bpy.data.objects.new('piv',None); sc.collection.objects.link(piv); new=[o for o in sc.objects if o.name not in keep and o!=piv]; [setattr(o,'parent',piv) for o in new]
    for mode in('d','n'):
        nt=mode=='n'; s.data.energy=.10 if nt else 3.2; s.data.color=(.55,.7,1) if nt else (1,.90,.74); bg.inputs[0].default_value=(.12,.18,.32,1) if nt else (.50,.68,1,1); bg.inputs[1].default_value=.10 if nt else .95; sc.view_settings.exposure=.6 if nt else .05
        for m in bpy.data.materials:
            if 'e' in m: m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=m['e'] if nt else 0
        for k in range(32): piv.rotation_euler=(0,0,k/32*2*PI); sc.render.filepath=f'{os.getcwd()}/spr/{name}_{mode}_{k:02d}.png'; bpy.ops.render.render(write_still=True)
    for o in new+[piv]: bpy.data.objects.remove(o,do_unlink=True)
print('SPRITES DONE')
