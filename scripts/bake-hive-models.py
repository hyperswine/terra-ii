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


def heavy(card):
    """Keep feet planted while the thorax breathes and the two weapons strike.
    Mobile groups share the body origin so wear and animation stay in register.
    """
    m = Sculpt()
    crusher, master = card == 90, card == 94
    h = {90: 561, 94: 481, 96: 648}[card]
    sides = [(-1, "left"), (1, "right")]

    def scute(x, y, z, w, rise, length, shell="plate", rim="rim"):
        # Expose a broad trailing edge even at the normal play camera.
        shield(m, rim, x, y, z, w, rise, length)
        shield(m, shell, x, y+33, z-15, w*.93, rise, length*.92)

    # Weight-bearing hindquarters with spurred toes. The low Roach Master
    # walks on six legs. The other two need space in front for their fists.
    for s, side in sides:
        for i, z in enumerate((463, 40, -394) if master else (487, 116)):
            x = (699 if master else 545) - (64 if i == 0 else 0)
            m.limb("feet", (s*259,h,z,145), (s*x,h-50,z+38,157),
                   (s*(x+111),157,z-9,93), (s*(x+125),27,z-81,49))
            shield(m,"feet",s*x,h-61,z,168,223,246)
            for d in (-1,1):
                m.limb("toes",(s*(x+110)+d*46,143,z-56,44),
                       (s*(x+136)+d*56,25,z-182,3))
    m.pod("hide",0,h,62,532 if master else 468,324,669)
    m.pod("hide",0,h-31,-533,267,212,267)
    for s, side in sides:
        m.pod("glow",s*161,h+4,-741,65,41,44)
        m.limb("ivory",(s*94,h-67,-711,45),(s*79,h-195,-819,5))
    scute(0,h+74,-545,313,145,314)
    if crusher:
        # High forward horn, paired shoulders and heavy flat-ended gauntlets.
        for i in range(3):
            scute(0,h+166-i*48,44+i*237,439-i*49,177,344)
        m.limb("ivory",(0,638,-521,143),(0,848,-702,98),(0,1140,-822,2),ribs=8)
        for s, side in sides:
            scute(s*407,h+89,-99,266,231,381)
            for i in range(3):
                m.pod("glow",s*(453-i*29),h+97,123+i*126,54,53,81)
            m.limb(side,(s*423,642,-178,181),(s*687,493,-321,217),
                   (s*774,278,-566,218),(s*779,120,-635,155),ribs=8)
            for i in range(2):
                shield(m,side+"Edge",s*(688+i*66),443-i*142,-369-i*158,247,214,280)
                shield(m,side,s*(688+i*66),481-i*142,-354-i*158,227,210,251)
            for d in (-1,0,1):
                m.limb(side+"Edge",(s*775+d*114,241,-704,74),
                       (s*780+d*108,92,-852+abs(d)*50,29))
    elif master:
        # A broad scalloped mantle with acidic gills under the rim.
        scute(0,h+76,63,860,265,795)
        for i in range(3):
            scute(0,h+244-i*46,-101+i*277,559-i*60,147,362)
        for s, side in sides:
            for i in range(3):
                z=-236+i*305
                scute(s*(501-i*28),h+98,z,337,166,333)
                m.pod("glow",s*(468-i*34),h+207,z-104,78,65,97)
                shield(m,"chitin",s*(646-i*28),h+163,z,251,168,265)
            m.limb("rim",(s*142,h+101,-605,34),(s*271,h+199,-798,23),
                   (s*576,h+239,-951,16),(s*763,h+161,-963,2))
            m.pod(side,s*239,h-32,-670,128,126,127)
            m.limb(side+"Edge",(s*222,h-21,-678,93),(s*327,h-75,-807,83),
                   (s*276,h-135,-981,60),(s*81,h-158,-1106,2),ribs=9)
    else:
        # A broken obsidian ridge. Split rock faces expose luminous seams.
        for i in range(3):
            scute(0,h+195-i*48,10+i*246,531-i*40,201,381,rim="glow")
        for s, side in sides:
            for i in range(3):
                x,z=s*(308+58*i),-105+245*i
                top=(1450 if s<0 else 1208)-i*152
                m.limb("rim",(x,657,z,164),(x+s*110,971-i*98,z+70,145),
                       (x+s*217,top,z+188,5),ribs=5)
                m.limb("plate",(x,709,z-66,136),(x+s*128,993-i*92,z+6,118),
                       (x+s*217,top+23,z+188,1),ribs=5)
                m.limb("glow",(x,766,z-193,36),(x+s*126,1001-i*99,z-114,27),
                       (x+s*199,top-25,z+141,2),ribs=5)
            m.limb("ivory",(s*221,644,-581,105),(s*364,812,-726,85),
                   (s*433,1050,-679,4))
            m.limb(side,(s*402,684,-121,201),(s*744,507,-294,249),
                   (s*727,263,-582,189),ribs=8)
            shield(m,side,s*679,534,-296,315,301,408)
            for i in (-1,0,1):
                x=s*725+i*134
                m.limb(side+"Edge",(x,341,-560,81),(x+i*20,245,-786,75),
                       (x+i*37,54,-932+abs(i)*81,3),ribs=7)
    # One tile is 2400 wide. Check the rest pose before any animation.
    assert all(max(abs(x),abs(z)) < 1200 for faces in m.parts.values()
               for tri in faces for x,y,z in tri)
    return m.parts


