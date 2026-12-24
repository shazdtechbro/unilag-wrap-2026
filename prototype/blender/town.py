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
    if FONT is None: FONT=bpy.data.fonts.load('/home/claude/bl/dela.ttf')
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
def person(x,y,z,shirt,rot=0,sit=False,skin='skin',arm=0,hat=None):
    M0=B.M; B.M=M0@Matrix.Translation((x,y,z))@Matrix.Rotation(rot,4,'Z')@Matrix.Scale(.92,4)
    if sit:
        for s in(-1,1): beam((s*.065,0,.24),(s*.07,.22,.23),.05,'dark',8); beam((s*.07,.22,.23),(s*.07,.23,.02),.045,'dark',8)
        h=.2
    else:
        for s in(-1,1): beam((s*.06,0,0),(s*.06,0,.3),.05,'dark',8)
        h=.27
    cyl(0,0,h,.125,.32,shirt,.09,seg=12,b=.03)
    for s in(-1,1): beam((s*.11,0,h+.28),(s*(.17),.06+.1*arm,h+.08+.3*arm),.034,skin,8)
    ball(0,0,h+.43,.105,skin); ball(0,-.012,h+.462,.104,'black',(1,1,.85))
    if hat: cyl(0,0,h+.5,.17,.02,hat,seg=14); cyl(0,0,h+.51,.1,.09,hat,.08,seg=14)
    B.M=M0
def palm(x,y,z,h=2.6,lean=.4,ang=0):
    p=Vector((x,y,z)); n=7; pts=[]
    for i in range(n+1):
        t=i/n; pts.append(p+Vector((math.cos(ang)*lean*t*t,math.sin(ang)*lean*t*t,h*t)))
    for i in range(n): beam(pts[i],pts[i+1]+Vector((0,0,.03)),.085-.035*i/n,'trunk' if i%2 else 'wood2',8,sway=0)
    top=pts[-1]
    for k in range(4): ball(top.x+.09*math.cos(k*1.6),top.y+.09*math.sin(k*1.6),top.z-.08,.07,'orange' if k%2 else 'wood2',sub=1)
    m=9
    for k in range(m):
        a=k/m*2*PI+random.uniform(-.2,.2); L=random.uniform(1.05,1.35); up=random.uniform(.25,.5); vs=[];fs=[];S=7
        d=Vector((math.cos(a),math.sin(a),0)); q=Vector((-d.y,d.x,0))
        for i in range(S+1):
            t=i/S; c=top+d*(L*t)+Vector((0,0,up*math.sin(t*2.3)-.72*t*t)); w=.2*math.sin(PI*min(1,t*.92+.08))**.7*(1-.35*t)+.012
            zig=.75 if i%2 else 1.15
            vs+=[tuple(c+q*w*zig+Vector((0,0,-.10*w*4*.5))),tuple(c),tuple(c-q*w*zig+Vector((0,0,-.10*w*4*.5)))]
        for i in range(S): a0=i*3; fs+=[(a0,a0+1,a0+4,a0+3),(a0+1,a0+2,a0+5,a0+4)]
        poly(vs,fs,random.choice(['leaf','leaf2','leaf3']),sway=lambda co,T=top:min(1,(Vector((co.x,co.y,0))-Vector((T.x,T.y,0))).length*.7))
def tree(x,y,z,s=1,col=None):
    cyl(x,y,z,.09*s,.75*s,'trunk',.06*s,seg=8)
    for k in range(4):
        a=k*1.7+x; r=.0 if k==0 else .26*s
        ball(x+r*math.cos(a),y+r*math.sin(a),z+(1.02+.12*(k%2)+(.24 if k==0 else 0))*s,(.44-.05*k)*s,col or random.choice(['leaf','leaf2','leaf3']),(1,1,.8),2,lump=.06,sway=.12)
def bush(x,y,z,s=.3,flower=None):
    for k in range(3): ball(x+random.uniform(-.6,.6)*s,y+random.uniform(-.6,.6)*s,z+s*.35,s*random.uniform(.55,.8),random.choice(['leaf','leaf2','leaf3']),(1,1,.8),1,lump=.08)
    if flower:
        for k in range(6): a=random.uniform(0,6.28); ball(x+s*.7*math.cos(a),y+s*.7*math.sin(a),z+s*random.uniform(.6,.95),.04,flower,sub=1)
LAMPS=[]
def lamp(x,y,z,h=2.0,face=0):
    cyl(x,y,z,.11,.12,'dark',.07,seg=10); beam((x,y,z),(x,y,z+h),.032,'dark',8)
    dx,dy=math.cos(face),math.sin(face); beam((x,y,z+h-.02),(x+dx*.5,y+dy*.5,z+h+.1),.026,'dark',8)
    cyl(x+dx*.5,y+dy*.5,z+h-.02,.15,.13,'dark',.05,seg=14); ball(x+dx*.5,y+dy*.5,z+h-.02,.085,'white',glow=1,sub=2)
    LAMPS.append(tuple(B.M@Vector((x+dx*.5,y+dy*.5,z+h-.18))))
