"""Architecture of the floating Moonstage at (0,67,0) facing north."""
from sequencer import *
import random, math
from math import cos,sin,pi,hypot
def world(data):
    cells={}
    rng=random.Random(168)
    def setb(x,y,z,b,overwrite=True):
        p=(round(x),round(y),round(z))
        if b=='air':cells.pop(p,None)
        elif overwrite or p not in cells:cells[p]=b
    def free(x,y,z,b):setb(x,y,z,b,False)
    def rect(x,y,z,u,v,w,b):
        for i in range(x,u+1):
            for j in range(y,v+1):
                for k in range(z,w+1):
                    setb(i,j,k,b)
    def pole(x,y,z,h,b):rect(x,y,z,x,y+h-1,z,b)
    def traced(x1,y1,z1,x2,y2,z2,block):
        n=max(abs(x1-x2),abs(y1-y2),abs(z1-z2),1)
        for j in range(n+1):
            f=j/n
            setb(x1+(x2-x1)*f,y1+(y2-y1)*f,z1+(z2-z1)*f,block)
    ink='polished_blackstone_bricks'
    ink2='deepslate_tiles'
    line='polished_deepslate'
    tile='polished_blackstone'
    dark='black_concrete'
    satin='black_glazed_terracotta'
    teal='dark_prismarine'
    jade='waxed_oxidized_cut_copper'
    aqua='sea_lantern'
    violet='amethyst_block'
    gold='gold_block'
    honey='ochre_froglight'
    pearl='pearlescent_froglight'
    pink='pink_concrete'
    white='smooth_quartz'
    larch='stripped_mangrove_log'
    cherry='cherry_leaves[persistent=true]'
    light='light[level=13]'
    # Two floating floors with narrow gold keylines and independent parapets.
    for x in range(-33,34):
        for z in range(-45,21):
            r=hypot(x,(z+12)*.98)
            if r>31.55:continue
            a=math.atan2(z+12,x)
            step=math.cos(a*16)>.96
            floor=ink2
            if r>=30.35:floor=honey if step else tile
            elif r>=29.35:floor=jade
            elif r>=28.35:floor=ink
            elif r>=27.35:floor=line
            elif r>=26.35:floor=gold if step else teal
            elif r>=24.9:floor=teal
            elif int(r)%6==0:floor=line
            elif (x//3+z//3)%2:floor=ink
            if (abs(x) in [16,17] and -31<z<8):floor=jade if abs(x)==16 else tile
            if z in [6,7] and abs(x)<20:floor=jade if z==6 else teal
            if abs(x)==16 and z%5==0:floor=aqua
            setb(x,66,z,floor)
            if r>29.8:
                setb(x,65,z,ink)
                setb(x,64,z,jade if r<30.9 else line)
                if r<30.4:setb(x,63,z,honey if step else ink2)
            elif r>28.9:
                setb(x,65,z,teal);setb(x,64,z,ink2);setb(x,63,z,gold)
            elif r<22.6:
                setb(x,65,z,dark)
    for j in range(24):
        a=2*pi*j/24
        x,z=round(30.6*cos(a)),round(30.6*sin(a)/.98-12)
        pole(x,67,z,1,tile)
        setb(x,68,z,'lantern' if j%3 else 'soul_lantern')
        pole(x,62,z,2,ink);setb(x,61,z,gold)
        pole(x,57-j%3,z,4+j%3,'iron_chain')
        setb(x,56-j%3,z,'lantern[hanging=true]')
    # The round listening pad and long approach.
    for x in range(-9,10):
        for z in range(-6,18):
            r=hypot(x,z)
            r1=hypot(x+1.8,z-.2)
            if r<8:
                b=tile
                if 6.95<=r<8:b=teal
                if 6.7<=r<7.3:b=jade
                if 4.8<=r<5.5:b=pearl if abs(x*z) in [0,12] else white
                if r<4.8:b='blue_terracotta'
                if r<3.85 and r1>=4.2:b=honey if z==0 or x==0 else gold
                if r<1.2:b=jade
                if x==0 and z==0:b=aqua
                setb(x,66,z,b)
            elif abs(x)<=4 and z>5:
                setb(x,66,z,teal if abs(x)==4 else line if abs(x)==3 else 'polished_blackstone_bricks')
                if abs(x)==3 and z%3==0:setb(x,66,z,honey)
    for sign in [-1,1]:
        for z in range(7,17,4):
            x=sign*5
            pole(x,67,z,1,ink)
            setb(x,68,z,'soul_lantern')
        for x in range(6,15):
            setb(x*sign,66,0,teal if x%3 else honey)
    # Stair-stepped wooden instrument housings. Air at each power inlet is intentional.
    widths=[14,11,12,16,12,14,15,10,6]
    for j,wid in enumerate(widths):
        z,y=-8-3*j,68+j
        for x in range(-wid,wid+1):
            rect(x,66,z-1,x,y-2,z+1,ink2 if abs(x)<wid-1 else teal)
            setb(x,y-2,z+1,ink if (x+j)%2 else line)
            setb(x,y-1,z-1,ink)
            setb(x,y-1,z,line)
            setb(x,y-1,z+1,teal)
            if abs(x)>=wid-1 and not (j==3 and abs(x)==15):
                setb(x,y-1,z+1,gold if abs(x)==wid-1 else jade)
                setb(x,y-1,z,honey if abs(x)==wid-1 else ink)
            if abs(x)==wid:
                setb(x,y,z,teal);setb(x,y+1,z,'lantern' if j%2==0 else 'soul_lantern')
            if abs(x)>1 and abs(x)%5==0 and j>0:setb(x,y-2,z+1,honey)
    for t in array(data):
        a,y,z=t.pos
        setb(a,y-1,z,t.block)
        setb(a,y,z,f'note_block[instrument={t.i},note={t.n},powered=false]')
        setb(a,y+1,z,'air')
        setb(*t.lamp,'redstone_lamp[lit=false]')
        setb(*t.power,'air')
    # Silver and gold stair rails.
    for side in [-1,1]:
        for x in (18,21):
            for z in range(-31,-5):
                y=67+(-z-6)//3
                if x==21:y-=1
                pole(side*x,66,z,y-65,ink)
                setb(side*x,y,z,teal if x==18 else jade)
                if z%3==0:setb(side*x,y,z,aqua if x==21 else honey)
                if x==18 and z%6==0:setb(side*x,y+1,z,'lantern')
            for z in range(-31,-5):
                y=66+(-z-6)//3
                for i in (19,20):pole(side*i,66,z,y-65,line)
    # Enormous light-scattering crescent and orbit. Negative z is the backdrop.
    mx,my,mz=-12,87,-44
    for a in range(-15,16):
        for b in range(-15,16):
            r=hypot(a,b)
            c=hypot(a-4.9,b-2.35)
            if r<10.56 and c>9.06:
                kind=honey if r>9.35 or c<10.26 else pearl if b>1 else 'end_stone' if a<-7 else 'sandstone'
                if r<9 and c>11:kind=rng.choice([honey,white,'bone_block','smooth_sandstone',white])
                setb(mx+a,my+b,mz,kind)
                if r<9.4 and c>10:setb(mx+a,my+b,mz-1,gold)
            if 12.45<r<13.32 and (b>0 or a<4) and (a+b)%7!=6:
                setb(mx+a,my+b,mz-2,teal if (a+b)%4 else aqua)
    def star(x,y,z,r=1,block=honey):
        setb(x,y,z,block)
        if r>=1:
            for d in (-1,1):
                setb(x+d,y,z,gold if block==honey else white)
                setb(x,y+d,z,block)
                if r==2:setb(x,y+2*d,z,white)
    star(-9,87,-44,2);star(-5,91,-45,0,pearl)
    star(-3,84,-45,0);star(-4,97,-45,0,aqua)
    # Hand-drawn monoline block type in warm glass, above the high percussion.
    letters={'K':['10001','10010','10100','11000','10100','10010','10001'],
             'A':['01110','10001','10001','11111','10001','10001','10001'],
             'G':['01111','10000','10000','10111','10001','10001','01110'],
             'U':['10001','10001','10001','10001','10001','10001','01110'],
             'Y':['10001','10001','01010','00100','00100','00100','00100']}
    for j,c in enumerate('KAGUYA'):
        for l,row in enumerate(letters[c]):
            for a,v in enumerate(row):
                if v=='1':
                    x=2+6*j+a;y=90-l
                    setb(x,y,-47,pearl if l<5 else honey)
                    setb(x,y,-48,'blue_concrete')
    for i in range(2,37):
        if i not in range(16,23):setb(i,81,-47,teal if i%6 else aqua)
    star(19,81,-47,1,honey)
    for x,y,z,r in [(5,94,-47,1),(11,97,-48,0),(29,94,-48,1),(31,98,-47,0),(37,95,-40,1),(-31,91,-46,1),(-37,86,-42,2),(-21,103,-46,1),(-2,105,-44,0),(18,99,-54,1)]:
        star(x,y,z,r,aqua if r==0 else honey)
    # A torii at the back of the audience walkway.
    for side in [-1,1]:
        x=side*4
        pole(x,67,13,10,larch);pole(x,67,13,2,ink)
        setb(x,69,13,gold);setb(x,76,13,gold)
    rect(-6,74,13,6,74,13,larch);rect(-7,77,13,7,77,13,larch)
    rect(-8,78,12,8,78,14,ink)
    for side in [-1,1]:
        rect(side*8 if side==-1 else 7,79,12,side*7 if side==-1 else 8,79,14,teal)
        for i in [2,6]:
            pole(side*i,72,13,2,'iron_chain')
            setb(side*i,71,13,'lantern[hanging=true]')
    setb(0,76,13,honey);setb(0,75,13,gold)
    # Branching cherry trees, exposed lanterns, and small garden lamps.
    def tree(x,y,z,s,scale):
        d=int(6*scale)
        rect(x-2,y-1,z-2,x+2,y-1,z+2,teal)
        rect(x-1,y-1,z-1,x+1,y-1,z+1,'moss_block')
        pole(x,y,z,d,'cherry_log')
        for dx,dz in [(-1,0),(1,0),(0,-1),(0,1)]:
            pole(x+dx,y,z+dz,rng.randint(1,max(2,d-2)),'cherry_wood')
        for j in range(8):
            a=pi*2*j/8+.3
            reach=scale*rng.uniform(2.4,4.4)
            ax=x+round(1.5*s+reach*cos(a))
            ay=y+d+rng.randint(0,3)
            az=z+round(reach*sin(a))
            traced(x,y+d-3,z,ax,ay-1,az,'cherry_wood')
            for xx in range(-4,5):
                for zz in range(-4,5):
                    for yy in range(-2,3):
                        r=(xx**2+zz**2+yy**2*2.8)**.5
                        if r<scale*2.82+rng.uniform(-.45,.48):
                            free(ax+xx,ay+yy,az+zz,cherry)
            setb(ax,ay,az,pearl)
            if j%2==0:
                for i in range(1,4):setb(ax,ay-i,az,'iron_chain')
                setb(ax,ay-4,az,'lantern[hanging=true]')
        for a in (-1,1):
            setb(x+2*a,y,z,'soul_lantern')
    for s in [-1,1]:
        tree(24*s,67,-19,s,1.25)
        tree(14*s,67,4,s,1.)
        tree(17*s,67,10,s,.85)
        tree(19*s,68,-32,s,1.05)
        for x,z in [(9,-1),(11,8),(15,-4),(23,-8)]:
            x*=s
            pole(x,67,z,2,ink);setb(x,69,z,honey);setb(x,70,z,'polished_blackstone_slab')
            for a in (-1,1):setb(x,69,z+a,'acacia_trapdoor[open=true,facing='+('south' if a<0 else 'north')+']')
    # Luminous wayfinding and a console with freestanding labels.
    for side in [-1,1]:
        pole(side*4,67,-3,1,teal)
        setb(side*4,68,-3,'soul_lantern')
        setb(side*3,67,-3,'polished_blackstone_slab')
        for d in (-1,1):
            free(side*6,71,d*3,'light[level=11]')
    extra=[]
    for x,name,cn,en,base,button,color in buttons:
        setb(x,67,-3,base)
        setb(x,68,-3,button+'[face=floor,facing=south]')
        setb(x,66,-3,honey)
        ex='setblock %d 67 -2 minecraft:dark_oak_wall_sign[facing=south]{is_waxed:1b,front_text:{has_glowing_text:1b,color:"%s",messages:["","%s","%s",""]}}'%(x,color,cn,en)
        extra.append(ex)
    # Check that no decoration intrudes on an instrument or any trigger cell.
    for t in array(data):
        assert cells[t.pos].startswith('note_block') and cells[t.lamp].startswith('redstone_lamp'),t
        assert (t.x,t.y+1,t.z) not in cells and t.power not in cells,t
        assert cells[t.x,t.y-1,t.z]==t.block,t
    return cells,extra
def export_scene():
    cells,extra=world(read_notes())
    print('stage',len(cells),len(set(cells.values())),'states')
    text='\n'.join('%d %d %d %s'%(*p,c) for p,c in sorted(cells.items(),key=lambda a:(a[0][1],a[0][2],a[0][0])))
    (SOURCE/'stage.tsv').write_text(text+'\n',encoding='utf8')
    (SOURCE/'setup.txt').write_text('\n'.join(rules+extra)+'\n',encoding='utf8')
(SOURCE/'parts.txt').write_text('\n'.join('%03d %d'%(b,atbar(b)) for b,_ in chapters)+'\n',encoding='utf8')
if __name__=='__main__':export_scene()
