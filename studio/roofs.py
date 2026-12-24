from sat import *
O=json.load(open('off.json')); B=bld(); R={}; g=clr**.9
for i,t,p in B:
    q=np.array([spx(*c,O) for c in p],np.float32); x0,y0=np.floor(q.min(0)).astype(int); x1,y1=np.ceil(q.max(0)).astype(int)+1
    if x0<0 or y0<0 or x1>=W or y1>=H: continue
    m=np.zeros((y1-y0,x1-x0),np.uint8); cv2.fillPoly(m,[(q-[x0,y0]).astype(np.int32)],1)
    if m.sum()>60: m=cv2.erode(m,np.ones((3,3),np.uint8))
    c=g[y0:y1,x0:x1][m>0]
    if len(c)<3: continue
    veg=((c[:,1]>c[:,2]*1.04)&(c[:,1]>c[:,0]*1.02)&(c.mean(1)<.42)); keep=c[~veg]
    if len(keep)<max(3,.3*len(c)): R[i]=dict(new=1,v=round(float(veg.mean()),2)); continue
    L=keep.mean(1); keep=keep[L>=np.percentile(L,35)]; b,gg,r=np.median(keep,axis=0); R[i]=dict(c=[round(float(v),3) for v in(r,gg,b)],v=round(float(veg.mean()),2))
json.dump(R,open('roofs.json','w')); print(len(B),len(R),sum('new' in r for r in R.values()))
import re
for i,t,p in B:
    cx=sum(a for a,_ in p)/len(p); cy=sum(b for _,b in p)/len(p); xs=[a for a,_ in p]; ys=[b for _,b in p]; A=abs(sum(p[k][0]*p[(k+1)%len(p)][1]-p[(k+1)%len(p)][0]*p[k][1] for k in range(len(p))))/2
    if t.get('name') or (A>9 and -105<cx<85 and -110<cy<45): print(i,'%.0f,%.0f'%(cx,cy),'A%.1f'%A,'%.1fx%.1f'%(max(xs)-min(xs),max(ys)-min(ys)),len(p),t.get('name',''),t.get('building:levels',''),R.get(i,{}).get('c',R.get(i)))
