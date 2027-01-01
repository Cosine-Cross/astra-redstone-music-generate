"""Third-pass evidence. Measure spectral growth at original sample positions.
Compare both stereo channels to avoid cancellation. No sound is synthesized here."""
from evidence import *
def measure(x):
    # Frame starts 5 ms after grid. 60 ms Hann taper, stereo power.
    N=2646
    win=np.hanning(N).astype('f')
    slides=np.lib.stride_tricks.sliding_window_view(np.pad(x,((N,N),(0,0))),N,axis=0)
    h=np.arange(1,11)
    f=hz(pitches[:,None,None]+np.arange(-.44,.45,.11))*h[None,:,None]
    k=np.round(f*8192/fs).astype(int).clip(0,4095)
    weight=(f<12300)*np.clip((f/1500)**.58,.35,1.75)
    output=[]
    for block in np.array_split(times,44):
        idx=np.rint((block+.004)*fs).astype(int)+N
        a=np.linalg.norm(fft.rfft(slides[idx]*win,8192,workers=3),axis=1)*2.828/N
        y=np.log1p(a*175)
        z=np.maximum(y-nd.uniform_filter1d(y,27,axis=1),0)
        new=(z-np.roll(z,1,axis=0)*.8).clip(0)
        if output:new[0]=(z[0]-.8*last).clip(0)
        last=z[-1]
        def score(m):
            v=m[:,k]*weight
            odd=v[:,:,::2].sum(2)
            even=v[:,:,1::2].sum(2)
            return (odd+np.minimum(odd,even)).max(2)
        output.append(np.stack([score(z),score(new),a[:,k[:,0]].max(2)],axis=2))
    return np.vstack(output).astype('f')
def analyze():
    def stem(s):return np.memmap(w/f'{s}.f32',mode='r',dtype='f').reshape(-1,2)
    results={'mix':measure(au),'clean':measure(au-stem('drums')-stem('bass'))}
    for name in ['piano','other','guitar']:results[name]=measure(stem(name))
    np.savez_compressed(w/'attacks.npz',**results)
if __name__=='__main__':analyze()
