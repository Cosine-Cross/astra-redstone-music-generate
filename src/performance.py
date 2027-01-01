"""Independent re-performance with a piano attack bank measured in the supplied source."""
from resample_keys import *
perclevel={36:1.23,35:1.23,42:.19,46:.338,37:.33,38:.36,45:.49,49:.38}
def play(data,save=True):
    piano_keys=dict(np.load(w/'keybank.npz'))
    kit=dict(np.load(w/'drumbank.npz'))
    lead=np.zeros_like(au,subok=False)
    harmony=lead.copy();drums=lead.copy();bass=lead.copy()
    def add(track,y,v,t,pan=0):
        st=round(t*fs)
        for i in [0,1]:track[st:st+len(y),i]+=v*y[:,i]*(1+(2*i-1)*pan)**.5
    for e in data:
        if e.part in PARTS[5:]:
            k=e.p
            if k==36 and e.u%8==4:k=35
            x=kit['k%d'%k]
            v=perclevel[k]*(e.v/(115 if k in (36,35) else 42 if k==42 else 76 if k==49 else 64))**1.5
            if k in (36,35) and e.v<98:v*=.82
            if k==49 and e.b in (51,59):v*=.8
            add(drums,x,v,e.t)
        elif e.part=='bass':
            y=note(e)
            t=np.arange(len(y))/fs
            f=hz(e.p)
            # Electronically driven low end, short plucks on off-beats.
            tone=0
            for h,q in enumerate([1,.59,.33,.19,.155,.12,.095,.069,.054,.041,.032],1):
                tone=tone+q*np.sin(2*np.pi*f*h*t+.16*h)*np.exp(-(2.8+.6*h)*t)
            y=.53*y+.84*np.tanh(1.56*tone)*np.minimum(200*t,1)*np.exp(-np.maximum(t-e.d,0)*65)
            add(bass,np.stack([y,y],axis=1),1.12*(e.v/100)**1.24,e.t)
        elif e.part=='swell':
            y=note(e)
            add(harmony,np.stack([y,y],axis=1),.71,e.t)
        else:
            gm=note(e)
            n=len(gm);t=np.arange(n)/fs
            y=np.stack([gm,gm],axis=1)
            x=piano_keys.get('p%d'%e.p)
            if e.p>=57 and x is not None:
                use=min(n,len(x));xx=x[:use].copy()
                xx*=np.exp(-np.maximum(0,t[:use]-e.d)*(13 if e.part=='lead' else 22))[:,None]
                if e.b==170:xx*=np.exp(-t[:use,None]*5.2)
                q=.27 if e.p>=74 else .50
                y[:use]*=np.clip(q+t[:use]*.75,q,1)[:,None]
                y[:use]+=(1-.16*q)*xx
            v=(e.v/100)**1.33
            if e.part=='lead':
                v*=1 if e.p<92 else .91
                if e.b in [1,2,3,4,5,6,7,8] and e.p<68:v*=1.05
                if 51<=e.b<=58 or 121<=e.b<=129:v*=1.18
                add(lead,y,v,e.t,np.clip((e.p-77)*.005,-.08,.08))
            elif e.part=='right':add(harmony,y,v*.84,e.t,.16)
            else:add(harmony,y,v*.69,e.t,-.18)
    lead=room(lead,.26)
    harmony=room(harmony,.23)
    for x,level in [(lead,.17),(harmony,.124),(drums,.184),(bass,.102)]:x*=level/rms(x)
    # Small large-room send, preserving the separation between the digitised notes.
    piano=lead+harmony
    if save:
        score=master(piano+drums+bass,-14.15)
        for file,y in [('concert',score),('sole',master(lead,-15.8))]:
            sf.write(w/(file+'.wav'),y,fs,'PCM_24')
        for name,x in [('piano_mix',piano),('drum_mix',drums),('bass_mix',bass)]:
            sf.write(w/(name+'.wav'),x,fs,'FLOAT')
    return piano,drums,bass
if __name__=='__main__':play(read_notes())
