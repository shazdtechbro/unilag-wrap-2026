# Realistic pass over the campus: scanned trees, palms, cars, PBR materials, photographed sky
import bpy,sys,math,random,json,numpy as np
from mathutils import Vector,Matrix
sys.path.insert(0,globals().get('UWD','/home/claude/uw')); from geo import *
A=sys.argv; random.seed(4); PI=math.pi; D=globals().get('UWD','/home/claude/uw/')
bpy.ops.wm.open_mainfile(filepath=D+'campus.blend'); sc=bpy.context.scene
hx=lambda h:tuple((int(h[i:i+2],16)/255)**2.2 for i in(1,3,5))
for n in('Trees','Sun'):
    o=bpy.data.objects.get(n); o and bpy.data.objects.remove(o,do_unlink=True)
def haze(M):  # soft tropical distance haze, same on every surface
    N,L=M.node_tree.nodes,M.node_tree.links; out=[n for n in N if n.type=='OUTPUT_MATERIAL' and n.is_active_output][0]; src=out.inputs[0].links[0].from_socket
    c=N.new('ShaderNodeCameraData'); m=N.new('ShaderNodeMapRange'); m.inputs[1].default_value=25; m.inputs[2].default_value=330; m.inputs[4].default_value=.62; m.interpolation_type='SMOOTHSTEP'; L.new(c.outputs['View Distance'],m.inputs[0]); e=N.new('ShaderNodeEmission'); e.inputs[0].default_value=(.56,.70,.86,1); e.inputs[1].default_value=.95; x=N.new('ShaderNodeMixShader'); L.new(m.outputs[0],x.inputs[0]); L.new(src,x.inputs[1]); L.new(e.outputs[0],x.inputs[2]); L.new(x.outputs[0],out.inputs[0])
def new(name): M=bpy.data.materials.new(name); M.use_nodes=True; return M,M.node_tree.nodes,M.node_tree.links,M.node_tree.nodes['Principled BSDF']
def tex(N,f,scale,L,co,cs='sRGB',proj='BOX'):
    t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(D+'kit_assets/tex/'+f,check_existing=True); t.image.colorspace_settings.name=cs; t.projection=proj; t.projection_blend=.2; m=N.new('ShaderNodeMapping'); m.inputs['Scale'].default_value=(scale,)*3; L.new(co,m.inputs[0]); L.new(m.outputs[0],t.inputs[0]); return t
def mixc(N,L,mode,f,a,b):
    m=N.new('ShaderNodeMix'); m.data_type='RGBA'; m.blend_type=mode; m.inputs[0].default_value=f if not hasattr(f,'links') else 1
    if hasattr(f,'links'): L.new(f,m.inputs[0])
    L.new(a,m.inputs[6]); L.new(b,m.inputs[7]) if hasattr(b,'links') else setattr(m.inputs[7],'default_value',(*b,1)); return m.outputs[2]
def ramp(N,L,src,a,b,ca=(0,0,0,1),cb=(1,1,1,1)):
    r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=a; e[1].position=b; e[0].color=ca; e[1].color=cb; L.new(src,r.inputs[0]); return r.outputs[0]
