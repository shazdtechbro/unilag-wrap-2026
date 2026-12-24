# Characters (with swinging limbs) and the clockwork inside the tower. Limb id travels in the Sway channel.
import math, random, numpy as np, bpy
import town as T
from mathutils import Matrix, Vector
PI=math.pi; LL,LR,AL,AR,HD=.2,.4,.6,.8,1.0
T.C.update({k:T.hexc(v) for k,v in dict(sk1='#5a3420',sk2='#7a4a2c',sk3='#93603a',sk4='#402417',jean='#2c4a78',khaki='#b08a52',char='#2b2d33',shoe='#f2efe8',brass='#d99a2b',brass2='#b8791c',steel2='#8f9aa3',plank='#8a5a35',plank2='#6f4426',ink='#141316',lip='#7c2f2a',hair='#17110f',scarf1='#1d7f7a',scarf2='#d9493a').items()})
def character(shirt='coral',legs='jean',skin='sk2',hair='low',extra=None,sit=False,hatc='yellow'):
    J=dict(jit=0)
    for s,c in((-1,LL),(1,LR)):
        k=0 if sit else c
        if sit:
            T.beam((s*.075,0,.25),(s*.085,.27,.25),.066,legs,10,sway=0,**J); T.ball(s*.085,.27,.25,.066,legs,sway=0,**J); T.beam((s*.085,.27,.25),(s*.085,.28,.05),.056,legs,10,sway=0,**J); T.ball(s*.085,.32,.035,.06,'shoe',(.85,1.45,.62),sway=0,**J)
        else:
            T.beam((s*.075,0,.36),(s*.078,0,.05),.062,legs,10,sway=k,**J); T.ball(s*.078,.035,.036,.06,'shoe',(.85,1.45,.62),sway=k,**J)
    z=.22 if sit else .33
    T.cyl(0,0,z,.148,.33,shirt,.112,seg=18,b=.035,**J); T.cyl(0,0,z-.01,.146,.05,legs,seg=18,b=.012,**J); T.cyl(0,0,z+.32,.05,.06,skin,seg=10,**J)
    sh=z+.285
    for s,c in((-1,AL),(1,AR)):
        T.ball(s*.125,0,sh,.052,shirt,sway=c,**J); T.beam((s*.13,0,sh),(s*.185,.01,sh-.12),.047,shirt,10,sway=c,**J); T.beam((s*.18,.01,sh-.11),(s*.205,.03,sh-.235),.036,skin,10,sway=c,**J); T.ball(s*.208,.033,sh-.255,.046,skin,sway=c,**J)
    h=z+.53; K=dict(sway=HD,jit=0)
    T.ball(0,0,h,.178,skin,(1,.96,1.03),3,**K)
    for s in(-1,1):
        T.ball(s*.172,-.01,h-.01,.036,skin,(.6,1,1.2),**K); T.ball(s*.062,.158,h+.018,.0235,'ink',(1,.55,1.45),2,**K); T.ball(s*.062+.008,.171,h+.034,.0075,'white',sub=1,**K); T.beam((s*.035,.163,h+.075),(s*.088,.150,h+.078),.0075,'hair',6,**K)
    T.ball(0,.176,h-.022,.019,skin,(1.15,.7,.8),**K)
    pts=[(math.sin(a)*.052,.166-.010*abs(math.sin(a)),h-.045-.030*math.cos(a)) for a in np.linspace(-1.05,1.05,6)]
    for a,b in zip(pts,pts[1:]): T.beam(a,b,.0085,'lip',6,**K)
    if hair in('low','bun','braids'): T.ball(0,-.022,h+.028,.182,'hair',(1.0,.98,1.0),3,**K)
    if hair=='afro':
        for k in range(16): a=k*2.4; e=.25+1.15*(k/16); T.ball(.115*math.cos(a)*math.cos(e),-.05+.115*math.sin(a)*math.cos(e),h+.07+.12*math.sin(e),.118,'hair',sub=2,**K)
    if hair=='bun': T.ball(0,-.05,h+.215,.078,'hair',**K); T.cyl(0,-.045,h+.155,.06,.03,'yellow',seg=12,**K)
    if hair=='braids':
        for k in range(9): a=PI+ (k-4)*.33+PI/2-PI/2; x,y=.165*math.sin((k-4)*.42),-.165*math.cos((k-4)*.42); T.beam((x,y,h+.06),(x*1.1,y*1.08,h-.24),.021,'hair',6,**K); T.ball(x*1.1,y*1.08,h-.25,.02,'yellow' if k%2 else 'coral',sub=1,**K)
    if hair=='cap': T.ball(0,-.012,h+.05,.187,hatc,(1,1,.88),3,**K); T.box(0,.185,h+.055,.24,.17,.022,hatc,.01,rot=(-.08,0,0),**K); T.ball(0,-.012,h+.213,.02,hatc,sub=1,**K)
    if hair=='scarf': T.ball(0,-.03,h+.012,.196,hatc,(1.0,.98,1.06),3,**K); T.cyl(0,-.015,h-.29,.185,.17,hatc,.13,seg=18,b=.03,**K)
    if hair=='straw': T.ball(0,-.022,h+.028,.182,'hair',sub=2,**K); T.cyl(0,-.01,h+.10,.30,.02,'sand',seg=24,**K); T.cyl(0,-.01,h+.11,.165,.12,'sand',.13,seg=20,b=.02,**K); T.cyl(0,-.01,h+.112,.17,.03,'coral',.166,seg=20,**K)
    if extra=='bag': T.box(0,-.17,z+.05,.23,.12,.27,'yellow',.045,seg=2,**J); T.box(0,-.235,z+.07,.16,.03,.12,'black',.02,**J)
    if extra=='bag2': T.box(0,-.17,z+.05,.23,.12,.27,'teal',.045,seg=2,**J); T.box(0,-.235,z+.07,.16,.03,.12,'cream',.02,**J)
    if extra=='phones':
        for s in(-1,1): T.cyl(s*.17,-.005,h,.05,.035,'red',seg=14,rot=(0,s*PI/2,0),**K)
        for k in range(8):
            a,b=PI*k/8,PI*(k+1)/8; T.beam((.19*math.cos(a),-.005,h+.205*math.sin(a)),(.19*math.cos(b),-.005,h+.205*math.sin(b)),.012,'black',6,**K)
    if extra=='book': T.box(.17,.10,sh-.27,.03,.17,.21,'coral',.006,sway=AR,**J); T.box(.17,.105,sh-.262,.022,.165,.195,'white',.0,sway=AR,**J)
