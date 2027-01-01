"""Pitch-specific 5 ms evidence for local re-attacks, octave checks and note timing."""
from evidence import *
def analyze():
    def read(name):
        return np.memmap(w/(name+'.f32'),'f',mode='r').reshape(-1,2).mean(1)
    clean=read('original')-read('drums')-read('bass')
    # Relative to file sample zero; no MP3 encoder delay is added.
    t=np.arange(0,duration,.005)
    for stem in ('clean','piano','other','guitar'):
        x=clean if stem=='clean' else read(stem)
        f=hz(pitches[:,None,None]+np.arange(-.5,.51,.1))*np.arange(1,11)[None,:,None]
        k=(f*8192/fs).round().astype(int).clip(0,4095)
        weight=np.minimum((f/1200)**.4,1.6)*(f<12500)
        weight[:,0]*=1.4
        n=3072
        win=np.hanning(n).astype('f')
        frames=np.lib.stride_tricks.sliding_window_view(np.pad(x,n//2),n)
        blocks=[]
        for ix in np.array_split(np.rint(t*fs).astype(int),240):
            a=np.abs(fft.rfft(frames[ix]*win,8192,workers=4))/768
            whiten=np.log1p(a*300)
            r=(whiten-.87*nd.uniform_filter1d(whiten,23,axis=1)).clip(0)
            z=r[:,k]*weight
            odd=z[:,:,::2].sum(2)
            sal=odd+np.minimum(z[:,:,1::2].sum(2),1.23*odd)
            h=a[:,k[:,:5]].max(3)
            fund=h[:,:,0]
            clarity=fund/(.018+nd.maximum_filter1d(fund,3,axis=1))
            vol=(fund+.68*np.minimum(h[:,:,1:].sum(2),.03+fund*3))*clarity
            blocks.append(np.stack((sal.max(2),vol,fund),axis=2).astype('f'))
        np.save(w/('detail_'+stem+'.npy'),np.vstack(blocks))
if __name__=='__main__':analyze()