# --- buildings: painted plaster with rain streaks, glass that reflects
M,N,L,P=new('Real'); g=N.new('ShaderNodeNewGeometry'); vc=N.new('ShaderNodeVertexColor'); vc.layer_name='Col'; gl=N.new('ShaderNodeAttribute'); gl.attribute_name='Glow'
pl=tex(N,'painted_plaster_wall_diff.jpg',1.6,L,g.outputs['Position']); bw=N.new('ShaderNodeRGBToBW'); L.new(pl.outputs[0],bw.inputs[0]); v=ramp(N,L,bw.outputs[0],.15,.75,(.72,.72,.72,1),(1.08,1.08,1.08,1)); c=mixc(N,L,'MULTIPLY',.75,vc.outputs[0],v)
sx=N.new('ShaderNodeMapping'); sx.inputs['Scale'].default_value=(9,9,.7); L.new(g.outputs['Position'],sx.inputs[0]); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1; n.inputs['Detail'].default_value=6; L.new(sx.outputs[0],n.inputs[0]); st=ramp(N,L,n.outputs[0],.46,.72,(1,1,1,1),(.50,.46,.40,1)); c=mixc(N,L,'MULTIPLY',.62,c,st)
n2=N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=.9; n2.inputs['Detail'].default_value=8; L.new(g.outputs['Position'],n2.inputs[0]); c=mixc(N,L,'MULTIPLY',.5,c,ramp(N,L,n2.outputs[0],.35,.7,(1.05,1.05,1.05,1),(.70,.67,.62,1)))
gm=N.new('ShaderNodeMath'); gm.operation='GREATER_THAN'; gm.inputs[1].default_value=.05; L.new(gl.outputs['Fac'],gm.inputs[0]); w=N.new('ShaderNodeTexWhiteNoise'); sn=N.new('ShaderNodeVectorMath'); sn.operation='SNAP'; sn.inputs[1].default_value=(.42,.42,.36); L.new(g.outputs['Position'],sn.inputs[0]); L.new(sn.outputs[0],w.inputs[0]); wc=ramp(N,L,w.outputs[0],.55,1,(.012,.016,.020,1),(.10,.12,.13,1)); c=mixc(N,L,'MIX',gm.outputs[0],c,wc); sat=N.new('ShaderNodeHueSaturation'); sat.inputs['Saturation'].default_value=1.22; sat.inputs['Value'].default_value=.86; L.new(c,sat.inputs['Color']); L.new(sat.outputs[0],P.inputs['Base Color'])
rr=N.new('ShaderNodeMapRange'); rr.inputs[3].default_value=.72; rr.inputs[4].default_value=.10; L.new(gm.outputs[0],rr.inputs[0]); L.new(rr.outputs[0],P.inputs['Roughness']); bu=N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.18; bu.inputs['Distance'].default_value=.02; L.new(bw.outputs[0],bu.inputs['Height']); L.new(bu.outputs[0],P.inputs['Normal']); real=M; haze(M)
for n_ in('Campus','Bridge'): o=bpy.data.objects[n_]; o.data.materials.clear(); o.data.materials.append(real)
# --- ground
M,N,L,P=new('RealGround'); g=N.new('ShaderNodeNewGeometry'); gt=N.new('ShaderNodeTexImage'); gt.image=bpy.data.images.load(D+'ground.png',check_existing=True); gt.interpolation='Cubic'
a=tex(N,'aerial_grass_rock_diff.jpg',.55,L,g.outputs['Position'],proj='FLAT'); b=tex(N,'asphalt_02_diff.jpg',.9,L,g.outputs['Position'],proj='FLAT'); bw=N.new('ShaderNodeRGBToBW'); L.new(a.outputs[0],bw.inputs[0]); b2=N.new('ShaderNodeRGBToBW'); L.new(b.outputs[0],b2.inputs[0])
sp=N.new('ShaderNodeSeparateColor'); L.new(gt.outputs[0],sp.inputs[0]); s1=N.new('ShaderNodeMath'); s1.operation='SUBTRACT'; L.new(sp.outputs[1],s1.inputs[0]); L.new(sp.outputs[2],s1.inputs[1]); grass=ramp(N,L,s1.outputs[0],.03,.09)
gd=mixc(N,L,'MULTIPLY',.9,gt.outputs[0],ramp(N,L,bw.outputs[0],.05,.32,(.42,.42,.40,1),(1.35,1.32,1.2,1))); rd=mixc(N,L,'MULTIPLY',.8,gt.outputs[0],ramp(N,L,b2.outputs[0],.05,.35,(.6,.6,.6,1),(1.2,1.2,1.2,1))); c=mixc(N,L,'MIX',grass,rd,gd); c=mixc(N,L,'MULTIPLY',.45,c,(.72,.74,.70)); L.new(c,P.inputs['Base Color']); P.inputs['Roughness'].default_value=.92; bu=N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.5; bu.inputs['Distance'].default_value=.05; L.new(bw.outputs[0],bu.inputs['Height']); L.new(bu.outputs[0],P.inputs['Normal']); haze(M)
o=bpy.data.objects['Ground']; o.data.materials.clear(); o.data.materials.append(M)
# --- lagoon
M,N,L,P=new('Lagoon'); P.inputs['Base Color'].default_value=(.030,.075,.085,1); P.inputs['Roughness'].default_value=.10; g=N.new('ShaderNodeNewGeometry'); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=2.2; n.inputs['Detail'].default_value=7; L.new(g.outputs['Position'],n.inputs[0]); bu=N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.30; bu.inputs['Distance'].default_value=.05; L.new(n.outputs[0],bu.inputs['Height']); L.new(bu.outputs[0],P.inputs['Normal']); haze(M); o=bpy.data.objects['Water']; o.data.materials.clear(); o.data.materials.append(M)
# --- scatter helper: one quad per copy, size and turn from the quad
hold=bpy.data.collections.new('Scatter'); sc.collection.children.link(hold)
def scatter(name,obs,pts):
    vs=[];fs=[]
    for x,y,z,s,r in pts:
        c_,s_=math.cos(r)*s/2,math.sin(r)*s/2; o=len(vs); vs+=[(x-c_+s_,y-s_-c_,z),(x+c_+s_,y+s_-c_,z),(x+c_-s_,y+s_+c_,z),(x-c_-s_,y-s_+c_,z)]; fs.append((o,o+1,o+2,o+3))
    m=bpy.data.meshes.new(name); m.from_pydata(vs,[],fs); E_=bpy.data.objects.new(name,m); hold.objects.link(E_); E_.instance_type='FACES'; E_.use_instance_faces_scale=True; E_.show_instancer_for_render=False
    for o in obs: hold.objects.link(o) if o.name not in hold.objects else None; o.parent=E_; o.location=(0,0,0)