def umbrella(x,y,z,h,r,c1,c2,seg=10):
    beam((x,y,z),(x,y,z+h),.025,'steel',8)
    for i in range(seg):
        a,b=i/seg*2*PI,(i+1)/seg*2*PI; t=(x,y,z+h+.05); m=lambda q,k,dz:(x+r*k*math.cos(q),y+r*k*math.sin(q),z+h-dz)
        poly([t,m(a,.6,.1),m(b,.6,.1),m(a,1,.3),m(b,1,.3),m((a+b)/2,1,.36)],[(0,1,2),(1,3,5,4,2)],c1 if i%2 else c2)
def crate(x,y,z,w,d,fruit,rot=0):
    M0=B.M;B.M=M0@Matrix.Translation((x,y,z))@Matrix.Rotation(rot,4,'Z')
    box(0,0,0,w,d,.05,'wood2',.01)
    for s in(-1,1):
        for k in range(2): box(s*w/2,0,.04+k*.1,.03,d,.075,'wood',.008); box(0,s*d/2,.04+k*.1,w,.03,.075,'wood',.008)
    nx,ny=max(2,int(w/.13)),max(2,int(d/.13))
    for i in range(nx):
        for j in range(ny): ball(-w/2+w*(i+.5)/nx,-d/2+d*(j+.5)/ny,.2+random.uniform(0,.05),.066,fruit,sub=1)
    B.M=M0
def pot(x,y,z,s=.14,c='brick'):
    cyl(x,y,z,s*.7,s*1.3,c,s,seg=12); bush(x,y,z+s*1.2,s*1.3)

# ---------------------------------------------------------------- terrain shape (shared with the website)
RR=12.6
def road_r(t): return RR+.45*math.sin(2*t+.6)+.28*math.sin(3*t+2.1)
def coast(t): return 18.0+.75*math.sin(2*t+1.0)+.5*math.sin(5*t+.4)+.35*math.sin(3*t)
def sm(a,b,x): x=max(0,min(1,(x-a)/(b-a))); return x*x*(3-2*x)
def height(x,y):
    r=math.hypot(x,y); t=math.atan2(y,x); c=coast(t); lx=.6
    hill=2.0*(1-sm(3.0,6.3,r)); z=lx+hill
    if r>c-2.6: z=lx+(-.05-lx)*sm(c-2.6,c,r)
    if r>c: z=-.05-1.6*sm(c,c+3.2,r)
    return z
STOP=[(i*2*PI/N) for i in range(N)]
def frame(i,r=9.0,z=.6): return Matrix.Rotation(STOP[i]-PI/2,4,'Z')@Matrix.Translation((0,r,z))
def polar(t,r,z=None):
    x,y=r*math.cos(t),r*math.sin(t); return x,y,(height(x,y) if z is None else z)

def home():
    box(0,-.3,-.1,4.0,3.2,.2,'grey',.04)
    box(.3,-.4,.1,3.0,2.5,1.75,'mint',.05); box(.3,-.4,1.8,3.2,2.7,.12,'white',.03)
    box(.65,-.6,1.92,2.3,2.1,1.5,'cream',.05); gable(.65,-.6,3.42,2.8,2.7,.85,'rust','cream')
    box(-.1,.9,.1,.62,.08,1.2,'wood2',.02); box(-.1,.95,.16,.5,.05,1.08,'teal',.02); ball(.09,1.0,.72,.03,'yellow',sub=1)
    box(-.1,1.2,1.42,1.0,.7,.06,'rust',.02); 
    for s in(-1,1): beam((-.1+s*.42,1.48,.1),(-.1+s*.42,1.48,1.42),.035,'white',8)
    win(1.05,.86,1.0,.62,.72,shut='teal'); win(1.05,.46,2.7,.62,.72,shut='teal'); win(.2,.46,2.7,.5,.72)
    win(-1.2,-.5,1.05,.6,.7,side=-1); win(1.8,-.5,1.05,.6,.7,side=1); win(1.8,-.7,2.7,.6,.7,side=1); win(-.5,-.7,2.7,.6,.7,side=-1)
    # balcony rail
    for k in range(9): beam((-1.2+k*.165,.85,1.92),(-1.2+k*.165,.85,2.3),.016,'white',6)
    box(-.55,.85,2.29,1.42,.06,.05,'white',.015); pot(-1.0,.55,1.92); pot(-.72,.3,1.92,.11,'teal')
    # tank on tower
    for sx in(-1,1):
        for sy in(-1,1): beam((-2.35+sx*.3,-1.2+sy*.3,0),(-2.35+sx*.26,-1.2+sy*.26,2.3),.035,'steel',6)
    for z in(.7,1.5): beam((-2.63,-1.5,z),(-2.07,-.92,z+.6),.018,'steel',6); beam((-2.63,-.9,z+.6),(-2.07,-.9,z),.018,'steel',6)
    box(-2.35,-1.2,2.3,.85,.85,.07,'steel',.02); cyl(-2.35,-1.2,2.37,.38,.78,'black',seg=24,b=.06)
    for z in(2.52,2.74,2.96): cyl(-2.35,-1.2,z,.395,.05,'black',seg=24)
    cyl(-2.35,-1.2,3.15,.3,.08,'black',.14,seg=24)
    # fence + gate
    for k in range(17):
        x=-2.4+k*.3
        if -.75<x+.1<.55: continue
        box(x,2.0,0,.2,.05,.52,'white',.02)
    for x0,x1 in((-2.5,-.8),(.62,2.5)): box((x0+x1)/2,1.97,.15,x1-x0,.04,.06,'white',.01); box((x0+x1)/2,1.97,.36,x1-x0,.04,.06,'white',.01)
    # laundry
    beam((2.1,1.2,0),(2.1,1.2,1.25),.03,'wood2'); beam((2.5,-1.1,0),(2.5,-1.1,1.25),.03,'wood2'); beam((2.1,1.2,1.22),(2.5,-1.1,1.22),.008,'white')
    for k,c in enumerate(['coral','white','sky','yellow','lilac']):
        t=.12+k*.18; x=2.1+.4*t; y=1.2-2.3*t; box(x,y,.72 if k%2 else .84,.025,.3,.5 if k%2 else .38,c,.008,rot=(0,0,.17),sway=.15)
    bush(-1.7,1.4,0,.34,'coral'); bush(1.6,1.45,0,.28,'yellow'); tree(-2.6,.7,0,1.15); person(-.1,1.75,0,'coral',.2,arm=.6)
    cyl(1.6,-.4,3.55,.02,.55,'steel'); cyl(1.6,-.3,4.1,.02,.06,'white',.2,seg=16,rot=(-1.0,0,0))

