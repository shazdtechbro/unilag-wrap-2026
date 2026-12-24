# The real Akoka campus from OpenStreetMap footprints, with hand-modelled landmarks. 1 unit = 10 m.
import bpy, bmesh, math, random, sys, time, json, numpy as np, cv2
bpy.ops.wm.read_factory_settings(use_empty=True)
import kit as K
from kit import *
from geo import *
random.seed(11); X0,X1,Y0,Y1=-118,122,-92,92
C.update({k:hexc(v) for k,v in dict(conc='#c9bda6',conc2='#a99d88',concd='#7d7364',cream='#efe0bd',gold='#e0a63a',maroon='#6b1f1c',rustb='#a8472a',ochre='#d8a24a',roof1='#a4502f',roof2='#7c7f86',roof3='#b9b2a4',roof4='#3f6f63',roof5='#8c3b2c',wall1='#efe3cb',wall2='#e6cfa3',wall3='#d9d5ca',wall4='#e9c9a0',wall5='#cfd8cf',win='#3d5160',green1='#3f7f3a',green2='#5f9e44',green3='#2f6636',bark='#6e5138',tarmac='#55565c',pitch='#4f9b45',track='#b5553a',pool='#46c3dd',steelw='#e8ecee',glass='#5f8796').items()})
C.update({k:hexc(v) for k,v in dict(crestb='#2f7fb5',gateg='#dcb868',gatem='#8a4334',maroonb='#7e3a32',creamh='#efe6cd',creamw='#eee7d8',orangeb='#d0602c',artsg='#7cc3a4',artsd='#62a78a',shed='#5c635f',shedd='#4a4f4c',winr='#2b3038',tan='#d9bd84',tan2='#cbab70',teal='#4f9a94',signr='#b5282a').items()})
def sign_text(t,x,y,z,size,col):
    M_=K.B.M; K.B.M=M_@Matrix.Translation((x,y,z))@Matrix.Rotation(PI,4,'Z'); text(t,0,0,0,size,col); K.B.M=M_
def area(p): return .5*sum(p[i-1][0]*p[i][1]-p[i][0]*p[i-1][1] for i in range(len(p)))   # + when anticlockwise
def inside(pt,p):
    c=False;j=len(p)-1
    for i in range(len(p)):
        if (p[i][1]>pt[1])!=(p[j][1]>pt[1]) and pt[0]<(p[j][0]-p[i][0])*(pt[1]-p[i][1])/(p[j][1]-p[i][1])+p[i][0]: c=not c
        j=i
    return c
# ---- land and water masks from the lagoon boundary
S=2048; MX=260.; px=lambda p:(int((p[0]+MX/2)/MX*S),int((p[1]+MX/2)/MX*S))
mask=np.zeros((S,S),np.uint8); line=mask.copy()
for r in rels(lambda t:t.get('natural')=='water' and t.get('name')=='Lagos Lagoon'):
    for m in r['members']:
        g=[px(xy(p)) for p in m.get('geometry',[]) if p]
        if len(g)>1: cv2.polylines(line,[np.array(g,np.int32)],False,255,3)
ff=np.zeros((S+2,S+2),np.uint8); fl=line.copy(); cv2.floodFill(fl,ff,px((95,45)),128); water=(fl==128).astype(np.uint8); water=cv2.dilate(water,np.ones((5,5),np.uint8)); print('water share',water.mean())
import sat as SA
_O=json.load(open('off.json')); _j,_i=np.mgrid[0:S,0:S].astype(np.float32); _wx=(_i+.5)/S*MX-MX/2; _wy=(_j+.5)/S*MX-MX/2
_a,_b=SA.spx(_wx,_wy,_O); cov=((_a>8)&(_a<SA.W-8)&(_b>8)&(_b<SA.H-8)); sw=cv2.remap(cv2.GaussianBlur(SA.clr,(0,0),1.6),_a.astype(np.float32),_b.astype(np.float32),cv2.INTER_LINEAR)
_l=sw.mean(2); _g=sw[...,1]-np.maximum(sw[...,2],sw[...,0]); wet=(_g<.030)&(_l<.34); wet=cv2.morphologyEx(wet.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); wet=(cv2.GaussianBlur(wet.astype(np.float32),(0,0),2.0)>.5)
_n=cv2.resize(np.random.default_rng(3).random((60,60)).astype(np.float32),(S,S),interpolation=cv2.INTER_CUBIC); osmw=water>0; inlet=(_wx<62)&(_wy>8)
water=(osmw&np.where(cov,wet|~inlet,np.where(inlet,_n>.80,True))).astype(np.uint8); marsh=(osmw&(water==0)).astype(np.float32); marsh=cv2.GaussianBlur(marsh,(0,0),1.5)
forest=np.where(cov,np.clip((sw[...,1]-np.maximum(sw[...,2],sw[...,0]))*14,0,1)*np.clip((.52-_l)*6,0,1),0).astype(np.float32); forest=cv2.GaussianBlur(forest,(0,0),2)*(1-marsh)
bare=np.where(cov,np.clip((sw[...,2]-sw[...,1])*9,0,1)*np.clip((_l-.42)*5,0,1),0).astype(np.float32); bare=cv2.GaussianBlur(bare,(0,0),1.5)*(1-marsh)
paved=np.where(cov,np.clip(1-np.abs(sw[...,2]-sw[...,1])*22,0,1)*np.clip((_l-.36)*6,0,1),0).astype(np.float32); paved=cv2.GaussianBlur(paved,(0,0),1.2)*(1-marsh)
dist_l=cv2.distanceTransform(1-water,cv2.DIST_L2,5)*MX/S; dist_w=cv2.distanceTransform(water,cv2.DIST_L2,5)*MX/S; sd=cv2.GaussianBlur(dist_l-dist_w,(0,0),2.5)
def shore(x,y):
    a,b=px((x,y)); return float(sd[min(S-1,max(0,b)),min(S-1,max(0,a))])
def marshy(x,y): a,b=px((x,y)); return float(marsh[min(S-1,max(0,b)),min(S-1,max(0,a))])
def gz(x,y):
    d=shore(x,y)
    if marshy(x,y)>.4: return max(-1.2,min(-.10,(d-.5)*.35-.1))
    return max(-1.2,min(.0,(d-1.2)*.35)) if d<1.2 else 0.
