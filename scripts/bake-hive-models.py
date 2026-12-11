"""Build the articulated Hiveform meshes. Coordinates are millitiles, nose toward -Z."""
from collections import defaultdict
from math import cos, sin, pi, sqrt
from pathlib import Path

OUTPUT = Path(__file__).resolve().parents[1] / "models/units/hiveform.fpr"


def cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


def norm(a):
    length = sqrt(sum(v*v for v in a))
    return tuple(v/length for v in a)


class Sculpt:
    def __init__(self):
        self.parts = defaultdict(list)

    def rings(self, material, rings):
        for low, high in zip(rings, rings[1:]):
            for i in range(len(low)):
                j = (i+1) % len(low)
                for face in [(low[i], low[j], high[j]), (low[i], high[j], high[i])]:
                    points = [tuple(round(v) for v in p) for p in face]
                    if len(set(points)) == 3:
                        self.parts[material].append(points)

    def pod(self, mat, x, y, z, w, h, depth):
        rings = []
        for level in range(6):
            lat = pi * level / 5 - pi/2
            rings.append([(x+w*cos(lat)*cos(a*pi/5), y+h*sin(lat),
                           z-depth*cos(lat)*sin(a*pi/5)) for a in range(10)])
        self.rings(mat, rings)

    def limb(self, mat, *nodes, ribs=6):
        rings = []
        for i, (x,y,z,r) in enumerate(nodes):
            prev, nxt = nodes[max(i-1,0)], nodes[min(i+1,len(nodes)-1)]
            axis = norm([nxt[j]-prev[j] for j in range(3)])
            side = norm(cross(axis, (0,0,1) if abs(axis[2])<.9 else (1,0,0)))
            up = cross(axis, side)
            rings.append([tuple(v+r*(side[j]*cos(a*2*pi/ribs)+up[j]*sin(a*2*pi/ribs))
                                for j,v in enumerate((x,y,z))) for a in range(ribs)])
        self.rings(mat, rings)

    def sail(self, mat, root, tip, back, ridge):
        self.parts[mat].extend([[root,tip,ridge],[tip,back,ridge],[back,root,ridge],
                                [root,back,tip]])


def shield(m, mat, x, y, z, width, rise, length):
    """Pointed shell with two sloping faces and a raised median keel."""
    outline=[(0,-1),(.64,-.64),(1,.22),(.68,.89),(0,.62),(-.68,.89),(-1,.22),(-.64,-.64)]
    rim=[(x+a*width,y+rise*(.17 if abs(a)<.7 else 0),z+b*length) for a,b in outline]
    spine=[(x+a*width*.62,y+rise*(.54 if b>0 else .42),z+b*length*.57) for a,b in outline]
    ridge=(x,y+rise,z+.07*length)
    underside=(x,y-rise*.12,z)
    for i,a in enumerate(rim):
        j=(i+1)%len(rim)
        b,hi,hj=rim[j],spine[i],spine[j]
        m.parts[mat].extend([[a,hi,hj],[a,hj,b],[hi,ridge,hj],[a,b,underside]])


def place(dst, src, x, z, size, yaw):
    for mat,faces in src.parts.items():
        for face in faces:
            dst.parts[mat].append([(x+size*(a*cos(yaw)+c*sin(yaw)),b*size,
                                    z+size*(c*cos(yaw)-a*sin(yaw))) for a,b,c in face])


