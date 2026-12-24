import os,sys,json; os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
import cv2,numpy as np,OpenEXR
def rd(f):
    c=OpenEXR.File(f).channels(); return (c['RGB'].pixels if 'RGB' in c else np.stack([c[k].pixels for k in 'RGB'],2)).astype('f')[...,::-1]
src=sys.argv[1]; A='/home/claude/site/a/'; scale={}; 
for n in('town','ground'):
    for k in('dawn','morning','afternoon','dusk','night'):
        im=rd(f'{src}/{n}_{k}.exr'); im=np.nan_to_num(np.maximum(im,0))
        s=float(np.percentile(im.max(2)[im.max(2)>1e-5],99.7)) if n=='town' else float(np.percentile(im.max(2),99.8)); s=min(s,3.2 if k!='night' else 1.2); scale[f'{n}_{k}']=round(s,4)
        for size in(1024,2048):
            q=im if im.shape[0]==size else cv2.resize(im,(size,size),interpolation=cv2.INTER_AREA if size<im.shape[0] else cv2.INTER_LINEAR)
            cv2.imwrite(f'{A}{n}_{k}_{size}.webp',(np.sqrt(np.clip(q/s,0,1))*255+.5).astype('uint8'),[cv2.IMWRITE_WEBP_QUALITY,int(sys.argv[2]) if len(sys.argv)>2 else 88])
b={str(z):sum(os.path.getsize(A+f) for f in os.listdir(A) if f in('town_geo.json','ground.webp') or f.endswith(f'_{z}.webp')) for z in(1024,2048)}
json.dump(dict(scale=scale,bytes=b),open(A+'light.json','w')); print(scale,b)
