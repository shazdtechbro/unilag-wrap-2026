# Students on the real campus. Campus units are 10 m, so people are placed at a tenth of their size.
import sys; ARGV=sys.argv[:]; sys.argv=['x']
UWD=globals().get('UWD','/home/claude/uw/'); PPD=globals().get('PPD','/home/claude/pp/'); exec(compile(open(UWD+'real_night.py').read(),'real_night.py','exec'))
PS=.1; exec(open(PPD+'people.py').read()); exec(open(PPD+'cast_names.py').read()); RT_=json.load(open(UWD+'route.json'))['route']
def pbr(n,c,r=.5,m=0,e=0,ec=None):
    M=bpy.data.materials.get(n)
    if M: return M
    M,N,L,P=new(n); P.inputs['Base Color'].default_value=(*hx(c),1); P.inputs['Roughness'].default_value=r; P.inputs['Metallic'].default_value=m
    if ec: P.inputs['Emission Color'].default_value=(*hx(ec),1); P.inputs['Emission Strength'].default_value=e
    return M
def bx(x,y,z,l,w,h,m,rz=0,bev=.0008):
    me=bpy.data.meshes.new('b'); me.from_pydata([(sx*l/2,sy*w/2,sz*h) for sz in(0,1) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))],[],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]); me.materials.append(m); o=bpy.data.objects.new('b',me); sc.collection.objects.link(o); o.location=(x,y,z); o.rotation_euler=(0,0,rz)
    if bev: b=o.modifiers.new('v','BEVEL'); b.width=bev; b.segments=2
    return o
def kerbs():
    import itertools; s=0; G=[Vector(p) for p in RT_]; W=pbr('kw','#e9e6dc',.8); K_=pbr('kb','#1b1b1c',.8); n=0
    for a,b in zip(G,G[1:]):
        L_=(b-a).length; u=(b-a)/max(L_,1e-6); t=0
        while t<L_:
            for sd in(-1,1): q=a+u*t+Vector((-u.y,u.x))*sd*.545; bx(q.x,q.y,-.005,.098,.022,.024,W if n%2 else K_,math.atan2(u.y,u.x),0)
            t+=.1; n+=1
def along(i,off=0.,ds=0.): G=RT_; a,b=Vector(G[i]),Vector(G[i+1]); u=(b-a).normalized(); q=a+u*ds+Vector((-u.y,u.x))*off; return q,math.degrees(math.atan2(u.y,u.x))
exec(open(UWD+'sprites.py').read().split('def bus():')[1].join(['def bus():','']).split('def car(c):')[0]) if 0 else None
src=open(UWD+'sprites.py').read(); exec(src[src.index('def M('):src.index('TH,PH=')].replace('def M(','def Msp(').replace("M('","Msp('").replace('=M(','=Msp(').replace(',M(',',Msp('))
def shuttle(x,y,rz):
    keep=set(bpy.data.objects); bus(); e=bpy.data.objects.new('sh',None); sc.collection.objects.link(e)
    for o in [o for o in bpy.data.objects if o not in keep and o!=e]: o.parent=e; e['n']=1
    e.location=(x,y,0); e.rotation_euler=(0,0,rz); return e
def ball(x,y,z):
    with bpy.data.libraries.load(D0+'kit_assets/models/dirty_football/dirty_football.blend') as (a,b): b.objects=['dirty_football_LOD1']
    o=b.objects[0]; sc.collection.objects.link(o); o.scale=(.1,)*3; o.location=(x,y,z); return o
def bench(x,y,rz):
    with bpy.data.libraries.load(D0+'kit_assets/models/painted_wooden_bench/painted_wooden_bench.blend') as (a,b): b.objects=['painted_wooden_bench']
    o=b.objects[0]; sc.collection.objects.link(o); o.scale=(.1,)*3; o.location=(x,y,0); o.rotation_euler=(0,0,rz); return o
D0=D; kerbs(); TMP=[]
def clear(x,y,r,cars=True):
    "lift away trees, palms and parked cars that would stand in the shot"
    for o in bpy.data.objects:
        if o.name in('T0','T1','Palms') or (cars and o.name.startswith('C#') and o.type=='MESH' and o.instance_type=='FACES'):
            v=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,4,3); c=v.mean(1); m=np.hypot(c[:,0]-x,c[:,1]-y)<r; v[m,:,2]-=60; o.data.vertices.foreach_set('co',v.reshape(-1)); o.data.update()
def cam_(p,q,lens,f=None,fs=2.8,dist=.34,h=.128,up=.13,side=0.):
    f=Vector(f); d=(Vector(p)-f); d.z=0; d.normalize(); p=f+d*dist; p.z=h; t=Vector((f.x,f.y,h-.016))+Vector((-d.y,d.x,0))*side
    cam.data.type='PERSP'; cam.data.sensor_fit='VERTICAL'; cam.data.sensor_height=36; cam.data.lens=29 if lens<27 else 31; cam.data.shift_y=up; cam.data.clip_start=.005; cam.location=p; cam.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler(); cam.data.dof.use_dof=True; cam.data.dof.focus_distance=(f-p).length; cam.data.dof.aperture_fstop=fs*10
    clear(p.x,p.y,.55); clear(f.x,f.y,.5); clear((p.x+f.x)/2,(p.y+f.y)/2,.5)
    for M in bpy.data.materials:
        if M.node_tree:
            for n in M.node_tree.nodes:
                if n.type=='MAP_RANGE' and n.interpolation_type=='SMOOTHSTEP': n.inputs[1].default_value=6; n.inputs[2].default_value=150; n.inputs[4].default_value=.55