def hunter(card):
    m=Sculpt()
    # Each body has its own pose. Only the pack formation is instanced.
    if card==85:
        m.pod("shell",0,236,40,370,165,409)
        for n in range(3):
            shield(m,"bone",0,272+n*8,-228+205*n,390-22*n,169,235)
            shield(m,"shell",0,287+n*8,-222+205*n,365-22*n,169,219)
        shield(m,"bone",0,175,-342,210,155,199)
    elif card==86:
        m.pod("shell",0,363,136,154,147,337)
        m.limb("shell",(0,370,-15,136),(0,525,-161,116),(0,826,-244,85),(0,985,-377,80))
        m.sail("bone",(0,333,-110),(0,949,-389),(0,790,-526),(42,649,-345))
        shield(m,"shell",0,971,-413,146,99,239)
    else:
        ravager=card==89
        m.pod("bone",0,460,25,165,144,335)
        for n in range(3):
            shield(m,"shell",0,490+40*(2-n),-166+178*n,222-n*19,149,253)
            m.limb("bone",(0,594-n*23,-80+175*n,60),(0,691-n*22,73+175*n,36),
                   (0,713-n*21,146+175*n,0))
        shield(m,"shell",0,438,-355,172,160,228)
    for side,leg in [(-1,"left"),(1,"right")]:
        def pt(x,y,z,r):
            return (side*x,y,z,r)
        if card==85:
            m.limb("bone",pt(128,280,-396,15),pt(217,501,-514,10),pt(336,591,-650,6),pt(444,566,-735,0))
            for n in range(3):
                z=-240+211*n
                m.limb(leg,pt(195,178,z,68),pt(357,207,z,56),pt(427,31,z-60,29),pt(453,10,z-101,0))
            eye=(151,252,-440)
        elif card==86:
            m.pod("light",side*117,959,-429,91,73,112)
            m.limb("bone",pt(67,1003,-405,30),pt(112,1100,-240,16),pt(150,1118,-127,0))
            m.limb("bone",pt(75,928,-470,38),pt(82,895,-593,22),pt(71,850,-612,0))
            for n in range(2):
                z=-142+n*367
                m.limb(leg,pt(97,392,z,55),pt(271,471,z-140,42),pt(398,24,z-215,16),pt(425,8,z-243,0))
            continue
        else:
            if ravager:
                # Paired back-swept cheek fins carry the skull silhouette into the shoulders.
                m.sail("bone",(side*52,403,-532),(side*281,769,-130),
                       (side*139,540,-173),(side*178,593,-322))
                m.sail("shell",(side*64,439,-504),(side*273,749,-126),
                       (side*161,565,-164),(side*184,599,-294))
            for n in range(3):
                z=-227+195*n
                if ravager and n==0:
                    m.limb(leg,pt(144,472,z,84),pt(334,635,-416,78),pt(464,423,-572,81),
                           pt(459,211,-645,47),pt(333,64,-680,0))
                else:
                    m.limb(leg,pt(136,450,z,46),pt(307,558,z+93,44),
                           pt(483,125,z-60,25),pt(532,12,z-106,13),pt(551,35,z-148,0))
            m.limb("bone",pt(80,466,-431,38),pt(107,375,-547,29),pt(54,344,-603,0))
            eye=(103,509,-460)
        m.pod("light",side*eye[0],eye[1],eye[2],32,21,39)
    return m


def burrowers(m):
    # A foremost open spiral of cutters; two trailing worms break the bank at other angles.
    for x,z,h,r,lean in [(35,-230,535,295,-.5),(-460,190,490,150,.52),(449,320,736,168,.37)]:
        outer=Sculpt()
        for i in range(6):
            y=h*i/6
            outer.pod("shell",0,y,60-y*.37,r*(.7+.05*i),h*.21,r)
            if i%2==0:
                shield(outer,"bone",0,y+42,110-y*.37,r*.82,68,r*.91)
        # The crown faces forward and up, its swept teeth surrounding a hollow mouth.
        for j in range(9):
            a=2*pi*j/9
            def tooth(angle,rad,forward):
                u,v=rad*cos(angle),rad*sin(angle)
                return (u,h+.58*v+.8*forward,-h*.37+.8*v-.58*forward)
            outer.sail("bone",tooth(a,r*.94,-60),tooth(a+.55,r*.35,75),
                       tooth(a+.65,r,-55),tooth(a+.24,r*.72,72))
        outer.pod("light",0,h+18,-h*.37-45,38,23,29)
        place(m,outer,x,z,1,lean)


def relay(m):
    # The illustration has one tall neural flower and two satellites on stilt roots.
    for x,z,h,r in [(0,-72,880,1),(-503,215,525,.55),(488,260,603,.6)]:
        for j in range(4):
            a=2*pi*j/4+.32
            def stalk(rad,y,depth):
                return (x+rad*cos(a),y,z+rad*sin(a),depth)
            m.limb("shell",stalk(272*r,9,14),stalk(178*r,h*.35,67*r),stalk(45*r,h*.67,68*r),stalk(9,h,34*r))
        m.pod("light",x,h,z,101*r,150*r,93*r)
        for j in range(6):
            a=j*pi/3
            def petal(rad,y,offset=0):
                return (x+r*(rad*cos(a)-offset*sin(a)),h+y*r,z+r*(rad*sin(a)+offset*cos(a)))
            m.sail("bone",petal(29,-132),petal(336,204),petal(206,4,-78),petal(157,31,71))
            m.sail("shell",petal(48,-108),petal(300,162),petal(188,6,-54),petal(153,45,55))
            m.limb("bone",(*petal(92,41),12*r),(*petal(146,257),9*r),(*petal(111,344),4*r))
            m.pod("light",*petal(111,344),14*r,15*r,14*r)


