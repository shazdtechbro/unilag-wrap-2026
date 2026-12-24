import sys,json,math,heapq,random; sys.path.insert(0,'.'); from geo import *
K=('secondary','tertiary','primary','secondary_link','tertiary_link','residential','unclassified','service')
G={};P={}
def k(p): return (round(p[0],2),round(p[1],2))
roads=[]
for w in ways(lambda t:t.get('highway') in K):
    g=[xy(p) for p in w['geometry']]; cost=1 if w['tags']['highway'] in K[:5] else 1.25 if w['tags']['highway'] in K[5:7] else 1.6
    for a,b in zip(g,g[1:]):
        d=math.dist(a,b)*cost; G.setdefault(k(a),[]).append((k(b),d)); G.setdefault(k(b),[]).append((k(a),d))
    if len(g)>1 and all(-108<x<84 and -100<y<60 for x,y in g): roads.append((w['tags']['highway'],g,w['tags'].get('name','')))
def near(p): return min(G,key=lambda q:math.dist(p,q))
def path(a,b):
    a,b=near(a),near(b); D={a:0};pr={};h=[(0,a)]
    while h:
        d,u=heapq.heappop(h)
        if u==b: break
        if d>D[u]: continue
        for v,c in G[u]:
            if d+c<D.get(v,1e9): D[v]=d+c; pr[v]=u; heapq.heappush(h,(d+c,v))
    o=[b]
    while o[-1]!=a: o.append(pr[o[-1]])
    return o[::-1]
way=[(-101.5,-2.4),(-20,14),(16,9),(43,14),(52,20),(70,14)]
R=[]
for a,b in zip(way,way[1:]): R+=path(a,b)[(1 if R else 0):]
# drop doubling back
out=[]
for p in R:
    if p in out: out=out[:out.index(p)+1]
    else: out.append(p)
L=sum(math.dist(a,b) for a,b in zip(out,out[1:])); print('route pts',len(out),'len',L,out[0],out[-1])
s=0; 
for a,b in zip(out,out[1:]):
    if int(s/12)!=int((s+math.dist(a,b))/12): print(round(s),b)
    s+=math.dist(a,b)
json.dump(dict(route=out,roads=[(h,[(round(x,2),round(y,2)) for x,y in g]) for h,g,n in roads]),open('route.json','w'))
