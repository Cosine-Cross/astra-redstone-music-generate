import hashlib,random,time,sys,os
from fractions import Fraction
import torch
from demucs.htdemucs import HTDemucs
from demucs.apply import apply_model
from demucs.states import load_model
from pulse import au,fs,w,np,lab
torch.set_num_threads(8)
torch.set_num_interop_threads(1)
random.seed(112);torch.manual_seed(112)
def separate(f='5c90dfd2-34c22ccb.th',shifts=1):
    fp=lab/'models'/f
    assert hashlib.sha256(fp.read_bytes()).hexdigest().startswith(f.split('-')[1][:8])
    with torch.serialization.safe_globals([HTDemucs,Fraction]):
        pack=torch.load(fp,'cpu',weights_only=True)
    model=load_model(pack).eval()
    assert model.samplerate==fs
    print('Sources',model.sources,flush=True)
    src=torch.from_numpy(au.T.copy())
    mono=src.mean(0)
    std=mono.std()
    mean=mono.mean()
    src=(src-mean)/std
    t=time.time()
    with torch.inference_mode():
        out=apply_model(model,src[None],device='cpu',shifts=shifts,split=True,overlap=.33,progress=True,num_workers=0)[0]
    print('Time:',time.time()-t,flush=True)
    for i,label in enumerate(model.sources):
        y=(out[i]*std+mean).T.contiguous().numpy()
        print(label,float(np.mean(y**2)**.5))
        y.tofile(w/(label+'.f32'))
if __name__=='__main__':separate(shifts=int(sys.argv[1]) if len(sys.argv)>1 else 1)