def structures(m, card):
    if card==81:
        m.pod("light",0,411,0,570,361,465)
        for i in range(4):
            a=pi/4+i*pi/2
            def node(r,y,w):
                return (r*cos(a),y,r*sin(a),w)
            m.limb("shell",node(795,16,46),node(556,129,145),node(523,463,117),
                   node(346,668,86),node(68,745,32))
            m.limb("bone",node(692,33,33),node(573,235,45),node(505,517,46),node(295,731,25),node(50,746,0))
            for bend in (-.26,.26):
                m.limb("shell",node(530,90,56),(675*cos(a+bend),44,675*sin(a+bend),37),
                       (875*cos(a+2*bend),18,875*sin(a+2*bend),3))
        shield(m,"shell",0,668,0,245,96,236)
    elif card==82:
        for side in (-1,1):
            m.limb("shell",(side*720,10,180,98),(side*382,295,120,162),(side*164,660,50,146),
                   (side*120,1020,40,85),(side*(80 if side<0 else 228),1460+side*100,92,0))
            m.limb("bone",(side*628,16,-190,64),(side*305,331,-112,77),(side*110,805,-72,45),(side*81,1200,6,0))
            for n in range(3):
                y=480+n*247; reach=795-92*n
                root=(side*95,y,10);tip=(side*reach,y+215,260)
                m.sail("light",root,tip,(side*(reach-55),y+12,65),(side*390,y+112,-97))
                m.limb("shell",(*root,38),(side*389,y+119,-95,30),(*tip,2))
    elif card==83:
        m.pod("light",0,258,0,292,242,310)
        for j in range(4):
            a=pi/4+j*pi/2; h=626+147*(j%2)
            def arm(r,y,w):
                return (r*cos(a),y,r*sin(a),w)
            m.limb("shell",arm(706,14,88),arm(515,162,141),arm(516,h*.69,103),arm(414,h,83))
            m.limb("bone",arm(504,h*.68,88),arm(415,h,92),arm(267,h+72,61),arm(175,h-50,2))
            m.limb("bone",arm(416,h,56),arm(376,h+160,31),arm(323,h+200,0))
            m.limb("light",arm(178,h-45,10),(32*cos(a+.8),450,32*sin(a+.8),10),
                   (190*cos(a+2.8),324,190*sin(a+2.8),7))
    else:  # Siphons, with fluted open mouths inclined toward the target.
        for x,z,k in [(0,-150,1),(-431,214,.6),(439,266,.72)]:
            organ=Sculpt()
            organ.pod("bone",0,175,105,301,171,365)
            organ.limb("shell",(0,103,193,188),(0,249,36,179),(0,453,-95,128),(0,665,-174,122))
            rings=[]
            for radius,y in [(108,517),(131,674),(215,820),(230,839),(145,748),(71,649)]:
                rings.append([(radius*cos(a*pi/8),y+(24 if a%2==0 else -12)*radius/230-.54*radius*sin(a*pi/8),
                               -y*.4+85-radius*sin(a*pi/8)) for a in range(16)])
            organ.rings("bone",rings)
            organ.pod("light",0,758,-219,137,35,116)
            for j in range(8):
                a=j*pi/4
                organ.limb("shell",(115*cos(a),534,-129-115*sin(a),19),
                           (141*cos(a),689-40*sin(a),-187-141*sin(a),14),
                           (215*cos(a),859-118*sin(a),-250-215*sin(a),4))
            for side in (-1,1):
                organ.limb("shell",(side*292,18,320,33),(side*239,157,235,68),
                           (side*201,270,40,36),(side*113,585,-129,8))
            place(m,organ,x,z,k,x/1600)


