import contextlib
def fbx_ctx():
    W=bpy.context.window_manager.windows if bpy.context.window_manager else []
    if not len(W): return contextlib.nullcontext()
    w=W[0]; A=[a for a in w.screen.areas if a.type=='VIEW_3D'] or list(w.screen.areas); a=A[0]; r=[x for x in a.regions if x.type=='WINDOW'][0]
    return bpy.context.temp_override(window=w,area=a,region=r)
def fbx_in(**k):
    with fbx_ctx(): return bpy.ops.wm.fbx_import(**k)
import bpy,numpy as np,math,os
from mathutils import Matrix,Vector,Quaternion
PP=globals().get('PPD','/home/claude/pp/'); MV={}
def mv(n):
    if n not in MV: z=np.load(PP+f'mv/{n}.npz'); MV[n]=dict(b={x:i for i,x in enumerate(z['bones'])},R=z['R'].astype(np.float32),T=z['T'],P=z['P'],H=z['H'],n=len(z['T']))
    return MV[n]
class Person:
    def __init__(s,kind,scale=1.0):
        b=set(bpy.data.objects); fbx_in(filepath=PP+f'av/{kind}/{kind}.fbx'); new=[o for o in bpy.data.objects if o not in b]; s.kind=kind; s.g='f' if 'Female' in kind else 'm'; s.arm=[o for o in new if o.type=='ARMATURE'][0]; s.mesh=[o for o in new if o.type=='MESH']; s.sc=scale
        for o in new:
            if o.type=='EMPTY': bpy.data.objects.remove(o)
        for m in s.mesh:
            for p in m.data.polygons: p.use_smooth=True
            for sl in m.material_slots: sl.material=s.mat(sl.material.name)
        for o in [s.arm]+s.mesh: o.animation_data_clear()
        s.rest={b.name:np.array(b.matrix_local.to_3x3().normalized()) for b in s.arm.data.bones}; s.par={b.name:b.parent.name if b.parent else None for b in s.arm.data.bones}; s.order=[b.name for b in s.arm.data.bones]; s.arm.rotation_mode='QUATERNION'; s.hip0=s.arm.matrix_world.translation.z
        for pb in s.arm.pose.bones: pb.rotation_mode='QUATERNION'
    def mat(s,name):
        k='body' if 'body' in name else 'head' if 'head' in name else 'opacity'; nm=f'{s.kind}_{k}'; M=bpy.data.materials.get(nm)
        if M: return M
        M=bpy.data.materials.new(nm); M.use_nodes=True; N,L=M.node_tree.nodes,M.node_tree.links; P=N['Principled BSDF']; f=PP+f'tx/{s.kind}__{k}_color'; f=f+('.png' if os.path.exists(f+'.png') else '.jpg'); t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f,check_existing=True); L.new(t.outputs[0],P.inputs['Base Color'])
        if f.endswith('png'): L.new(t.outputs[1],P.inputs['Alpha'])
        g=PP+f'tx/{s.kind}__{k}_normal.jpg'
        if os.path.exists(g): n=N.new('ShaderNodeTexImage'); n.image=bpy.data.images.load(g,check_existing=True); n.image.colorspace_settings.name='Non-Color'; m=N.new('ShaderNodeNormalMap'); m.inputs[0].default_value=.8; L.new(n.outputs[0],m.inputs[1]); L.new(m.outputs[0],P.inputs['Normal'])
        P.inputs['Roughness'].default_value={'body':.72,'head':.50,'opacity':.55}[k]; P.inputs['Specular IOR Level'].default_value=.35
        if k=='head': P.inputs['Subsurface Weight'].default_value=.10; P.inputs['Subsurface Radius'].default_value=(1.,.35,.2); P.inputs['Subsurface Scale'].default_value=.009*globals().get('PS',1.); P.inputs['Roughness'].default_value=.44
        return M
    def pose(s,name,f,at=(0,0,0),face=0.,travel=None,loop=True,mir=False,lift=0.,scale=None):
        "name without gender. f in 30 fps frames (float ok). face: heading in degrees (0 = +x). travel: keep the walk's own forward motion"
        n=name if name[:2] in('m_','f_') else f'{s.g}_{name}'; n=n if os.path.exists(PP+f'mv/{n}.npz') else ('m_' if n[0]=='f' else 'f_')+n[2:]; a=mv(n); N_=a['n']; walk=abs(a['H'][-1]-a['H'][0]).max()>.3; cyc=N_-1
        if loop and not walk: q=f%(2*cyc); q=2*cyc-q if q>cyc else q; k=0
        else: k=int(f//cyc) if loop else 0; q=f-k*cyc if loop else min(f,cyc)
        i=int(min(q,N_-1)); R=a['R'][i]; T=a['T'][i].copy(); st=a['H'][-1]-a['H'][0]; H=a['H'][i]-a['H'][0]+k*st; T[:2]-=(a['H'][i])[:2]
        yaw=math.radians(face+90); Z=np.array(Matrix.Rotation(yaw,3,'Z')); go=np.array([0,0,0.]) if travel is None else H*(travel*(.42 if 'run' in n else 1.)); w=Z@((T+go)*s.sc)+np.array(at)+np.array([0,0,lift])
        A=Z@R[0]; q0=Matrix(A.tolist()).to_quaternion(); s.arm.matrix_world=Matrix.LocRotScale(Vector(w),q0,Vector((.01*s.sc,)*3)); Ai=R[0].T; b=a['b']; PO={}
        for n_ in s.order:
            pb=s.arm.pose.bones[n_]; j=b.get(n_); W=Ai@R[j] if j is not None else None
            p=s.par[n_]
            if W is None: W=(PO[p]@s.rest[p].T@s.rest[n_]) if p else s.rest[n_]
            PO[n_]=W; loc=(PO[p]@(s.rest[p].T@s.rest[n_])) if p else s.rest[n_]; pb.rotation_quaternion=Matrix((loc.T@W).tolist()).to_quaternion()
        return Vector(w)
    def hand(s,side='R'): bpy.context.view_layer.update(); return s.arm.matrix_world@s.arm.pose.bones[f'Bip01 {side} Hand'].matrix