# ---- buildings
B0=[]
for w in ways(lambda t:'building' in t):
    p=[xy(q) for q in w['geometry']][:-1]
    if len(p)<3: continue
    B0.append((p,w['tags'],w['id']))
for r in rels(lambda t:'building' in t):
    o=[m for m in r['members'] if m.get('role')=='outer']
    for m in o:
        p=[xy(q) for q in m['geometry']][:-1]; inn=[[xy(q) for q in n['geometry']][:-1] for n in r['members'] if n.get('role')=='inner'] if len(o)==1 else []
        if len(p)>=3: B0.append((p,dict(r['tags'],inner=inn),r['id']))
uni=[[xy(q) for q in w['geometry']] for w in ways(lambda t:t.get('name')=='University of Lagos' and t.get('amenity')=='university')][0]
def extr(p,z0,z1,col,inner=()):
    if area(p)<0: p=p[::-1]
    n=len(p); poly([(x,y,z0) for x,y in p]+[(x,y,z1) for x,y in p],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],col)
    bm=bmesh.new(); vs=[bm.verts.new((x,y,z1)) for x,y in p]; es=[bm.edges.new((vs[i],vs[(i+1)%n])) for i in range(n)]
    bmesh.ops.triangle_fill(bm,use_beauty=True,edges=es); [f.normal_flip() for f in bm.faces if f.normal.z<0]; return bm
def off(p,d):
    if area(p)<0: p=p[::-1]
    n=len(p);o=[]
    for i in range(n):
        a,b,c=Vector(p[i-1]),Vector(p[i]),Vector(p[(i+1)%n]); u=(b-a).normalized(); v=(c-b).normalized(); n1=Vector((u.y,-u.x)); n2=Vector((v.y,-v.x)); m=(n1+n2); L=m.length
        if L<.3: o.append(tuple(b+n1*d)); continue
        m/=L; o.append(tuple(b+m*(d/max(.45,m.dot(n1)))))
    return o
def rect_of(p):
    (cx,cy),(w,h),a=cv2.minAreaRect(np.array(p,np.float32)); return cx,cy,w,h,math.radians(a)
def windows(p,z0,fl,fh,col='win',gap=.42,wf=.6):
    if area(p)<0: p=p[::-1]
    vs=[];fs=[]
    for i in range(len(p)):
        a,b=Vector(p[i]),Vector(p[(i+1)%len(p)]); d=b-a; L=d.length
        if L<.5: continue
        u=d/L; nn=Vector((u.y,-u.x))*.012; k=max(1,int(L/gap)); st=L/k
        for f in range(fl):
            zb=z0+f*fh+fh*.3; zt=z0+f*fh+fh*.82
            for j in range(k):
                s0=a+u*(st*(j+.5-wf/2))+nn; s1=a+u*(st*(j+.5+wf/2))+nn; o=len(vs); vs+=[(s0.x,s0.y,zb),(s1.x,s1.y,zb),(s1.x,s1.y,zt),(s0.x,s0.y,zt)]; fs.append((o,o+1,o+2,o+3))
    if vs:
        acc=K.B.acc; o=len(acc.v); acc.v+=vs; acc.sw+=[0]*len(vs); c=C[col]
        for f in fs: acc.f.append([o+i for i in f]); acc.c.append(c); acc.g.append(1 if random.random()<.62 else .12); acc.s.append(False)
def hip(p,z,h,col):
    cx,cy,w,d,a=rect_of(p); 
    if w<d: w,d=d,w; a+=PI/2
    w+=.22;d+=.22; r=max(0,(w-d)/2); c,s=math.cos(a),math.sin(a); T=lambda x,y,zz:(cx+c*x-s*y,cy+s*x+c*y,zz)
    poly([T(-w/2,-d/2,z),T(w/2,-d/2,z),T(w/2,d/2,z),T(-w/2,d/2,z),T(-r,0,z+h),T(r,0,z+h)] if r>.05 else [T(-w/2,-d/2,z),T(w/2,-d/2,z),T(w/2,d/2,z),T(-w/2,d/2,z),T(0,0,z+h)],[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4),(3,2,1,0)] if r>.05 else [(0,1,4),(1,2,4),(2,3,4),(3,0,4),(3,2,1,0)],col)
ROOF={int(k):v for k,v in json.load(open('roofs.json')).items()}
def tint(rgb,key):
    r,g,b=rgb; L=(r+g+b)/3; sp=max(r,g,b)-min(r,g,b)
    if b-r>.10 and b-g>.03: base,k='#3f73bd','metal'
    elif r-b>.10 and r-g>.055: base,k=('#b5413f','#c0564a','#a93a45')[key%3],'metal'
    elif g-r>.055 and b-r>-.02: base,k=('#74b79b','#7fae98','#5f9f8a')[key%3],'metal'
    elif b-r>.10: base,k='#3c6db4','metal'
    else:
        v=np.clip((L-.45)/.5,0,1); a=np.array([.36,.345,.315]); c=np.array([.80,.785,.74]); q=a+(c-a)*v; return tuple(float(x)**2.2 for x in q),'grey'
    c=np.array(hexc(base)); return tuple(float(x) for x in np.clip(c*(.72+.5*(L-.5)/.4),0,1)),k
def pitched(p,z,rise,col,ov=.10):
    q0=off(p,ov); n=len(q0); q0=q0 if area(q0)>0 else q0[::-1]; P=np.array(q0,np.float32); mn=P.min(0); k=40.; m=np.zeros(tuple((np.ceil((P.max(0)-mn)*k)+3).astype(int)[::-1]),np.uint8); cv2.fillPoly(m,[((P-mn)*k).astype(np.int32)+1],1); R=float(cv2.distanceTransform(m,cv2.DIST_L2,5).max())/k; ins=R*.93; ok=None
    for _ in range(14):
        q=off(q0,-ins); good=area(q)>0
        for i in range(n):
            a=Vector(q0[(i+1)%n])-Vector(q0[i]); b=Vector(q[(i+1)%n])-Vector(q[i])
            if a.length>.02 and a.dot(b)<-1e-4: good=False; break
        if good: ok=q; break
        ins*=.8
    if ok is None: extr(p,z,z+.08,col); return
    h=rise*min(1,ins/(R*.93)+.25); poly([(x,y,z) for x,y in q0]+[(x,y,z+h) for x,y in ok],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],col); bm=extr(ok,z+h-.004,z+h,col); emit(bm,col); bm=extr(q0,z-.035,z,'white'); bm.free()