def flier(apex):
    m=Sculpt()
    m.limb("shell",(0,334,-530,32),(0,401,-370,127),(0,405,-135,166),
           (0,362,152,100),(0,354,434,63),(0,400,718,33),(0,481,981 if apex else 768,0))
    shield(m,"shell",0,431,-316,157,119,238)
    for side,wing in [(-1,"left"),(1,"right")]:
        m.pod("light",side*92,415,-431,48,35,65)
        m.limb("bone",(side*88,384,-423,36),(side*74,296,-541,19),(side*42,265,-556,0))
        m.limb("shell",(side*84,340,125,65),(side*243,298,317,61),
               (side*168,167,-101,26),(side*97,155,-222,0))
        for rear in range(2 if apex else 1):
            length=(1121 if apex else 889)-rear*145
            z=-155+rear*298
            # Lens-shaped wing with a leading spar, a cambered membrane and cross veins.
            bands=[]
            for t,width in [(0,9),(.24,89),(.56,122),(.79,98),(1,3)]:
                center=(side*(83+length*t),430+197*t+54*sin(pi*t),z+(-321+rear*816)*t)
                x,y,cz=center
                bands.append([(x,y,cz-width),(x,y+26*sin(pi*t),cz),(x,y-9,cz+width)])
            for a,b in zip(bands,bands[1:]):
                for j in range(2):
                    m.sail(wing,a[j],b[j],b[j+1],a[j+1])
            for j in (0,2):
                m.limb(wing+"Veins",*[(*b[j],17-i*3) for i,b in enumerate(bands)])
            for a,b in zip(bands[1:-1],bands[2:]):
                m.limb(wing+"Veins",(*a[0],13),(*b[1],11),(*a[2],10))
    for n in range(3):
        shield(m,"bone",0,462-n*24,-95+n*128,100-n*15,68,126)
    return m


def siege(m, card):
    master=card==94
    height=579 if master else 493
    m.pod("shell",0,height,54,518 if master else 434,306,650)
    for n in range(3):
        z=-277+n*269
        width=(590 if master else 489)-n*43
        shield(m,"bone",0,height+51-n*11,z,width,264,304)
        shield(m,"shell",0,height+73-n*11,z+10,width-20,259,288)
        # Pale trailing margins trace each overlapping plate above the dark dome.
        for side in (-1,1):
            m.limb("bone",(0,height+328-n*11,z+34,11),(side*width*.45,height+260-n*11,z+72,15),
                   (side*width*.71,height+161-n*11,z+101,18),(side*width*.92,height+111-n*11,z+125,9))
    shield(m,"shell",0,height-74,-510,272,202,265)
    for s,leg in [(-1,"left"),(1,"right")]:
        m.pod("light",s*160,height-8,-645,47,29,50)
        for n in range(3):
            z=-354+n*333
            m.limb(leg,(s*278,height-15,z,103),(s*493,height+15,z-61,121),
                   (s*603,172,z-150,91),(s*632,33,z-216,58))
            shield(m,leg,s*501,height,z-59,142,126,168)
            # Inset rows run with the forearm; both animate on this side of the animal.
            for band in range(2):
                m.limb(leg,(s*574,305-band*89,z-145,81),(s*610,276-band*89,z-159,96),
                       (s*622,259-band*89,z-166,84))
        if master:
            m.limb("bone",(s*165,495,-574,95),(s*244,357,-715,81),
                   (s*203,237,-822,55),(s*101,199,-834,22),(s*65,233,-793,0))
        else:
            m.limb(leg,(s*297,475,-327,141),(s*492,383,-518,175),(s*521,185,-646,188))
            for i in range(2):
                shield(m,leg,s*517,223+i*127,-598+i*84,204,134,234)
            for j in (-1,0,1):
                m.limb(leg,(s*514+j*93,155,-661,61),(s*532+j*93,63,-785,44),(s*529+j*93,30,-860,0))
    if master:
        for s in (-1,1):
            m.limb("bone",(s*141,580,-511,23),(s*308,681,-625,17),(s*458,644,-836,6),(s*502,576,-897,0))
    else:
        m.limb("bone",(0,491,-545,116),(0,615,-694,89),(0,902,-777,42),(0,1080,-730,0))


def queen(m):
    m.pod("shell",0,453,192,432,306,482)
    m.limb("shell",(0,397,15,185),(0,657,-58,128),(0,903,-167,94))
    shield(m,"bone",0,914,-210,151,111,188)
    for s,leg in [(-1,"left"),(1,"right")]:
        m.pod("light",s*93,954,-316,26,19,28)
        for n in range(3):
            z=-180+n*278
            m.limb(leg,(s*264,479,z,88),(s*456,567,z+52,82),(s*582,207,z-69,40),(s*661,14,z-111,0))
            m.pod("bone",s*(248+24*(n%2)),618-n*25,z+142,128,145,154)
            m.pod("bone",s*(365+12*(n%2)),552-n*22,z+168,90,101,99)
            shield(m,"shell",s*218,619-n*25,z+63,108,99,138)
        for j in range(3):
            h=1320-j*105; reach=170+j*144
            root=(s*50,906,-77);tip=(s*reach,h,-6+j*73)
            m.sail("shell",root,tip,(s*(reach+113),h-206,30+j*73),(s*reach*.64,1074,-144+j*40))
            m.limb("bone",(*root,20),(s*reach*.63,1111,-116+j*40,20),(*tip,0))
    for x,z,k in [(-568,-337,.19),(467,-456,.16)]:
        place(m,hunter(84),x,z,k,x/720)


