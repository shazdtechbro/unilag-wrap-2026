# UNILAG WRAPPED: every student in every scene, high quality. Each place is set up once, then the students take turns in it.
import traceback,os
R='~/Downloads/UnilagWrap/work/pp/'; exec(open(os.path.expanduser(R+'render_people.py')).read(),globals()); O=UWD+'out/h/'; os.makedirs(O,exist_ok=True)
S2=('gate_in','late','trek','sport','love','senate_win','party')
class Stop(Exception): pass
def setup_(sc,sm,w,q=95,fmt='JPEG'):
    gpu(); c=sc.cycles; c.use_denoising=True; c.use_adaptive_sampling=True; c.adaptive_threshold=.02 if w>1080 else .03; sc.render.use_persistent_data=True; sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage=w,w*16//9,100; c.samples=sm; sc.render.use_border=False; sc.render.use_crop_to_border=False; i=sc.render.image_settings; i.file_format=fmt; i.quality=q
    if fmt=='WEBP': i.color_mode='RGBA'
    else: i.color_mode='RGB'
def frames(G,scenes,S,kind,order):
    HID=[]
    for n in order:
        build=scenes[n]; todo=[h for h in CH if not os.path.exists(O+f'{n}_{h}.json')] if not (n.startswith('eat_') and n!='eat_moria') else []
        if not todo and os.path.exists(O+n+'.jpg'): continue
        t=time.time(); G['HERO']='F08'
        for o in HID:
            try: o.hide_render=False
            except ReferenceError: pass
        HID=[]
        for o in G.get('TMP',[]): o.hide_render=True
        old=set(bpy.data.objects) if kind=='out' else set()
        if kind=='out':
            with G['fbx_ctx'](): act=build()
        else: act=build()
        sc=G['sc']=bpy.context.scene; cam=sc.camera; G['cam']=cam; sc.render.film_transparent=False
        if not os.path.exists(O+n+'.jpg'): setup_(sc,110,1440); sc.render.filepath=O+n+'.jpg'; bpy.ops.render.render(write_still=True)
        if kind=='in' and todo: setup_(sc,90,1080); sc.render.filepath=O+n+'__p.jpg'; bpy.ops.render.render(write_still=True)
        log('plate',n,round(time.time()-t),'s'); pl=None
        if kind=='out':
            new=[o for o in bpy.data.objects if o not in old]
            for o in bpy.data.objects:
                if o in new and o.type!='LIGHT':
                    if o.type=='MESH': o.is_holdout=True; o.visible_shadow=False
                    continue
                if o.type=='CAMERA' or o.hide_render: continue
                if o.type=='LIGHT' and (o.data.type=='SUN' or (o.matrix_world.translation-cam.location).length<2.5): continue
                o.hide_render=True; HID.append(o)
            z=.0024 if n=='lagoon' else .0004; me=bpy.data.meshes.new('sc_'); c=cam.location; me.from_pydata([(c.x+x*4,c.y+y*4,z) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))],[],[(0,1,2,3)]); pl=bpy.data.objects.new('sc_',me); sc.collection.objects.link(pl); pl.is_shadow_catcher=True
        step=2 if n in S2 else 3
        for h in todo:
            t=time.time(); P=G['people_for'](act,h); b=bounds(sc,cam,P,S,G['pose_all']); setup_(sc,28,1080,92,'WEBP' if kind=='out' else 'JPEG'); sc.render.film_transparent=kind=='out'; sc.render.use_border=True; sc.render.use_crop_to_border=True; sc.render.border_min_x,sc.render.border_max_x,sc.render.border_min_y,sc.render.border_max_y=b
            for i in range(0,36,step):
                if os.path.exists(UWD+'STOP'): raise Stop()
                G['pose_all'](P,i,S); sc.render.filepath=O+f'{n}_{h}_{i:02d}'+('.webp' if kind=='out' else '.jpg'); bpy.ops.render.render(write_still=True)
            json.dump(dict(b=b,step=step,rgba=kind=='out'),open(O+f'{n}_{h}.json','w'))
            for p in P: [bpy.data.objects.remove(o,do_unlink=True) for o in p[0].mesh+[p[0].arm]]
            log(n,h,round(time.time()-t),'s')
        if pl: bpy.data.objects.remove(pl,do_unlink=True)
def part(kind,order):
    try:
        f='scenes_out.py' if kind=='out' else 'scenes_in.py'; G={'__name__':kind,'PPD':PPD,'UWD':UWD,'KA':KA}; exec(compile(open(PPD+f).read(),f,'exec'),G); frames(G,G['OUT' if kind=='out' else 'IN'],.1 if kind=='out' else 1.,kind,order); return True
    except Stop: log('stopped'); return False
    except Exception: log('FAIL',kind,traceback.format_exc()); return True
log('HD start'); _=part('out',['gate_in','senate_hero','trek','lagoon']) and part('in',['eat_moria','hostel_search','class_sleep','party','read_night','hostel_gist','class_empty','eat_korede','eat_cits','eat_mavise','eat_cafe','eat_mara','eat_other']) and part('out',['sport','shuttle_q','love','senate_win','late','portal']); log('HD DONE')