def gate_in():
    mode('day'); sun(300,40); cam_((-99.0,-2.50,.150),(-101.5,-2.52,.40),24,(-99.80,-2.47,.14),dist=.40,h=.115,up=.20); clear(-100.6,-2.45,1.0); return [('hero','walk_neutral',0,(-99.98,-2.47,0),2,0),('F05','walk_neutral_01',12,(-100.55,-2.16,0),3,0),('M17','walk_stroll_01',20,(-100.75,-2.86,0),2,0),('F11','walk_neutral_02',6,(-101.0,-2.05,0),4,0),('M04b','walk_neutral',22,(-101.1,-3.0,0),0,0)]
def late():
    mode('day'); sun(235,40); cam_((35.35,18.10,.145),(37.2,20.7,.42),23,(35.92,18.91,.13),dist=.42); clear(36.4,19.5,1.0); return [('hero','run_fast_01',0,(36.12,19.19,0),235,0),('M08','walk_neutral',5,(36.75,19.62,0),60,0),('FP2','cell_phone_textmessage',30,(36.05,19.62,0),250,0)]
def trek():
    q,a=along(54,-.74); c,_=along(54,-.60,1.02); mode('day'); sun(200,58); cam_((c.x,c.y,.150),(q.x-.6,q.y+.10,.13),26,(q.x+.34,q.y,.14),up=.17,side=-.03); p2,_=along(53,-.80); p3,_=along(52,-.72); return [('hero','walk_slow_01',0,(q.x+.12,q.y-.02,0),a,0),('F03b','walk_neutral',14,(p2.x,p2.y,0),a,0),('M04b','walk_stroll_01',30,(p3.x,p3.y,0),a,0)]
def shuttle_q():
    q,a=along(56,-.36); mode('day'); sun(228,46); shuttle(q.x,q.y,math.radians(a)); r=math.radians(a); u=Vector((math.cos(r),math.sin(r))); n=Vector((u.y,-u.x)); o=Vector((q.x,q.y)); P=lambda f,s:tuple(o+u*f+n*s)+(0,); c=o+u*.86+n*.62; cam_((c.x,c.y,.158),(*(o+u*.02+n*.20),.13),24,(*(o+u*.34+n*.36),.14),dist=.40,side=.035); return [('hero','idle_waiting_01',40,P(.34,.36),a+20,0),('F05','cell_phone_textmessage',30,P(.18,.37),a+5,0),('M17','idle_waiting_01',100,P(.04,.36),a-8,0),('F11','idle_look_around_01',20,P(-.10,.37),a+12,0),('M08','idle_neutral_01',9,P(-.24,.36),a,0),('F03b','idle_waiting_01',10,P(-.38,.38),a+10,0)]
def sport():
    mode('day'); sun(300,40); cam_((-61.55,-13.62,.120),(-64.2,-13.95,.55),25,(-62.42,-13.76,.12),dist=.42,h=.105); ball(-62.33,-13.66,.011); return [('hero','run_neutral',0,(-62.62,-13.78,0),6,0),('M17','run_slow_01',9,(-63.0,-13.35,0),-8,0),('M08','cheer_03',20,(-63.25,-14.12,0),20,0),('M04b','run_neutral',14,(-63.35,-13.7,0),0,0)]
def lagoon(lone=False):
    mode('gold'); sun(196,30); sc.view_settings.exposure=.75; y=12.2; x=71.
    while shore(x,y)>.75: x+=.05
    cam_((x-1.02,y-.36,.135),(x+3,y+.30,.20),24,(x-.30,y+.03,.09),dist=.36,h=.112,up=.10); clear(x,y,2.2); clear(x+2,y,2.4); bench(x-.30,y+.03,PI/2+PI); PV=pbr('pave','#b9b2a2',.85); RL=pbr('rail','#e9e6de',.5); [bx(x-1.55+i*.165,y-2.2+j*.165,-.012,.162,.162,.0135,PV,0,.0008) for i in range(9) for j in range(28)]; bx(x-.075,y,-.06,.05,4.4,.075,pbr('wall_','#d9d2c0',.8),0,.001); [bx(x-.075,y-2.1+j*.28,.014,.012,.012,.085,RL,0,.001) for j in range(16)]; [bx(x-.075,y,zz,.008,4.3,.008,RL,0,.001) for zz in(.050,.092)]; A_=[('hero','sit_chair_idle_relaxed_01',10,(x-.32,y-.02,0),200,0),('F05','sit_chair_gestic_shrug_01',4,(x-.31,y+.055,0),168,0),('M17','gestic_laugh_loud',20,(x-.30,y+.17,0),200,0),('F03b','gestic_laugh_low',30,(x-.20,y-.17,0),165,0)]; return A_
