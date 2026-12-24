# Turns rendered people frames into small files for the site: a plate, and per student one .bin of see-through frames.
import cv2,numpy as np,json,glob,os,struct,sys,io
from PIL import Image
from between import mid
R=sys.argv[1]; O='/home/claude/w/a/p/'; os.makedirs(O,exist_ok=True); W,H=720,1280; J=O+'scenes.json'; M=json.load(open(J)) if os.path.exists(J) else {}; CH=['F08','M12','F03','M18','F17','M04']; k3=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5))
def diff(P,fr,b):
    h,ww=fr[0].shape[:2]; x0,y1=int(b[0]*W),int(H-b[3]*H); best=(1e9,0,0)
    for dy in range(-2,3):
        for dx in range(-2,3):
            X,Y=x0+dx,y1+dy
            if X<0 or Y<0 or X+ww>W or Y+h>H: continue
            D=cv2.absdiff(P[Y:Y+h,X:X+ww],fr[0]).max(2); e=float(np.median(D[::3,::3])+D.mean()*.1)
            if e<best[0]: best=(e,X,Y)
    _,X,Y=best; Pc=P[Y:Y+h,X:X+ww]; A=[]
    for F in fr:
        d=cv2.GaussianBlur(cv2.absdiff(F,Pc).max(2),(0,0),1.1).astype(np.float32); a=np.clip((d-5)/11,0,1); core=cv2.morphologyEx((a>.6).astype(np.uint8),cv2.MORPH_OPEN,k3); near=cv2.dilate(core,k3,iterations=4); a=np.where(near>0,a,0); cl=cv2.morphologyEx((a>.5).astype(np.uint8),cv2.MORPH_CLOSE,k3,iterations=3); a=np.maximum(a,cv2.GaussianBlur(cv2.erode(cl,k3).astype(np.float32),(0,0),.8)); A.append((np.clip(a,0,1)*255).astype(np.uint8))
    return A,X,Y
for f in sorted(glob.glob(R+'*.json')):
    n=os.path.basename(f)[:-5]; s,c=n.rsplit('_',1)
    if c not in CH or not os.path.exists(R+s+'.jpg') or c in M.get(s,{}).get('real',{}): continue
    j=json.load(open(f)); st=j['step']; b=j['b']; ids=range(0,36,st); P=np.array(Image.open(R+s+'.jpg').convert('RGB'))
    if j['rgba']: im=[np.array(Image.open(R+f'{n}_{i:02d}.webp').convert('RGBA')) for i in ids]; fr=[x[...,:3] for x in im]; h_,w_=fr[0].shape[:2]; yy,xx=np.mgrid[0:h_,0:w_]; e=np.full((h_,w_),1.); r=70. # shadows that run past the edge of the drawn area fade out
        if b[0]>.004: e=np.minimum(e,xx/r)
        if b[1]<.996: e=np.minimum(e,(w_-1-xx)/r)
        if b[3]<.996: e=np.minimum(e,yy/r)
        if b[2]>.004: e=np.minimum(e,(h_-1-yy)/r)
        A=[np.where(x[...,3]<9,0,np.where(x[...,:3].max(2)<14,x[...,3]*e,x[...,3])).astype(np.uint8) for x in im]; X,Y=round(b[0]*W),H-round(b[3]*H); X=min(X,W-fr[0].shape[1]); Y=max(0,min(Y,H-fr[0].shape[0]))
    else: fr=[np.array(Image.open(R+f'{n}_{i:02d}.jpg').convert('RGB')) for i in ids]; A,X,Y=diff(P,fr,b)
    if st==2: # walking and dancing: make the in-between frames
        Z=[np.dstack([F,a]) for F,a in zip(fr,A)]; Q=[]
        for p_,q_ in zip(Z,Z[1:]): Q+=[p_,mid(p_,q_)]
        Q.append(Z[-1]); fr=[x[...,:3] for x in Q]; A=[x[...,3] for x in Q]; st=1
    u=np.max(A,0); ys,xs=np.where(u>10); bx=[int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1]; out=[]
    for F,a in zip(fr,A): q=io.BytesIO(); m=np.dstack([F,a])[bx[1]:bx[3],bx[0]:bx[2]].copy(); m[m[...,3]==0]=0; Image.fromarray(m,'RGBA').save(q,'WEBP',quality=68,alpha_quality=70,method=3); out.append(q.getvalue())
    open(O+n+'.bin','wb').write(struct.pack('<I',len(out))+b''.join(struct.pack('<I',len(z)) for z in out)+b''.join(out)); e=M.setdefault(s,{'box':{}})
    if not e.get('real'): e['box']={}; e['real']={}; e['step']=st; Image.fromarray(P).save(O+s+'.webp','WEBP',quality=82,method=5)
    e['box'][c]=[X+bx[0],Y+bx[1],bx[2]-bx[0],bx[3]-bx[1]]; e['real'][c]=1; json.dump(M,open(J,'w')); print(n,round(sum(map(len,out))/1e6,2),'MB',flush=True)