def lib(f,names):
    with bpy.data.libraries.load(D+f'kit_assets/models/{f}/{f}.blend') as (a,b): b.objects=names
    return b.objects
T=[]
for f in('island_tree_01','island_tree_02'):
    o=lib(f,[f+'_LOD1'])[0]; h=o.dimensions.z; T.append((o,h))
seen=set()
for o,h in T:
    for m in o.data.materials:
        if m.name in seen: continue
        seen.add(m.name); N,L=m.node_tree.nodes,m.node_tree.links
        dst=None
        for n in N:
            if n.type=='GROUP' and 'Diffuse' in n.inputs: dst=n.inputs['Diffuse']
            elif n.type=='BSDF_PRINCIPLED' and 'branches' in m.name: dst=n.inputs['Base Color']
        if dst is not None and dst.links:
            src=dst.links[0].from_socket; bw=N.new('ShaderNodeRGBToBW'); L.new(src,bw.inputs[0]); ob=N.new('ShaderNodeObjectInfo'); lo=ramp(N,L,ob.outputs['Random'],.1,.9,(.030,.085,.014,1),(.105,.20,.030,1)); v=ramp(N,L,bw.outputs[0],.02,.20,(.45,.45,.45,1),(1.9,1.9,1.7,1)); L.new(mixc(N,L,'MULTIPLY',1.,lo,v),dst)
        haze(m)
# palm: ringed trunk and feathered fronds
def palm():
    V=[];F=[];mi=[]
    def add(v,f,m): o=len(V); V.extend(v); F.extend([tuple(o+i for i in q) for q in f]); mi.extend([m]*len(f))
    S_=9; R=26
    ring=[[( (.030-.012*(k/R)+.004*(k%2))*math.cos(2*PI*j/S_)+.03*math.sin(k/R*1.4),(.030-.012*(k/R)+.004*(k%2))*math.sin(2*PI*j/S_),k/R) for j in range(S_)] for k in range(R+1)]
    add([p for r in ring for p in r],[(k*S_+j,k*S_+(j+1)%S_,(k+1)*S_+(j+1)%S_,(k+1)*S_+j) for k in range(R) for j in range(S_)],0)
    tx=.03*math.sin(1.4)
    for q in range(20):
        a=q*2.399; up=.95-1.25*(q/19); Ln=.46+.08*random.random(); pts=[]
        p=Vector((tx,0,1.0)); d=Vector((math.cos(a),math.sin(a),up)).normalized()
        for k in range(15): pts.append(p.copy()); p+=d*Ln/14; d=(d+Vector((0,0,-.115))).normalized()
        for k in range(14):
            u=(pts[k+1]-pts[k]).normalized(); sd=u.cross(Vector((0,0,1))).normalized(); add([pts[k]-sd*.004,pts[k]+sd*.004,pts[k+1]+sd*.004,pts[k+1]-sd*.004],[(0,1,2,3)],1)
            if k<1: continue
            for h in(0,.5):
                b=pts[k].lerp(pts[k+1],h); ll=.155*math.sin(PI*min(1,(k+h)/14*.86+.12))+.02
                for s in(-1,1): t=b+sd*s*ll+u*ll*.55+Vector((0,0,-ll*.42)); add([b-u*.007,b+u*.007,t],[(0,1,2)],1)
    m=bpy.data.meshes.new('Palm'); m.from_pydata(V,[],F)
    for n,c,r in(('PalmTrunk','#8b8271',.9),('PalmLeaf','#3f5f1c',.6)):
        M,N,L,P=new(n); P.inputs['Base Color'].default_value=(*hx(c),1); P.inputs['Roughness'].default_value=r
        if n=='PalmLeaf': P.inputs['Subsurface Weight'].default_value=.15
        haze(M); m.materials.append(M)
    m.polygons.foreach_set('material_index',mi); return bpy.data.objects.new('Palm',m)