WALLS=[(38,-16,6,'#e6cf8d'),(43,-3,5,'#e9ddc0'),(25,-3,8,'#e7dcc2'),(-82,-27,9,'#ecd9ac'),(-29,20,14,'#e9dcc6'),(-13,17,10,'#e4d8c0'),(-91,8,16,'#ead89c'),(-46,13,5,'#ead79c'),(52,30,12,'#dcd8cd'),(59,30,9,'#cfc9bb'),(54,-29,9,'#d9d2c2'),(-41,-19,8,'#e2cda2'),(-88,-14,14,'#ead9ae')]
FAM=['#e8dcbc','#e5d6b0','#ded6c6','#e9dfca','#d8d0c1','#ead7a2','#e4e0d6']
def wallcol(cx,cy,bid):
    for x,y,r,c in WALLS:
        if math.hypot(cx-x,cy-y)<r: return c
    return FAM[bid%len(FAM)]
SENATE=653186158; AUD=707225648; ARTS=1253601100; ENG=1195573086
name_h={'Afe Babalola Hall':1.5,'Main Auditorium':1.7,'Multipurpose Hall':1.7,'UNILAG New Hall':1.9,'Eni Njoku Hall, UNILAG':1.6,'ALiyu Makama Bida Hostel':1.6,'Erastus Akingola Hall':1.6,'MADhouse':1.2,'Honours Hall':2.0,'faculty of Arts':1.8,'High rise A':4.6,'High rise B':4.6,'High rise C':4.6}
done=0; foot=np.zeros((S,S),np.uint8)
def generic(p,t,bid):
    global done
    A=abs(area(p)); cx=sum(q[0] for q in p)/len(p); cy=sum(q[1] for q in p)/len(p)
    if not(X0<cx<X1 and Y0<cy<Y1) or A<.12: return
    if shore(cx,cy)<.2: return
    camp=inside((cx,cy),uni); cv2.fillPoly(foot,[np.array([px(q) for q in off(p,.25)],np.int32)],255)
    if bid in(SENATE,ARTS): return
    if bid==ENG: workshop(p); done+=1; return
    if t.get('building')=='stadium': return            # it is the running track, painted on the ground
    if t.get('building')=='grandstand':                # covered stand, facing the track (east)
        x0=min(q[0] for q in p); x1=max(q[0] for q in p); y0=min(q[1] for q in p); y1=max(q[1] for q in p); L=y1-y0; m_=(y0+y1)/2; n=8
        for i in range(n): X=x1-(i+.5)*(x1-x0)/n; box(X,m_,-.05,(x1-x0)/n+.005,L,.12+.10*i,'conc',0); box(X-.02,m_,.07+.10*i,.06,L*.96,.05,'green1',0)
        for k in range(8): Y=y0+.15+(L-.3)*k/7; beam((x0-.05,Y,0),(x0+.35,Y,1.55),.06,'maroon'); beam((x0+.3,Y,1.5),(x1+.35,Y,1.75),.045,'maroon')
        poly([(x0-.3,y0-.1,1.5),(x1+.5,y0-.1,1.82),(x1+.5,y1+.1,1.82),(x0-.3,y1+.1,1.5),(x0-.3,y0-.1,1.56),(x1+.5,y0-.1,1.88),(x1+.5,y1+.1,1.88),(x0-.3,y1+.1,1.56)],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'roof3'); done+=1; return
    lib=(abs(cx-58.9)<4 and abs(cy-25)<5 and A>15)
    if lib or bid==AUD: hero_slab(p,2.0 if lib else 1.9,lib); done+=1; return
    fl=int(t.get('building:levels') or 0); rnd=random.random
    rf=ROOF.get(bid,{}); rgb=rf.get('c') or random.choice([(.75,.74,.68),(.62,.62,.54),(.9,.72,.64),(.8,.78,.7),(.55,.55,.48)]); lin,kind=tint(rgb,bid); rc='r%d'%bid; C[rc]=lin; wc_='w%d'%bid; C[wc_]=hexc(wallcol(cx,cy,bid)); nm=t.get('name','')
    if not camp:
        h=.35+.3*(rnd()<.45)+.3*(rnd()<.12); bm=extr(p,-.05,h,wc_); bm.free(); (hip if len(p)==4 else pitched)(p,h,.14+.08*rnd(),rc); done+=1; return
    HOST={'UNILAG New Hall','Eni Njoku Hall, UNILAG','ALiyu Makama Bida Hostel'}; newh=nm in HOST or math.hypot(cx+26,cy-22)<13 and A>3
    h=name_h.get(nm) or (1.45 if newh else fl*.36 if fl else (.42 if A<2.2 else .78 if A<6 else 1.12 if A<16 else 1.3)); h*=random.uniform(.96,1.05)
    if newh and nm!='Unilag Cafeteria': C[rc]=hexc('#85776d')
    fh=.36; fl=max(1,int(round(h/fh)))
    if t.get('building')=='roof': bm=extr(off(p,.05),.45,.55,rc); emit(bm,rc); return
    bm=extr(p,-.05,h,wc_); emit(bm,rc); windows(p,0,fl,h/fl,gap=.34 if newh else .40 if A<30 else .46,wf=.42 if newh else .6)
    for f in range(1,fl): bm=extr(off(p,.045),h/fl*f-.03,h/fl*f+.02,'white' if bid%3 else 'maroonb'); bm.free()
    if kind=='metal' or newh or A<7: (hip if len(p)==4 and A<14 else pitched)(p,h,min(.55,.16+.05*math.sqrt(A)),rc)
    else:
        bm=extr(off(p,.06),h-.02,h+.09,wc_); emit(bm,rc); q=off(p,-.05); C[rc+'d']=tuple(x*.86 for x in lin); bm=extr(q,h+.02,h+.095,rc+'d'); emit(bm,rc)
        for _ in range(int(min(6,A/4))):
            a_=random.choice(p); b=(cx+(a_[0]-cx)*random.uniform(.2,.7),cy+(a_[1]-cy)*random.uniform(.2,.7))
            if inside(b,p):
                if rnd()<.5: cyl(b[0],b[1],h+.1,.10,.18,'black' if rnd()<.7 else 'steelw',seg=8)
                else: box(b[0],b[1],h+.1,.3,.22,.12,'conc2',0,rot=(0,0,rnd()*3))
    done+=1
