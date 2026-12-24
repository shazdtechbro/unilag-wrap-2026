import cv2,numpy as np
D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
def _g(x): # people over flat grey so the flow follows the bodies, not the empty space
    a=x[...,3:].astype(np.float32)/255; return cv2.cvtColor((x[...,:3]*a+128*(1-a)).astype(np.uint8),cv2.COLOR_RGB2GRAY)
def mid(A,B):
    ga,gb=_g(A),_g(B); f=D.calc(ga,gb,None); b=D.calc(gb,ga,None); h,w=ga.shape; y,x=np.mgrid[0:h,0:w].astype(np.float32)
    pm=lambda I:np.dstack([I[...,:3].astype(np.float32)*(I[...,3:].astype(np.float32)/255),I[...,3].astype(np.float32)])
    wa=cv2.remap(pm(A),x-f[...,0]*.5,y-f[...,1]*.5,cv2.INTER_LINEAR,borderValue=0); wb=cv2.remap(pm(B),x-b[...,0]*.5,y-b[...,1]*.5,cv2.INTER_LINEAR,borderValue=0); m=(wa+wb)/2; al=m[...,3:]; rgb=np.where(al>1,m[...,:3]*255/np.maximum(al,1),0); return np.dstack([np.clip(rgb,0,255),np.clip(al,0,255)]).astype(np.uint8)