CAST=dict(
 P0=dict(shirt='yellow',legs='jean',skin='sk2',hair='afro',extra='bag2'), P1=dict(shirt='white',legs='khaki',skin='sk1',hair='low',extra='bag'), P2=dict(shirt='coral',legs='char',skin='sk3',hair='bun',extra='book'),
 P3=dict(shirt='sky',legs='jean',skin='sk4',hair='cap',hatc='red'), P4=dict(shirt='lilac',legs='plum',skin='sk2',hair='scarf',hatc='scarf1',extra='bag'), P5=dict(shirt='mint',legs='khaki',skin='sk1',hair='braids'), P6=dict(shirt='orange',legs='char',skin='sk3',hair='low',extra='phones'),
 P7=dict(shirt='white',legs='char',skin='sk1',hair='straw'),
 S0=dict(shirt='lime',legs='jean',skin='sk2',hair='afro',sit=True), S1=dict(shirt='yellow',legs='khaki',skin='sk4',hair='low',extra='phones',sit=True), S2=dict(shirt='pink',legs='jean',skin='sk3',hair='braids',sit=True), S3=dict(shirt='sky',legs='char',skin='sk1',hair='cap',hatc='yellow',sit=True))
def gear(r,n,th,col,col2,hole=.0,spokes=5):
    """axis along y, centred at origin"""
    M0=T.B.M; T.B.M=M0@Matrix.Rotation(PI/2,4,'X')
    m=48; ri=max(hole,r*.72); vs=[];fs=[]
    for i in range(m):
        a=2*PI*i/m; c,s=math.cos(a),math.sin(a); vs+=[(r*.9*c,r*.9*s,th/2),(ri*c,ri*s,th/2),(r*.9*c,r*.9*s,-th/2),(ri*c,ri*s,-th/2)]
    for i in range(m): a=i*4;b=((i+1)%m)*4; fs+=[(a,b,b+1,a+1),(a+2,a+3,b+3,b+2),(a,a+2,b+2,b),(a+1,b+1,b+3,a+3)]
    T.poly(vs,fs,col,jit=0)
    for k in range(n): a=2*PI*k/n; T.box(r*.95*math.cos(a),r*.95*math.sin(a),-th/2,r*.16,2*PI*r/n*.5,th,col,.004,rot=(0,0,a),jit=0)
    if not hole:
        T.cyl(0,0,-th*.8,r*.2,th*1.6,col2,seg=20,jit=0); T.cyl(0,0,th*.8,r*.09,th*.5,'steel',seg=6,smooth=False,jit=0)
        for k in range(spokes): a=2*PI*k/spokes; T.box(r*.46*math.cos(a),r*.46*math.sin(a),-th*.3,r*.62,r*.11,th*.6,col2,.004,rot=(0,0,a),jit=0)
    else:
        for k in range(12): a=2*PI*k/12; T.ball(r*.81*math.cos(a),r*.81*math.sin(a),th/2,r*.03,col2,(1,1,.5),1,jit=0)
    T.B.M=M0