def workshop(p):
    "Engineering: the long dark ridged workshop roof"
    bm=extr(p,-.05,.62,'conc'); emit(bm,'shedd'); windows(p,0,1,.62,gap=.5); cx,cy,w,d,a=rect_of(p); 
    if w<d: w,d=d,w; a+=PI/2
    u=Vector((math.cos(a),math.sin(a))); v=Vector((-u.y,u.x)); c=Vector((cx,cy)); n=int(w/.62)
    for i in range(n):
        t=-w/2+(i+.5)*w/n; run=None; m=int(d/.12)
        for j in range(m+2):
            q=c+u*t+v*(-d/2+j*d/m); ins=j<=m and inside((q.x,q.y),p)
            if ins and run is None: run=j
            if not ins and run is not None:
                if j-run>3:
                    A_=c+u*(t-w/n*.5)+v*(-d/2+run*d/m); B_=c+u*(t-w/n*.5)+v*(-d/2+(j-1)*d/m); e=u*(w/n*.98); r_=u*(w/n*.72)
                    poly([(A_.x,A_.y,.63),(B_.x,B_.y,.63),(B_.x+e.x,B_.y+e.y,.63),(A_.x+e.x,A_.y+e.y,.63),(A_.x+r_.x,A_.y+r_.y,.90),(B_.x+r_.x,B_.y+r_.y,.90)],[(1,0,4,5),(3,2,5,4),(0,3,4),(2,1,5)],'shed')
                run=None
def arts():
    "Faculty of Arts: twin slabs, green metal roofs, orange gable ends, cream honeycomb of window boxes"
    p=[q for q in B0 if q[2]==ARTS][0][0]; cx,cy,w,d,a=rect_of(p)
    if w<d: w,d=d,w; a+=PI/2
    M0=K.B.M; K.B.M=Matrix.Translation((cx,cy,0))@Matrix.Rotation(a,4,'Z'); L=w*.98; F=6; fh=.33; H=.34+F*fh; bw=d*.29
    for s_ in(-1,1):
        Y=s_*(d/2-bw/2); box(0,Y,.34,L-.06,bw-.14,H-.34,'win',0); box(0,Y,0,L-.3,bw-.35,.36,'concd',0)
        for x in(-1,1): box(x*(L/2-.03),Y,.0,.09,bw+.02,H+.02,'orangeb',0)
        n=int(L/.36)
        for k in range(n+1): 
            x=-L/2+L*k/n
            for q in(-1,1): box(x,Y+q*(bw/2-.05),.34,.055,.13,H-.34,'creamh',0)
            if k%3==0: box(x,Y+bw/2-.12,0,.07,.07,.36,'creamh',0); box(x,Y-bw/2+.12,0,.07,.07,.36,'creamh',0)
        for f_ in range(F+1):
            for q in(-1,1):
                box(0,Y+q*(bw/2-.05),.34+f_*fh-.035,L,.15,.07,'creamh',0)
                if f_<F: box(0,Y+q*(bw/2-.065),.34+f_*fh,L,.05,.10,'white',0)
        poly([(-L/2-.08,Y-bw/2-.10,H),(L/2+.08,Y-bw/2-.10,H),(L/2+.08,Y+bw/2+.10,H),(-L/2-.08,Y+bw/2+.10,H),(-L/2-.08,Y,H+.16),(L/2+.08,Y,H+.16)],[(0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4),(3,2,1,0)],'artsg')
        for k in range(int(L/.3)): x=-L/2+(k+.5)*.3; beam((x,Y-bw/2-.1,H+.008),(x,Y,H+.168),.008,'artsd',4); beam((x,Y+bw/2+.1,H+.008),(x,Y,H+.168),.008,'artsd',4)
    for x in(-.22,.12,.40): box(x*L,0,.3,1.0,d-2*bw+.2,H-.5,'maroonb',0); box(x*L,0,H-.22,1.1,d-2*bw+.2,.06,'artsd',0); box(x*L,0,H-.16,.5,.3,.14,'conc',0)
    K.B.M=M0
def hero_slab(p,h,lib):
    "McMillan concrete: deep roof slab floating over tall fins"
    q=off(p,-.45); bm=extr(p,-.05,.28,'conc2'); emit(bm,'conc'); bm=extr(q,.28,h-.3,'glass'); bm.free()
    if area(q)<0: q=q[::-1]
    for i in range(len(q)):
        a,b=Vector(q[i]),Vector(q[(i+1)%len(q)]); L=(b-a).length; n=max(1,int(L/(.34 if lib else .75))); u=(b-a).normalized(); nn=Vector((u.y,-u.x)); ang=math.atan2(u.y,u.x)
        for k in range(n+1): c=a+u*(L*k/n)+nn*.12; box(c.x,c.y,.28,.09 if lib else .2,.26,h-.55,'gold' if not lib and k%1==0 else 'conc',.01,rot=(0,0,ang))
    bm=extr(p,h-.34,h,'conc2'); emit(bm,'concd'); bm=extr(off(p,.12),h-.06,h+.03,'conc'); emit(bm,'roof3'); cx,cy,w,d,a=rect_of(p); box(cx,cy,h,w*.45,d*.4,.3,'conc',.03,rot=(0,0,a))
