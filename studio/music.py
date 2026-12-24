# Original track: 112 bpm highlife guitar over an amapiano-style log drum. Made from scratch, no samples.
import numpy as np, subprocess
sr=44100; bpm=112; bt=60/bpm; bar=4*bt; bars=39; BODY=34; N=int(sr*(bars*bar+1.5)); L=np.zeros(N); R=np.zeros(N); rng=np.random.default_rng(4)
def put(s,t,g=1,p=0):
    i=int(t*sr); n=min(len(s),N-i)
    if n>0 and i>=0: L[i:i+n]+=s[:n]*g*np.sqrt((1-p)/2)*1.41; R[i:i+n]+=s[:n]*g*np.sqrt((1+p)/2)*1.41
T=lambda d:np.arange(int(sr*d))/sr; hz=lambda m:440*2**((m-69)/12)
def kick(): t=T(.32); f=46+95*np.exp(-t*34); return np.sin(2*np.pi*np.cumsum(f)/sr)*np.exp(-t*11)
def log_(m,d=.42): t=T(d); f=hz(m)*(1+.55*np.exp(-t*30)); x=np.sin(2*np.pi*np.cumsum(f)/sr); return np.tanh(2.2*x)*np.exp(-t*5.5)*(1-np.exp(-t*600))
def pluck(m,d=.7,b=.5): # string by delay line
    n=int(sr/hz(m)); buf=rng.uniform(-1,1,n); buf=np.convolve(buf,[.25,.5,.25],'same'); o=np.zeros(int(sr*d)); a=buf.copy()
    for i in range(0,len(o),n):
        k=min(n,len(o)-i); o[i:i+k]=a[:k]; a=.996*(b*a+(1-b)*np.roll(a,1))
    return o*np.minimum(1,(len(o)-np.arange(len(o)))/800)
def hp(x,a=.86): y=np.zeros_like(x); y[1:]=x[1:]-x[:-1]*a; return y
shk=lambda d=.05:hp(rng.normal(0,1,int(sr*d)))*np.exp(-T(d)*75)*.5
def clap(): t=T(.2); x=hp(rng.normal(0,1,len(t)),.7); e=sum(np.where(t>=o,np.exp(-(t-o)*(90 if o<.02 else 22)),0) for o in(0,.010,.021)); return x*e*.33
def rim(): t=T(.06); return np.sin(2*np.pi*1750*t)*np.exp(-t*95)
def pad(ms,d): t=T(d); x=sum(np.sin(2*np.pi*hz(m)*t+k)+.35*np.sin(4*np.pi*hz(m)*1.002*t)+.5*np.sin(2*np.pi*hz(m)*1.004*t) for k,m in enumerate(ms)); return x/len(ms)*np.minimum(1,t/.25)*np.minimum(1,(d-t)/.3)
CH=[(55,[62,67,71,74]),(52,[64,67,71,76]),(48,[64,67,72,76]),(50,[62,66,69,74])]  # G Em C D
RIFF=[(0,74),(.5,71),(1,74),(1.5,79),(2,78),(2.5,74),(3,71),(3.5,69)],[(0,76),(.5,71),(1,79),(1.5,76),(2.25,74),(3,71),(3.5,67)],[(0,76),(.5,72),(1,76),(1.5,79),(2,76),(2.5,74),(3,72),(3.5,74)],[(0,74),(.5,69),(1,78),(1.5,74),(2,76),(2.5,78),(3,81),(3.5,78)]
for b in range(bars):
    t0=b*bar; rt,ch=CH[b%4]; full=b>=2 and b!=BODY; end=b>=bars-1; brk=b==BODY; rt,ch=CH[(b-BODY-1)%4] if b>BODY else (rt,ch)
    put(pad(ch,bar+.25),t0,.10 if full else .15)
    ri=(b-BODY-1)%4 if b>BODY else b%4
    if brk: # everything stops, the roll builds, then the title lands on the next bar
        put(kick(),t0,.7); put(log_(31,1.2),t0,.5)
        for k in range(16): put(clap(),t0+bar/2+k*bar/32,.05+.028*k,(-1)**k*.2)
        n_=T(bar*.98); w_=hp(rng.normal(0,1,len(n_)),.6); put(w_*(n_/n_[-1])**2.6*.22,t0)
        for i,m in enumerate([62,67,71,74,79,83]): put(pluck(m,.5),t0+bar/2+i*bar/12,.20,-.4+.16*i)
    if b==BODY+1: put(kick(),t0,.9); put(log_(31,1.6),t0,.7); [put(pluck(m,1.8),t0+i*.018,.34,-.5+.2*i) for i,m in enumerate([55,62,67,71,74,79])]; c_=T(2.2); put(hp(rng.normal(0,1,len(c_)),.8)*np.exp(-c_*2.4)*.22,t0)
    if not end and not brk:
        for i,(q,m) in enumerate(RIFF[ri]): x=pluck(m,.55); put(x,t0+q*bt+(.012 if i%2 else 0),.30 if full else .24,-.35); 
        if b%8>=4 or b>=18:
            for q,m in RIFF[ri][::2]: put(pluck(m-5 if (m-5)%12 in(2,7,9,11,0,4,6) else m-3,.5),t0+q*bt+bt*.25,.17,.45)
        for q in np.arange(0,4,.25): put(shk(),t0+q*bt+(.014 if int(q*4)%2 else 0),(.24 if q%1==.5 else .13)*(1 if b else .5),.3 if int(q*4)%2 else -.2)
    if full and not end and b not in(16,17):
        for q in range(4): put(kick(),t0+q*bt,.62)
        for q in(1,3): put(clap(),t0+q*bt,.62,.05)
        for q in(.75,1.5,2.75,3.25): put(rim(),t0+q*bt,.13,.4)
        for q,o in((.5,0),(1.25,0),(1.75,12),(2.5,0),(3,7),(3.5,0)) if b%2==0 else ((.5,0),(1.5,12),(2,0),(2.75,7),(3.25,5),(3.75,0)): put(log_(rt-12+o),t0+q*bt,.44)
    if b in(1,9,17,25): 
        for k in range(8): put(clap(),t0+bar-bt+k*bt/8,.12+.05*k)
    if end: put(kick(),t0,.7); [put(pluck(m,2.2,.5),t0+i*.04,.32,(-.4+.2*i)) for i,m in enumerate([55,62,67,71,74,79])]
d=int(.29*sr)
for a in(L,R): a[d:]+=.20*a[:-d]
x=np.stack([L,R],1); x=np.tanh(x*1.15); x/=abs(x).max(); x*=.92; (x*32767).astype('<i2').tofile('/tmp/t.raw')
D='/home/claude/w/a/'
for o in('track.m4a','track.aac'): subprocess.run(['ffmpeg','-y','-v','error','-f','s16le','-ar','44100','-ac','2','-i','/tmp/t.raw','-c:a','aac','-b:a','112k','-movflags','+faststart',D+o] if o[-1]=='a' else ['ffmpeg','-y','-v','error','-f','s16le','-ar','44100','-ac','2','-i','/tmp/t.raw','-c:a','aac','-b:a','112k',D+o])
print(bars*bar)
