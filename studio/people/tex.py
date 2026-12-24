# Compact textures, and deeper skin on the students who need it (skin pixels only, clothes untouched)
import cv2,numpy as np,glob,os
from PIL import Image
def rd(f):
    a=np.array(Image.open(f)); return cv2.cvtColor(a,cv2.COLOR_RGBA2BGRA if a.ndim==3 and a.shape[2]==4 else cv2.COLOR_RGB2BGR)
os.makedirs('tx',exist_ok=True); DEEP={'Female_Adult_08':1,'Female_Adult_03':1,'Female_Adult_17':1,'Female_Adult_05':1,'Male_Adult_08':1,'Female_Adult_11':.75,'Female_Party_02':.45,'Male_Adult_17':.35,'Male_Adult_04':.35}
for d in sorted(glob.glob('av/*')):
    n=os.path.basename(d)
    for f in glob.glob(d+'/*.tga'):
        a=rd(f); s=os.path.basename(f)[:-4]; kind='body' if '_body_' in s else 'head' if '_head_' in s else 'opacity'; t=s.split('_')[-1]; a=cv2.resize(a,(1536,1536) if kind!="head" else (2048,2048),interpolation=cv2.INTER_AREA)
        if t=='color' and kind!='normal' and n in DEEP:
            k=DEEP[n]; c=a[...,:3].astype(np.float32)/255; hsv=cv2.cvtColor(c,cv2.COLOR_BGR2HSV); H,S,V=cv2.split(hsv); b,g,r=cv2.split(c)
            if kind in('body','head'):
                m=((H<34)|(H>350))&(S>.16)&(S<.72)&(V>.30)&(r>g*1.06)&(g>b*1.02); m=cv2.GaussianBlur(cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3))).astype(np.float32),(0,0),2.2)
                if kind=='head': m=np.maximum(m,cv2.GaussianBlur((((H<40)|(H>340))&(S>.10)&(V>.22)).astype(np.float32),(0,0),2))
                L=c.mean(2); mean=(L*m).sum()/max(1,m.sum()); d_=(c/ max(.05,mean)); tgt=(np.array([.170,.225,.315],np.float32) if n=='Male_Adult_08' else np.array([.160,.228,.350],np.float32)); new=np.clip(tgt*(1+(L/max(.05,mean)-1)*.85)[...,None]*np.clip(c/np.maximum(L[...,None],.02),.6,1.5)**.35,0,1); c=c*(1-(m*k)[...,None])+new*(m*k)[...,None]
                if kind=='head': dark=((V<.45)&(m<.4)).astype(np.float32); dark=cv2.GaussianBlur(dark,(0,0),2); c*=1-(dark*.55)[...,None]
            else: L=c.mean(2,keepdims=True); c=L*np.array([.30,.32,.36])*1.0
            a=np.dstack([np.clip(c,0,1)*255]+([a[...,3]] if a.shape[2]==4 else [])).astype(np.uint8)
        e='png' if a.ndim==3 and a.shape[2]==4 else 'jpg'; cv2.imwrite(f'tx/{n}__{kind}_{t}.{e}',a,[cv2.IMWRITE_JPEG_QUALITY,90])