def senate():
    p=[q for q in B0 if q[2]==SENATE][0][0]; cx,cy,w,d,a=rect_of(p); bm=extr(p,-.05,.7,'conc'); emit(bm,'concd'); windows(p,.0,2,.34,gap=.36); bm=extr(off(p,.10),.66,.78,'cream'); emit(bm,'concd')
    M0=K.B.M; base=(48.5,17.9); ang=a if abs(math.cos(a))>.7 else a+PI/2; K.B.M=Matrix.Translation((*base,.0))@Matrix.Rotation(ang,4,'Z'); fh=.40; T=0
    def tower(X,Y,W,D,F,z0=.55):
        H=F*fh; box(X,Y,z0,W-.30,D-.30,H,'winr',.0)
        for f in range(F+1): box(X,Y,z0+f*fh-.02,W-.10,D-.10,.045,'cream',.0)
        for s in(-1,1):
            for ax,L,O in((0,W,D/2),(1,D,W/2)):
                n=int(L/.155)
                for k in range(n+1):
                    t=-L/2+.06+(L-.12)*k/n; P=(X+t,Y+s*(O-.05)) if ax==0 else (X+s*(O-.05),Y+t); box(P[0],P[1],z0,.028 if ax==0 else .10,.10 if ax==0 else .028,H,'cream' if k%4==0 else 'rustb',0)
                for f in range(F):
                    for k in range(n):
                        if (k*5+f*3+k//4)%7<4:
                            t=-L/2+.06+(L-.12)*(k+.5)/n; z=z0+f*fh+.05+.09*((k+f)%2); P=(X+t,Y+s*(O-.01)) if ax==0 else (X+s*(O-.01),Y+t); box(P[0],P[1],z,.13 if ax==0 else .05,.05 if ax==0 else .13,.15,'rustb' if (k+f)%5 else 'cream',0)
                for t in(-L/2+.02,0,L/2-.02): P=(X+t,Y+s*(O+.02)) if ax==0 else (X+s*(O+.02),Y+t); box(P[0],P[1],0,.13,.13,H+z0+.1,'cream',.01)
        box(X,Y,z0+H,W+.10,D+.10,.26,'cream',.02); box(X,Y,z0+H+.24,W-.1,D-.1,.04,'concd',0); return z0+H
    t1=tower(-.75,.55,2.15,2.0,13); t2=tower(.72,-.45,2.15,2.0,10); box(-.35,.8,t1+.2,1.15,1.2,.62,'cream',.02); box(-.35,.8,t1+.62,1.17,.5,.07,'win',0)
    beam((-.6,.9,t1+.8),(-.6,.9,t1+2.0),.018,'red'); beam((.3,.5,t1+.3),(.3,.5,t1+1.0),.012,'white'); beam((1.2,-.3,t2+.2),(1.2,-.3,t2+1.3),.015,'white')
    cyl(-1.0,-1.55,0,.95,1.35,'creamw',seg=28); [box(-1.0+.96*math.cos(q),-1.55+.96*math.sin(q),.25,.05,.22,.8,'rustb',0,rot=(0,0,q)) for q in [i*PI/7 for i in range(14)]]; box(-1.0,-1.55,1.32,2.5,2.2,.26,'cream',.02); [box(-1.0+x*1.15,-1.55+y*1.0,0,.14,.14,1.34,'cream',.01) for x in(-1,1) for y in(-1,1)]
    sign_text('SENATE HOUSE',-1.0,-2.67,1.39,.17,'rustb')
    K.B.M=M0; return base[0],base[1],t1
def mosque():
    x,y=-45.8,13.7; cyl(x,y,.7,.85,.25,'tan',seg=24); ball(x,y,.92,.80,'artsg',(1,1,.62),3); M0=K.B.M; K.B.M=Matrix.Translation((-46.9,11.6,0))@Matrix.Rotation(.55,4,'Z')
    box(0,0,0,.72,.72,2.3,'tan',.02); [box(sx*.25,sy*.25,0,.24,.24,2.55,'tan2',.01) for sx in(-1,1) for sy in(-1,1)]; box(0,0,2.3,.52,.52,.75,'tan',.02)
    for q in range(4):
        for k in(-1,0,1): box(math.cos(q*PI/2)*.265-math.sin(q*PI/2)*k*.13,math.sin(q*PI/2)*.265+math.cos(q*PI/2)*k*.13,2.4,.02 if q%2==0 else .06,.06 if q%2==0 else .02,.45,'win',0)
    ball(0,0,3.05,.25,'artsg',(1,1,.7),3); beam((0,0,3.2),(0,0,4.0),.014,'steelw')
    box(-1.5,.3,0,2.3,1.3,.85,'tan',.02); hipq=[(-2.7,-.4,.85),(-.3,-.4,.85),(-.3,1.0,.85),(-2.7,1.0,.85),(-2.2,.3,1.1),(-.8,.3,1.1)]; poly(hipq,[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],'teal'); K.B.M=M0
def tents():
    for x,y,r,q in((59.2,-5.6,1.5,.35),(63.3,-4.2,1.45,.35)):
        P=[(x+r*math.cos(q+k*PI/2),y+r*math.sin(q+k*PI/2)) for k in range(4)]; poly([(a,b,.55) for a,b in P]+[(x,y,1.75)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],'white'); [beam((a,b,0),(a,b,.55),.03,'steelw') for a,b in P]
def jaja_sign():
    x,y,a=42.8,-13.6,.5; M0=K.B.M; K.B.M=Matrix.Translation((x,y,0))@Matrix.Rotation(a,4,'Z'); [beam((s*.13,0,0),(s*.13,0,.36),.010,'dark') for s in(-1,1)]; box(0,0,.30,.50,.03,.30,'signr',.005); sign_text('KING JAJA HALL',0,-.018,.36,.045,'white'); K.B.M=M0
def gate(x,y,ang):
    M0=K.B.M; K.B.M=Matrix.Translation((x,y,0))@Matrix.Rotation(ang,4,'Z')
    def prism(pts,y0,y1,col): n=len(pts); poly([(a,y0,b) for a,b in pts]+[(a,y1,b) for a,b in pts],[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],col)
    for s in(-1,1):
        prism([(s*.10,0),(s*.46,0),(s*.46,1.16),(s*.155,.82),(s*.155,.60),(s*.0,.60),(s*.0,0)],-.10,.10,'gateg')
        prism([(s*.20,0),(s*.475,0),(s*.475,.58)],-.115,.115,'gatem')
        for k,d in enumerate((0,.20)):
            X=s*(2.05+.0*k); poly([(X-.045,d-.09,0),(X+.045,d-.09,0),(X+.045,d+.07,0),(X-.045,d+.07,0),(X-.045,d-.09,.98),(X+.045,d-.09,.98),(X+.045,d+.07,1.22),(X-.045,d+.07,1.22)],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7),(3,2,1,0)],'gateg')
        for z in(.25,.42,.59,.76): box(s*2.05,.09,z,.07,.12,.05,'gatem',0)
        N_=14; A0=(s*.44,.88); A1=(s*2.0,.70)
        for y_ in(-.07,.07):
            for dz in(0,-.075): beam((A0[0],y_,A0[1]+dz),(A1[0],y_,A1[1]+dz),.008,'dark',5)
            for k in range(N_): t=k/N_; t2=(k+1)/N_; f=lambda t:A0[0]+(A1[0]-A0[0])*t; g_=lambda t:A0[1]+(A1[1]-A0[1])*t; beam((f(t),y_,g_(t)-(0 if k%2 else .075)),(f(t2),y_,g_(t2)-(.075 if k%2 else 0)),.005,'dark',4)
        for k in range(N_+1): t=k/N_; beam((A0[0]+(A1[0]-A0[0])*t,-.07,A0[1]+(A1[1]-A0[1])*t),(A0[0]+(A1[0]-A0[0])*t,.07,A0[1]+(A1[1]-A0[1])*t),.005,'dark',4)
        poly([(A0[0],-.085,A0[1]+.012),(A1[0],-.085,A1[1]+.012),(A1[0],.085,A1[1]+.012),(A0[0],.085,A0[1]+.012)],[(0,1,2,3)],'steelw')
        beam((s*.42,-.02,.86),(s*.12,-.02,.60),.008,'dark',5)
        for k in range(9): x_=s*(.72+.14*k); beam((x_,0,0),(x_,0,.16),.004,'steelw',4)
        beam((s*.72,0,.16),(s*1.84,0,.16),.004,'steelw',4)
    for f in(-1,1):
        cyl(0,f*.030,.73,.135,.03,'white',seg=48,rot=(PI/2,0,0),smooth=False); y=f*.068
        def flat_(P,col,k): poly([(px_,y+f*.001*k,.73+pz_) for px_,pz_ in P],[tuple(range(len(P)))],col)
        cr=lambda r,a0,a1,n=26:[(r*math.cos(a0+(a1-a0)*i/n),r*math.sin(a0+(a1-a0)*i/n)) for i in range(n+1)]
        flat_(cr(.106,0,2*PI),'green1',1); flat_(cr(.098,0,PI),'sky',2); flat_(cr(.098,PI,2*PI),'crestb',2); flat_(cr(.034,0,PI),'gold',3)
        for q in range(5): a_=PI*(q+.5)/5; flat_([(.040*math.cos(a_-.10),.040*math.sin(a_-.10)),(.074*math.cos(a_),.074*math.sin(a_)),(.040*math.cos(a_+.10),.040*math.sin(a_+.10))],'gold',3)
        flat_([(0,-.004),(.066,.010),(.066,-.030),(0,-.044),(-.066,-.030),(-.066,.010)],'white',4); flat_([(-.0015,-.004),(.0015,-.004),(.0015,-.044),(-.0015,-.044)],'dark',5)
        for q in(-.060,-.074,-.087): flat_([(-.05-q*.2,q),(.05+q*.2,q),(.05+q*.2,q+.005),(-.05-q*.2,q+.005)],'white',4)
        box(0,f*.115,.505,.64,.02,.062,'white',.002)
    sign_text('UNIVERSITY of LAGOS',0,-.128,.522,.050,'dark')
    M2=K.B.M; K.B.M=M2@Matrix.Rotation(PI,4,'Z'); sign_text('UNIVERSITY of LAGOS',0,-.128,.522,.050,'dark'); K.B.M=M2
    K.B.M=M0
