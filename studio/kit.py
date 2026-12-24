import bpy, bmesh, math, random, sys
from mathutils import Matrix, Vector, Euler
import numpy as np
random.seed(7)
PI=math.pi; N=7
def hexc(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)
C=dict(yellow='#ffc21a',black='#1b1a1c',white='#f7f4ec',mint='#8fd0b5',sky='#7fb9dd',pink='#f29a96',coral='#ee6a4d',rust='#a8432c',rust2='#8f3524',
 wood='#a86f42',wood2='#7d4d2c',teal='#16787a',cream='#f3dfb6',grey='#a9abaa',dark='#4a4d52',steel='#c9ced1',leaf='#4f9b45',leaf2='#77b544',leaf3='#2f7a4a',
 trunk='#8b6646',rock='#9d948b',rock2='#857c75',red='#d8372f',blue='#2c5fb3',lilac='#a48fd0',orange='#f58a2a',glass='#33505e',skin='#6d4329',skin2='#8d5a38',sand='#efd6a0',court='#2f7fb8',brick='#c8603f',lime='#c6d64b',plum='#7a3558',night='#223')
C={k:hexc(v if len(v)==7 else '#222233') for k,v in C.items()}
WARM=hexc('#ffb555')

class Acc:
    def __init__(s): s.v=[];s.f=[];s.c=[];s.g=[];s.s=[];s.sw=[]
class B:
    acc=None; M=Matrix()
def emit(bm,color,glow=0,smooth=False,sway=0,jit=.035):
    if isinstance(color,str): color=C[color]
    k=1+random.uniform(-jit,jit); col=tuple(min(1,x*k) for x in color)
    a=B.acc; o=len(a.v); bm.verts.ensure_lookup_table(); bm.verts.index_update()
    zs=[v.co.z for v in bm.verts]
    for v in bm.verts:
        a.v.append(tuple(B.M@v.co)); a.sw.append(sway(v.co) if callable(sway) else sway)
    for f in bm.faces:
        a.f.append([o+v.index for v in f.verts]); a.c.append(col); a.g.append(glow); a.s.append(smooth)
    bm.free()
def tr(bm,loc,rot): bmesh.ops.transform(bm,matrix=Matrix.Translation(loc)@Euler(rot).to_matrix().to_4x4(),verts=bm.verts)
def bev(bm,w,seg=2):
    if w>0: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=w,segments=seg,profile=.6,affect='EDGES',clamp_overlap=True)
def box(x,y,z,sx,sy,sz,color,b=.03,rot=(0,0,0),glow=0,seg=1,**k):   # z = base
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=(sx,sy,sz),verts=bm.verts)
    bev(bm,min(b,.45*min(sx,sy,sz)),seg); tr(bm,(x,y,z+sz/2),rot); emit(bm,color,glow,**k)
def cyl(x,y,z,r,h,color,r2=None,seg=16,b=0,rot=(0,0,0),glow=0,smooth=True,**k):
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r,radius2=r if r2 is None else r2,depth=h)
    if b: bmesh.ops.bevel(bm,geom=[e for e in bm.edges if len(e.link_faces)==2 and any(len(f.verts)>4 for f in e.link_faces)],offset=b,segments=2,affect='EDGES',profile=.6)
    bmesh.ops.translate(bm,vec=(0,0,h/2),verts=bm.verts); tr(bm,(x,y,z),rot); emit(bm,color,glow,smooth,**k)
def ball(x,y,z,r,color,sc=(1,1,1),sub=2,glow=0,rot=(0,0,0),lump=0,**k):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=r)
    if lump:
        for v in bm.verts: v.co*=1+random.uniform(-lump,lump)
    bmesh.ops.scale(bm,vec=sc,verts=bm.verts); tr(bm,(x,y,z),rot); emit(bm,color,glow,True,**k)
def beam(p,q,r,color,seg=6,**k):
    p,q=Vector(p),Vector(q); d=q-p; e=d.to_track_quat('Z','Y').to_euler()
    cyl(p.x,p.y,p.z,r,d.length,color,seg=seg,rot=tuple(e),**k)
def poly(verts,faces,color,b=0,**k):
    bm=bmesh.new(); vs=[bm.verts.new(v) for v in verts]
    for f in faces: bm.faces.new([vs[i] for i in f])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bev(bm,b,1); emit(bm,color,**k)
