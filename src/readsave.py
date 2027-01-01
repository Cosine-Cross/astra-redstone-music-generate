"""Independent readback of local 26.4 Anvil chunks."""
from keyboard import *
import nbtlib as n, io,zlib,functools
class Save:
    def __init__(self,name):
        self.s=WORLDDIR/name if isinstance(name,str) else name
        self.data=n.load(self.s/'level.dat')['Data']
    @functools.lru_cache(maxsize=24)
    def chunk(self,cx,cz):
        path=self.s/'dimensions/minecraft/overworld/region'/f'r.{cx>>5}.{cz>>5}.mca'
        with path.open('rb') as f:
            f.seek(4*(cx%32+32*(cz%32)))
            i=int.from_bytes(f.read(3),'big')*4096
            assert i>0
            f.seek(i)
            l=int.from_bytes(f.read(4),'big')
            assert f.read(1)==b'\2'
            a=f.read(l-1)
        return n.File.parse(io.BytesIO(zlib.decompress(a)))
    def block(self,x,y,z):
        c=self.chunk(x//16,z//16)
        s=next(sec for sec in c['sections'] if sec['Y']==y//16)['block_states']
        p=s['palette'];idx=0
        if len(p)>1:
            nbits=max(4,(len(p)-1).bit_length())
            q,r=divmod(y%16*256+z%16*16+x%16,64//nbits)
            idx=int(s['data'][q])>>(r*nbits)&((1<<nbits)-1)
        return p[idx]
