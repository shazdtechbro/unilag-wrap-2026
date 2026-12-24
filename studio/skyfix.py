# The city beyond the campus fence: Akoka and Bariga roofs instead of water, matched to each frame's camera.
import numpy as np,cv2,math,sys
R=np.random.default_rng(7); N=3072; U=48.  # tile covers 48 units (480 m)
S=N/U
def tile():
    T=np.full((N,N,3),(150,186,188),np.uint8); n=cv2.resize(R.integers(0,255,(48,48),np.uint8),(N,N),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255; T=np.clip(T*(.82+.3*n[...,None]),0,255).astype(np.uint8)
    B=3.1; k=int(U//B); lots=[]
    for i in range(k+1):
        c=(158,176,184) if i%5 else (118,120,124); w=int(.30*S) if i%5 else int(.85*S); cv2.line(T,(int(i*B*S),0),(int(i*B*S),N),c,w,cv2.LINE_AA); cv2.line(T,(0,int(i*B*S*1.0)),(N,int(i*B*S)),c,w,cv2.LINE_AA)
    sh=np.zeros((N,N),np.uint8); H=[]
    RO=[(104,134,172),(112,140,178),(124,146,170),(188,194,198),(206,208,210),(168,172,176),(92,98,190),(150,164,150),(102,120,150),(196,200,204)]
    for i in range(k):
        for j in range(k):
            for a in range(2):
                for b in range(3):
                    if R.random()<.1: continue
                    x=(i*B+.36+a*1.24+R.uniform(0,.12)); y=(j*B+.34+b*.84+R.uniform(0,.08)); w=R.uniform(.86,1.1); h=R.uniform(.5,.72); H.append((x,y,w,h))
    f=lambda v:int(v*S)
    for x,y,w,h in H: cv2.rectangle(sh,(f(x-.10),f(y+.05)),(f(x+w-.05),f(y+h+.12)),255,-1)
    T[sh>0]=(T[sh>0]*.66).astype(np.uint8)
    for x,y,w,h in H:
        c=np.array(RO[R.integers(len(RO))],float)*R.uniform(.9,1.14); hz=w>h; m=(y+h/2)
        cv2.rectangle(T,(f(x),f(y)),(f(x+w),f(m)),tuple(np.clip(c*1.08,0,255)),-1); cv2.rectangle(T,(f(x),f(m)),(f(x+w),f(y+h)),tuple(c*.80),-1)
    for _ in range(900):
        x,y=R.integers(0,N,2); r=int(R.uniform(.12,.34)*S); g=R.uniform(.75,1.15)
        for q in range(7): dx,dy=R.integers(-r,r+1,2)//2; cv2.circle(T,(int(x+dx),int(y+dy)),int(r*.6),(int(40*g),int(98*g),int(62*g)),-1,cv2.LINE_AA)
    return T
T=tile(); TH,PH=math.radians(130),math.radians(42); RT=np.array([math.sin(TH),-math.cos(TH),0]); FW=np.array([math.cos(TH)*math.cos(PH),math.sin(TH)*math.cos(PH),-math.sin(PH)]); G=np.array([-101.5,-2.4,0]); W,H=720,1280; XE=float(sys.argv[1]); T2=[T]
while T2[-1].shape[0]>48: T2.append(cv2.pyrDown(T2[-1]))
wob=cv2.resize(R.integers(0,255,(64,64),np.uint8),(1024,1024),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255
for k in range(64):
    F=cv2.imread(f'rn/sky{k:02d}.jpg'); u=k/63; e=lambda a,b:(lambda t:t*t*t*(t*(6*t-15)+10))(max(0,min(1,(u-a)/(b-a)))); d=math.exp(math.log(44)+(math.log(400)-math.log(44))*e(.34,1)); wide=math.exp(math.log(36)+(math.log(14)-math.log(36))*e(.30,1)); p=math.radians(44+(-86)*e(0,.62)); C=G-FW*d; L=np.array([math.cos(TH)*math.cos(p),math.sin(TH)*math.cos(p),math.sin(p)]); Up=np.cross(RT,L); f=W/2/(wide/2/d)
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); D=(L[None,None]*f+RT*(xx-W/2+.5)[...,None]+Up*(H/2-yy-.5)[...,None]).astype(np.float32); D/=np.linalg.norm(D,axis=2,keepdims=True); hit=D[...,2]<-1e-4; t=np.where(hit,-C[2]/np.minimum(D[...,2],-1e-4),1e6); X=C[0]+t*D[...,0]; Y=C[1]+t*D[...,1]
    if not (hit&(X<XE+24)).any(): cv2.imwrite(f'rn/skyfix/{k:02d}.png',F); continue
    foot=t/f/np.maximum(-D[...,2],.05)*.7  # world units per pixel
    lv=np.clip(np.log2(np.maximum(foot*S,1)),0,len(T2)-1); a=math.radians(17); Q=cv2.remap(wob,np.mod(X*.9,1024).astype(np.float32),np.mod(Y*.9,1024).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)*14; X_,Y_=X,Y; X=X+Q; Y=Y+Q[:, ::1]*.7; U1=(X*math.cos(a)+Y*math.sin(a)); V1=(-X*math.sin(a)+Y*math.cos(a)); X,Y=X_,Y_; col=np.zeros((H,W,3),np.float32)
    for l in range(len(T2)):
        w=np.clip(1-np.abs(lv-l),0,1)
        if (w*hit).max()<=0: continue
        n=T2[l].shape[0]; s=n/U; col+=cv2.remap(T2[l],np.mod(U1*s,n).astype(np.float32),np.mod(-V1*s,n).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP).astype(np.float32)*w[...,None]
    big=cv2.remap(wob,np.mod(X*2.2,1024).astype(np.float32),np.mod(Y*2.2,1024).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP); col*=(.80+.36*big)[...,None]; col[...,1]+=6*(big>.6)
    hz=np.clip((t-d-12)/ (330),0,1)**.7; haze=np.array([214,200,186],np.float32); col=col*(1-hz[...,None]*.93)+haze*hz[...,None]*.93
    m=np.clip((XE+19+10*(big-.5)-X)/9,0,1)*hit; hor=np.clip(-D[...,2]*f/5,0,1); m=m*hor; m=cv2.GaussianBlur(m.astype(np.float32),(0,0),.8)[...,None]
    cv2.imwrite(f'rn/skyfix/{k:02d}.png',np.clip(F*(1-m)+col*m,0,255).astype(np.uint8))
