import numpy as np, soundfile as sf, json, sys
from scipy.signal import butter, sosfilt
SR=48000; T=float(sys.argv[1]) if len(sys.argv)>1 else 54.0; N=int(SR*T)
DROP=float(sys.argv[2]) if len(sys.argv)>2 else 6.2   # full drums start
BREAK=(float(sys.argv[3]),float(sys.argv[4])) if len(sys.argv)>4 else (None,None)
BPM=120; B=60/BPM; rng=np.random.default_rng(11)
L=np.zeros(N); R=np.zeros(N)
def add(buf,at,sig,g=1.0):
    a=int(at*SR)
    if a>=N: return
    if a<0: sig=sig[-a:]; a=0
    z=min(N,a+len(sig)); buf[a:z]+=g*sig[:z-a]
def lp(x,fc,o=2): return sosfilt(butter(o,fc/(SR/2),'low',output='sos'),x)
def hp(x,fc,o=2): return sosfilt(butter(o,fc/(SR/2),'high',output='sos'),x)
def bp(x,f1,f2): return sosfilt(butter(2,[f1/(SR/2),f2/(SR/2)],'band',output='sos'),x)
def saw(f,t): return 2*((f*t)%1)-1
n2f=lambda n:440*2**((n-69)/12)
# progression: Cmaj7, Am7, Fmaj7, G6  (2 bars each? 1 bar each = 2 s)
CH=[[60,64,67,71],[57,60,64,67],[53,57,60,64],[55,59,62,64]]; ROOT=[36,33,29,31]
bar=4*B; nb=int(T/bar)+1
# pad (detuned saws, lowpassed), stereo
for b in range(nb):
    c=CH[b%4]; n=int(bar*SR); t=np.arange(n)/SR
    env=np.minimum(1,t/0.25)*np.minimum(1,(bar-t)/0.25)
    l=sum(saw(n2f(m)*1.003,t)+saw(n2f(m)*0.997,t+0.01) for m in c)/8
    r=sum(saw(n2f(m)*1.006,t+0.003)+saw(n2f(m)*0.994,t) for m in c)/8
    add(L,b*bar,lp(l,1800)*env,0.22); add(R,b*bar,lp(r,1800)*env,0.22)
# pluck arp 16ths with echo
arp_pat=[0,2,1,3,2,1,3,2]
for b in range(nb):
    c=CH[b%4]
    for k in range(16):
        tt=b*bar+k*B/4; m=c[arp_pat[k%8]]+12; f=n2f(m); n=int(0.4*SR); t=np.arange(n)/SR
        s=(np.sin(2*np.pi*f*t)+0.5*np.sin(2*np.pi*2*f*t)*np.exp(-t*18)+0.25*np.sin(2*np.pi*3*f*t)*np.exp(-t*30))*np.exp(-t*10)
        v=0.6+0.4*(k%4==0)
        add(L,tt,s,0.09*v); add(R,tt+0.012,s,0.08*v)
        add(L,tt+3*B/4,s,0.03*v); add(R,tt+3*B/4+0.01,s,0.035*v)   # dotted echo
# bass: root 8ths, octave bounce
for b in range(nb):
    r0=ROOT[b%4]
    for k in range(8):
        tt=b*bar+k*B/2; f=n2f(r0+(12 if k%4==3 else 0)); n=int(B/2*SR*0.95); t=np.arange(n)/SR
        s=(np.sin(2*np.pi*f*t)+0.35*lp(saw(f,t),900))*np.minimum(1,t/0.005)*np.exp(-t*3)
        if tt<DROP-0.01: s*=0.45
        add(L,tt,s,0.30); add(R,tt,s,0.30)
# drums
kt=np.arange(int(0.35*SR))/SR; kick=np.sin(2*np.pi*(48+110*np.exp(-kt*28))*kt)*np.exp(-kt*9); kick+=0.15*hp(rng.standard_normal(len(kt)),3000)*np.exp(-kt*120)
ct=np.arange(int(0.25*SR))/SR; clap=bp(rng.standard_normal(len(ct)),900,4000)*(np.exp(-ct*30)+0.6*np.exp(-np.maximum(0,ct-0.012)*25)*(ct>0.012))
ht=np.arange(int(0.06*SR))/SR; hat=hp(rng.standard_normal(len(ht)),7000)*np.exp(-ht*70)
ot=np.arange(int(0.25*SR))/SR; ohat=hp(rng.standard_normal(len(ot)),6000)*np.exp(-ot*14)
pump=np.ones(N)
k=0.0
while k<T:
    beat=int(round(k/B)); inbreak=BREAK[0] is not None and BREAK[0]<=k<BREAK[1]
    full=k>=DROP-0.01 and not inbreak
    if full:
        add(L,k,kick,0.85); add(R,k,kick,0.85)
        a=int(k*SR); z=min(N,a+int(0.3*SR)); tt=np.arange(z-a)/SR; pump[a:z]=np.minimum(pump[a:z],1-0.55*np.exp(-tt*9))
        if beat%2==1: add(L,k,clap,0.35); add(R,k+0.006,clap,0.35)
        add(L,k+B/2,ohat,0.10); add(R,k+B/2,ohat,0.12)
    for q in range(4):
        v=(0.10 if q%2 else 0.05)*(1 if full else 0.5)
        add(L,k+q*B/4,hat,v*0.9); add(R,k+q*B/4,hat,v)
    k+=B
L*=pump**0.8; R*=pump**0.8
# riser into the drop + crash
n=int(2.0*SR); t=np.arange(n)/SR; ris=hp(rng.standard_normal(n),400)*(t/2.0)**2
add(L,DROP-2.0,lp(ris,6000),0.18); add(R,DROP-2.0,lp(ris,6000),0.18)
n=int(2.0*SR); t=np.arange(n)/SR; crash=hp(rng.standard_normal(n),5000)*np.exp(-t*2.2)
add(L,DROP,crash,0.16); add(R,DROP+0.01,crash,0.16)
# intro filter sweep (lowpass opening up)
pre=int(DROP*SR)
if pre>0:
    for buf in (L,R):
        seg=buf[:pre].copy(); seg=lp(seg,1200); buf[:pre]=seg
# fades
fi=int(0.4*SR); fo=int(2.5*SR)
for buf in (L,R): buf[:fi]*=np.linspace(0,1,fi); buf[-fo:]*=np.linspace(1,0,fo)**1.5
m=max(np.abs(L).max(),np.abs(R).max()); y=np.stack([L,R],1)/m*0.9
sf.write('out/music.wav',y.astype(np.float32),SR); print('music',T)