TR=json.load(open(D+'trees.json')); br=[t for t in TR if not t[3]]; pa=[t for t in TR if t[3]]
main=[w for w in ways(lambda t:t.get('highway') in('secondary','tertiary','primary'))]
for w in main: # avenue palms both sides, as in the drone photos
    G=[Vector(xy(p)) for p in w['geometry']]; acc=0
    for a_,b_ in zip(G,G[1:]):
        L_=(b_-a_).length
        if L_<.01: continue
        u=(b_-a_)/L_; t=0
        while t<L_:
            if acc>=1.05:
                acc=0; q=a_+u*t
                if -100<q.x<62 and -30<q.y<32:
                    for s in(-1,1):
                        if random.random()<.72: pa.append([q.x-u.y*s*.82,q.y+u.x*s*.82,random.uniform(.8,1.05),1])
            t+=.05; acc+=.05
def zz(x,y): return -.02
for k,(o,h) in enumerate(T):
    P_=[(x,y,-.03,(s*1.15+.22)/h,random.random()*6.28) for i,(x,y,s,_) in enumerate(br) if i%2==k]; scatter(f'T{k}',[o],P_)
scatter('Palms',[palm()],[(x,y,-.02,random.uniform(.95,1.35)*max(.8,s),random.random()*6.28) for x,y,s,_ in pa])
import collections
occ=collections.defaultdict(int)
for w in ways(lambda t:'building' in t): q=xy(w['geometry'][0]); occ[(round(q[0]/2.2),round(q[1]/2.2))]+=1
uniP=[[xy(q) for q in w['geometry']] for w in ways(lambda t:t.get('name')=='University of Lagos' and t.get('amenity')=='university')][0]
def inp(x,y,P_):
    c=False; j=len(P_)-1
    for i in range(len(P_)):
        if (P_[i][1]>y)!=(P_[j][1]>y) and x<(P_[j][0]-P_[i][0])*(y-P_[i][1])/(P_[j][1]-P_[i][1])+P_[i][0]: c=not c
        j=i
    return c
def house(i,roof,wall):
    w,d,h,e=.5,.36,.34+.16*(i%2),.05; V=[(-w,-d,0),(w,-d,0),(w,d,0),(-w,d,0),(-w,-d,h),(w,-d,h),(w,d,h),(-w,d,h)]; F=[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]; mi=[0]*4
    o=len(V); V+=[(-w-e,-d-e,h),(w+e,-d-e,h),(w+e,d+e,h),(-w-e,d+e,h),(-w*.45,0,h+.17),(w*.45,0,h+.17)]; F+=[(o,o+1,o+5,o+4),(o+1,o+2,o+5),(o+2,o+3,o+4,o+5),(o+3,o,o+4),(o+3,o+2,o+1,o)]; mi+=[1]*5
    for s in(-1,1):
        for k in range(4): x=-w*.75+k*w*.5; o=len(V); y=s*(d+.004); V+=[(x-.05,y,h*.35),(x+.05,y,h*.35),(x+.05,y,h*.72),(x-.05,y,h*.72)]; F.append((o,o+1,o+2,o+3) if s<0 else (o+3,o+2,o+1,o)); mi.append(2)
    m=bpy.data.meshes.new('House%d'%i); m.from_pydata(V,[],F)
    for n,c,ro in(('HW%d'%i,wall,.9),('HR%d'%i,roof,.6),('HG','#12171b',.2)):
        M=bpy.data.materials.get(n)
        if not M: M,N,L,P=new(n); P.inputs['Base Color'].default_value=(*hx(c),1); P.inputs['Roughness'].default_value=ro; haze(M)
        m.materials.append(M)
    m.polygons.foreach_set('material_index',mi); return bpy.data.objects.new('House%d'%i,m)