def matriarch():
    """A pale mask framed by a radial leaf ruff, with a brood on each flank."""
    m = Sculpt()
    m.pod("hide",0,447,102,570,350,623)
    for i in range(3):
        z = 308 - i*247
        shield(m,"gold",0,584,z,486-i*56,237,395)
        shield(m,"shell",0,615,z+21,450-i*56,246,368)
    for s in (-1,1):
        for i,z in enumerate((-384,84,495)):
            x=713 if i!=1 else 838
            m.limb("legs",(s*274,528,z,106),(s*x,621,z-90,116),
                   (s*(x+104),285,z-183,65),(s*(x+139),22,z-349,4))
            shield(m,"gold",s*x,562,z-91,156,154,229)
            shield(m,"legs",s*x,589,z-85,128,155,211)
            m.limb("gold",(s*x,688,z-21,51),(s*(x+129),829,z+128,1))
        for i in range(5):
            z=-159+161*i
            x=423+int(75*sin(i*pi/4))
            m.pod("pearl",s*x,680,z,110,133,113)
            m.pod("glow",s*x,796,z,44,28,49)
        m.limb("gold",(s*160,936,-363,54),(s*329,1070,-438,32),
               (s*445,1093,-598,3))
        m.limb("shell",(s*256,508,-356,85),(s*411,426,-604,91),
               (s*374,283,-786,55),(s*298,239,-945,3))
    m.limb("hide",(0,469,-129,232),(0,787,-362,172),(0,1050,-460,142))
    m.pod("mask",0,1000,-502,195,178,176)
    shield(m,"mask",0,967,-586,172,154,202)
    for s in (-1,1):
        m.pod("eyes",s*86,1031,-658,44,27,36)
        m.limb("mask",(s*111,1096,-492,67),(s*202,1216,-428,39),(s*245,1356,-339,1))
    # The tilted fan exposes its inner surface to both battlefield cameras.
    for i in range(-4,5):
        a=i*.41
        def leaf(r,w):
            d=r*cos(a)-w*sin(a)
            return (r*sin(a)+w*cos(a),959+d*.63,-318+d*.74+abs(i)*26)
        base,tip=leaf(86,0),leaf(753-abs(i)*14,0)
        edge=leaf(474,153)
        m.sail("fan",base,leaf(474,-153),tip,leaf(481,0))
        m.sail("fan",base,edge,tip,leaf(481,0))
        m.limb("ribs",(*base,26),(*leaf(487,0),20),(*tip,4))
        m.limb("ribs",(*edge,17),(*tip,6))
    return m.parts


