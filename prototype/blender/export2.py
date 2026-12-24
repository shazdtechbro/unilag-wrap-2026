import bpy, numpy as np, json, base64, random, math
import town as T, cast as K
from mathutils import Matrix, Vector
# replay the town build to learn which faces are the frozen people (and the ball), then leave them out
cut=[]; spots=[]; P0=T.person; B0=T.ball
def person(x,y,z,shirt,rot=0,sit=False,skin='skin',arm=0,hat=None):
    a=len(T.B.acc.f); P0(x,y,z,shirt,rot,sit,skin,arm,hat); cut.append((a,len(T.B.acc.f))); M=T.B.M@Matrix.Translation((x,y,z))@Matrix.Rotation(rot,4,'Z'); p=M@Vector((0,0,0)); f=(M.to_3x3()@Vector((0,1,0))); spots.append(dict(p=[round(p.x,3),round(p.z,3),round(-p.y,3)],a=round(math.atan2(f.y,f.x),3),sit=int(sit),arm=arm,hat=hat or ''))
def ball(x,y,z,*a,**k):
    n=len(T.B.acc.f); B0(x,y,z,*a,**k)
    if (x,y,z)==(-.55,-.12,1.02): cut.append((n,len(T.B.acc.f)))
T.person=person; T.ball=ball
random.seed(7); T.B.acc=T.Acc()
for i,f in enumerate((T.home,T.study,T.calls,T.eat,T.market,T.court,T.fun)): T.B.M=T.frame(i); f()
T.B.M=Matrix(); T.tower(); T.surroundings(); acc=T.B.acc; T.person=P0; T.ball=B0
bpy.ops.wm.open_mainfile(filepath='/home/claude/bl/daytown.blend')
me=bpy.data.objects['Town'].data; co=np.zeros(len(me.vertices)*3,'f'); me.vertices.foreach_get('co',co); d=np.abs(co.reshape(-1,3)-np.array(acc.v,'f')).max() if len(acc.v)==len(me.vertices) else 'MISMATCH'; print('replay diff',d); assert d<1e-3
drop=np.zeros(len(me.polygons),bool)
for a,b in cut: drop[a:b]=True
print('people',len(spots),'faces dropped',drop.sum())
out=bytearray(); idx={}
def ex(ob,name,uv=True,drop=None):
    me=ob.data; me.calc_loop_triangles(); nl=len(me.loops); vi=np.zeros(nl,int); me.loops.foreach_get('vertex_index',vi)
    co=np.zeros(len(me.vertices)*3,'f'); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)[vi]; nr=np.zeros(nl*3,'f'); me.corner_normals.foreach_get('vector',nr); nr=nr.reshape(-1,3)
    c=np.zeros(nl*4,'f'); me.color_attributes['Col'].data.foreach_get('color',c); c=c.reshape(-1,4)[:,:3]; g=np.zeros(nl,'f'); me.attributes['Glow'].data.foreach_get('value',g); s=np.zeros(len(me.vertices),'f'); me.attributes['Sway'].data.foreach_get('value',s); s=s[vi]
    u=np.zeros(nl*2,'f')
    if uv: me.uv_layers['Light'].data.foreach_get('uv',u)
    u=u.reshape(-1,2); P=np.c_[co[:,0],co[:,2],-co[:,1]]; Nn=np.c_[nr[:,0],nr[:,2],-nr[:,1]]
    sc=500 if uv or np.abs(P).max()>8 else 4000
    if name=='Bus' or name=='Canoe': sc=500
    rec=np.zeros(nl,dtype=[('p','<i2',4),('u','<u2',2),('c','u1',4),('n','i1',4)]); rec['p'][:,:3]=np.round(P*sc); rec['u']=np.round(np.clip(u,0,1)*65535); rec['c'][:,:3]=np.round(np.sqrt(np.clip(c,0,1))*255); rec['c'][:,3]=np.round(np.clip(s,0,1)*255); rec['n'][:,:3]=np.round(Nn*127) if not uv else 0; rec['n'][:,3]=np.round(np.clip(g,0,1)*127)
    b=rec.view('V20').ravel(); q,inv=np.unique(b,return_inverse=True); n=len(me.loop_triangles); tri=np.zeros(n*3,int); me.loop_triangles.foreach_get('loops',tri); tri=tri.reshape(-1,3)
    if drop is not None: pi=np.zeros(n,int); me.loop_triangles.foreach_get('polygon_index',pi); tri=tri[~drop[pi]]
    I=inv[tri.ravel()]; _,first=np.unique(I,return_index=True); order=np.argsort(first); remap=np.zeros(len(q),int); remap[_[order]]=np.arange(len(_)); q=q[_[order]]; I=remap[I]
    while len(out)%4: out.append(0)
    a=len(out); out.extend(q.tobytes()); i0=len(out); out.extend(I.astype('<u4' if len(q)>65535 else '<u2').tobytes()); idx[name]=dict(v=a,n=len(q),i=i0,t=len(I),w=4 if len(q)>65535 else 2,s=sc); print(name,len(q),len(I)//3,sc)
ex(bpy.data.objects['Town'],'Town',drop=drop); ex(bpy.data.objects['Ground'],'Ground'); ex(bpy.data.objects['Bus'],'Bus',False); ex(bpy.data.objects['Canoe'],'Canoe',False)
random.seed(3); coll=[]
def new(fn,name):
    T.B.acc=T.Acc(); T.B.M=Matrix(); fn(); o=T.mesh_of(T.B.acc,name); o.data.materials.append(bpy.data.materials['Paint']); o['dynamic']=1; coll.append(o); return o
for k,v in K.CAST.items(): ex(new(lambda:K.character(**v),k),k,False)
ex(new(K.room,'Room'),'Room',False)
for n,a in dict(G0=(.50,30,.07,'brass','brass2',.30),G1=(.27,16,.07,'coral','steel',0),G2=(.21,13,.07,'teal','brass',0),G3=(.15,10,.06,'steel2','coral',0),G4=(.33,20,.05,'brass2','brass',0)).items(): ex(new(lambda:K.gear(*a),n),n,False)
ex(new(lambda:B0(0,0,0,.12,'orange',sub=3),'Ball'),'Ball',False)
idx['spots']=spots; idx['lamps']=json.load(open('/home/claude/site/a/town.json'))['lamps']
json.dump(idx,open('/home/claude/site/a/town.json','w')); json.dump({'about':'Daytown geometry: 20-byte vertices and indices, base64. Offsets are in town.json.','data':base64.b64encode(bytes(out)).decode()},open('/home/claude/site/a/town_geo.json','w')); print(len(out))
# lay the cast out for the .blend and take their portrait
sc=bpy.context.scene
for i,o in enumerate(coll): o.location=((i%12)*.75-4.1, -60-(i//12)*3, 0)
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/bl/daytown_full.blend',compress=True)
import daylight as D; D.set_time('morning'); cam=sc.camera; cam.location=(0,-51,1.5); cam.rotation_euler=(Vector((0,-60,.5))-cam.location).to_track_quat('-Z','Y').to_euler(); cam.data.lens=38
for o in coll[:12]: o.rotation_euler[2]=.12
for o in bpy.data.objects:
    if o not in coll[:12] and o.type=='MESH': o.hide_render=True
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=24; sc.cycles.use_denoising=True; sc.render.resolution_x,sc.render.resolution_y=1500,360; sc.render.image_settings.file_format='JPEG'; sc.render.filepath='/home/claude/bl/cast.jpg'; bpy.ops.render.render(write_still=True)