def study():
    box(0,-.35,-.1,4.9,3.4,.34,'cream',.04); box(0,1.45,-.1,3.6,.5,.24,'cream',.03); box(0,1.8,-.1,3.8,.4,.14,'cream',.03)
    box(0,-.6,.24,4.3,2.6,2.1,'brick',.05); box(0,-.4,2.3,4.7,3.1,.2,'cream',.04)
    for k in range(6): x=-1.95+k*.78; cyl(x,1.0,.3,.13,1.9,'white',.11,seg=18); box(x,1.0,.22,.36,.36,.1,'white',.03); box(x,1.0,2.18,.36,.36,.12,'white',.03)
    box(0,.72,.24,.95,.08,1.55,'wood2',.02)
    for s in(-1,1): box(s*.22,.77,.3,.4,.05,1.4,'teal',.02); box(s*.22,.8,.95,.26,.03,.6,'glass',.005,glow=1)
    for x in(-1.55,-.95,.95,1.55): win(x,.7,1.25,.42,1.2,'cream')
    for y in(-1.2,-.2): win(2.15,y,1.25,.6,1.1,'cream',side=1); win(-2.15,y,1.25,.6,1.1,'cream',side=-1)
    box(0,1.08,2.5,2.5,.12,.5,'teal',.03); text('LIBRARY',0,1.16,2.75,.32,'white',ex=.03)
    # giant open book on the roof
    box(0,-.4,2.5,2.9,1.5,.12,'teal',.04)
    for s in(-1,1):
        vs=[];fs=[];S=8
        for i in range(S+1):
            t=i/S; x=s*(.02+1.3*t); z=2.62+.34*math.sin(PI*min(1,t*1.15+.02))**.8*(1-.45*t)+.03
            for y in(-1.05,.25): vs+=[(x,y,z),(x,y,2.62)]
        for i in range(S): a=i*4;b=a+4; fs+=[(a,b,b+2,a+2),(a,a+1,b+1,b),(a+2,b+2,b+3,a+3)]
        fs.append((S*4,S*4+1,S*4+3,S*4+2)); poly(vs,fs,'white')
        for l in range(6): 
            y=.05-l*.17; box(s*.62,y,2.945-.0*l,.8,.035,.012,'grey',0,rot=(0,s*.19,0))
    # stacks
    z=.24
    for c,w,d,r in(('coral',.7,.5,.1),('sky',.62,.46,-.15),('yellow',.66,.48,.25),('plum',.5,.4,-.05)): box(2.75,1.2,z-.24,w,d,.15,c,.025,rot=(0,0,r)); box(2.75,1.2,z-.215,w-.03,d+.02,.1,'white',.01,rot=(0,0,r)); z+=.155
    person(2.75,1.2,z-.24,'mint',.3,sit=True); bush(-2.75,1.1,0,.36,'white'); tree(-2.75,-.9,0,1.3,'leaf3'); tree(2.9,-.9,0,1.2)
    box(-1.5,2.35,.0,1.1,.3,.06,'wood',.02); [box(-1.5+s*.42,2.35,-.05,.08,.26,.08,'dark',.01) for s in(-1,1)]; person(-1.35,2.3,-.17,'yellow',0,sit=True,skin='skin2')