HP=[]; tk=set()
for w in ways(lambda t:t.get('highway') in('residential','unclassified','service','tertiary','secondary')):
    G=[Vector(xy(p)) for p in w['geometry']]
    for a_,b_ in zip(G,G[1:]):
        L_=(b_-a_).length
        if L_<.3: continue
        u=(b_-a_)/L_; t=.5
        while t<L_:
            for s_ in(-1,1):
                for row in(0,1):
                    q=a_+u*t+Vector((-u.y,u.x))*s_*(1.0+row*1.15); key=(round(q.x/1.05),round(q.y/1.05))
                    if key in tk or not(-129<q.x<129 and -129<q.y<129) or inp(q.x,q.y,uniP): continue
                    if any(occ.get((round(q.x/2.2)+i,round(q.y/2.2)+j)) for i in(-1,0,1) for j in(-1,0,1)): continue
                    gx=bpy.data.objects['Ground'];
                    tk.add(key)
                    if random.random()<.86: HP.append((q.x,q.y,-.02,random.uniform(.78,1.2),math.atan2(u.y,u.x)+random.choice([0,PI/2,PI])+random.gauss(0,.05)))
            t+=1.08
HK=[('#8a3b2f','#e6d8b8'),('#77746c','#d9cfba'),('#9b978c','#e9dcc0'),('#5f5c56','#cdbf9f'),('#7a4a3a','#e2d4c0'),('#a7a498','#d3c6ad')]; print('houses',len(HP)); random.shuffle(HP)
for i,(a_,b_) in enumerate(HK): scatter('H%d'%i,[house(i,a_,b_)],HP[i::len(HK)])
# --- cars on the car parks and roads
def car(col):
    V=[];F=[];mi=[]
    def loft(sec,m):
        o=len(V); n=len(sec[0]); [V.extend(s) for s in sec]
        for k in range(len(sec)-1):
            for j in range(n): F.append((o+k*n+j,o+k*n+(j+1)%n,o+(k+1)*n+(j+1)%n,o+(k+1)*n+j)); mi.append(m)
        F.append(tuple(o+j for j in reversed(range(n)))); F.append(tuple(o+(len(sec)-1)*n+j for j in range(n))); mi.extend([m,m])
    def sec(x,w,z0,z1): return [(x,-w,z0),(x,w,z0),(x,w*1.02,(z0+z1)/2),(x,w*.93,z1),(x,-w*.93,z1),(x,-w*1.02,(z0+z1)/2)]
    loft([sec(-.225,.075,.03,.075),sec(-.215,.088,.022,.093),sec(-.10,.092,.02,.10),sec(.10,.092,.02,.098),sec(.20,.088,.022,.082),sec(.228,.072,.03,.062)],0)
    loft([sec(-.165,.080,.095,.098),sec(-.115,.074,.095,.145),sec(.03,.074,.095,.148),sec(.105,.080,.095,.098)],1)
    loft([sec(-.105,.068,.142,.1505),sec(.025,.068,.142,.1525)],0)
    for x in(-.14,.14):
        for s in(-1,1):
            o=len(V); n=10; V.extend([(x+.034*math.cos(2*PI*j/n),s*.094+d,.034+.034*math.sin(2*PI*j/n)) for d in(-.012,.004) for j in range(n)]); F.extend([(o+j,o+(j+1)%n,o+n+(j+1)%n,o+n+j) for j in range(n)]+[tuple(o+j for j in range(n)),tuple(o+n+j for j in reversed(range(n)))]); mi.extend([2]*(n+2))
    m=bpy.data.meshes.new('Car'); m.from_pydata(V,[],F)
    for n,c,r,me in(('CarP'+col,col,.22,.3),('CarG','#0c1013',.06,0),('CarT','#101011',.8,0)):
        M=bpy.data.materials.get(n)
        if not M:
            M,N,L,P=new(n); P.inputs['Base Color'].default_value=(*hx(c),1); P.inputs['Roughness'].default_value=r; P.inputs['Metallic'].default_value=me; haze(M)
        m.materials.append(M)
    m.polygons.foreach_set('material_index',mi); return bpy.data.objects.new('Car'+col,m)
