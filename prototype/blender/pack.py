# smaller geometry: split into streams, store differences, then deflate
import json,base64,zlib,numpy as np
A='/home/claude/site/a/'; src=json.load(open('/home/claude/bl/site_v3/a/town_geo.json')); raw=base64.b64decode(src['data']); idx=json.load(open('/home/claude/bl/site_v3/a/town.json'))
out=bytearray(); order=[]
def planes(a): b=np.ascontiguousarray(a).view('u1').reshape(len(a),-1); return b.T.tobytes()
for k,m in idx.items():
    if not isinstance(m,dict) or k=='Ground': continue
    r=np.frombuffer(raw,'u1',m['n']*20,m['v']).reshape(-1,20); p=r[:,:6].copy().view('<i2'); u=r[:,8:12].copy().view('<u2'); c=r[:,12:20]
    d=lambda a,t:np.diff(a.astype('i4'),axis=0,prepend=0).astype(t)
    zz=lambda a:((a.astype('i4')<<1)^(a.astype('i4')>>31)).astype('u2')
    for i in range(3): out+=planes(zz(d(p[:,i],'i2').astype('i2')))
    for i in range(2): out+=planes(zz(d(u[:,i],'i2').astype('i2')))
    for i in range(8): out+=d(c[:,i],'u1').tobytes()
    I=np.frombuffer(raw,'<u4' if m['w']==4 else '<u2',m['t'],m['i']).astype('i8'); hw=np.maximum.accumulate(np.concatenate([[-1],I[:-1]]))+1; e=(hw-I); assert e.min()>=0
    out+=planes(e.astype('<u4')); order.append(k)
co=zlib.compressobj(9,zlib.DEFLATED,-15,9); z=co.compress(bytes(out))+co.flush(); idx['order']=order; idx.pop('Ground',None)
json.dump(idx,open(A+'town.json','w'),separators=(',',':')); json.dump({'about':'Daytown geometry, deflated. scene.js unpacks it.','data':base64.b64encode(z).decode()},open(A+'town_geo.json','w')); print('geometry',len(raw),'->',len(z),'b64',len(z)*4//3)