def bridge():
    pts=sorted({(round(a,1),round(b,1)) for w in ways(lambda t:t.get('name')=='Third Mainland Bridge') for a,b in [xy(p) for p in w['geometry']]},key=lambda q:q[1]); return pts
K.B.acc=Acc(); K.B.M=Matrix()
for p,t,i in B0: generic(p,t,i)
arts(); mosque(); tents(); jaja_sign(); sc_=senate(); GX,GY=-101.5,-2.4; gate(GX,GY,PI/2+.06)
br=bridge(); print('bridge',br[:2],br[-2:],'buildings',done,'senate',sc_)
# Third Mainland Bridge on the horizon, following its real line
_by=np.array([q[1] for q in br]);_bx=np.array([q[0] for q in br])
def brx(y):
    w=np.exp(-((_by-y)/14)**2)+1e-9; return float((w*_bx).sum()/w.sum())
json.dump(dict(senate=sc_,gate=(GX,GY)),open('marks.json','w'))
# pool, stands
for w in ways(lambda t:t.get('name')=='Swimming Pool Facility'):
    cx,cy,ww,d,a=rect_of([xy(q) for q in w['geometry']]); box(cx,cy,0,ww*.55,d*.55,.06,'pool',0,rot=(0,0,a))
town=mesh_of(K.B.acc,'Campus'); print('campus verts',len(town.data.vertices),'tris',sum(len(p.vertices)-2 for p in town.data.polygons))
# ---- ground picture: roads, grass, paths, shoreline
G=4096; f=G/MX; pg=lambda p:(int(round((p[0]+MX/2)*f*16)),int(round((p[1]+MX/2)*f*16)))
rng=np.random.default_rng(5)
def noise(n,o=4):
    a=np.zeros((G,G),np.float32); k=1.;t=0
    for i in range(o): a+=k*cv2.resize(rng.random((n*2**i+3,)*2).astype(np.float32),(G,G),interpolation=cv2.INTER_CUBIC); t+=k; k*=.55
    return a/t
