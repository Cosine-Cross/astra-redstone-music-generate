"""Parallel physical redstone timebase. The optional data pack controls only the listener."""
from sequencer import *
import collections
HEIGHT=66
Z0=19
CENTRES=tuple(range(3,22,3))
MAXTIME=round(duration*20)
PHASE=0
def sign_of(t):return -1 if t%2==PHASE else 1
def assigned(data,limit=MAXTIME):
    ts=defaultdict(list)
    for t,k,e in events(data):
        if t<limit:ts[t].extend(paired(k))
    mapped=[]
    for ti,group in sorted(ts.items()):
        s=sign_of(ti)
        avail=[x+s2 for x in CENTRES for s2 in (-1,1)]
        for k in group:
            pref={'lead':2,'left':11,'right':7,'bass':16,'kick':22,'hat':19,'snare':18,'crash':20,'swell':4}[k.part]
            xpos=min(avail,key=lambda x:(abs(x-pref),x))
            avail.remove(xpos)
            pos=(s*xpos,HEIGHT,-Z0-2*(ti//2))
            mapped.append((ti,k,pos))
    return mapped
def rail_layout(data,ticks=MAXTIME):
    cells={};p=HEIGHT
    def put(x,z,b,y=p):cells[x,y,z]=b
    def put_floor(x,z,b='polished_blackstone'):put(x,z,b,p-1)
    def span(left,right,z,b,y=p):
        for xx in range(left,right+1):put(xx,z,b,y)
    repeater='repeater[delay=1,facing=south]'
    lamp='redstone_lamp'
    panel='deepslate_tiles';jade='dark_prismarine';dark='polished_blackstone'
    cyan='sea_lantern';gold='ochre_froglight';edge='waxed_oxidized_cut_copper'
    for z in range(-4,10):
        span(-24,24,z,panel,p-1)
    for z in range(0,9):
        for x in range(-7,8):put_floor(x,z,edge if abs(x)==7 else jade if abs(x)>4 else dark)
    put_floor(0,0,'gold_block')
    put(0,0,'polished_blackstone_button[face=floor,facing=south]')
    # Filter to event strength 10. The starting button is 9 and 10 blocks away.
    # The first notes lie beyond the vibration detection radius.
    for direction in [-1,1]:
        xx=-9 if direction<0 else 10
        put(xx,0,'calibrated_sculk_sensor[facing=north]')
        put(xx,7,'redstone_block')
        for z in range(1,7):
            put_floor(xx,z,'smooth_quartz')
            put(xx,z,'redstone_wire[north=side,south=side,power=%d]'%(z+9))
        put(xx,-1,repeater);put(xx,-2,'smooth_quartz')
        for i in range(3,22):
            x=direction*i
            connections=[]
            if i!=3:connections.append(('west' if direction==1 else 'east')+'=side')
            if i!=21:connections.append(('east' if direction==1 else 'west')+'=side')
            if i in CENTRES:connections.append('north=side')
            if x==xx:connections.append('south=side')
            put(x,-3,'redstone_wire['+','.join(connections)+']')
            put_floor(x,-3,'smooth_quartz')
    length=min(ticks,4914)
    for z in range(-4,-Z0-length-2,-1):
        for radius in CENTRES:
            for side in (-1,1):
                x=side*radius
                material=jade if side==-1 else 'waxed_cut_copper'
                put(x,z,repeater if z%2==0 else lamp)
                put_floor(x,z,material)
        if z%2:
            put_floor(0,z,edge)
        else:put_floor(0,z,dark)
    for ti,k,(x,y,z) in assigned(data,ticks):
        assert (x,y,z) not in cells
        put_floor(x,z,k.block)
        if k.block in ['sand','dirt']:put(x,z,dark,p-2)
        put(x,z,'note_block[instrument=%s,note=%d,powered=false]'%(k.i,k.n))
    # Suspended aurora track. Each side has seven independent voices with two keys.
    # Only sensor pulses and repeater propagation are required for the score.
    for z in range(3,-min(ticks,4930)-27,-1):put(0,z,'glass',76)
    for z in range(-5,-Z0-length-1,-1):
        at=-z-Z0
        edgepos=abs(z)%32
        for side in (-1,1):
            put(side*24,z,edge if side<0 else 'waxed_cut_copper',64)
            if z%2==1:put(side*24,z,cyan if side<0 else gold,65)
            if edgepos==0:
                for j in range(65,71):put(side*25,z,panel,j)
                put(side*25,z,gold if side==1 else cyan,71)
                put(side*25,z,'end_rod',72)
                put(side*25,z,'end_rod',73)
            if z%8==0:
                for x in range(1,25):put(side*x,z,panel,63)
            if z%8==4:
                put(side*9,z,'light[level=12]',69)
                put(side*19,z,'light[level=11]',69)
        if at>=0 and any(abs(at-round(bt(b)*20))<=.01 for b in range(1,171)):
            put_floor(0,z,'ochre_froglight')
            for s in (-1,1):put(s, z, 'pearlescent_froglight',65)
        elif at>=0 and abs(at%50)==0:put_floor(0,z,'amethyst_block')
    # Small floating departure station, marked with matching filter colours.
    for z in range(-3,10):
        for s in [-1,1]:
            put_floor(s*23,z,cyan if s<0 else gold)
            if z%4==1:put(s*23,z,'soul_lantern' if s<0 else 'lantern')
            if z>=1:put_floor(s*4,z,edge)
            if z in (2,5,8):
                put(s*6,z,panel);put(s*6,z,'soul_lantern' if s<0 else 'lantern',67)
            if z>=0 and z<8:
                put_floor(s*(9 if s<0 else 10)+s,z,'waxed_oxidized_cut_copper' if s<0 else 'waxed_cut_copper')
    for x in (-2,2):
        put(x,0,'dark_prismarine');put(x,0,'soul_lantern' if x<0 else 'lantern',67)
    for z in range(1,7):
        for side in (-1,1):put_floor(side*2,z,'ochre_froglight' if z==2 else 'dark_prismarine')
    for x in range(-3,4):put_floor(x,8,'dark_prismarine')
    put_floor(0,3,'sea_lantern')
    for s in (-1,1):
        for j in range(4):put(s*(3+j),-2,'light[level=13]',69)
    def arch(z,r=24):
        for side in (-1,1):
            x=side*r
            for y in range(65,84):
                put(x,z,'stripped_mangrove_log' if y not in (66,79,82) else 'gold_block',y)
                if y==68:put(x,z,cyan if side<0 else gold,y)
            for x1 in (r-3,r-6):
                for y in range(78,81):put(side*x1,z,'iron_chain',y)
                put(side*x1,z,'lantern[hanging=true]',77)
        span(-r-2,r+2,z,'stripped_mangrove_log',81)
        span(-r-3,r+3,z,'polished_blackstone_bricks',84)
        span(-r-1,r+1,z,edge,83)
        for s in (-1,1):
            for k in (r+2,r+3):put(k*s,z,edge,85)
        put(0,z,'gold_block',82);put(0,z,gold,81)
    arch(-13)
    for b,_ in chapters:
        if b in (0,1) or atbar(b)>=ticks:continue
        arch(-Z0-atbar(b))
    # End gate and luminous crescent, directly in the final field of view.
    end=-min(ticks,4930)-36
    for x in range(-12,13):
        for j in range(-11,12):
            if x*x+j*j<=100 and (x-5)**2+(j-2)**2>76:
                put(x,end,'ochre_froglight' if j<3 else 'pearlescent_froglight',74+j)
    for x,y in [(4,76),(9,71),(12,80),(-14,82)]:
        for dx,dy in [(1,0),(0,1),(0,-1),(-1,0),(0,0)]:put(x+dx,end,'sea_lantern',y+dy)
    return cells
def prepare_rail(name,ticks):
    path=WORLDDIR/name
    assert re.fullmatch(r'kg_rail[a-z0-9_]+',name) and not path.exists()
    data=read_notes()
    cells=rail_layout(data,ticks)
    (path/'datapacks').mkdir(parents=True,exist_ok=False)
    with (SOURCE/'rail.tsv').open('w',encoding='utf8') as output:
        for pos in sorted(cells,key=lambda q:(-q[2],q[1],q[0])):output.write('%d %d %d %s\n'%(*pos,cells[pos]))
    from camera import camera
    camera(path/'datapacks'/'camera.zip',ticks)
    # Signs sit on their own plinths, outside the direct path to either sensor.
    extra=['setblock -2 66 1 minecraft:dark_oak_wall_sign[facing=south]{is_waxed:1b,front_text:{has_glowing_text:1b,color:"light_blue",messages:["红石长卷","BlackY","KAGUYA","168 BPM"]}}',
           'setblock 2 66 1 minecraft:dark_oak_wall_sign[facing=south]{is_waxed:1b,front_text:{has_glowing_text:1b,color:"yellow",messages:["金色台座","右键按钮","自动跟随","约四分钟"]}}']
    (SOURCE/'rail_setup.txt').write_text('\n'.join(rules+extra)+'\n',encoding='utf8')
    print(name,ticks,len(cells),Counter(s.split('[')[0] for s in cells.values()).most_common(6))
if __name__=='__main__':prepare_rail(sys.argv[1],int(sys.argv[2]))
