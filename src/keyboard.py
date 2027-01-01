"""Logical-to-physical mapping, shared by world builder, datapack and audio preview."""
from midiout import *
from typing import NamedTuple
from math import dist
MCDIR=D/'03 Minecraft'
MCDIR.mkdir(exist_ok=True)
WORLDNAME='Kaguya_Moonstage_168'
WORLDDIR=w/'run'/'saves'
SOURCE=w/'run'
EAR=(0.5,68.62,0.5)
# Instrument, underlying block and note 0. "0" means an unpitched instrument.
bases={'pling':('glowstone',54),'flute':('clay',66),'bell':('gold_block',78),
       'harp':('dirt',54),'xylophone':('bone_block',78),'iron_xylophone':('iron_block',54),
       'bass':('oak_planks',30),'guitar':('cyan_wool',42),'bit':('emerald_block',54),
       'basedrum':('stone',0),'snare':('sand',0),'hat':('glass',0),'chime':('packed_ice',78)}
kit={('kick',36):('basedrum',7),('snare',37):('snare',19),('snare',38):('snare',10),
     ('snare',45):('snare',2),('hat',42):('hat',20),('hat',46):('hat',10),('crash',49):('hat',1)}
class Tile(NamedTuple):
    part:str
    pitch:int
    alt:int
    i:str
    n:int
    x:int
    y:int
    z:int
    @property
    def pos(self):return (self.x,self.y,self.z)
    @property
    def power(self):return (self.x,self.y,self.z-1 if self.alt==2 else self.z+1)
    @property
    def lamp(self):return (self.x,self.y+(1 if self.part=='lead' and self.pitch>=79 else -1),self.power[2])
    @property
    def sounded(self):return self.n+bases[self.i][1] if self.part not in PARTS[5:] else 0
    @property
    def block(self):return bases[self.i][0]
    @property
    def distance(self):return dist(EAR,(self.x+.5,self.y+.5,self.z+.5))
def tile_for(part,p,alt=0):
    if part=='lead':inst='pling' if p<=78 else 'flute' if p<=90 else 'bell'
    if part=='right':inst='harp' if p<79 else 'xylophone'
    if part=='left':inst='bass' if p<42 else 'guitar'
    if part=='bass':inst='bass'
    if part=='swell':inst='iron_xylophone' if p<=78 else 'chime'
    if (part,p) in kit:return kit[part,p]
    return (inst,p+(12 if p<30 else 0)-bases[inst][1])
def rows():
    # x limits inclusive. Greyed end caps fill unused positions.
    return [
      ('lead',55,78,-11,68,-8),('lead',79,90,-5,69,-11),('lead',91,101,-4,70,-14),
      ('right',60,78,-9,71,-17),('right',79,101,-8,72,-20),
      ('left',38,59,-10,73,-23),('bass',24,52,-13,74,-26),
      ('swell',74,83,-2,75,-29)]
def keyboard(data):
    out={}
    keys=sorted(set((e.part,e.p) for e in data))
    def add(part,p,x,y,z,alt=0):
        i,n=tile_for(part,p,alt)
        k=Tile(part,p,alt,i,n,x,y,z)
        assert 0<=n<=24 and k.distance<42,k
        assert (part,p,alt) not in out
        out[part,p,alt]=k
    for part,lo,hi,x,y,z in rows():
        ps=[p for a,p in keys if a==part and lo<=p<=hi]
        for j,p in enumerate(ps):add(part,p,x+j,y,z)
    # Two independent hammers for 32nd notes that quantize to the same tick.
    for part,p in keys:
        if part not in PARTS[5:]:continue
        x,y,z={36:(0,76,-32),37:(-14,71,-17),38:(-13,71,-17),45:(-12,71,-17),
               42:(13,71,-17),46:(12,71,-17),49:(14,71,-17)}[p]
        add(part,p,x,y,z)
        if p in (36,45):add(part,p,x+1,y,z,1)
    assert all((a,p,0) in out for a,p in keys)
    assert len(out)==len({k.pos for k in out.values()})
    for k in out.values():
        assert [b for b in out.values() if dist(k.power,b.pos)==1]==[k]
    return out
def paired(k):
    if k.part=='lead' and k.pitch>=79:
        return (k,Tile(k.part,k.pitch,2,'bell',k.pitch-78,k.x,k.y,k.z+2))
    return (k,)
def array(data):
    a=keyboard(data)
    tiles=[m for k in a.values() for m in paired(k)]
    for k in a.values():
        assert [m for m in tiles if dist(k.power,m.pos)==1]==list(paired(k))
    return tiles
def events(data,rate=20):
    pianos=keyboard(data)
    used=Counter()
    stream=[]
    for e in data:
        t=round(e.t*rate)
        dup=used[t,e.part,e.p]
        used[t,e.part,e.p]+=1
        tile=pianos[e.part,e.p,dup]
        assert e.part!='lead' or tile.sounded==e.p
        stream.append((t,tile,e))
    return stream
def record_layout(notes):
    tiles=array(notes)
    with (MCDIR/'音符盒坐标与调音.csv').open('w',encoding='utf-8-sig',newline='') as f:
        wr=csv.writer(f)
        wr.writerow('声部 原MIDI 原音名 实际音名 乐器 底座 调音次数 X Y Z 红石X 红石Y 红石Z 用途'.split())
        for tile in tiles:
            t=tile
            wr.writerow([CN[t.part],t.pitch,key(t.pitch) if t.sounded else '',key(t.sounded) if t.sounded else '',t.i,t.block,t.n,*t.pos,*t.power,['基本','备用击槌','高音同度叠奏'][t.alt]])
    with (MCDIR/'全曲触发时间表.csv').open('w',encoding='utf-8-sig',newline='') as f:
        wr=csv.writer(f)
        wr.writerow('序号 小节 原谱秒数 游戏刻 量化偏差毫秒 声部 原MIDI 实际音名 乐器 调音次数 X Y Z'.split())
        for j,(tick,t,e) in enumerate(events(notes)):
            wr.writerow([j+1,e.b,round(e.t,6),tick,round(1000*(tick/20-e.t),4),CN[e.part],e.p,key(t.sounded) if t.sounded else '',t.i,t.n,*t.pos])
    print(len(tiles),'physical tiles',Counter(t.i for t in tiles))
    print('events',Counter(t.i for _,t,_ in events(notes)))
    print('timing',len(set(i for i,k,e in events(notes))),max(abs(i/20-e.t) for i,k,e in events(notes)))
if __name__=='__main__':record_layout(read_notes())