def dragon():
    """Wing roots and tail pivot about local zero at the thorax."""
    m=Sculpt()
    m.limb("hide",(0,-35,-663,3),(0,0,-462,144),(0,5,-175,189),
           (0,0,54,114),(0,-24,199,72))
    for i in range(3):
        shield(m,"gold",0,58,-393+i*159,183,129,221)
        shield(m,"shell",0,77,-372+i*159,164,130,207)
    for i in range(6):
        x,y,z=(13*i*i,-25-i*34,90+i*141)
        m.limb("tail",(x,y,z,102-12*i),(13*(i+1)**2,y-34,z+148,86-12*i))
        m.limb("rings",(x,y,z,104-12*i),(x+6+i*5,y-8,z+30,105-12*i))
    m.limb("rings",(460,-225,920,34),(534,-155,1027,3))
    for s,side in [(-1,"l"),(1,"r")]:
        m.pod("glow",s*111,32,-494,75,72,98)
        m.limb("gold",(s*103,74,-358,55),(s*221,221,-159,28),(s*268,318,18,2))
        m.limb("ivory",(s*85,-28,-523,49),(s*117,-119,-642,28),(s*60,-169,-701,1))
        for i in range(3):
            z=-310+i*158
            m.limb("hide",(s*88,0,z,49),(s*255,-119,z+88,38),
                   (s*149,-277,z-101,22),(s*164,-309,z-148,2))
        for rear in (False,True):
            wing=side+("Back" if rear else "Front")
            # Paired cambered surfaces, amber branching veins and an eyespot.
            def point(t,w):
                return (s*(60+(993 if rear else 1120)*t),
                        50*t+101*sin(t*pi)+w*14,
                        (71+476*t if rear else -142-395*t)+w*208*sin(t*pi)**.68)
            levels=[0,.19,.38,.58,.77,.91,1]
            for a,b in zip(levels,levels[1:]):
                for w in (-1,1):
                    mat=wing if w<0 else wing+"Silk"
                    p,q,r,t=point(a,w),point(b,w),point(b,0),point(a,0)
                    # Both faces remain visible at the top of a wing beat.
                    for face in ((p,q,r),(p,r,t)):
                        if len(set(face))==3:
                            m.parts[mat].extend([face,face[::-1]])
                if a>0:
                    m.limb(wing+"Vein",(*point(a,-1),11),(*point(b,0),10),(*point(a,1),8))
            for w in (-1,0,1):
                m.limb(wing+"Vein",*[(*point(t,w),21-14*t) for t in levels])
            x,y,z=point(.74,.21)
            m.pod(wing+"Vein",x,y,z,77,19,77)
            m.pod(wing+"Silk",x,y+14,z,48,15,46)
    return m.parts


def battery():
    """Three trumpet mouths with a luminous throat and toothed lips."""
    m=Sculpt()
    m.pod("hide",0,226,58,692,221,530)
    for s in (-1,1):
        for i,z in enumerate((-306,47,376)):
            x=501 if i!=1 else 673
            m.limb("hide",(s*247,250,z,142),(s*x,365,z,108),
                   (s*(x+229),25,z-138,4))
            shield(m,"rim",s*x,322,z,164,135,237)
            shield(m,"shell",s*x,351,z+24,150,135,217)
        m.pod("sac",s*248,325,-287,247,259,304)
        for i in range(3):
            m.limb("glow",(s*(113+i*104),382,-503,28),
                   (s*(129+i*106),539,-322,22),(s*(139+i*104),409,-129,4))
    for s in (0,-1,1):
        x,y,z,k=(s*576,876,32,.66) if s else (0,1100,-311,1)
        m.limb("shell",(s*300,228,221,225*k),(x,580,193,184*k),
               (x,y-116*k,z+138*k,182*k),(x,y,z,221*k),ribs=10)
        def circle(r,h):
            return [(x+k*r*cos(a),y+k*(h*.79-r*.61*sin(a)),z-k*(h*.61+r*.79*sin(a)))
                    for a in (i*pi/8 for i in range(16))]
        m.rings("rim",[circle(165,-121),circle(314,29),circle(287,69)])
        m.rings("shell",[circle(287,69),circle(182,12)])
        m.rings("acid",[circle(182,12),circle(0,33)])
        for i in range(0,16,2):
            m.limb("rim",(*circle(166,-140)[i],36*k),(*circle(293,44)[i],43*k),
                   (*circle(356,141)[i],2))
    return m.parts


def roots(m, count, radius):
    """A dark foot and tapering tendrils keep each structure on its tile."""
    m.pod("soil",0,60,0,radius,59,radius*.85)
    for i in range(count):
        angle=2*pi*i/count
        def node(r,twist,y,w):
            return (r*cos(angle+twist),y,r*sin(angle+twist),w)
        m.limb("root",node(164,0,314,116),node(461,.14,178,104),
               node(708,0,105,63),node(928,-.18,54,26),node(1024,-.27,26,2))
        m.limb("vein",node(305,.085,366,20),node(471,.14,276,26),
               node(701,0,167,16),node(923,-.18,79,1))