pk=[]
for w in ways(lambda t:t.get('amenity')=='parking'):
    P_=[xy(p) for p in w['geometry']]; xs=[p[0] for p in P_]; ys=[p[1] for p in P_]
    if not(-105<min(xs) and max(xs)<85): continue
    k=max(range(len(P_)-1),key=lambda i:math.dist(P_[i],P_[i+1])); a_=math.atan2(P_[k+1][1]-P_[k][1],P_[k+1][0]-P_[k][0]); u=Vector((math.cos(a_),math.sin(a_))); v=Vector((-u.y,u.x)); c0=Vector((sum(xs)/len(xs),sum(ys)/len(ys)))
    from itertools import product
    for i,j in product(range(-60,61),range(-14,15)):
        q=c0+u*i*.27+v*(j*1.15+(.0)); 
        for e in(-.27,.27):
            r=q+v*e; ins=False; jj=len(P_)-1
            for ii in range(len(P_)):
                if (P_[ii][1]>r.y)!=(P_[jj][1]>r.y) and r.x<(P_[jj][0]-P_[ii][0])*(r.y-P_[ii][1])/(P_[jj][1]-P_[ii][1])+P_[ii][0]: ins=not ins
                jj=ii
            if ins and random.random()<.62: pk.append((r.x,r.y,.0,1.,a_+PI/2+random.choice([0,PI])+random.gauss(0,.03)))
cols=['#d9dadb','#8d9196','#15171a','#6b1518','#1f3557','#b9b3a4','#e9b417']; random.shuffle(pk); print('cars',len(pk),'broadleaf',len(br),'palms',len(pa))
for i,c in enumerate(cols): scatter('C'+c,[car(c)],pk[i::len(cols)] if c!='#e9b417' else pk[i::len(cols)][::2])
# --- light: photographed sky plus a warm sun
wd=sc.world; wd.use_nodes=True; N,L=wd.node_tree.nodes,wd.node_tree.links; N.clear(); o=N.new('ShaderNodeOutputWorld'); bg=N.new('ShaderNodeBackground'); e=N.new('ShaderNodeTexEnvironment'); import glob; e.image=bpy.data.images.load(glob.glob(D+'kit_assets/hdri/*')[0]); tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,0,0.); L.new(tc.outputs['Generated'],mp.inputs[0]); L.new(mp.outputs[0],e.inputs[0]); L.new(e.outputs[0],bg.inputs[0]); L.new(bg.outputs[0],o.inputs[0]); bg.inputs[1].default_value=1.25
s=bpy.data.objects.new('Sun',bpy.data.lights.new('Sun','SUN')); sc.collection.objects.link(s); s.data.energy=3.2; s.data.color=(1,.90,.74); s.data.angle=math.radians(.6)
def sun(az,el): mp.inputs['Rotation'].default_value=(0,0,math.radians(145.9-az)); sun_(az,el)
def sun_(az,el): a_,e_=math.radians(az),math.radians(el); s.rotation_euler=Vector((math.cos(a_)*math.cos(e_),math.sin(a_)*math.cos(e_),math.sin(e_))).to_track_quat('Z','Y').to_euler()
sun(222,46); sc.render.engine='CYCLES'; sc.cycles.use_denoising=True; sc.cycles.max_bounces=5; sc.cycles.transparent_max_bounces=8; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - High Contrast'; sc.view_settings.exposure=.12; cam=sc.camera; cam.data.clip_end=3000
# --- night: lit windows, street lamps, moonlight. Day keeps both at zero.
NG=[]
def nightable(M):
    N,L=M.node_tree.nodes,M.node_tree.links; P=N['Principled BSDF']; v=N.new('ShaderNodeValue'); v.outputs[0].default_value=0; NG.append(v); g=N.new('ShaderNodeNewGeometry'); a=N.new('ShaderNodeAttribute'); a.attribute_name='Glow'; sn=N.new('ShaderNodeVectorMath'); sn.operation='SNAP'; sn.inputs[1].default_value=(.42,.42,.36); L.new(g.outputs['Position'],sn.inputs[0]); w=N.new('ShaderNodeTexWhiteNoise'); L.new(sn.outputs[0],w.inputs[0]); r1=ramp(N,L,w.outputs[0],.52,.56); gm=N.new('ShaderNodeMath'); gm.operation='GREATER_THAN'; gm.inputs[1].default_value=.05; L.new(a.outputs['Fac'],gm.inputs[0]); m=N.new('ShaderNodeMath'); m.operation='MULTIPLY'; L.new(r1,m.inputs[0]); L.new(gm.outputs[0],m.inputs[1]); m2=N.new('ShaderNodeMath'); m2.operation='MULTIPLY'; L.new(m.outputs[0],m2.inputs[0]); L.new(v.outputs[0],m2.inputs[1]); L.new(m2.outputs[0],P.inputs['Emission Strength']); L.new(ramp(N,L,w.outputs[1],.2,.8,(1,.50,.16,1),(1,.80,.48,1)),P.inputs['Emission Color'])
