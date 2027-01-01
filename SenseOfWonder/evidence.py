"""Measure pitch energy in the supplied recording at 1/32-note intervals."""
from pulse import *
step=60/178/8
times=np.arange(138*32)*step
pitches=np.arange(48,101)
def energy(a):
    frames=[]
    n=4096
    idx=np.rint((times+.028)*fs).astype(int)
    freqs=hz(pitches[:,None,None]+np.linspace(-.38,.38,5))*np.arange(1,8)[None,:,None]
    bins=np.rint(freqs*8192/fs).astype(int)
    win=np.hanning(n).astype('f')
    x=np.lib.stride_tricks.sliding_window_view(np.pad(a,n//2),n)
    for block in np.array_split(idx,24):
        a=abs(fft.rfft(x[block]*win,n=8192,workers=3))*4/n
        frames.append(a[:,bins].max(axis=3))
    return np.vstack(frames)
if __name__=='__main__':
    for name in ['original','piano','other','vocals','guitar']:
        if not (w/(name+'.f32')).exists(): continue
        x=np.memmap(w/(name+'.f32'),'f',mode='r').reshape(-1,2)
        e=energy(x.mean(1))
        print(name,np.round(np.quantile(e[:,:,0].max(1),[.25,.5,.9]),3))
        np.savez_compressed(w/('energy_'+name+'.npz'),e=e)