def mire():
    # Retain the salamander's low unbroken back. Ripples and timber stay
    # independent of the body as it sinks into the bog after impact.
    m=Sculpt()
    previous=sculpt(80)
    for name in ("mud","pool","mantle","gills","eyes","mark"):
        m.parts[name]=previous[name]
    for s in (-1,1):
        x,z=s*628,125+s*161
        h=612-s*99
        m.limb("bark",(x,47,z,119),(x+s*42,244,z,83),
               (x+s*136,408,z+49,47),(x+s*101,h,z+74,5))
        m.limb("bark",(x+s*69,281,z,56),(x-s*67,420,z-20,28),
               (x-s*153,h-95,z-84,2))
        m.limb("bark",(x+s*124,389,z+46,34),(x+s*237,h-78,z+84,5))
        for n in (-1,1):
            m.limb("bark",(x+s*14,216,z,49),(x-s*98,92,z+146*n,39),
                   (x-s*141,58,z+271*n,2))
        m.limb("moss",(x-s*108,h-160,z-49,14),(x-s*127,269,z-60,9),
               (x-s*151,147,z-52,1))
        # Crests follow the arch of the mantle, leaving the brow dark.
        m.limb("crest",(s*121-29,269,-267,3),(s*141,420,-10,24),
               (s*156+62,383,165,21),(s*97+114,282,324,12),(154+s*80,154,450,1))
        m.limb("brow",(-40+s*125,181,-495,8),(-41+s*238,219,-463,39),
               (s*287,189,-352,6))
        m.pod("eyes",-40+s*227,171,-502,70,30,30)
        m.pod("mark",-40+s*224,174,-531,10,23,6)
        for j in range(3):
            r=562+105*j
            m.limb("wave",*[(s*r*cos(a),99-j*7+8*sin(3*a),
                           r*.85*sin(a))+(13 if i in range(1,7) else 2,)
                           for i in range(8) for a in [-2.08+.36*i+.42*j]],ribs=5)
    return m.parts


def vat():
    m=Sculpt()
    roots(m,10,711)
    m.pod("amber",0,536,0,574,429,574)
    m.pod("heart",0,562,0,548,361,546)
    # Arches pass over the reservoir, exposing windows on every side.
    for i in range(6):
        a=(i+.5)*pi/3
        def node(r,y,w,t=0):
            return (cos(a+t)*r,y,sin(a+t)*r,w)
        m.limb("shell",node(794,51,108),node(670,425,153),
               node(517,772,150),node(244,944,110),node(32,983,62),ribs=8)
        m.limb("rim",node(846,70,9),node(796,434,41),
               node(621,862,49),node(264,1032,37),node(71,1017,17))
        m.limb("rim",node(546,775,62),node(697,908,4))
        m.limb("sap",node(335,218,20,.49),node(568,487,29,.59),
               node(529,717,16,.45),node(365,849,3,.49))
    shield(m,"shell",0,928,0,244,151,268)
    m.pod("sap",0,1058,0,90,68,90)
    return m.parts


def mutator():
    m=Sculpt()
    roots(m,7,562)
    # Two unequal spires cradle a luminous cleft. Swept leaf blades unfurl
    # separately on either side, each with a continuous raised midrib.
    for s,wing in [(-1,"west"),(1,"east")]:
        h=1270-s*122
        m.limb("shell",(s*389,87,-121,175),(s*190,571,-83,154),
               (s*125,h-283,19,111),(s*185,h,186,2),ribs=8)
        m.limb("rim",(s*586,86,-470,9),(s*311,372,-329,53),
               (s*160,674,-204,37),(s*170,h-68,105,4))
        for n in range(3):
            length=1046-151*n
            y=374+n*228-s*48
            z=-102+n*69
            a=(s*148,y,z)
            b=(s*length,y+277,z+296)
            mid=(s*length*.67,y+71,z+71)
            m.sail(wing,a,(s*length*.58,y+39,z-198),b,mid)
            m.sail(wing+"Tip",a,(s*length*.65,y+148,z+301),b,mid)
            m.limb(wing+"Rib",(*a,40),(*mid,26),(*b,4))
            m.limb(wing+"Rib",(*mid,15),(s*length*.58,y+39,z-198,6))
        m.limb("shell",(s*139,704,21,78),(s*544,422,444,86),
               (s*597,58,623,9))
    m.limb("core",(0,110,-41,121),(0,458,-194,107),(0,811,-69,54),(0,1078,43,1),ribs=9)
    return m.parts