nightable(real); LAMPS=[]
def lamps():
    for w in main:
        G=[Vector(xy(p)) for p in w['geometry']]; acc=0; side_=1
        for a_,b_ in zip(G,G[1:]):
            L_=(b_-a_).length; u=(b_-a_)/max(L_,1e-6); t=0
            while t<L_:
                if acc>=3.0:
                    acc=0; q=a_+u*t; side_*=-1
                    if -106<q.x<75 and -40<q.y<40:
                        l=bpy.data.lights.new('Lamp','POINT'); l.energy=95; l.color=(1,.66,.32); l.shadow_soft_size=.05; o=bpy.data.objects.new('Lamp',l); o.location=(q.x-u.y*side_*.62,q.y+u.x*side_*.62,.95); sc.collection.objects.link(o); LAMPS.append(o)
                t+=.1; acc+=.1
def flood():
    for x,y in((-66,-24),(-66,-4),(-52,-24),(-52,-4)):
        l=bpy.data.lights.new('Flood','SPOT'); l.energy=5200; l.color=(.86,.93,1); l.spot_size=1.9; l.spot_blend=.6; l.shadow_soft_size=.15; o=bpy.data.objects.new('Flood',l); o.location=(x,y,3.4); o.rotation_euler=(Vector((-59,-14,0))-Vector((x,y,3.4))).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o); LAMPS.append(o)
    for i,(x,y,z,s_,r_) in enumerate(HP[::5]):
        l=bpy.data.lights.new('Yard','POINT'); l.energy=26; l.color=(1,.72,.42) if i%3 else (.85,.95,1); l.shadow_soft_size=.04; o=bpy.data.objects.new('Yard',l); o.location=(x+.62*math.cos(i),y+.62*math.sin(i),.5); sc.collection.objects.link(o); LAMPS.append(o)
    for p,e in(((48.5,14.6,.6),380),((45.8,20.5,.6),300),((-103.4,-3.6,.4),160),((-103.2,-1.0,.4),160),((52,11,.5),260),((66,16,.5),160),((71,13,.4),150),((-46.9,10.4,.4),120)):
        l=bpy.data.lights.new('Wash','POINT'); l.energy=e; l.color=(1,.74,.42); l.shadow_soft_size=.1; o=bpy.data.objects.new('Wash',l); o.location=p; sc.collection.objects.link(o); LAMPS.append(o)
def mode(m):
    n=m=='night'; [setattr(v.outputs[0],'default_value',2.6 if n else 0) for v in NG]
    if n and not LAMPS: lamps(); flood()
    for o in LAMPS: o.hide_render=not n
    if m=='day': sun(222,46); s.data.energy=3.2; s.data.color=(1,.90,.74); bg.inputs[1].default_value=1.25; sc.view_settings.exposure=.02; hz=((.56,.70,.86),.95)
    if m=='gold': sun(205,17); s.data.energy=4.2; s.data.color=(1,.60,.30); bg.inputs[1].default_value=.55; sc.view_settings.exposure=.75; hz=((.95,.66,.42),.62)
    if n: sun(120,40); s.data.energy=.42; s.data.color=(.45,.62,1); bg.inputs[1].default_value=.05; sc.view_settings.exposure=1.0; hz=((.06,.10,.19),.5)
    for M in bpy.data.materials:
        if M.node_tree:
            for x in M.node_tree.nodes:
                if x.type=='EMISSION': x.inputs[0].default_value=(*hz[0],1); x.inputs[1].default_value=hz[1]
