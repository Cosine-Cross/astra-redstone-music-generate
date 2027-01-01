from evidence import *
def partials(stem):
    x=np.memmap(w/f'{stem}.f32','f',mode='r').reshape(-1,2).mean(1)
    n=4096
    frames=np.lib.stride_tricks.sliding_window_view(np.pad(x,n//2),n)
    win=np.hanning(n).astype('f')
    bins=hz(pitches[:,None,None]+np.arange(-.5,.51,.0625))*np.arange(1,17)[None,:,None]
    idx=(bins*8192/fs).round().astype(int).clip(0,4095)
    weights=(bins<11500)*(bins>200)*np.clip((bins/1600)**.42,.35,1.4)
    weights[:,0]*=1.65
    out=[]
    for group in np.array_split(np.rint((times+.032)*fs).astype(int),50):
        a=abs(fft.rfft(frames[group]*win,8192,workers=3))/1024
        y=np.log1p(a*260)
        z=np.maximum(0,y-.85*nd.uniform_filter1d(y,17,axis=1))
        val=z[:,idx]*weights
        # Require coincident odd harmonics to distinguish subharmonic candidates.
        odd=val[:,:,::2].sum(2)
        total=odd+np.minimum(val[:,:,1::2].sum(2),1.2*odd)
        out.append(total.max(2))
    return np.vstack(out)
if __name__=='__main__':
    for name in ['other','original','guitar','piano']:
        np.save(w/f'h_{name}.npy',partials(name))
