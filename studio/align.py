from sat import *
B=bld(); s=.5
g=cv2.resize(clr,None,fx=s,fy=s,interpolation=cv2.INTER_AREA); veg=np.clip((g[...,1]-g[...,2])*6+.3,0,1); br=g.mean(2); feat=(br-veg*.6).astype(np.float32)
m=np.zeros(feat.shape,np.float32)
for i,t,p in B:
    q=np.array([[a*s for a in spx(*c)] for c in p],np.int32); cv2.fillPoly(m,[q],1.)
m-=cv2.blur(m,(41,41)); feat-=cv2.blur(feat,(41,41))
best=[]
for dy in range(-20,21):
    for dx in range(-20,21): best.append((float((m[25:-25,25:-25]*np.roll(np.roll(feat,-dy,0),-dx,1)[25:-25,25:-25]).sum()),dx/s,dy/s))
best.sort(reverse=True); print(best[:4]); O=best[0][1:]
json.dump(O,open('off.json','w'))
v=(np.clip(clr**.75,0,1)*255).astype(np.uint8)
for i,t,p in B: cv2.polylines(v,[np.array([spx(*c,O) for c in p],np.int32)],True,(0,255,255),2)
def crop(x,y,r,n): a,b=map(int,spx(x,y,O)); cv2.imwrite(n,v[max(0,b-r):b+r,max(0,a-r):a+r])
crop(50,20,520,'c1.jpg'); crop(-65,8,560,'c2.jpg')
