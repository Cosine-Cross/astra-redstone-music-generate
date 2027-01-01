"""Audit actual packets emitted by NoteBlock and audition them using local game samples."""
from sequencer import *
from vanilla import sample
from audition import master,room
import soundfile as sf,functools
def readtrace(p):
    with (SOURCE/(p+'.csv')).open(encoding='utf8') as f:
        return [(int(t),int(x),int(y),int(z),i,int(n)) for t,x,y,z,i,n in csv.reader(f)]
def verify(name,data):
    for feature in ['full','solo']:
        expected=Counter((tk,*k.pos,k.i,k.n) for tk,primary,e in events(data) for k in paired(primary) if feature=='full' or k.part=='lead')
        observed=Counter(readtrace(name+'_'+feature))
        missing=expected-observed; extra=observed-expected
        print(feature,'notes',observed.total(),'missing',missing.total(),'extra',extra.total())
        if missing:print('missing',list(missing)[:6])
        if extra:print('extra',list(extra)[:6])
        assert observed==expected
    if (SOURCE/(name+'_jumps.csv')).exists():
        with (SOURCE/(name+'_jumps.csv')).open(encoding='utf8') as f:
            jumps=[tuple(map(int,s)) for s in csv.reader(f)]
        gold=[(b,atbar(b),sum(len(paired(k)) for t,k,e in events(data) if atbar(b)<=t<atbar(b)+29)) for b,_ in chapters]
        assert jumps==gold,(jumps,gold)
        print('All',len(jumps),'chapter first windows matched')
@functools.lru_cache(maxsize=512)
def note_sample(i,n):
    x,sr=sample(i)
    # An idealised OpenAL pitch multiplier, using only the game's local samples.
    factor=2**((n-12)/12)
    if sr*factor>fs:
        x=signal.sosfilt(signal.butter(6,.956*fs/(sr*factor),output='sos'),x)
    return np.interp(np.arange(0,len(x),sr*factor/fs),np.arange(len(x)),x).astype('f')
def render(trace,name,rate=20,spatial=True,lead=False,scroll=False):
    a=np.zeros_like(au,subok=False)
    for tick,x,y,z,i,n in trace:
        sig=note_sample(i,n)
        ear=(.5,78.62,14.5-(tick+26)) if scroll else EAR
        d=dist(ear,(x+.5,y+.5,z+.5))
        pan=np.clip(x/max(d,1)*.94,-.94,.94) if spatial else 0.
        gain=max(.0,1.-d/48)
        startsample=round(tick/rate*fs)
        for j in range(2):
            a[startsample:startsample+len(sig),j]+=gain*((1+pan*(2*j-1))**.5)*sig
    a=master(a,-16.1)
    if name:sf.write(w/(name+'.wav'),a,fs,subtype='PCM_24')
    return a
if __name__=='__main__':
    name=sys.argv[1]
    data=read_notes()
    verify(name,data)
    for k in ['full','solo']:
        trace=readtrace(name+'_'+k)
        print('Preview',k)
        render(trace,'blocks_'+k)
