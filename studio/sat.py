import sys; sys.path.insert(0,'/home/claude/uw')
import cv2,numpy as np,json
from geo import *
LO0,LA0,LO1,LA1=3.3834859733802634,6.508485086396641,3.4040107733197025,6.523517327942269
raw=cv2.imread('/home/claude/uw/sat.jpg'); H,W=raw.shape[:2]
def spx(x,y,o=(0,0)): lon=LON0+x*10/KX; lat=LAT0+y*10/KY; return ((lon-LO0)/(LO1-LO0)*W+o[0],(LA1-lat)/(LA1-LA0)*H+o[1])
# clear the haze: per channel black/white points
f=raw.astype(np.float32); lo=np.percentile(f[::4,::4].reshape(-1,3),1.2,axis=0); hi=np.percentile(f[::4,::4].reshape(-1,3),99.7,axis=0)
clr=np.clip((f-lo)/(hi-lo),0,1)
def bld():
    out=[]
    for w in ways(lambda t:'building' in t): out.append((w['id'],w['tags'],[xy(p) for p in w['geometry']]))
    for r in rels(lambda t:'building' in t):
        for m in r.get('members',[]):
            if m.get('role')=='outer' and m.get('geometry'): out.append((r['id'],r['tags'],[xy(p) for p in m['geometry']]))
    return out