# --- the master map: a long-lens view from the south-east, looking north-west. Screen position is linear in x,y,z.
TH,PH=math.radians(130),math.radians(42); PX=48.; WX,WY=(-96.,84.),(-58.,58.)
RT=Vector((math.sin(TH),-math.cos(TH),0)); FW=Vector((math.cos(TH)*math.cos(PH),math.sin(TH)*math.cos(PH),-math.sin(PH))); UP=RT.cross(FW).normalized()
def master(name,px,sm,win=None,fmt='JPEG'):
    "win = part of the map in map units (x0,x1,y0,y1)"
    x0,x1,y0,y1=win or(*WX,*WY); c=RT*(x0+x1)/2+UP*(y0+y1)/2-FW*400; cam.data.type='ORTHO'; cam.data.ortho_scale=max(x1-x0,y1-y0); cam.location=c; cam.rotation_euler=FW.to_track_quat('-Z','Y').to_euler(); W_,H_=round((x1-x0)*px),round((y1-y0)*px)
    for M in bpy.data.materials:
        if M.node_tree:
            for n in M.node_tree.nodes:
                if n.type=='MAP_RANGE' and n.interpolation_type=='SMOOTHSTEP': n.inputs[1].default_value=440; n.inputs[2].default_value=620; n.inputs[4].default_value=.45
    sc.render.resolution_x,sc.render.resolution_y=W_,H_; sc.cycles.samples=sm; sc.render.image_settings.file_format=fmt; sc.render.image_settings.quality=94; sc.render.filepath=D+name; bpy.ops.render.render(write_still=True)
def mask(name,px,win):
    keep={}
    for n in('Ground','Water'): o=bpy.data.objects[n]; keep[n]=o.is_holdout; o.is_holdout=True
    hid=[o for o in bpy.data.objects if o.name.startswith('C#') or o.name.startswith('Car#')]; [setattr(o,'hide_render',True) for o in hid]
    f=sc.render.film_transparent; sc.render.film_transparent=True; dn=sc.cycles.use_denoising; sc.cycles.use_denoising=False; mb=sc.cycles.max_bounces; sc.cycles.max_bounces=0; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'
    master(name,px,12,win,'PNG'); sc.render.image_settings.color_mode='RGB'; sc.render.film_transparent=f; sc.cycles.use_denoising=dn; sc.cycles.max_bounces=mb; [setattr(o,'hide_render',False) for o in hid]
    for n in keep: bpy.data.objects[n].is_holdout=keep[n]
# the descent: open sky, tilt down, long-lens landing that matches the map view exactly
GATE=Vector((-101.5,-2.4,0)); WEND=14.
def descend(k,n,w_,h_,sm,name):
    u=k/(n-1); e=lambda a,b: (lambda t:t*t*t*(t*(6*t-15)+10))(max(0,min(1,(u-a)/(b-a)))); d=math.exp(math.log(44)+(math.log(400)-math.log(44))*e(.34,1)); wide=math.exp(math.log(36)+(math.log(WEND)-math.log(36))*e(.30,1)); pitch=math.radians(44+(-42-44)*e(0,.62))
    cam.data.type='PERSP'; cam.data.sensor_fit='HORIZONTAL'; cam.data.angle_x=2*math.atan(wide/2/d) ; cam.location=GATE-FW*d; look=Vector((math.cos(TH)*math.cos(pitch),math.sin(TH)*math.cos(pitch),math.sin(pitch))); cam.rotation_euler=look.to_track_quat('-Z','Y').to_euler()
    for M in bpy.data.materials:
        if M.node_tree:
            for x in M.node_tree.nodes:
                if x.type=='MAP_RANGE' and x.interpolation_type=='SMOOTHSTEP': x.inputs[1].default_value=d+12; x.inputs[2].default_value=d+240; x.inputs[4].default_value=.55
    sc.render.resolution_x,sc.render.resolution_y=w_,h_; sc.cycles.samples=sm; sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=94; sc.render.filepath=D+name; bpy.ops.render.render(write_still=True)
def shore(x,y,_c={}):
    if 'v' not in _c: _c['v']=np.array([v.co[:] for v in bpy.data.objects['Ground'].data.vertices])
    V=_c['v']; k=((V[:,0]-x)**2+(V[:,1]-y)**2).argmin(); return 1. if V[k,2]>-.02 else 0.
def shot(p,q,name,lens,x,y,sm,dof=None):
    cam.location=p; cam.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler(); cam.data.lens=lens; sc.cycles.samples=sm; sc.render.resolution_x,sc.render.resolution_y=x,y; sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=93; sc.render.filepath=D+name; bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    if 'save' in A: bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=D+'real.blend',compress=True)
    if 'test' in A: mode('night'); master('m3.jpg',9,30)
