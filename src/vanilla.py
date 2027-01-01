"""Read locally available instrument metadata and measure the natural sampled tones."""
from pulse import *
import soundfile as sf, json, os
base=Path(os.environ.get('MINECRAFT',r'D:\PCL2CE\PCL2CE\.minecraft'))
assets=base/'assets'
version=base/'versions/26.4-Fabric_0.20.1'
index=json.loads((assets/'indexes/36.json').read_text(encoding='utf8'))['objects']
def asset(k):
    h=index['minecraft/'+k]['hash']
    return assets/'objects'/h[:2]/h
sounds=json.loads(asset('sounds.json').read_text(encoding='utf8'))
def sample(inst):
    snd=sounds['block.note_block.'+inst]['sounds'][0]
    path=asset('sounds/'+(snd if isinstance(snd,str) else snd['name'])+'.ogg')
    a,sr=sf.read(path,always_2d=True,dtype='float32')
    return a.mean(1),sr
def probe():
    for inst in [k[17:] for k in sounds if k.startswith('block.note_block.') and 'imitate' not in k]:
        x,sr=sample(inst)
        n=min(len(x),round(.26*sr))
        g=x[:n]*np.hanning(n)
        a=abs(fft.rfft(g,65536))
        pp=signal.find_peaks(a,distance=40)[0]
        idx=pp[order(a[pp],4)]
        print(inst,round(np.mean(x**2)**.5,3),round(np.max(abs(x)),3),' '.join('%s(%.1f/%d)'%(nm(round(midi(i*sr/65536))),midi(i*sr/65536),a[i]) for i in idx))
if __name__=='__main__':probe()