n1,n2=noise(24),noise(160,3); sdG=cv2.resize(sd,(G,G)); H_=lambda h:np.array([int(h[i:i+2],16)/255 for i in(5,3,1)],np.float32)
ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1)); im=np.empty((G,G,3),np.float32); im[:]=H_('#7fae55')
def mixc(col,m): im[:]=im+(H_(col)-im)*m[...,None]
mixc('#5f9445',ss(.45,.58,n1)); mixc('#a8b965',ss(.56,.7,n2)*.6)
um=np.zeros((G,G),np.uint8); cv2.fillPoly(um,[np.array([pg(p) for p in uni],np.int32)],255,cv2.LINE_AA,4); um=cv2.GaussianBlur(um,(0,0),14).astype(np.float32)/255; mixc('#c4b491',(1-um)*.72)
ft=cv2.GaussianBlur(cv2.resize(foot,(G,G)),(0,0),5).astype(np.float32)/255; mixc('#d6cbb4',ft*.85)
up=lambda a:cv2.resize(a,(G,G),interpolation=cv2.INTER_LINEAR)
CV=up(cv2.GaussianBlur(cov.astype(np.float32),(0,0),10)); im+= (H_('#6f8f4a')-im)*(CV*.8)[...,None]
mixc('#31502a',up(forest)*.92); mixc('#b99b72',up(bare)*.85); mixc('#8f8c86',up(paved)*.72); mm=up(marsh); mixc('#5f8a3c',mm); mixc('#47702f',mm*ss(.45,.6,n1)*.8); mixc('#86a552',mm*ss(.58,.7,n2)*.5)
def stroke(kinds,wd,col,un=None):
    m=np.zeros((G,G),np.uint8)
    for w in ways(lambda t:t.get('highway') in kinds): cv2.polylines(m,[np.array([pg(xy(p)) for p in w['geometry']],np.int32)],False,255,max(1,int(wd*f)),cv2.LINE_AA,4)
    mixc(col,m.astype(np.float32)/255); return m
main_=('secondary','tertiary','primary','secondary_link','tertiary_link'); side=('residential','unclassified'); serv=('service',); foot_=('footway','path','track')
stroke(foot_,.35,'#e6d8b8'); stroke(serv,.62,'#d9cfba'); stroke(side,.82,'#e2dac8'); stroke(main_,1.25,'#efe8d6'); stroke(serv,.44,'#7b7a7a'); stroke(side,.6,'#65666c'); stroke(main_,.98,'#4d4e55')
m=np.zeros((G,G),np.uint8)
for w in ways(lambda t:t.get('highway') in main_):
    P=[np.array(xy(p)) for p in w['geometry']]
    for a,b in zip(P,P[1:]):
        L=np.linalg.norm(b-a); k=0.
        while k<L: cv2.line(m,pg(a+(b-a)*k/L),pg(a+(b-a)*min(L,k+.5)/L),255,1,cv2.LINE_AA,4); k+=1.1
mixc('#f3ead2',m.astype(np.float32)/255*.9)
for w in ways(lambda t:t.get('leisure') in('pitch','track') or t.get('building')=='stadium'):
    m=np.zeros((G,G),np.uint8); q=[xy(p) for p in w['geometry']]; cv2.fillPoly(m,[np.array([pg(p) for p in q],np.int32)],255,cv2.LINE_AA,4); mixc('#5aa04c' if abs(area(q))>60 else '#c9673f',m.astype(np.float32)/255*.9); m[:]=0; cv2.polylines(m,[np.array([pg(p) for p in q],np.int32)],True,255,2,cv2.LINE_AA,4); mixc('#f7f2e2',m.astype(np.float32)/255)
for w in ways(lambda t:t.get('building')=='stadium'):
    q=[xy(p) for p in w['geometry']]; P_=lambda o:np.array([pg(p) for p in off(q,o)],np.int32)
    m=np.zeros((G,G),np.uint8); cv2.fillPoly(m,[P_(0)],255,cv2.LINE_AA,4); mixc('#c4502f',m.astype(np.float32)/255)
    m[:]=0; cv2.fillPoly(m,[P_(-1.0)],255,cv2.LINE_AA,4); mixc('#5c9a45',m.astype(np.float32)/255); m[:]=0
    for i in range(9): cv2.polylines(m,[P_(-.122*i)],True,255,1,cv2.LINE_AA,4)
    mixc('#f7f2e2',m.astype(np.float32)/255*.9)
mixc('#a99a72',(1-ss(.1,.7,sdG+(n2-.5)*.6))*(1-np.clip(mm*2,0,1))*.8); mixc('#6f9c8e',1-ss(-1.5,-.1,sdG)); im*=(1+(n2-.5)*.10)[...,None]
cv2.imwrite('ground.png',cv2.resize((np.clip(im,0,1)*255).astype(np.uint8),(4096,4096))[::-1])
# ---- ground mesh
n=230;a=Acc(); xs=[-MX/2+MX*i/n for i in range(n+1)]; a.v=[(x,y,gz(x,y)) for y in xs for x in xs]; a.f=[[j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i] for j in range(n) for i in range(n)]; m=len(a.f); a.c=[(.8,)*3]*m;a.g=[0]*m;a.s=[True]*m;a.sw=[0]*len(a.v); ground=mesh_of(a,'Ground')
uv=ground.data.uv_layers.new(name='Light'); 
for l in ground.data.loops: c=ground.data.vertices[l.vertex_index].co; uv.data[l.index].uv=((c.x+MX/2)/MX,(c.y+MX/2)/MX)
# ---- trees: thick where the campus is green, along roads, never on tarmac or roofs
rd=np.zeros((S,S),np.uint8)
for w in ways(lambda t:'highway' in t): cv2.polylines(rd,[np.array([px(xy(p)) for p in w['geometry']],np.int32)],False,255,9 if w['tags']['highway'] in main_ else 6)
for w in ways(lambda t:t.get('leisure') in('pitch','track')): cv2.fillPoly(rd,[np.array([px(xy(p)) for p in w['geometry']],np.int32)],255)
rd|=cv2.dilate(foot,np.ones((5,5),np.uint8)); TR=[]; grid=set(); 
for _ in range(260000):
    x,y=random.uniform(X0,X1),random.uniform(Y0,Y1); a_,b_=px((x,y)); d=shore(x,y)
    fo=forest[b_,a_]; ma=marsh[b_,a_]
    if rd[b_,a_] or d<.5 or (ma>.5 and random.random()>.012): continue
    c_=inside((x,y),uni)
    if random.random()>(fo*.95+.02 if cov[b_,a_] else .3 if c_ else .06): continue
    s=random.uniform(.6,1.35)*(.55 if ma>.5 else 1.); key=(int(x/(.62*s)),int(y/(.62*s)))
    if key in grid: continue
    grid.add(key); TR.append((x,y,s,random.random()<(.10 if fo<.5 else .03)))
    if len(TR)>=11000: break
