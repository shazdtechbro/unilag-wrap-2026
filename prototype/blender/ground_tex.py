import numpy as np, cv2, math
from town import coast,road_r,STOP,PI,N
def make(S=2048,W=48.):
    rng=np.random.default_rng(3); ax=(np.arange(S)+.5)/S*W-W/2; X,Y=np.meshgrid(ax,ax)   # row 0 = -y
    r=np.hypot(X,Y).astype('f'); t=np.arctan2(Y,X).astype('f')
    def noise(f,o=4):
        n=np.zeros((S,S),'f'); a=1;tot=0
        for k in range(o):
            g=rng.random((int(f*2**k)+3,)*2).astype('f'); n+=a*cv2.resize(g,(S,S),interpolation=cv2.INTER_CUBIC); tot+=a; a*=.55
        return n/tot
    n1,n2,n3=noise(14),noise(60,3),noise(300,2)
    H=lambda h:np.array([int(h[i:i+2],16)/255 for i in(1,3,5)],'f')
    ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1))
    c=(18+.75*np.sin(2*t+1)+.5*np.sin(5*t+.4)+.35*np.sin(3*t)); rr=12.6+.45*np.sin(2*t+.6)+.28*np.sin(3*t+2.1)
    img=np.empty((S,S,3),'f'); img[:]=H('#f0d9a6'); mix=lambda im,col,m:im+(H(col)-im)*m[...,None]
    img=mix(img,'#e2c488',ss(.45,.6,n1)*.6); img=mix(img,'#cfae76',ss(-.75,-.1,r-c+(n2-.5)*.5)); img=mix(img,'#5fae9d',ss(.2,3,r-c))
    e=c-3.0+(n1-.5)*2.2+(n2-.5)*.6; g=1-ss(-.12,.12,r-e); img=mix(img,'#7db54c',g); img=mix(img,'#5f9e44',g*ss(.46,.56,n1)); img=mix(img,'#a3c95a',g*ss(.55,.66,n2)*.7)
    q=np.abs(r-rr)
    # forecourt for every stop
    for i,(col) in enumerate(['#e8c9a0','#ead9b8','#d9b48c','#e6b48c','#d8a77a','#c9c3b4','#f0d9a6']):
        d=(t-STOP[i]+PI)%(2*PI)-PI; lx=np.abs(d*r); m=(1-ss(2.9,3.05,lx+(n2-.5)*.5))*(ss(6.7,6.9,r))*(1-ss(0,.1,r-rr)); img=mix(img,col,m)
        if i in(1,3,4):
            u=(d*r)/.42; v=r/.42; j=np.minimum(np.abs(u-np.round(u)),np.abs(v-np.round(v))); img=mix(img,'#b98f68',m*(1-ss(.03,.07,j))*.55)
    # stepped path to the tower
    d=(t-STOP[0]-PI/N+PI)%(2*PI)-PI; m=(1-ss(.42,.5,np.abs(d*r)))*(r<rr)*(r>1.6); img=mix(img,'#ead9b8',m); img=mix(img,'#b9996d',m*(np.abs((r/.38)%1-.5)>.44)*.7)
    img=mix(img,'#f3ead6',1-ss(1.18,1.22,q)); img=mix(img,'#c9bfa8',(1-ss(.0,.03,np.abs(q-1.0)))); img=mix(img,'#4b4c55',1-ss(.92,.95,q))
    img=mix(img,'#5a5b64',(1-ss(.9,.95,q))*ss(.5,.7,n3)*.5)
    arc=(t*rr/.55)%1; img=mix(img,'#fff3d2',(1-ss(.035,.05,q))*(arc<.55)); img=mix(img,'#ffc21a',(1-ss(.02,.035,np.abs(q-.82))))
    img*=(1+(n3-.5)*.10+(n2-.5)*.08)[...,None]
    return np.clip(img,0,1),W
if __name__=='__main__':
    im,W=make(); cv2.imwrite('ground.png',(im[::-1,:,::-1]*255).astype('uint8'))