def corr(x,y,z,w,d,rise,color,th=.05,n=None,rotz=0):
    """one corrugated sheet: ridge at local y=0,z=rise falling to y=d,z=0"""
    n=n or int(w/.16); vs=[];fs=[]
    for i in range(n*2+1):
        px=-w/2+w*i/(n*2); h=.045 if i%2 else 0
        vs+= [(px,0,rise+h),(px,d,h),(px,0,rise+h-th),(px,d,h-th)]
    for i in range(n*2):
        a=i*4;b=a+4; fs+=[(a,a+1,b+1,b),(a+2,b+2,b+3,a+3),(a+1,a+3,b+3,b+1),(a,b,b+2,a+2)]
    fs+=[(0,2,3,1),(n*8,n*8+1,n*8+3,n*8+2)]
    R=Matrix.Rotation(rotz,3,'Z'); vs=[tuple(R@Vector(v)+Vector((x,y,z))) for v in vs]; poly(vs,fs,color)
def gable(x,y,z,w,d,h,color,wall):
    corr(x,y,z,w,d/2+.0,h,color); corr(x,y,z,w,d/2+.0,h,color,rotz=PI)
    box(x,y,z+h-.02,w+.04,.16,.09,color,.03)
    s=.86; iw=w/2-.2
    for sx in(-1,1): poly([(x+sx*iw,y-d/2*s,z-.02),(x+sx*iw,y+d/2*s,z-.02),(x+sx*iw,y,z+h*s),(x+sx*(iw-.1),y-d/2*s,z-.02),(x+sx*(iw-.1),y+d/2*s,z-.02),(x+sx*(iw-.1),y,z+h*s)],[(0,1,2),(3,5,4),(0,2,5,3),(1,4,5,2),(0,3,4,1)],wall)
FONT=None
def text(s,x,y,z,size,color,glow=0,ex=.02):
    global FONT
    if FONT is None: FONT=bpy.data.fonts.load('/home/claude/uw/dela.ttf')
    cu=bpy.data.curves.new('t','FONT'); cu.body=s; cu.font=FONT; cu.size=size; cu.extrude=ex; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.resolution_u=3
    ob=bpy.data.objects.new('t',cu); me=ob.to_mesh(); bm=bmesh.new(); bm.from_mesh(me); ob.to_mesh_clear()
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4)
    tr(bm,(x,y,z),(PI/2,0,PI)); emit(bm,color,glow,jit=0); bpy.data.objects.remove(ob)
def win(x,y,z,w,h,frame='white',side=0,glow=1,cols=2,shut=None):
    """window on wall facing +y (side=0) or ±x (side=±1); x,y wall position, z centre"""
    M0=B.M; B.M=M0@Matrix.Translation((x,y,0))@Matrix.Rotation({0:0,1:-PI/2,-1:PI/2}[side],4,'Z')
    box(0,.03,z-h/2-.05,w+.12,.09,h+.1,frame,.02); box(0,.06,z-h/2,w,.06,h,'glass',.005,glow=glow)
    for i in range(1,cols): box(-w/2+w*i/cols,.085,z-h/2,.035,.04,h,frame,0)
    box(0,.085,z,w,.04,.03,frame,0); box(0,.1,z-h/2-.09,w+.22,.18,.05,frame,.015)
    if shut:
        for s in(-1,1):
            box(s*(w/2+.17),.05,z-h/2,.2,.05,h,shut,.012)
            for k in range(5): box(s*(w/2+.17),.08,z-h/2+.06+k*(h-.12)/5,.15,.03,.045,shut,0)
    B.M=M0

def mesh_of(a,name):
    me=bpy.data.meshes.new(name); me.from_pydata(a.v,[],a.f); me.polygons.foreach_set('use_smooth',a.s)
    n=len(me.loops); ls=np.zeros(len(me.polygons),int); me.polygons.foreach_get('loop_total',ls)
    col=np.repeat(np.c_[np.array(a.c),np.ones(len(a.c))],ls,axis=0); gl=np.repeat(np.array(a.g,float),ls)
    A=me.color_attributes.new('Col','FLOAT_COLOR','CORNER'); A.data.foreach_set('color',col.ravel().astype('f'))
    G=me.attributes.new('Glow','FLOAT','CORNER'); G.data.foreach_set('value',gl.astype('f'))
    S=me.attributes.new('Sway','FLOAT','POINT'); S.data.foreach_set('value',np.array(a.sw,'f'))
    me.update(); ob=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(ob); return ob