def room():
    # inward-facing lining, so the camera can pass through either clock face
    R=.735; z0,z1=6.13,7.72
    def quad(p,c,**k): T.poly(p,[(0,1,2,3)],c,**k)
    acc=T.B.acc
    def wall(axis,sgn):
        n=9
        for i in range(n):
            a=-R+2*R*i/n; b=a+2*R/n-.006; c='plank' if i%2 else 'plank2'
            if axis=='x': pts=[(sgn*R,a,z0),(sgn*R,b,z0),(sgn*R,b,z1),(sgn*R,a,z1)]
            else: pts=[(a,sgn*R,z0),(b,sgn*R,z0),(b,sgn*R,z1),(a,sgn*R,z1)]
            nrm=(Vector(pts[1])-Vector(pts[0])).cross(Vector(pts[2])-Vector(pts[0])); want=Vector((-sgn,0,0)) if axis=='x' else Vector((0,-sgn,0))
            if nrm.dot(want)<0: pts=pts[::-1]
            o=len(acc.v); acc.v+=[tuple(p) for p in pts]; acc.sw+=[0]*4; acc.f.append([o,o+1,o+2,o+3]); acc.c.append(tuple(x*random.uniform(.85,1.1) for x in T.C[c])); acc.g.append(0); acc.s.append(False)
    for ax in 'xy':
        for s in(-1,1): wall(ax,s)
    for z,up in((z0,1),(z1,-1)):
        for i in range(9):
            a=-R+2*R*i/9; b=a+2*R/9-.006; pts=[(a,-R,z),(b,-R,z),(b,R,z),(a,R,z)]; pts=pts if up>0 else pts[::-1]
            o=len(acc.v); acc.v+=pts; acc.sw+=[0]*4; acc.f.append([o,o+1,o+2,o+3]); acc.c.append(T.C['plank' if (i+(up>0))%2 else 'plank2']); acc.g.append(0); acc.s.append(False)
    for s in(-1,1): # glowing dials seen from behind, with the numerals reversed
        y=s*(R-.004); m=48; o=len(acc.v); ring=[(.6*math.cos(2*PI*i/m),y,6.93+.6*math.sin(2*PI*i/m)) for i in range(m)]; f=list(range(o,o+m)); f=f if s>0 else f[::-1]
        acc.v+=ring; acc.sw+=[0]*m; acc.f.append(f); acc.c.append((1,.93,.76)); acc.g.append(1); acc.s.append(False)
        for h in range(12): a=h*PI/6; L=.09 if h%3 else .14; T.box(.5*math.sin(a),s*(R-.012),6.93+.5*math.cos(a)-L/2,.03 if h%3 else .045,.012,L,'ink',0,rot=(0,a,0),jit=0)
        for i in range(24): a,b=2*PI*i/24,2*PI*(i+1)/24; T.beam((.62*math.cos(a),s*(R-.01),6.93+.62*math.sin(a)),(.62*math.cos(b),s*(R-.01),6.93+.62*math.sin(b)),.025,'brass',6,jit=0)
    for sx in(-1,1):
        for sy in(-1,1): T.box(sx*(R-.04),sy*(R-.04),z0,.08,.08,z1-z0,'wood2',.01)
    for x in(-.45,.45): T.box(x,0,7.62,.08,1.46,.08,'wood2',.01)
    T.beam((-.5,-.72,6.60),(-.5,.45,6.60),.02,'steel2',8); T.beam((.5,-.72,7.35),(.5,.3,7.35),.02,'steel2',8); T.beam((.47,-.72,6.52),(.47,.3,6.52),.018,'steel2',8)
    T.cyl(.0,.0,7.45,.05,.17,'brass',seg=12); T.ball(0,0,7.42,.05,'white',glow=1); 
    T.box(-.42,.1,6.13,.45,.4,.16,'wood',.015); T.cyl(.52,.3,6.13,.09,.2,'red',seg=14,b=.01)