def sculpt(card):
    m=Sculpt()
    if card==80:
        # Asymmetric mud skirt and a continuous membrane drawn up around the mantle.
        for mat, profile in [
            ("mud", [(1,12),(.95,48),(.55,63),(0,64)]),
            ("pool", [(.94,43),(.83,76),(.72,62),(.56,95),(.38,110),(0,125)]),
        ]:
            rings=[]
            for radius,height in profile:
                ring=[]
                for n in range(32):
                    a=2*pi*n/32
                    ripple=radius*(1+.075*sin(3*a)+.055*cos(5*a))
                    ring.append((910*ripple*cos(a),height+10*radius*sin(3*a),-760*ripple*sin(a)))
                rings.append(ring)
            m.rings(mat,rings)
        # Cross sections run from the broad salamander muzzle to a trailing ribbon.
        rings=[]
        for z,x,width,height in [(-618,-54,0,12),(-570,-48,218,73),(-465,-40,325,130),
                                 (-270,-26,320,215),(-30,5,397,356),(175,59,367,320),
                                 (330,112,268,220),(440,170,174,112),(545,222,84,53),(620,253,0,10)]:
            rings.append([(x+width*cos(a*pi/8),85+height*max(0,sin(a*pi/8)),z) for a in range(9)]
                         + [(x-width,50,z),(x+width,50,z)])
        m.rings("mantle",rings)
        for side in (-1,1):
            m.pod("eyes",-40+side*226,176,-478,59,32,43)
            m.pod("mark",-40+side*226,185,-513,31,8,9)
            for n in range(3):
                z=10+86*n
                m.limb("gills",(29+side*145,420-n*11,z,6),(29+side*286,339-n*9,z-43,26),
                       (29+side*376,230-n*6,z-90,24),(29+side*405,107,z-125,3))
        for x,z,lean,h in [(-610,50,-1,365),(545,320,1,285)]:
            m.limb("wood",(x,34,z,78),(x+lean*34,148,z+16,53),(x+lean*86,h,z+44,9))
            m.limb("wood",(x+lean*38,170,z+18,37),(x-lean*38,223,z-31,20),(x-lean*61,h-13,z-48,2))
    elif card in (81,82,83,91):
        structures(m,card)
    elif card in (84,85,86,89):
        poses={
            84:[(0,-260,.84,.05),(-445,265,.42,-.28),(415,160,.52,.34),(-95,520,.31,-.15)],
            85:[(0,-200,.86,0),(-550,155,.65,-.18),(545,208,.63,.21)],
            86:[(120,-185,.95,.1),(-540,220,.70,-.34)],
            89:[(0,-220,.91,-.05),(-432,325,.55,-.38),(428,256,.58,.31)],
        }
        body=hunter(card)
        for x,z,size,yaw in poses[card]:
            place(m,body,x,z,size,yaw)
    elif card==87:
        burrowers(m)
    elif card==88:
        relay(m)
    elif card in (92,95):
        if card==95:
            m=flier(True)
        else:
            flight=flier(False)
            for x,z,k,yaw in [(20,-200,.71,.08),(-456,202,.38,-.20),(433,290,.38,.24)]:
                place(m,flight,x,z,k,yaw)
    elif card==93:
        queen(m)
    else:
        siege(m,card)
    return m.parts


def main():
    lines=["# Generated by scripts/bake-hive-models.py; independently animated material groups."]
    names=[]
    for card in range(80,96):
        for mat,faces in sculpt(card).items():
            name=f"hive{card}_{mat}"
            names.append(name)
            chunks=[" ".join(str(round(v)) for tri in faces[i:i+12] for point in tri for v in point)
                    for i in range(0,len(faces),12)]
            lines.append(name+' = ' + '\n  + '.join('"'+s+' "' for s in chunks)+'.')
    lines.append('meshes = ['+',\n  '.join(f'("{n}",{n})' for n in names)+'].')
    OUTPUT.write_text('\n'.join(lines)+'\n')


if __name__=="__main__":
    main()