def splicer():
    m=Sculpt()
    roots(m,6,546)
    m.pod("embryo",0,327,0,408,299,466)
    m.limb("core",(0,297,-451,32),(-64,559,-233,46),
           (0,633,37,41),(74,546,265,37),(0,262,457,5))
    # Anchor each strand to a real hook. Move the whole loom together
    # so filament ends cannot detach during a pulse or a hit.
    tips={}
    for s in (-1,1):
        for n,z in enumerate((-465,0,465)):
            h=564+n*186
            x=640+98*(n%2)
            m.limb("claw",(s*481,62,z,88),(s*x,h-294,z+63,129),
                   (s*(x-71),h-38,z+92,116),(s*414,h+74,z,72),ribs=8)
            tip=(s*327,h,z-64)
            m.limb("bone",(s*(x+74),h-246,z+74,28),(s*(x-65),h+40,z+96,57),
                   (s*419,h+98,z,77),(*tip,4))
            m.limb("bone",(s*(x-49),h+24,z+92,48),(s*(x+34),h+163,z+143,3))
            tips[s,n]=tip
    for a,b in [(0,1),(1,0),(0,2),(2,0),(1,2),(2,1)]:
        p,q=tips[-1,a],tips[1,b]
        m.limb("thread",(*p,11),(0,(p[1]+q[1])/2-42,(p[2]+q[2])/2,15),(*q,11),ribs=5)
    return m.parts