def calls():
    # telecom mast
    X,Y=1.55,-1.0; H=7.2
    P=lambda k,z:(X+.62*(1-z/H*.82)*math.cos(k*2*PI/3+.5),Y+.62*(1-z/H*.82)*math.sin(k*2*PI/3+.5),z)
    lv=[H*i/12 for i in range(13)]
    for i in range(12):
        c='red' if (i//2)%2==0 else 'white'
        for k in range(3): beam(P(k,lv[i]),P(k,lv[i+1]),.04,c); beam(P(k,lv[i]),P(k+1,lv[i+1]),.018,c); beam(P(k,lv[i+1]),P(k+1,lv[i+1]),.02,c)
    box(X,Y,-.05,1.7,1.7,.12,'grey',.03); beam((X,Y,H),(X,Y,H+.8),.025,'white'); ball(X,Y,H+.84,.07,'red',glow=.8)
    for z,a in((6.5,1.2),(5.9,2.4),(5.4,.4)): cyl(X+.25*math.cos(a),Y+.25*math.sin(a),z,.1,.22,'white',.3,seg=20,rot=(PI/2,0,a-PI/2+PI))
    for a in(0,2.1,4.2): box(X+.3*math.cos(a),Y+.3*math.sin(a),6.55,.12,.05,.62,'white',.02,rot=(0,0,a+PI/2))
    # phone shop, a painted container
    box(-1.0,-.4,0,2.7,1.7,1.62,'yellow',.05); 
    for k in range(16): box(-2.28+k*.17,-1.26,.1,.07,.04,1.42,'yellow',.01)
    for k in range(9): box(.36,-1.15+k*.17,.1,.04,.07,1.42,'yellow',.01); box(-2.36,-1.15+k*.17,.1,.04,.07,1.42,'yellow',.01)
    box(-1.35,.46,.62,1.5,.06,.78,'black',.01); box(-1.35,.44,.66,1.42,.06,.7,'cream',0,glow=.9); box(-1.35,.62,.56,1.6,.36,.07,'wood',.02)
    for k,c in enumerate(['coral','sky','lime','lilac','white']): box(-1.9+k*.27,.49,.95,.17,.03,.26,c,.01)
    box(-.05,.45,.05,.62,.07,1.3,'teal',.02); poly([(-2.25,.45,1.5),(-.45,.45,1.5),(-.45,1.15,1.26),(-2.25,1.15,1.26),(-2.25,.45,1.46),(-.45,.45,1.46),(-.45,1.15,1.22),(-2.25,1.15,1.22)],[(0,1,2,3),(4,7,6,5),(3,2,6,7),(0,3,7,4),(1,5,6,2)],'black')
    box(-1.0,.42,1.68,2.3,.1,.5,'black',.03); text('CALLS',-1.0,.49,1.93,.36,'yellow',glow=.5)
    umbrella(.95,1.5,0,1.5,.85,'yellow','black'); box(.95,1.5,.0,.5,.4,.5,'wood',.03); person(1.4,1.5,0,'sky',1.4); person(-1.35,1.55,0,'pink',PI,arm=.9,skin='skin2')
    # phone booth
    box(2.45,1.2,0,.7,.7,.1,'red',.02); box(2.45,1.2,1.6,.74,.74,.2,'red',.05); box(2.45,.92,.1,.6,.05,1.5,'red',.01)
    for sx in(-1,1):
        for sy in(-1,1): box(2.45+sx*.3,1.2+sy*.3,.1,.07,.07,1.5,'red',.01)
    box(2.45,1.0,.8,.26,.1,.4,'black',.02); box(2.45,1.2,1.56,.4,.4,.05,'white',0,glow=1); bush(-2.55,.9,0,.3,'coral'); tree(-2.6,-1.2,0,1.2)

def eat():
    box(0,-.4,-.1,4.6,3.0,.18,'cream',.03); box(0,-1.5,.08,4.2,.12,2.0,'coral',.03)
    for s in(-1,1): box(s*2.05,-.9,.08,.12,1.3,2.0,'coral',.03); box(s*2.05,.75,.08,.14,.14,1.75,'wood',.02)
    corr(0,-1.75,1.9,4.9,2.9,.72,'teal',th=.06); box(0,1.02,1.72,4.5,.1,.14,'wood',.02)
    box(0,1.2,2.1,2.5,.1,.62,'wood2',.03); text('EAT',0,1.27,2.41,.46,'yellow',glow=.6)
    for s in(-1,1): beam((s*.9,1.15,1.8),(s*.9,1.15,2.15),.03,'dark')
    box(-.85,-.3,.08,2.0,.55,.72,'wood',.03); box(-.85,-.3,.8,2.15,.66,.07,'cream',.02)
    for k,c in enumerate(['steel','steel','red']): cyl(-1.5+k*.6,-.3,.87,.2,.24,c,seg=20,b=.03); cyl(-1.5+k*.6,-.3,1.11,.21,.03,c,.15,seg=20); ball(-1.5+k*.6,-.3,1.17,.03,'black',sub=1)
    person(-.9,-.85,.08,'white',0,arm=.5,hat='white')
    for k in range(4): box(-1.6+k*.55,-1.42,1.2,.42,.05,.02,'wood',0); cyl(-1.6+k*.55,-1.38,1.22,.07,.2,['yellow','sky','lime','orange'][k],seg=12)
    win(1.2,-1.45,1.2,.9,.6,'white')
    for x,y in((1.2,-.1),(1.35,1.75),(-1.35,1.75)):
        cyl(x,y,.0 if y>1 else .08,.05,.5,'dark',seg=10); cyl(x,y,.5 if y>1 else .56,.42,.05,'white',seg=24,b=.015)
        z=.56 if y>1 else .62; cyl(x-.12,y+.1,z,.12,.02,'sky',seg=16); ball(x-.12,y+.1,z+.02,.09,'orange',(1,1,.6),1); cyl(x+.16,y-.05,z,.04,.12,'glass',seg=10)
        for a in(.6,3.3): cyl(x+.62*math.cos(a),y+.62*math.sin(a),-.0 if y>1 else .08,.13,.3,'yellow' if a<1 else 'coral',.11,seg=14)
    person(1.35+.62*math.cos(3.3),1.75+.62*math.sin(3.3),.07,'lime',-1.4,sit=True); person(-1.35+.62*math.cos(.6),1.75+.62*math.sin(.6),.07,'lilac',1.9,sit=True,skin='skin2')
    # string lights
    for a,b in(((-2.1,1.1,1.75),(-2.1,2.55,1.6)),((2.1,1.1,1.75),(2.1,2.55,1.6)),((-2.1,2.55,1.6),(2.1,2.55,1.6))):
        a,b=Vector(a),Vector(b); n=max(5,int((b-a).length/.38)); pr=a
        for k in range(1,n+1):
            t=k/n; q=a.lerp(b,t)-Vector((0,0,.22*math.sin(PI*t))); beam(pr,q,.007,'black',4); pr=q
            if k<n: ball(q.x,q.y,q.z-.05,.045,'cream',glow=1,sub=1)
    for s in(-1,1): beam((s*2.1,2.55,0),(s*2.1,2.55,1.62),.03,'wood2')
    cyl(1.6,-1.0,2.2,.13,.9,'steel',seg=14); cyl(1.6,-1.0,3.1,.19,.1,'steel',.05,seg=14); LAMPS.append(tuple(B.M@Vector((0,.2,1.55)))); LAMPS.append(tuple(B.M@Vector((0,2.0,1.35))))
    tree(-2.7,-.3,0,1.2); bush(2.7,.6,0,.33,'orange')

def market():
    cols=[('coral','white'),('yellow','white'),('teal','cream'),('lilac','white'),('orange','cream')]
    for k,(x,y) in enumerate(((-1.9,.35),(-.35,.0),(1.35,.3),(-1.2,-1.4),(.9,-1.5))):
        a,b=cols[k]; w,d=1.35,1.0
        for sx in(-1,1):
            for sy in(-1,1): beam((x+sx*w/2,y+sy*d/2,0),(x+sx*w/2,y+sy*d/2,1.45 if sy>0 else 1.75),.03,'wood2')
        n=7
        for i in range(n):
            x0=x-w/2-.08+(w+.16)*i/n; x1=x0+(w+.16)/n; c=a if i%2==0 else b
            poly([(x0,y-d/2-.1,1.82),(x1,y-d/2-.1,1.82),(x1,y+d/2+.2,1.42),(x0,y+d/2+.2,1.42),(x1,y+d/2+.2,1.26),(x0,y+d/2+.2,1.26),((x0+x1)/2,y+d/2+.2,1.2)],[(0,1,2,3),(3,2,4,6,5)],c)
        box(x,y+.1,0,w-.1,.62,.5,'wood',.02); fr=[['orange','lime','red'],['leaf2','orange','yellow'],['red','coral','leaf'],['yellow','orange','lime'],['plum','red','orange']][k]
        for j in range(3): crate(x-.42+j*.42,y+.18,.52,.38,.46,fr[j],0)
    person(-1.9,-.25,0,'sky',0); person(-.35,-.6,0,'white',0,hat='orange',skin='skin2'); person(1.35,-.3,0,'coral',.1,arm=.7)
    person(-1.0,1.5,0,'yellow',PI+.3); person(.45,1.4,0,'plum',2.6,skin='skin2'); person(2.0,1.65,0,'mint',PI-.4)
    for x,y,c in((2.45,.9,'cream'),(2.55,.5,'cream'),(-2.75,1.0,'sand')): cyl(x,y,0,.2,.3,c,.17,seg=14,b=.05); ball(x,y,.3,.16,'brick' if c=='sand' else 'white',(1,1,.5),1)
    # watermelons, pineapples
    for k in range(6): ball(2.45+.2*(k%3)-.1,1.45+.2*(k//3),.12+(.0),.13,'leaf3',sub=2)
    # sign arch
    for s in(-1,1): beam((s*1.6,2.25,0),(s*1.6,2.25,2.35),.05,'wood2',10)
    box(0,2.25,1.95,3.6,.1,.62,'coral',.03); text('MARKET',0,2.32,2.26,.42,'white',ex=.03)
    # bunting
    for k in range(9):
        x=-1.6+k*.4; z=1.9-.12*math.sin(PI*(k+.5)/9); poly([(x,2.3,z),(x+.24,2.3,z),(x+.12,2.3,z-.22)],[(0,1,2)],['yellow','teal','white'][k%3],sway=.1)
    tree(-2.8,-1.0,0,1.2); tree(2.7,-.9,0,1.3); LAMPS.append(tuple(B.M@Vector((-.3,.9,1.3)))); LAMPS.append(tuple(B.M@Vector((1.3,1.0,1.3))))

def court():
    box(0,-.2,-.1,5.0,4.2,.14,'coral',.03); box(0,-.35,.03,4.2,3.3,.02,'court',0)
    L=lambda x,y,w,d:box(x,y,.045,w,d,.012,'white',0)
    L(0,1.3,4.2,.06);L(0,-2.0,4.2,.06);L(-2.1,-.35,.06,3.3);L(2.1,-.35,.06,3.3); L(-.6,-1.35,.05,1.3);L(.6,-1.35,.05,1.3);L(0,-.7,1.25,.05)
    for k in range(18):
        a=k/18*PI; a2=(k+1)/18*PI; m=(a+a2)/2; r=1.65; box(r*math.cos(m),-1.75+r*math.sin(m),.045,.06,r*PI/18+.02,.012,'white',0,rot=(0,0,m))
        r=.6; box(r*math.cos(m),-.7+r*math.sin(m),.045,.045,r*PI/18+.01,.012,'white',0,rot=(0,0,m))
    beam((0,-2.35,0),(0,-2.35,2.1),.07,'dark',12); beam((0,-2.35,2.05),(0,-1.95,2.35),.05,'dark',10)
    box(0,-1.9,1.95,1.25,.06,.85,'white',.02); box(0,-1.86,2.12,.5,.02,.04,'red',0);box(0,-1.86,2.45,.5,.02,.04,'red',0);box(-.24,-1.86,2.12,.04,.02,.36,'red',0);box(.24,-1.86,2.12,.04,.02,.36,'red',0)
    n=16
    for k in range(n):
        a,b=k/n*2*PI,(k+1)/n*2*PI; R=.24; beam((R*math.cos(a),-1.55+R*math.sin(a),2.1),(R*math.cos(b),-1.55+R*math.sin(b),2.1),.02,'orange')
        if k%2==0: beam((R*math.cos(a),-1.55+R*math.sin(a),2.1),(.14*math.cos(a+.6),-1.55+.14*math.sin(a+.6),1.75),.007,'white',4); beam((R*math.cos(a),-1.55+R*math.sin(a),2.1),(.14*math.cos(a-.6),-1.55+.14*math.sin(a-.6),1.75),.007,'white',4)
    # chain fence
    for k in range(9): beam((-2.5+k*.625,-2.45,0),(-2.5+k*.625,-2.45,1.5),.03,'teal')
    for z in(.1,.8,1.48): beam((-2.5,-2.45,z),(2.5,-2.45,z),.02,'teal')
    for k in range(28): beam((-2.5+k*.18,-2.45,.1),(-2.5+k*.18+.12,-2.45,1.48),.005,'steel',4); beam((-2.38+k*.18,-2.45,.1),(-2.5+k*.18,-2.45,1.48),.005,'steel',4)
    # bleachers
    for k in range(3): box(-2.75-k*.32,-.3,0,.3,2.3,.24+.24*k,'steel',.02); box(-2.75-k*.32,-.3,.24+.24*k,.32,2.36,.05,'yellow',.015)
    person(-2.75,-.9,.08,'sky',-PI/2,sit=True); person(-3.05,.2,.32,'lime',-PI/2,sit=True,skin='skin2')
    for s in(-1,1):
        beam((s*2.55,1.7,0),(s*2.55,1.7,3.6),.05,'steel',10); box(s*2.55,1.64,3.55,.7,.1,.3,'dark',.03,rot=(.5,0,0)); 
        for k in range(3): ball(s*2.55-.21+k*.21,1.56,3.66,.075,'white',glow=1,sub=1)
        LAMPS.append(tuple(B.M@Vector((s*2.4,1.3,3.4))))
    person(-.6,.1,.05,'yellow',PI-.3,arm=1.3); person(.7,-.5,.05,'coral',PI/2+.6,arm=1,skin='skin2'); person(.0,.75,.05,'white',PI); ball(-.55,-.12,1.02,.12,'orange')
    text('PLAY',0,1.62,.19,.3,'white',ex=.05); tree(3.0,-1.3,0,1.2)

def fun():
    # beach bar (inside), thatched
    cyl(0,-.3,-.05,2.0,.14,'wood',seg=32)
    for k in range(8): a=k/8*2*PI; beam((1.55*math.cos(a),-.3+1.55*math.sin(a),0),(1.55*math.cos(a),-.3+1.55*math.sin(a),1.75),.055,'wood2',8)
    for r,z,h in((2.25,1.55,.75),(1.7,2.05,.75),(1.1,2.55,.8)): cyl(0,-.3,z,r,h,'sand',r*.35,seg=28,smooth=False,jit=.1)
    for k in range(40): a=k/40*2*PI; box(2.18*math.cos(a),-.3+2.18*math.sin(a),1.38,.3,.05,.26,'sand',0,rot=(0,.3,a),jit=.2)
    ball(0,-.3,3.4,.12,'wood2'); cyl(0,-.3,.09,1.0,.75,'teal',seg=28); cyl(0,-.3,.84,1.15,.07,'wood',seg=28,b=.02)
    for k,c in enumerate(['yellow','coral','lime','sky','orange','plum']): a=.4+k*.45; cyl(.9*math.cos(a),-.3+.9*math.sin(a),.91,.04,.16,c,seg=10)
    for k in range(5): a=.25+k*.66; cyl(1.55*math.cos(a)*1.0,-.3+1.5*math.sin(a),.05,.13,.42,'coral',.12,seg=14)
    person(0,-.65,.35,'pink',0,arm=.6); person(1.5*math.cos(.91),-.3+1.5*math.sin(.91),.24,'yellow',2.4,sit=True,skin='skin2'); LAMPS.append(tuple(B.M@Vector((0,-.1,1.5))))
    for k in range(12): a=k/12*2*PI; ball(2.1*math.cos(a),-.3+2.1*math.sin(a),1.3,.05,'cream',glow=1,sub=1)
    # outside: sand things at world radius 15.6+
    Y=6.6
    for x,c in((-1.7,('coral','white')),(1.4,('sky','white'))):
        umbrella(x,Y+.3,-.35,1.7,.95,*c)
        for s in(-1,1):
            M0=B.M;B.M=M0@Matrix.Translation((x+s*.5,Y,-.33))@Matrix.Rotation(s*.12,4,'Z')
            box(0,.15,.18,.42,.9,.05,'wood',.015); box(0,-.42,.2,.42,.5,.05,'wood',.015,rot=(-.65,0,0)); box(0,.15,.23,.36,.86,.05,c[0],.02); box(0,-.41,.26,.36,.46,.05,c[0],.02,rot=(-.65,0,0))
            for a in(-.18,.18):
                for b in(-.2,.5): box(a,b,0,.05,.05,.2,'wood2',0)
            B.M=M0
    person(-1.2,Y+.05,-.2,'lilac',0,sit=True); ball(.0,Y+.9,-.35,.2,'coral'); ball(.0,Y+.9,-.345,.2,'white',(1.01,.35,1.01))
    text('CHILL',0,1.95,1.75,.36,'coral',ex=.05); beam((-.8,1.93,1.9),(.8,1.93,1.9),.02,'wood2')
    palm(-2.7,-.9,0,2.9,.5,2.6); palm(2.7,-.6,0,3.2,.6,.4); palm(-2.9,6.0,-.2,2.7,.8,2.9); palm(3.0,6.1,-.25,3.0,.7,.3)

def tower():
    z=2.6
    for k in range(11): a=k*.57; ball(2.2*math.cos(a),2.2*math.sin(a),z-.15,.42+.12*(k%3),'rock' if k%2 else 'rock2',(1,1,.8),1,lump=.14)
    for k in range(3): cyl(0,0,z-.1+k*.14,1.75-.22*k,.16,'cream',seg=8,smooth=False,rot=(0,0,PI/8))
    z+=.4; box(0,0,z,1.7,1.7,2.9,'white',.06); 
    for sx in(-1,1):
        for sy in(-1,1): box(sx*.82,sy*.82,z,.3,.3,2.95,'coral',.04)
    box(0,0,z+2.9,2.1,2.1,.18,'coral',.05); box(0,0,z+3.08,1.75,1.75,1.7,'white',.06); box(0,0,z+4.76,2.15,2.15,.16,'coral',.05)
    for k in range(4):
        M0=B.M;B.M=M0@Matrix.Rotation(k*PI/2,4,'Z')
        cyl(0,.93,z+3.93,.78,.1,'coral',seg=40,rot=(-PI/2,0,0)); cyl(0,.97,z+3.93,.7,.08,'cream',seg=40,rot=(-PI/2,0,0),glow=.55)
        for h in range(12): a=h*PI/6; q=.58; box(q*math.sin(a),1.055,z+3.93+q*math.cos(a)-(.05 if h%3 else .075),.035 if h%3 else .05,.02,.1 if h%3 else .15,'black',0,rot=(0,a,0))
        win(0,.85,z+1.9,.5,.85,'coral'); 
        B.M=M0
    box(0,.87,z,.6,.06,1.05,'teal',.02)
    for sx in(-1,1):
        for sy in(-1,1): cyl(sx*.75,sy*.75,z+4.92,.1,.85,'white',seg=12)
    cyl(0,0,z+5.75,1.5,.12,'coral',seg=4,smooth=False,rot=(0,0,PI/4)); cyl(0,0,z+5.87,1.42,1.35,'teal',.06,seg=4,smooth=False,rot=(0,0,PI/4))
    ball(0,0,z+7.27,.12,'yellow'); beam((0,0,z+7.2),(0,0,z+7.9),.025,'yellow'); cyl(0,0,z+5.05,.34,.42,'yellow',.2,seg=20); ball(0,0,z+5.1,.09,'dark')
    return z+3.93

def surroundings():
    B.M=Matrix()
    for i in range(N):
        m=STOP[i]+PI/N
        for r,da,s in((9.6,0,1.35),(7.6,.12,1.5),(8.4,-.16,1.15)):
            x,y,z=polar(m+da,r); tree(x,y,z,s)
        x,y,z=polar(m-.05,10.9); bush(x,y,z,.34,random.choice(['coral','yellow','white','lilac']))
        if i not in(): 
            x,y,z=polar(m+.05,road_r(m)+2.35); palm(x,y,z,2.5+random.random()*.8,.5,m+random.uniform(-.6,.6))
        for d in(-.2,.2):
            t=m+d; x,y,z=polar(t,road_r(t)+1.42); lamp(x,y,z,2.0,t+PI)
        t=STOP[i]+.27; x,y,z=polar(t,road_r(t)+1.4)
        # bus stop sign
        beam((x,y,z),(x,y,z+1.15),.025,'dark',8); cyl(x,y,z+1.15,.2,.04,'yellow',seg=20,rot=(PI/2,0,t-PI/2),b=.0)
    for k in range(30):
        t=random.uniform(0,2*PI); r=coast(t)+random.uniform(-.1,.7); x,y=r*math.cos(t),r*math.sin(t); s=random.uniform(.18,.5)
        if any(abs((t-STOP[6]+PI)%(2*PI)-PI)<.3 for _ in(0,)): continue
        ball(x,y,-.08,s,random.choice(['rock','rock2']),(1,1,.7),1,lump=.14)
    for k in range(26):
        t=random.uniform(0,2*PI); r=random.uniform(3.6,6.0); x,y,z=polar(t,r); (bush(x,y,z,.3,random.choice([None,'yellow','white','coral'])) if k%3 else tree(x,y,z-.05,random.uniform(.8,1.2)))
    # jetty between stops 6 and 0
    t=STOP[6]+PI/N+.02; B.M=Matrix.Rotation(t-PI/2,4,'Z')
    for k in range(17): box(0,15.7+k*.34,.36,1.15,.29,.07,'wood',.015,jit=.12)
    for k in range(5):
        for s in(-1,1): beam((s*.55,16+k*1.3,-1.4),(s*.55,16+k*1.3,.78),.06,'wood2',8)
    lamp(.45,21.0,.42,1.5,PI); person(-.2,20.7,.42,'orange',0,arm=1.1,hat='sand'); beam((-.1,20.8,1.0),(-.1,22.0,1.9),.012,'wood2',4); B.M=Matrix()

def bus():
    """faces +x, origin on the road"""
    y='yellow'
    box(0,0,.2,2.3,1.02,.62,y,.09,seg=3,jit=0); box(-.08,0,.76,2.06,.94,.56,y,.12,seg=3,jit=0); box(-.12,0,1.3,1.8,.8,.05,'white',.02,jit=0)
    for z in(.5,.62): box(0,0,z,2.32,1.045,.05,'black',.01,jit=0)
    for s in(-1,1):
        for k,(x,w) in enumerate(((-.78,.42),(-.28,.44),(.22,.44))): box(x,s*.465,.86,w,.03,.33,'glass',.02,glow=.7,jit=0)
        box(.66,s*.462,.86,.3,.03,.31,'glass',.02,glow=.5,jit=0); box(.05,s*.515,.28,.02,.012,.95,'black',0,jit=0)
        for x in(-.7,.72): cyl(x,s*.4,.2,.2,.17*1,'black',seg=22,rot=(-s*PI/2,0,0),b=.03,jit=0); cyl(x,s*.53,.2,.1,.05,'steel',seg=16,rot=(-s*PI/2,0,0),jit=0)
        ball(1.13,s*.36,.42,.085,'white',(.5,1,1),glow=1,jit=0); box(-1.14,s*.38,.36,.03,.14,.14,'red',.01,glow=.8,jit=0); box(.92,s*.6,.95,.05,.12,.16,'black',.02,jit=0)
    box(.955,0,.87,.03,.78,.33,'glass',.02,rot=(0,-.1,0),glow=.3,jit=0); box(-1.12,0,.88,.03,.7,.3,'glass',.02,glow=.5,jit=0)
    box(1.14,0,.2,.08,1.0,.1,'black',.03,jit=0); box(-1.14,0,.2,.08,1.0,.1,'black',.03,jit=0); box(1.145,0,.36,.02,.4,.1,'black',.01,jit=0)
    beam((-.9,-.3,1.38),(.6,-.3,1.38),.018,'steel'); beam((-.9,.3,1.38),(.6,.3,1.38),.018,'steel')
    box(-.45,.02,1.37,.5,.5,.2,'coral',.03,jit=0); box(.05,-.05,1.37,.36,.42,.16,'sky',.03,jit=0); cyl(.35,.12,1.37,.13,.24,'sand',seg=12,jit=0)
def canoe():
    vs=[];fs=[];S=12
    for i in range(S+1):
        t=i/S*2-1; w=.34*(1-t*t)**.7+.01; z=.12+.26*t*t; x=t*1.35
        vs+=[(x,-w,z+.2),(x,-w*.6,z-.08),(x,w*.6,z-.08),(x,w,z+.2),(x,w*.86,z+.2),(x,w*.5,z),(x,-w*.5,z),(x,-w*.86,z+.2)]
    for i in range(S):
        a=i*8;b=a+8
        for k in range(8): fs.append((a+k,a+(k+1)%8,b+(k+1)%8,b+k))
    poly(vs,fs,'coral'); box(-.4,0,.24,.18,.56,.04,'wood',.01); box(.4,0,.24,.18,.56,.04,'wood',.01); beam((-.2,-.5,.4),(.7,.3,.3),.02,'wood2'); box(.78,.36,.26,.3,.02,.14,'yellow',.01,rot=(0,0,.7))
def cloud():
    for x,y,z,r in((0,0,0,1),(1,.1,-.1,.8),(-1,.05,-.12,.75),(.45,-.3,.45,.7),(-.45,.2,.4,.62),(1.7,0,-.25,.5),(-1.65,0,-.28,.45)): ball(x,y,z,r,(1,1,1),(1,.9,.72),3,jit=0)

def build(fn,M=Matrix()):
    B.acc=Acc(); B.M=M; r=fn() if callable(fn) else None; return B.acc,r
def mesh_of(a,name):
    me=bpy.data.meshes.new(name); me.from_pydata(a.v,[],a.f); me.polygons.foreach_set('use_smooth',a.s)
    n=len(me.loops); ls=np.zeros(len(me.polygons),int); me.polygons.foreach_get('loop_total',ls)
    col=np.repeat(np.c_[np.array(a.c),np.ones(len(a.c))],ls,axis=0); gl=np.repeat(np.array(a.g,float),ls)
    A=me.color_attributes.new('Col','FLOAT_COLOR','CORNER'); A.data.foreach_set('color',col.ravel().astype('f'))
    G=me.attributes.new('Glow','FLOAT','CORNER'); G.data.foreach_set('value',gl.astype('f'))
    S=me.attributes.new('Sway','FLOAT','POINT'); S.data.foreach_set('value',np.array(a.sw,'f'))
    me.update(); ob=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(ob); return ob