def love():
    q,a=along(54,-.74); c,_=along(54,-.60,1.02); mode('gold'); sun(a+205-360,20); sc.view_settings.exposure=.55; cam_((c.x,c.y,.150),(q.x-.6,q.y+.10,.13),26,(q.x+.34,q.y,.14),up=.15,side=-.02,dist=.36); r=math.radians(a); n=Vector((-math.sin(r),math.cos(r))); o=Vector((q.x+.14,q.y-.02)); m='P'; return [('hero','walk_stroll_01',0,(*(o+n*.034),0),a,0),(m,'walk_stroll_01',3,(*(o-n*.034),0),a,0)]
def senate_win():
    mode('day'); sun(236,42); cam_((50.55,11.9,.105),(49.2,16.4,1.42),20,(50.15,12.62,.15),dist=.40,h=.10,up=.24); clear(50,13,1.3); return [('hero','cheer_01',30,(50.15,12.62,0),-66,0),('F05','claphands_01',20,(50.29,12.78,0),-100,0),('M17','cheer_04',12,(49.99,12.80,0),-50,0),('F11','claphands_01',44,(49.86,12.66,0),-40,0)]
def senate_hero():
    mode('gold'); sun(236,20); cam_((50.55,11.9,.112),(49.35,16.2,1.05),21,(50.15,12.62,.15),dist=.36,h=.10,up=.24); clear(50,13,1.3); return [('hero','idle_neutral_01',10,(50.15,12.62,0),-64,0)]
def party():
    q,a=along(47,.0); mode('night'); [setattr(v.outputs[0],'default_value',.9) for v in NG]; sc.view_settings.exposure=.15; o=Vector((-22.6,16.15)); cam_((o.x-.12,o.y-1.08,.150),(o.x+.05,o.y+1.4,.26),23,(o.x,o.y-.30,.14),dist=.40); cols=['#ff5a3c','#ffd24a','#5ad1ff','#7dff8a']
    for i in range(14): t=i/13; bx(o.x-.9+1.8*t,o.y+.22+.05*math.sin(i),.335-.055*math.sin(t*PI),.012,.012,.012,pbr('fairy%d'%(i%4),cols[i%4],.3,0,30,cols[i%4]),0,0)
    for x,e,c in((-.5,4.5,(1,.62,.32)),(.55,4.5,(.55,.75,1)),(0,3.2,(1,.8,.5))): l=bpy.data.lights.new('sc','POINT'); l.energy=e; l.color=c; l.shadow_soft_size=.03; ob=bpy.data.objects.new('sc',l); ob.location=(o.x+x,o.y-.55,.42); sc.collection.objects.link(ob); TMP.append(ob)
    return [('hero','dancing_cool',30,(o.x,o.y-.32,0),-88,0),('F05','dancing_affective' ,20,(o.x+.17,o.y-.12,0),-110,0),('M17','dancing_neutral',50,(o.x-.18,o.y-.10,0),-70,0),('F03b','dancing_neutral',10,(o.x+.05,o.y+.10,0),-95,0),('M08','claphands_01',10,(o.x-.36,o.y+.08,0),-60,0),('F11','cheer_03',10,(o.x+.36,o.y+.09,0),-120,0)]
def portal():
    mode('day'); sun(235,40); cam_((36.2,18.35,.150),(37.9,20.9,.36),25,(36.62,19.0,.14),dist=.30); clear(36.8,19.4,1.0); return [('hero','cell_phone_textmessage',40,(36.62,19.0,0),-115,0),('M08','walk_neutral',5,(37.2,20.1,0),200,0),('F11','walk_neutral',15,(36.3,20.0,0),20,0)]
OUT=dict(gate_in=gate_in,late=late,trek=trek,shuttle_q=shuttle_q,sport=sport,lagoon=lagoon,love=love,senate_win=senate_win,senate_hero=senate_hero,portal=portal)
def clear_people():
    for o in [o for o in bpy.data.objects if o.name.startswith(('Bip01','m0','f0','sf0','sm0')) or 'hipoly' in o.name]: bpy.data.objects.remove(o,do_unlink=True)
if __name__=='__main__' and len(ARGV)>1:
    HERO=ARGV[1]; sc.cycles.samples=10; sc.render.resolution_x,sc.render.resolution_y=720,1280; sc.render.resolution_percentage=int(ARGV[2]); sc.render.image_settings.file_format='JPEG'; sc.render.use_persistent_data=False
    for n in(ARGV[3:] or OUT):
        for o in TMP: o.hide_render=True
        P=people_for(OUT[n](),HERO); [(pose_all(P,i_,.1),setattr(sc.render,'filepath',f'/home/claude/pp/o_{n}_{i_}.jpg'),bpy.ops.render.render(write_still=True)) for i_ in(0,35)]
        for p in P: [bpy.data.objects.remove(o,do_unlink=True) for o in p[0].mesh+[p[0].arm]]
        print('OK',n)
