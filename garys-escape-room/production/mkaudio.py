import os, numpy as np, subprocess, wave, render2 as V
SR=44100; N=int(SR*V.TOTAL)+SR; out=np.zeros(N); mus=np.zeros(N)
def load(f):
    raw=subprocess.run(["ffmpeg","-loglevel","error","-i",f,"-f","s16le","-ac","1","-ar",str(SR),"-"],capture_output=True).stdout
    return np.frombuffer(raw,np.int16)/32768.0
def add(buf,sig,t):
    i=int(t*SR); j=min(len(buf),i+len(sig)); buf[i:j]+=sig[:j-i]
def pluck(f,dur=0.45,amp=0.3):
    n=int(SR*dur); p=max(2,int(SR/f)); b=np.random.uniform(-1,1,p); y=np.zeros(n)
    for i in range(n): y[i]=b[i%p]; b[i%p]=0.996*0.5*(b[i%p]+b[(i+1)%p])
    return y*amp
note=lambda m:440*2**((m-69)/12)
np.random.seed(3)
def tune(t0,t1,root=60):
    ch=[[0,4,7],[5,9,12],[7,11,14],[0,4,7]]; e=0.24; t=t0; k=0
    while t<t1-0.2:
        c=ch[(k//8)%4]; m=root+c[[0,1,2,1,0,2,1,2][k%8]]+12
        add(mus,pluck(note(m),0.5,0.25),t)
        if k%4==0: add(mus,pluck(note(root+c[0]-12),0.9,0.3),t)
        t+=e;k+=1
for s,e,ev in V.TL:
    kind,ln,shot,p,hold=ev
    if ln: add(out,load(f"lines/L{ln:02d}.mp3"),s)
    if shot in ("establish","montage","endcard"): tune(s,e)
    if shot=="title": tune(s,e,62)
    if shot=="trustfall":
        n=int(SR*0.4); tt=np.arange(n)/SR
        add(out,(np.sin(2*np.pi*60*tt)*0.9+np.random.randn(n)*0.3)*np.exp(-tt*12),s+1.0)
    if shot=="keyzoom":
        for k,(m,d) in enumerate([(38,0.5),(37,0.5),(31,1.6)]):
            n=int(SR*d); tt=np.arange(n)/SR; f=note(m)
            sig=(np.sign(np.sin(2*np.pi*f*tt))*0.3+np.sin(2*np.pi*f*2*tt)*0.3)*np.exp(-tt*1.5)*0.5
            add(out,sig,s+0.05+k*0.45)
    if shot in ("title","card","endcard","raccoon","keyzoom","establish"):
        n=int(SR*0.35); w=np.convolve(np.random.randn(n),np.ones(12)/12,'same')*np.sin(np.linspace(0,np.pi,n))**2*0.15
        add(out,w,max(0,s-0.15))
out=out/np.max(np.abs(out))*0.95
mus=mus/np.max(np.abs(mus))*0.35
mix=out+mus; mix=mix/max(1,np.max(np.abs(mix)))*0.97
with wave.open(os.environ.get("AOUT","audio.wav"),"w") as w:
    w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mix*32767).astype(np.int16).tobytes())
print("ok", V.TOTAL)
