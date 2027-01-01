"""Concert variant of the Moonstage, using the physical keyboard without retuning it."""
from stage import *
from math import floor
NAME='Kaguya_Live_168'
END=round(duration*20)
SHORT=atbar(136)
KEYS=[
    (-2,'menu','选 段','MENU','amethyst_block','pink'),
    (-1,'short','一分钟','60 SEC','diamond_block','light_blue'),
    (0,'play','全 曲','SHOW','gold_block','yellow'),
    (1,'fixed','定 机','STILL','emerald_block','lime'),
    (2,'solo','主旋律','SOLO','pink_concrete','pink')]
# Small independent accents on the steps. They are outside the instrument circuits.
def strip(side,k):
    z=-8-2*k
    return side*20,67+(-z-6)//3,z
def layout(data):
    cells,_=world(data)
    def put(x,y,z,b):
        cells[x,y,z]=b
    def glow(x,y,z,v):
        cells.setdefault((x,y,z),'light[level=%d]'%v)
    # Raise the backdrop so that both the organ and the entire title read from the centre.
    sky={p:cells.pop(p) for p in list(cells) if p[2]<=-44 and p[1]>=73}
    for (x,y,z),b in sky.items():
        if b in ['end_stone','sandstone','smooth_sandstone','bone_block','smooth_quartz'] and z==-44:
            b='pearlescent_froglight' if (x+2*y)%5==1 else 'ochre_froglight'
        put(x-(3 if x>=2 else 0),y+3,z-5,b)
    # Open a clean sightline for the new keyboard, moving only the two rear gardens.
    trees={p:cells.pop(p) for p in list(cells) if abs(p[0])>=14 and p[2] in range(-40,-25) and p[1]>=75 and cells[p].split('[')[0] in ('cherry_leaves','cherry_wood','cherry_log','iron_chain','lantern','pearlescent_froglight')}
    for (x,y,z),b in trees.items():
        s=1 if x>0 else -1
        put(x+s*6,y,z,b)
    for s in [-1,1]:
        for j in range(7):
            for h in range(2):put(s*(19+j),72+j//2+h,-32,'cherry_wood')
        for x in range(22,28):
            for z in (-31,-19):
                glow(s*x,77,z,13)
        # Framing lanterns and brass piano hinges.
        for z in (-9,-15,-21,-27):
            h=68+(-z-6)//3
            for j in range(2):put(s*18,h+j,z,'waxed_oxidized_cut_copper')
            put(s*18,h+2,z,'sea_lantern' if s<0 else 'ochre_froglight')
            put(s*18,h+3,z,'polished_blackstone_slab')
        for k in range(12):
            x,y,z=strip(s,k)
            put(x,y-1,z,'waxed_cut_copper')
            put(x,y,z,'cyan_terracotta' if s<0 else 'brown_terracotta')
    # The pitch rail has one column for every sounding semitone from G3 to F7.
    for x in range(-23,24):
        p=x+78
        black=p%12 in (1,3,6,8,10)
        for y in range(73,77):
            put(x,y,-37,'dark_prismarine' if y<76 else 'polished_blackstone_bricks')
        put(x,76,-36,'waxed_oxidized_cut_copper' if p%12 else 'ochre_froglight')
        put(x,77,-37,'polished_blackstone' if black else 'smooth_quartz')
        put(x,77,-36,'black_concrete' if black else 'quartz_pillar')
        if black:put(x,78,-37,'black_concrete')
        for y in range(78,82):cells.pop((x,y,-36),None)
        if p%4==0:glow(x,78,-35,12)
    for s in (-1,1):
        for y in range(71,81):
            put(s*24,y,-37,'stripped_mangrove_log')
        put(s*24,78,-37,'gold_block')
        put(s*24,81,-37,'ochre_froglight')
        for k in range(6):
            x=s*(25+k)
            put(x,78+k,-37,'waxed_oxidized_cut_copper')
            put(x,79+k,-37,'sea_lantern' if k%2==1 else 'dark_prismarine')
    # Soft fill above the wood. Always keep the first space above each tile empty.
    for j in range(9):
        for x in range(-14,15,4):
            glow(x,71+j,-8-3*j,13)
    for x in [-10,-5,0,5,10]:
        glow(x,69,-5,11)
    # Thin rings of stars above the two flanks, leaving the middle clear.
    for s in [-1,1]:
        for k in range(16):
            x=s*(30+(k*7)%18)
            y=80+(k*k*3+k*5+(1 if s==-1 else 2))%24
            z=-44-(k*11)%17
            put(x,y,z,'sea_lantern' if k%3==0 else 'ochre_froglight')
    # Recess a dark piano case into the floor. The key tops are individual display
    # entities. Remove the old console from the shot and give the player a balcony.
    for x in range(-15,16):
        for z in range(-6,0):
            for y in range(67,72):cells.pop((x,y,z),None)
            put(x,66,z,'black_concrete' if -14<=x<=13 and z<-1 else 'polished_blackstone')
            if x in (-15,14) or z==-1:
                put(x,67,z,'polished_blackstone_slab' if x not in (-15,14) or z not in (-6,-1) else 'ochre_froglight')
        if x%4==0:glow(x,69,-4,11)
    for s in [-1,1]:
        for y in range(67,72):cells.pop((s*9,y,0),None)
        for z in range(-6,0):put(-15 if s<0 else 14,66,z,'polished_blackstone')
        put(-15 if s<0 else 14,67,-3,'ochre_froglight')
        glow(s*2,77,9,13)
    for x in (-7,-5,-3,-1,0,2,4,6):put(x,66,0,'waxed_cut_copper')
    for x in (-2,1):put(x,66,0,'ochre_froglight')
    for x in range(-5,6):
        for z in range(6,14):
            b='dark_prismarine' if abs(x) in (4,5) else 'polished_blackstone_bricks'
            if z in (6,13):b='waxed_oxidized_cut_copper'
            if abs(x)==4 and z in (6,10,13):b='ochre_froglight'
            put(x,73,z,b)
            if abs(x)==5 or z==6:
                put(x,72,z,'polished_blackstone_bricks')
            if abs(x)==5 and z in (6,10,13):
                for y in range(67,73):put(x,y,z,'stripped_mangrove_log')
                put(x,74,z,'polished_blackstone_wall')
                put(x,75,z,'soul_lantern')
    put(0,73,10,'sea_lantern')
    for s in (-1,1):
        for y in range(74,77):put(4*s,y,7,'dark_prismarine')
        put(4*s,76,7,'lantern')
        for z in range(8,13):put(s*5,74,z,'polished_blackstone_wall')
    signs=[]
    for x,key_,a,b,mat,ink in KEYS:
        put(x,74,7,mat)
        put(x,75,7,'polished_blackstone_button[face=floor,facing=south]')
        put(x,73,7,'ochre_froglight')
        signs.append('setblock %d 74 8 minecraft:dark_oak_wall_sign[facing=south]{is_waxed:1b,front_text:{has_glowing_text:1b,color:"%s",messages:["","%s","%s",""]}}'%(x,ink,a,b))
    for t in array(data):
        assert cells[t.pos].startswith('note_block') and cells[t.lamp].startswith('redstone_lamp'),t
        assert t.power not in cells and (t.x,t.y+1,t.z) not in cells and cells[t.x,t.y-1,t.z]==t.block
    return cells,signs

# Constant heading per shot avoids visible angular steps in entity rotation packets.
# Displacements between the start and finish of a shot are in world blocks.
# A second camera moves to each incoming shot while still out of view.
SHOTS=[
 (0,180,-1.4,(-2.1,78.5,-2.7),(0,76.5,4.8)),
 (5,180,7.0,(0,77.6,6.6),(0,76.0,3.6)),
 (9,207,39.4,(-10.6,80.7,0.5),(-7.0,78.8,1.6)),
 (17,180,5.6,(0,76.5,5.7),(0,76.4,5.3)),
 (19,180,7.05,(0,78.5,5.8),(0,76.6,3.6)),
 (27,151.9,39.4,(10.5,80.1,1.5),(7.8,79,.2)),
 (35,180,66.1,(-3.2,91,-5.0),(3.2,89,-4.5)),
 (43,208.13,43.6,(-9.3,79.9,-1),(-6.0,78.8,1.6)),
 (51,180,46.4,(-2.9,78.2,3.4),(2.9,78.8,3.0)),
 (59,155,40.8,(8.5,79,0),(11.5,81.2,2.5)),
 (67,180,2.82,(0,76.8,6.5),(0,77.0,3.8)),
 (71,180,7.05,(0,76.8,6.9),(0,76.2,3.5)),
 (79,211,42.2,(-11,79.6,.2),(-8.2,79.0,1.2)),
 (87,180,42.2,(-3.4,85,1.6),(3.4,83.8,2.0)),
 (95,154.7,39.4,(9.5,77.9,0.8),(7.5,76.7,1.5)),
 (103,180,7.06,(0,78,4.6),(0,77.2,4.5)),
 (104,180,63.3,(0,91,-4.3),(0,89,-5.7)),
 (112,207,39.4,(-10,80.5,1),(-7.4,77.5,.2)),
 (119,180,5.7,(0,77.5,5.4),(0,77.2,6.4)),
 (121,180,47.8,(-3.5,77.1,3.4),(2,76.1,3)),
 (130,157.6,40.8,(7.1,77.8,-.1),(10.3,80.6,2.8)),
 (136,180,4.25,(0,76.4,4.8),(0,77.9,6.9)),
 (138,180,7.03,(0,77.7,6.5),(0,76.5,3.2)),
 (146,206,40.8,(-9.5,79.2,1.1),(-6.1,77.5,2.5)),
 (154,180,66.1,(-3.0,90.5,-4.8),(3.0,89.5,-5.4)),
 (158,150.5,42.2,(10.2,79.8,.5),(7.9,78.0,1.5)),
 (162,180,43.6,(0,83.1,3.3),(0,80.4,.8)),
 (166,180,7.04,(0,77.1,3.2),(0,78.9,6.8)),
 (169,180,5.64,(0,76.4,4.9),(0,77.9,7.5))]
STILL=(.5,77.24,6.95,180,7.04)
def pos(i,t):
    b,yaw,pit,src,dest=SHOTS[i]
    a=atbar(b)
    end=atbar(SHOTS[i+1][0]) if i+1<len(SHOTS) else END
    u=min(1.,max(0.,(t-a)/(end-a)))
    f=u*(.52+.48*u*(3-2*u))
    v=[x+f*(y-x) for x,y in zip(src,dest)]
    return (v[0]+.5,v[1],v[2]+.5,yaw,pit)
def shotat(t):
    return next(i for i in reversed(range(len(SHOTS))) if atbar(SHOTS[i][0])<=t)
def rig(i):
    return '@e[type=minecraft:item_display,tag=kg.cam%d,limit=1]'%(i%2)
def angles(p):
    return ' '.join('%.4f'%t for t in p)
def fly(i,t):
    return 'tp '+rig(i)+' '+angles(pos(i,t))
def cut(i):
    return 'execute as @a[tag=kg.show] run spectate '+rig(i)+' @s'
def camera(data):
    d=np.array([pos(shotat(t),t)[:3] for t in range(END)])
    q=np.array([k.pos for k in array(data)])+.5
    longest=float(np.linalg.norm(d[:,None,:]-q[None,:,:],axis=2).max())
    assert longest<47 and max(dist(q1,STILL[:3]) for q1 in q)<47
    print('Camera safety',round(longest,2),'blocks;',len(SHOTS),'shots')
    ev=defaultdict(list)
    for i,(bar,*_) in enumerate(SHOTS):
        start=atbar(bar)
        stop=atbar(SHOTS[i+1][0]) if i+1<len(SHOTS) else END
        if i:
            ev[start-16].append(fly(i,start))
            ev[start].append(cut(i))
        for t in range(start,stop,2):
            ev[t].append(fly(i,min(t+3,stop-1)))
    return ev
if __name__=='__main__':
    notes=read_notes()
    print('Stage blocks',len(layout(notes)[0]),'duration',END,'excerpt',SHORT)
    camera(notes)