def pack_animal(card):
    """Bake one creature per species. Formation and gait belong to packPose."""
    m=Sculpt()
    sides=[(-1,"left"),(1,"right")]

    def scale(x,y,z,w,h,d):
        shield(m,"trim",x,y,z,w,h,d)
        shield(m,"plate",x,y+27,z+18,w*.88,h,d*.94)

    def legs(height, rows, span):
        for s,side in sides:
            for i,z in enumerate(rows):
                x=span-i*17
                m.limb(side,(s*107,height,z,69),(s*x,height+84,z+54,64),
                       (s*(x+102),117,z-47,39),(s*(x+121),22,z-143,5))
                shield(m,side,s*x,height+47,z+31,86,96,144)

    if card==84:
        # A small running lizard with a narrow beak and swept shoulder spurs.
        legs(359,(-144,166),306)
        m.pod("hide",0,363,0,156,143,294)
        m.limb("hide",(0,356,151,125),(0,288,378,65),(121,334,586,4))
        for i in range(3):
            scale(0,389-i*25,-126+152*i,218-i*24,176,241)
        scale(0,348,-282,184,123,269)
        for s,side in sides:
            m.limb("trim",(s*107,469,-125,74),(s*227,578,-18,34),(s*290,628,81,1))
            m.limb("glow",(s*92,418,-420,29),(s*142,431,-341,42),(s*173,446,-255,3))
            m.limb("ivory",(s*95,357,-366,38),(s*72,280,-465,26),(s*28,254,-510,1))
            m.limb("glow",(s*165,384,44,39),(s*128,342,221,31))
    elif card==85:
        # Broad overlapping copper shields and flexible antennae over a low jaw.
        legs(215,(-195,47,268),382)
        m.pod("hide",0,287,12,413,232,482)
        for i in range(3):
            scale(0,344-i*27,-198+i*252,515-i*42,241,347)
        scale(0,233,-388,253,175,231)
        for s,side in sides:
            for z in (-140,120,335):
                shield(m,"plate",s*338,256,z,169,127,204)
                m.pod("glow",s*408,278,z-88,40,37,56)
            m.limb("trim",(s*131,322,-469,32),(s*262,571,-595,21),
                   (s*393,607,-687,13),(s*477,542,-715,3))
            m.pod("glow",s*143,289,-486,58,38,56)
            m.limb("ivory",(s*147,243,-458,57),(s*137,186,-565,42),(s*44,147,-624,1))
    elif card==86:
        # Twin acid sacs frame the mouth. The crest curls back above the spine.
        legs(399,(-81,251),328)
        m.pod("hide",0,411,165,193,184,360)
        for i in range(2):
            scale(0,479-i*55,98+i*223,236-i*50,165,247)
        m.limb("plate",(0,418,38,164),(0,707,-151,130),
               (0,1051,-276,101),(0,1136,-461,131))
        m.limb("ivory",(0,484,-87,92),(0,702,-286,75),(0,999,-391,74))
        scale(0,1120,-389,218,151,311)
        m.limb("hide",(0,1082,-426,131),(0,1060,-654,84))
        for s,side in sides:
            m.sail("ivory",(s*60,496,-82),(s*95,1067,-401),
                   (s*212,853,-153),(s*151,687,-119))
            m.pod("glow",s*163,1038,-419,124,134,142)
            m.limb("trim",(s*82,1212,-356,49),(s*176,1324,-64,28),
                   (s*232,1360,247,16),(s*266,1288,420,2))
            m.limb("ivory",(s*93,1100,-581,34),(s*96,983,-706,2))
            m.limb("trim",(s*116,1128,-553,27),(s*207,1144,-365,35),
                   (s*273,1197,-186,1))
        m.pod("glow",0,1060,-654,67,55,43)
    else:
        # Raised scythes have separate pivots from the braced hind legs.
        legs(429,(97,304),343)
        m.pod("hide",0,509,46,232,203,367)
        for i in range(3):
            scale(0,555-i*45,-143+i*228,331-i*28,217,329)
        scale(0,453,-363,214,184,244)
        for s,side in sides:
            for n in range(3):
                z=n*178-137
                m.limb("trim",(s*172,648-n*35,z,76),(s*313,787-n*44,z+98,38),
                       (s*374,814-n*44,z+221,1))
                m.pod("glow",s*242,559-n*33,z,43,40,76)
            m.limb("ivory",(s*91,439,-484,39),(s*62,327,-584,2))
            m.pod("glow",s*117,517,-499,54,32,55)
            m.limb(side+'Arm',(s*173,456,-194,119),(s*429,702,-271,104),
                   (s*564,584,-455,94))
            shield(m,side+'Arm',s*428,603,-304,151,187,213)
            m.limb(side+"Fang",(s*526,641,-413,82),(s*615,510,-577,98),
                   (s*573,292,-737,57),(s*403,91,-856,1),ribs=8)
    return m.parts



def auger():
    # Centre the teeth on the roll axis so the throat can spin independently.
    m=Sculpt()
    for j in range(4):
        z=j*218
        r=421-j*47
        m.pod("hide",0,-j*j*36,z,r,r,290)
        for i in range(9):
            a=i*2*pi/9+j*.27
            def edge(t,d,h):
                return (round(d*cos(a+t)),round(d*sin(a+t)-j*j*36),z+h)
            m.sail("shell",edge(-.49,r,-108),edge(0,r+78,241),
                   edge(.49,r,-108),edge(0,r+87,-30))
            m.limb("lime",(*edge(-.31,r+16,-100),12),(*edge(0,r+62,-52),27),
                   (*edge(.31,r+16,-100),4))
    m.pod("pit",0,0,-217,332,332,100)
    for i in range(12):
        a=i*pi/6
        def fang(t,d,h):
            return (round(d*cos(a+t)),round(d*sin(a+t)),h)
        for mat,r,z in [("bronze",490,-111),("bone",446,-238),("rust",252,-310)]:
            m.sail(mat,fang(-.34,r,z),fang(.42,int(r*.41),z-177),
                   fang(.31,r,z),fang(.12,r+19,z-90))
    return m.parts