print('trees',len(TR)); json.dump([[round(x,2),round(y,2),round(s,2),int(p)] for x,y,s,p in TR],open('trees.json','w'))
K.B.acc=Acc()
for x,y,s,pl in TR:
    if pl:
        h=s*1.5; beam((x,y,0),(x+.12,y,h),.035,'bark',5)
        for k in range(7): q=k/7*6.28+x; poly([(x+.12,y,h),(x+.12+.32*math.cos(q-.25),y+.32*math.sin(q-.25),h+.10),(x+.12+.72*math.cos(q),y+.72*math.sin(q),h-.22),(x+.12+.32*math.cos(q+.25),y+.32*math.sin(q+.25),h+.10)],[(0,1,2,3)],random.choice(['green2','green1']))
    else:
        cyl(x,y,0,.045*s,.35*s,'bark',.03*s,seg=5); g=random.choice(['green1','green2','green3','green1'])
        for k in range(3): q=k*2.1+x*3; r=0 if k==0 else .22*s; ball(x+r*math.cos(q),y+r*math.sin(q),(.62+.14*(k==0))*s,(.42 if k==0 else .3)*s,g,(1,1,.78),1,lump=.10,jit=.12)
trees=mesh_of(K.B.acc,'Trees'); print('tree tris',sum(len(p.vertices)-2 for p in trees.data.polygons))
def mat(name,tex=None):
    M=bpy.data.materials.new(name); M.use_nodes=True; N=M.node_tree.nodes; L=M.node_tree.links; N.clear(); o=N.new('ShaderNodeOutputMaterial'); d=N.new('ShaderNodeBsdfDiffuse'); e=N.new('ShaderNodeEmission'); add=N.new('ShaderNodeAddShader')
    if tex: c=N.new('ShaderNodeTexImage'); c.image=bpy.data.images.load(tex); c.image.pack()
    else: c=N.new('ShaderNodeVertexColor'); c.layer_name='Col'
    L.new(c.outputs[0],d.inputs[0]); g=N.new('ShaderNodeAttribute'); g.attribute_name='Glow'; v=N.new('ShaderNodeValue'); v.name='GlowAmt'; v.outputs[0].default_value=0; mu=N.new('ShaderNodeMath'); mu.operation='MULTIPLY'
    L.new(g.outputs['Fac'],mu.inputs[0]);L.new(v.outputs[0],mu.inputs[1]);L.new(mu.outputs[0],e.inputs[1]); e.inputs[0].default_value=(1,.62,.28,1); L.new(d.outputs[0],add.inputs[0]);L.new(e.outputs[0],add.inputs[1]);L.new(add.outputs[0],o.inputs[0]); b=N.new('ShaderNodeTexImage'); b.name='BakeTarget'; return M
pm=mat('Paint'); town.data.materials.append(pm); trees.data.materials.append(pm); ground.data.materials.append(mat('GroundPaint','/home/claude/uw/ground.png'))
# bridge + water for the picture
K.B.acc=Acc()
print('bridge x',[round(brx(v)) for v in(-80,-40,0,40,80,160,240)])
for k in range(-70,72): y=k*4.; x=brx(y); box(x,y,.55,1.3,4.02,.16,'conc',0,rot=(0,0,0)); [box(x+s*.4,y,-1,.16,.3,1.6,'conc2',0) for s in(-1,1)]
bo=mesh_of(K.B.acc,'Bridge'); bo.data.materials.append(pm)
bpy.ops.mesh.primitive_plane_add(size=1800,location=(0,0,-.34)); wo=bpy.context.object; wo.name='Water'; M=bpy.data.materials.new('Water'); M.use_nodes=True; p=M.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=(*hexc('#1d6f86'),1); p.inputs['Roughness'].default_value=.14
nt=M.node_tree; ns=nt.nodes.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=900; bu=nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.12; nt.links.new(ns.outputs[0],bu.inputs['Height']); nt.links.new(bu.outputs[0],p.inputs['Normal']); wo.data.materials.append(M)
sc=bpy.context.scene; sun=bpy.data.objects.new('Sun',bpy.data.lights.new('Sun','SUN')); sc.collection.objects.link(sun)
wd=bpy.data.worlds.new('Sky'); sc.world=wd; wd.use_nodes=True; N=wd.node_tree.nodes; L=wd.node_tree.links; bg=N['Background']; tc=N.new('ShaderNodeTexCoord'); sx=N.new('ShaderNodeSeparateXYZ'); r=N.new('ShaderNodeValToRGB'); r.name='Sky'; r.color_ramp.elements[1].position=.45; L.new(tc.outputs['Generated'],sx.inputs[0]); L.new(sx.outputs[2],r.inputs[0]); L.new(r.outputs[0],bg.inputs[0])
cam=bpy.data.objects.new('Camera',bpy.data.cameras.new('Camera')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.clip_end=1500
def light(az,el,c,s,z,h,st,glow=0):
    a_,e_=math.radians(az),math.radians(el); d=Vector((math.cos(a_)*math.cos(e_),math.sin(a_)*math.cos(e_),math.sin(e_))); sun.rotation_euler=d.to_track_quat('Z','Y').to_euler(); sun.data.color=c; sun.data.energy=s; sun.data.angle=math.radians(1.2); el_=N['Sky'].color_ramp.elements; el_[0].color=(*h,1); el_[1].color=(*z,1); bg.inputs[1].default_value=st
    for m_ in(pm,bpy.data.materials['GroundPaint']): m_.node_tree.nodes['GlowAmt'].outputs[0].default_value=glow
def shot(p,q,name,lens=50,x=1500,y=900,s=40):
    cam.location=p; cam.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler(); cam.data.lens=lens; sc.render.engine='CYCLES'; sc.cycles.samples=s; sc.cycles.use_denoising=True; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.render.resolution_x,sc.render.resolution_y=x,y; sc.render.image_settings.file_format='JPEG'; sc.render.filepath='/home/claude/uw/'+name; bpy.ops.render.render(write_still=True)
light(160,38,(1,.88,.68),4.2,(.16,.36,.85),(.72,.84,.98),.9)
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/uw/campus.blend',compress=True)
if 'shots' in sys.argv:
    shot((14,33,13),(50,14,-1),'n1.jpg',30,1200,800,40); shot((-2,56,30),(-24,19,0),'n2.jpg',42,1200,760,32); shot((-78,-12,17),(-46,12,0),'n3.jpg',36,1200,760,32)
