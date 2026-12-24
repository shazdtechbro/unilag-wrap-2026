# Cuts the campus renders into map tiles. usage: tiles.py dev | final
import cv2,numpy as np,json,os,sys,shutil,glob
mode=sys.argv[1]; OUT='/home/claude/w/a/m'; UP='/mnt/user-data/uploads/Downloads/UnilagWrap/work/out/'; UW,UH=180,116
def joined(n,ext): # quadrants 0 1 / 2 3
    q=[cv2.imread(f'{UP}{n}{i}.{ext}',cv2.IMREAD_UNCHANGED) for i in range(4)]; return np.vstack([np.hstack(q[:2]),np.hstack(q[2:])])
if mode=='dev': PP=22; day=cv2.imread(UP+'t1.jpg'); W,H=day.shape[1],day.shape[0]; night=cv2.resize(cv2.imread(UP+'night_test.jpg'),(W,H),interpolation=cv2.INTER_CUBIC); mk=cv2.resize(cv2.imread('mk.png',-1)[...,3],(W,H),interpolation=cv2.INTER_CUBIC)
else:
    PP=48; day=joined('day','jpg'); W,H=day.shape[1],day.shape[0]; mk=joined('mask','png')[...,3]
    night=joined('night','jpg') if os.path.exists(UP+'night3.jpg') else cv2.resize(cv2.imread(UP+'night_test.jpg'),(W,H),interpolation=cv2.INTER_CUBIC)
def grade(a,sat,con,gain=(1,1,1)):
    f=a.astype(np.float32)/255; g=f.mean(2,keepdims=True); f=g+(f-g)*sat; f=f*np.array(gain,np.float32); f=np.clip(f,0,1); f=f+(f*f*(3-2*f)-f)*con; return (np.clip(f,0,1)*255).astype(np.uint8)
R=json.load(open('route.json')); th,ph=np.radians(130),np.radians(42)
def flat(x,y): return (np.sin(th)*x-np.cos(th)*y+96, 58-np.sin(ph)*(np.cos(th)*x+np.sin(th)*y))
rm=np.zeros((H//4,W//4),np.uint8) # only roads people and cars use need the over layer
for h,g in R['roads']: cv2.polylines(rm,[np.array([[a*PP/4,b*PP/4] for a,b in (flat(*p) for p in g)],np.int32)],False,255,max(2,int(2.6*PP/4)))
rm=cv2.resize(rm,(W,H),interpolation=cv2.INTER_NEAREST)
shutil.rmtree(OUT,ignore_errors=True); L=[]; tot=0
ppus=[6,12,22] if mode=='dev' else [6,12,24,48]
day=grade(day,1.10,.30,(1.02,1.0,1.0)); night=grade(night,1.12,.06,(1.14,1.06,1.0))
for k,p in enumerate(ppus):
    w,h=UW*p,UH*p; f=lambda a:a if p==PP else cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA); D,N,A,Q=f(day),f(night),f(mk),f(rm); nx,ny=-(-w//512),-(-h//512); ov=[]; sets=['day','night']+(['over','overn'] if k else [])
    for s in sets: os.makedirs(f'{OUT}/{s}/{k}',exist_ok=True)
    for y in range(ny):
        for x in range(nx):
            sl=(slice(y*512,min(h,y*512+512)),slice(x*512,min(w,x*512+512)))
            for s,a,q in(('day',D,70 if k<3 else 62),('night',N,66 if k<3 else 58)): fn=f'{OUT}/{s}/{k}/{x}_{y}.webp'; cv2.imwrite(fn,a[sl],[cv2.IMWRITE_WEBP_QUALITY,q]); tot+=os.path.getsize(fn)
            if k:
                al=cv2.min(A[sl],Q[sl]) if 0 else np.where(Q[sl]>90,A[sl],0).astype(np.uint8)
                if al.max()<12: continue
                ov.append(f'{x}_{y}')
                for s,a in(('over',D),('overn',N)): fn=f'{OUT}/{s}/{k}/{x}_{y}.webp'; cv2.imwrite(fn,cv2.merge([*cv2.split(np.where(al[...,None]>0,a[sl],0).astype(np.uint8)),al]),[cv2.IMWRITE_WEBP_QUALITY,52]); tot+=os.path.getsize(fn)
    L.append(dict(ppu=p,nx=nx,ny=ny,sets=sets,over=ov))
# sprites
K=[k for k in('bus','car0','car1','car2','car3','car4') if os.path.exists(f'spr/{k}_n_31.png')]; SP=None
if K:
    for m,o in(('d','sprites'),('n','sprites_n')): cv2.imwrite(f'/home/claude/w/a/{o}.webp',np.vstack([np.hstack([cv2.imread(f'spr/{k}_{m}_{i:02d}.png',-1) for i in range(32)]) for k in K]),[cv2.IMWRITE_WEBP_QUALITY,84])
    SP=dict(rows=K,n=32,size=192,ppu=150,ax=.5,ay=.5+.09*np.cos(ph)*150/192)
sk=sorted(glob.glob(UP+'sky*.jpg')); os.makedirs('/home/claude/w/a/s',exist_ok=True); n=0
if len(sk)>=2:
    for i,f in enumerate(sk): a=grade(cv2.imread(f),1.10,.30,(1.02,1.0,1.0)); cv2.imwrite(f'/home/claude/w/a/s/{i:02d}.webp',a,[cv2.IMWRITE_WEBP_QUALITY,64]); n+=1
json.dump(dict(route=[[round(a,2),round(b,2)] for a,b in R['route']],roads=R['roads'],levels=L,sprites=SP,sky=n,skyw=14),open('/home/claude/w/a/map.json','w')); print('levels',[(l['ppu'],l['nx'],l['ny']) for l in L],'MB',round(tot/1e6,1),'sprites',K,'sky',n)
