from geo import *; import cv2,numpy as np
S=9; W,H=1900,1500; P=lambda p:(int(W/2+p[0]*S),int(H/2-p[1]*S)); im=np.full((H,W,3),245,np.uint8)
for r in rels(lambda t:t.get('natural')=='water'):
    for m in r['members']:
        g=[P(xy(p)) for p in m.get('geometry',[]) if p]; 
        if g: cv2.polylines(im,[np.array(g)],False,(200,140,40),2)
for w in ways(lambda t:'natural' in t):
    g=np.array([P(xy(p)) for p in w['geometry']]); cv2.polylines(im,[g],False,(120,180,60),1); t=w['tags']; print(t.get('natural'),t.get('name'),len(g),[round(v,1) for v in xy(w['geometry'][0])])
for w in ways(lambda t:'highway' in t): cv2.polylines(im,[np.array([P(xy(p)) for p in w['geometry']])],False,(150,150,150),3 if w['tags']['highway'] in('secondary','tertiary','primary','motorway') else 1)
n=0;T=[]
for w in ways(lambda t:'building' in t or 'leisure' in t or t.get('amenity')=='university'):
    g=np.array([P(xy(p)) for p in w['geometry']]); t=w['tags']; b='building' in t; cv2.fillPoly(im,[g],(90,120,200)) if b else cv2.polylines(im,[g],True,(60,160,60),2)
    n+=b
for r in rels(lambda t:'building' in t):
    for m in r['members']:
        g=[P(xy(p)) for p in m.get('geometry',[])]; 
        if g: cv2.polylines(im,[np.array(g)],True,(0,0,160),2)
for e in E:
    t=e.get('tags',{}); 
    if t.get('name') and not t.get('highway') and (e['type']=='node' or 'geometry' in e):
        g=[xy(p) for p in e['geometry']] if 'geometry' in e else [xy(e)]; x=sum(p[0] for p in g)/len(g); y=sum(p[1] for p in g)/len(g)
        if abs(x)<105 and abs(y)<83: T.append((P((x,y)),t['name'][:28]))
from PIL import Image,ImageDraw,ImageFont
i=Image.fromarray(im[:,:,::-1].copy()); d=ImageDraw.Draw(i); f=ImageFont.load_default(15)
[d.text(p,t,fill=(0,0,0),font=f) for p,t in T]
i.save('map.jpg')