def beacon():
    m=Sculpt()
    for i in range(8):
        a=i*pi/4
        def pt(t,d,h):
            return (round(d*cos(a+t)),h,round(d*sin(a+t)))
        m.limb("bark",(*pt(0,667,14),24),(*pt(.2,413,305),86),
               (*pt(.61,134,534),83),(*pt(1,250,907),39))
        m.limb("sap",(*pt(.25,443,274),6),(*pt(.56,228,530),21),(*pt(1,275,871),9))
        h=1320 if i%2 else 1105
        for mat,d,y in [("leaf",725,h),("silk",628,h+28)]:
            m.sail(mat,pt(-.63,309,822),pt(.26,d,y),pt(.63,309,822),pt(.05,185,840 if mat=="leaf" else 996))
        m.limb("gold",(*pt(0,115,840),32),(*pt(.04,437,1010),26),(*pt(.26,725,h),2))
        m.limb("thread",(*pt(.1,78,1050),11),(*pt(.21,265,1362),9),
               (*pt(.35,470,1432),7),(*pt(.51,661,1391),4),ribs=4)
        m.pod("spark",*pt(.51,661,1391),32,33,32)
    m.pod("heart",0,1087,0,162,235,162)
    m.pod("spark",0,1220,0,101,112,101)
    return m.parts


def locust():
    m=Sculpt()
    m.pod("hide",0,0,0,206,179,511)
    for j in range(4):
        shield(m,"shell",0,56-j*14,-306+j*215,246-j*25,198-j*13,310-j*13)
        shield(m,"trim",0,61-j*14,-273+j*215,250-j*25,177-j*13,300-j*13)
    for s,key in [(-1,"left"),(1,"right")]:
        m.pod("eye",s*141,40,-398,72,89,119)
        m.limb("bone",(s*151,3,-366,57),(s*118,-98,-509,34),(s*42,-124,-588,2))
        m.limb("trim",(s*83,117,-424,18),(s*201,277,-606,11),(s*368,231,-815,2))
        m.limb("shell",(s*165,-12,110,64),(s*303,-17,473,84),
               (s*283,-232,349,36),(s*170,-277,-126,3))
        for j in range(3):
            m.limb("trim",(s*154,-86,j*107,17),(s*219,-43,j*107+111,33),(s*211,-119,j*107+172,2))
        # Facets meet along the wing spars. Keep the whole fan on one hinge.
        root=(s*116,93,-120)
        fan=[(s*x,y,z) for x,y,z in [(508,99,-178),(970,118,-122),(1136,163,30),
            (942,122,189),(631,97,262),(318,84,206)]]
        for i,(a,b) in enumerate(zip(fan,fan[1:])):
            m.sail(key+("Sun" if i in (1,2) else "Amber"),root,a,b,
                   tuple(round((x+y+v)/3)+ (28 if j==1 else 0) for j,(x,y,v) in enumerate(zip(a,b,root))))
            m.limb(key+"Rim",(*root,12),(*a,6),(*b,10),ribs=4)
    return m.parts


def main():
    lines=["# Generated by scripts/bake-hive-models.py; independently animated material groups."]
    names=[]
    # Preserve the original roster for comparisons and older previews.
    roster = [(f"hive{i}", sculpt(i)) for i in range(80,96)]
    roster.extend((f"titan{i}", heavy(i)) for i in (90,94,96))
    for card,build in [(93,matriarch),(95,dragon),(91,battery)]:
        parts=build()
        assert all(max(abs(x),abs(z))<1200 for faces in parts.values()
                   for tri in faces for x,y,z in tri)
        roster.append((f"crown{card}",parts))
    for card,build in enumerate((mire,vat,mutator,splicer),80):
        parts=build()
        assert all(max(abs(x),abs(z))<1200 for faces in parts.values()
                   for tri in faces for x,y,z in tri)
        roster.append((f"root{card}",parts))
    for card in (84,85,86,89):
        roster.append((f"pack{card}",pack_animal(card)))
    for card,build in [(87,auger),(88,beacon),(92,locust)]:
        parts=build()
        assert all(max(abs(x),abs(z))<1200 for faces in parts.values()
                   for tri in faces for x,y,z in tri)
        roster.append((f"wild{card}",parts))
    for prefix,parts in roster:
        for mat,faces in parts.items():
            name=f"{prefix}_{mat}"
            names.append(name)
            chunks=[" ".join(str(round(v)) for tri in faces[i:i+12] for point in tri for v in point)
                    for i in range(0,len(faces),12)]
            lines.append(name+' = ' + '\n  + '.join('"'+s+' "' for s in chunks)+'.')
    lines.append('meshes = ['+',\n  '.join(f'("{n}",{n})' for n in names)+'].')
    OUTPUT.write_text('\n'.join(lines)+'\n')


if __name__=="__main__":
    main()
