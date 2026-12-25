"""First HCP district and heavy units. Fixed parts use the ground origin.
Mobile parts share a bearing on the spine, or the roof of the walker.
"""
from math import sin, cos, pi
from pathlib import Path
from runpy import run_path

tools = run_path(str(Path(__file__).with_name("bake-armour.py")))
Sculpt, box, disc = (tools[k] for k in ("Sculpt", "box", "disc"))
OUT = Path(__file__).resolve().parents[1] / "models/units/hcp.fpr"
SIDES = (-1, 1)


def rod(m, mat, p, q, a, b):
    m.limb(mat, (*p,a), (*q,b), ribs=7)


def blade(m, mat, start, end, width, depth):
    # Closed, faceted lozenge with a raised spine and a tapered tip.
    x,y,z=start
    dx,dy,dz=(b-a for a,b in zip(start,end))
    def ring(k,w,d):
        return [(x+k*dx,y+k*dy+u*w,z+k*dz+v*d)
                for u,v in [(1,0),(0,1),(-1,0),(0,-1)]]
    rings=[ring(0,0,0),ring(.18,width,depth),ring(.76,width*.61,depth*.74),ring(1,0,0)]
    m.rings(mat,rings if dx>0 else rings[::-1])


def armour(m,x,y,z,w,h,d):
    m.pod("ivory",x,y,z,w,h,d)
    m.pod("gold",x,y,z-d*3//4,w*.54,h*.55,d*.37)
    m.pod("light",x,y,z-d,w*.29,h*.34,d*.24)


def seraph():
    m=Sculpt()
    # A prone pilot, swept greaves and an outstretched palm at the nose.
    m.limb("shade",(0,450,370,131),(0,593,15,210),(0,632,-274,149))
    armour(m,0,653,-94,261,194,277)
    m.pod("shade",0,792,-367,201,202,211)
    m.pod("gold",0,784,-491,163,150,110)
    m.pod("light",0,803,-547,133,47,68)
    for s in SIDES:
        rod(m,"ivory",(s*107,481,286),(s*235,343,678),107,73)
        rod(m,"gold",(s*235,344,661),(s*308,402,865),72,9)
        armour(m,s*245,647,-184,138,131,157)
        hand=(s*237,527,-813) if s==1 else (-548,471,177)
        elbow=(s*370,514,-437 if s==1 else -28)
        rod(m,"shade",(s*248,655,-177),elbow,95,68)
        rod(m,"ivory",elbow,hand,98,42)
        m.pod("gold",*hand,73,49,81)
        for i in (-1,0,1):
            rod(m,"ivory",(hand[0]+i*33,hand[1],hand[2]),
                (hand[0]+i*56,hand[1]+34,hand[2]-s*121),18,8)
        blade(m,"ivory",(s*65,550,171),(s*463,406,708),118,68)
    return m


def wing(s, flying):
    m=Sculpt()
    # The Seraph fans backwards. The Archangel's narrower vanes radiate outward.
    for i in range(3):
        start=(s*105,34-i*40,61+i*52)
        tip=(s*(966-i*114),315-i*98,225+i*287) if flying else (s*(1002-61*i),322-i*328,171+i*135)
        blade(m,"shade",start,tip,119 if flying else 89,115 if flying else 76)
        blade(m,"ivory",(start[0],start[1]+33,start[2]-26),
              (tip[0],tip[1]+35,tip[2]-26),93 if flying else 69,102 if flying else 63)
        rod(m,"gold",(s*234,start[1]+15,start[2]-86),(tip[0],tip[1]+25,tip[2]-28),19,6)
        rod(m,"light",(s*183,start[1]-30,start[2]-40),
            (s*501,(start[1]+tip[1])//2-32,(start[2]+tip[2])//2-69),24,10)
    return m


def archangel():
    m=Sculpt()
    m.limb("shade",(0,116,0,331),(0,850,0,181),(0,1082,0,290))
    for i in range(10):
        a=i*pi/5
        def p(r,y):
            return (r*cos(a),y,r*sin(a))
        rod(m,"ivory" if i%2==0 else "gold",p(147,910),p(398,325),88,114)
        rod(m,"ivory",p(398,327),p(511,67+51*(i%2)),117,4)
    armour(m,0,1000,-81,286,271,195)
    m.pod("shade",0,1367,0,151,191,154)
    m.pod("light",0,1365,-139,91,35,31)
    for s in SIDES:
        rod(m,"ivory",(s*91,1257,-71),(s*136,1644,-27),69,8)
        armour(m,s*286,1106,0,169,155,185)
        rod(m,"shade",(s*296,1036,0),(s*398,837,-171),100,66)
        rod(m,"ivory",(s*398,837,-171),(s*518,929,-460),106,49)
        m.pod("gold",s*522,942,-459,91,43,86)
        m.pod("light",s*520,1004,-463,46,65,49)
    return m


def window(m,x,y,z,w,h):
    box(m,"shade",x,z,w+16,19,y,y+h)
    box(m,"light",x,z,w,26,y+20,y+h-12)
    rod(m,"gold",(x,y+h,z),(x,y+h+92,z),w+12,3)


def dominion():
    m=Sculpt()
    box(m,"shade",0,0,541,548,547,761,.15,130)
    for s in SIDES:
        for t in SIDES:
            knee=(s*675,457,t*497)
            foot=(s*778,124,t*675)
            rod(m,"shade",(s*325,714,t*324),knee,155,97)
            rod(m,"ivory",knee,foot,107,158)
            armour(m,*knee,137,124,142)
            box(m,"gold",foot[0],foot[2],198,201,42,143,.17,60)
    m.pod("light",0,528,0,194,196,194)
    return m


def cathedral():
    m=Sculpt()
    box(m,"gold",0,0,634,674,-52,63,.07,99)
    box(m,"ivory",0,0,586,626,43,379,.16,94)
    box(m,"shade",0,0,379,552,355,474,.15,105)
    for s in SIDES:
        for i in (-1,0,1):
            window(m,i*234,62,s*629,63,217)
            box(m,"light",s*584,i*300,17,67,92,263)
        for z in (-397,0,397):
            rod(m,"ivory",(s*441,329,z),(s*441,689,z),98,16)
            rod(m,"gold",(s*441,650,z),(s*441,796,z),29,3)
    m.pod("gold",0,432,0,311,241,388)
    m.pod("ivory",0,451,0,287,242,363)
    return m


def throne():
    m=Sculpt()
    # A floating, many-sided dais encloses a luminous seat and twin sceptres.
    for mat,r,y,h in [("shade",407,75,153),("gold",565,217,78),("ivory",679,279,135),
                      ("shade",561,399,91),("gold",367,470,92)]:
        disc(m,mat,r,y,y+h)
    box(m,"ivory",0,222,285,138,487,1199,.23,64)
    box(m,"shade",0,70,217,66,546,1112)
    armour(m,0,864,-66,167,226,131)
    m.pod("light",0,1145,-59,107,139,105)
    for s in SIDES:
        box(m,"ivory",s*353,-104,110,317,439,715,.15,56)
        rod(m,"gold",(s*426,560,-364),(s*426,1258,-364),42,18)
        armour(m,s*426,1236,-364,74,134,74)
        for i in range(3):
            x=s*(210+i*202)
            rod(m,"shade",(x,413,221),(x,1531-i*163,420),99,67)
            rod(m,"ivory",(x,471,163),(x,1730-i*166,370),80,5)
    return m


def wheel():
    m=Sculpt()
    for i in range(12):
        a=i*pi/6
        def at(r,t=0):
            return (cos(a+t)*r,sin(a+t)*r,0)
        m.limb("gold",*[(*at(841,j*pi/48),41) for j in range(9)])
        m.limb("light",*[(*at(777,j*pi/48),19) for j in range(7)])
        rod(m,"ivory",at(812),at(1013),75,2)
        m.pod("shade",*at(841),64,64,71)
    return m


def sanctuary():
    m=Sculpt()
    # The crescent is centred at Y=1212 on the original gate. Pick out its
    # outer rim on both faces, leaving the broken edge open to the sky.
    for z in (-248,-37):
        m.limb("trim",*[(855*cos(a),1212+938*sin(a),z,29)
                        for a in [1.65+i*.154 for i in range(31)]])
    for s in SIDES:
        x=s*1463
        for z in (209,-285):
            scale=1 if z>0 else .74
            px=x if z>0 else s*1012
            for y,r in [(254,218),(995,128)]:
                rod(m,"trim",(px,y*scale,z),(px,(y+71)*scale,z),r*scale,r*scale)
            rod(m,"stripe",(px,1031*scale,z),(px,1820*scale,z),165*scale,5)
            rod(m,"trim",(px,1468*scale,z),(px,1905*scale,z),90*scale,4)
            for t in SIDES:
                rod(m,"light",(px,392*scale,z+t*116*scale),(px,929*scale,z+t*93*scale),45*scale,27*scale)
        for i in range(4):
            x=s*(261+i*384)
            box(m,"metal",x,762,158,80,120,552,.13,43)
            window(m,x,213,854,67,240)
        box(m,"stripe",s*1196,-796,630,44,108,186)
        box(m,"trim",s*1196,-796,605,30,186,217)
    for j in range(3):
        box(m,"trim",0,-897+j*110,426,25,145+j*38,176+j*38)
    for a,b in (("gold","trim"),("shade","metal")):
        m.parts[b].extend(m.parts.pop(a))
    return m


def reckoning():
    m=Sculpt()
    # A stepped battery with a luminous axial bore and four buttresses.
    for mat,r,y,h in [("shade",776,24,132),("gold",706,155,48),("ivory",642,202,115),
                      ("shade",527,313,120),("light",430,426,41),("gold",303,469,45)]:
        disc(m,mat,r,y,y+h)
    for a in (pi/4,3*pi/4,5*pi/4,7*pi/4):
        x,z=510*cos(a),510*sin(a)
        rod(m,"ivory",(x,254,z),(x,696,z),131,66)
        rod(m,"gold",(x,691,z),(x,816,z),75,4)
        rod(m,"light",(x*1.21,352,z*1.21),(x*1.12,667,z*1.12),32,18)
    return m


def sight():
    m=Sculpt()
    for s in SIDES:
        box(m,"gold",s*501,0,37,531,-22,23)
        box(m,"ivory",0,s*501,480,39,-24,27)
        box(m,"light",0,s*501,353,26,26,42)
    rod(m,"shade",(0,-337,0),(0,659,0),151,72)
    rod(m,"ivory",(0,63,0),(0,696,0),132,71)
    rod(m,"gold",(0,681,0),(0,736,0),90,91)
    rod(m,"light",(0,732,0),(0,975,0),73,3)
    for i in range(8):
        a=i*pi/4
        m.limb("light",*[(465*cos(a+t),625,465*sin(a+t),16) for t in (0,.21,.42,.63)])
    return m


def interceptor():
    m=Sculpt()
    m.limb("ivory",(0,0,-878,5),(0,47,-281,206),(0,0,223,222),(0,0,587,78),ribs=10)
    m.pod("shade",0,183,-227,128,87,312)
    rod(m,"gold",(0,263,-321),(0,219,184),17,11)
    for s in SIDES:
        x=s*209
        m.limb("shade",(x,0,-335,35),(x,34,114,163),(x,7,623,121),ribs=10)
        rod(m,"gold",(x,8,510),(x,8,589),138,139)
        rod(m,"light",(x,8,586),(x,8,783),108,8)
    return m


def crescent(s):
    # The leading edge curves towards the nose. The tips rise off the chord.
    m=Sculpt()
    sections=[(108,-605,471,41),(417,-377,477,77),(732,-276,364,91),
              (975,-410,109,114),(1043,-640,-296,216),(984,-755,-748,320)]
    def skin(mat,start,end,dy):
        levels=[]
        for x,a,b,y in sections:
            z=a+(b-a)*start
            far=a+(b-a)*end
            levels.append([(s*x,y+dy,z),(s*x,y+dy+44,(z+far)/2),
                           (s*x,y+dy,far),(s*x,y+dy-48,(z+far)/2)])
        m.rings(mat,levels if s>0 else levels[::-1])
    skin("ivory",0,1,0)
    skin("gold",0,.11,15)
    skin("shade",.64,.89,39)
    skin("light",.71,.77,76)
    return m


def revelator():
    m=Sculpt()
    # Offset pleats cascade behind the mirrored visor.
    for i in range(12):
        a=i*pi/6
        def at(r,y):
            return (r*cos(a),y,108+r*sin(a))
        m.limb("gold" if i%4==0 else "ivory",(*at(175,1117),107),
               (*at(227,613),99),(*at(402,95+75*(i%3)),122),(*at(484,60),9))
    m.pod("shade",0,991,-73,332,298,232)
    m.pod("ivory",0,1034,-171,239,277,109)
    m.pod("gold",0,1310,0,226,76,223)
    m.pod("shade",0,1491,-43,215,237,226)
    m.pod("light",0,1518,-191,173,55,97)
    for s in SIDES:
        armour(m,s*310,1130,0,173,145,166)
        rod(m,"shade",(s*317,1060,0),(s*411,740,-125),107,71)
        rod(m,"ivory",(s*408,745,-130),(s*392,920,-458),103,51)
        m.pod("gold",s*392,936,-463,86,38,87)
        for j in range(-1,2):
            rod(m,"ivory",(s*390+j*42,928,-485),(s*391+j*56,984,-602),19,8)
    return m


def oracle():
    m=Sculpt()
    for s in SIDES:
        rod(m,"gold",(s*392,-301,-464),(s*392,-148,-464),37,6)
        m.pod("light",s*392,-152,-464,76,88,76)
        blade(m,"ivory",(s*255,107,143),(s*566,524,231),88,68)
        blade(m,"shade",(s*269,106,88),(s*562,526,186),45,37)
    for i in range(6):
        a=i*pi/3
        m.limb("light",*[(596*cos(a+t),28,596*sin(a+t),18) for t in (0,.24,.48,.72,.96)])
    return m


def pylon():
    m=Sculpt()
    for mat,r,y,h in [("shade",724,22,126),("ivory",635,137,126),("gold",529,260,62),
                      ("light",357,320,49)]:
        disc(m,mat,r,y,y+h)
    for i in range(3):
        a=i*2*pi/3+pi/2
        def p(r,y):
            return (r*cos(a),y,r*sin(a))
        m.limb("ivory",(*p(493,176),159),(*p(635,694),91),(*p(494,1220),32))
        rod(m,"gold",p(543,1061),p(421,1432),58,3)
        rod(m,"shade",p(605,271),p(729,727),49,28)
    return m


def prism():
    m=Sculpt()
    for mat,y,r in [("gold",0,305),("ivory",57,246),("shade",-48,244)]:
        disc(m,mat,r,y-18,y+18)
    m.limb("light",(0,-399,0,2),(0,-68,0,214),(0,91,0,189),(0,474,0,1))
    for i in range(6):
        a=i*pi/3
        rod(m,"gold",(263*cos(a),0,263*sin(a)),(0,489,0),17,6)
    return m


def processional(n):
    # The mantle, hair and boots stay on the body. Both hands and anything
    # they hold move together around the shoulder line at y=983.
    m=Sculpt()
    hood=n in (64,67)
    for s in SIDES:
        x,z=s*143,s*117
        rod(m,"shade",(s*90,680,0),(x,105,z),118,79)
        rod(m,"ivory",(x,395,z),(x,94,z),111,78)
        m.pod("gold",x,75,z-58,106,78,165)
    m.limb("ivory",(0,540,0,230),(0,738,0,166),(0,956,0,257),(0,1085,0,131),ribs=10)
    disc(m,"gold",204,655,719)
    armour(m,0,928,-148,189,126,115)
    # Alternate pleats, leaving the leading boot and the back of the cape split.
    for j in range(-3,4):
        a=j*.56
        x,z=sin(a),cos(a)
        r=477 if hood else 321
        m.limb("gold" if j==0 else "ivory",
               (147*x,687,147*z,57),(r*x,184 if hood else 348,r*z+95,142),
               ((r+45)*x,80 if hood else 211,r*z+141,10))
    for s in SIDES:
        armour(m,s*248,994,0,158,117,161)
        if n==66 or n==64:
            for i in range(3):
                x=s*(230+i*191)
                m.limb("light" if i==2 else "shade" if n==66 else "ivory",
                       (s*167,1043,89,101),(x,697,442,136),(x+s*103,384+i*96,739-i*56,7))
        if n==65:
            for i in range(3):
                blade(m,"ivory",(s*170,930-i*74,0),(s*(533-i*59),1138-i*93,171),112,109)
    if hood:
        m.pod("ivory",0,1252,48,262,272,262)
        rod(m,"ivory",(0,1333,102),(0,1216,482),208,15)
        m.pod("gold",0,1258,-102,228,233,149)
    else:
        for j in range(-2,3):
            x=j*72
            m.limb("shade",(x,1333,2,92),(x,1220,241,93),
                   (x*2,929,427 if n==66 else 314,38))
        if n==65:
            m.pod("gold",0,1428,119,118,87,110)
            m.pod("shade",0,1511,150,134,95,128)
    m.pod("shade",0,1251,-94,201,215,187)
    m.pod("light",0,1264,-237,158,46,61)
    for s in SIDES:
        rod(m,"gold",(0,1322,-278),(s*194,1398,-118),28,16)
    return m


def regalia(n):
    m=Sculpt()
    hands={64:[(-506,-269,66),(435,74,-626)],65:[(93,-204,-414),(158,-58,-436)],
           66:[(-687,-101,-303),(363,-109,-370)],67:[(0,-221,-461),(0,184,-461)]}
    for s,p in zip(SIDES,hands[n]):
        elbow=(s*391,-222 if s<0 else -129,-139)
        rod(m,"shade",(s*237,0,0),elbow,110,82)
        rod(m,"ivory",elbow,p,112,69)
        cuff=tuple((a+b*4)/5 for a,b in zip(elbow,p))
        m.pod("gold",*cuff,98,93,98)
        m.pod("ivory",*p,81,85,94)
    if n==64:
        for i in range(-2,3):
            rod(m,"gold",(435+i*23,80,-667),(435+i*44,155-abs(i)*16,-795),24,12)
        m.pod("light",432,208,-878,121,121,121)
        for s in SIDES:
            m.limb("light",(435+s*59,221,-876,10),(435+s*217,206,-731,33),
                   (435+s*148,93,-486,12))
    elif n==65:
        rod(m,"gold",(51,-309,-405),(245,117,-466),44,47)
        rod(m,"gold",(-21,139,-462),(460,-49,-462),17,47)
        for s in SIDES:
            m.limb("light",(220,48,-461,37),(371+s*104,377,-514,69),
                   (528+s*63,647,-595,47),(623,830,-635,2))
        m.pod("ivory",226,51,-477,101,104,75)
    elif n==66:
        # A shallow folded kite leaves the hand visible from the rear.
        # Tile-scale highlights run down the ridge and both swept shoulders.
        rim=[(0,501),(-365,312),(-297,-242),(0,-764),(297,-242),(365,312)]
        def panel(mat,r,z):
            def face(scale,depth):
                return [(443+x*scale,y*scale,z+depth+abs(x)*scale*.37)
                        for x,y in rim]
            m.rings(mat,[face(0,-11),face(r,0),face(r,44),face(0,52)])
        panel("gold",1,-658)
        panel("ivory",.88,-682)
        panel("shade",.65,-705)
        rod(m,"gold",(443,-670,-717),(443,421,-717),8,30)
        for s in SIDES:
            rod(m,"gold",(443,39,-739),(443+s*304,281,-588),39,9)
            rod(m,"ivory",(443,-128,-735),(443+s*176,36,-659),24,8)
        m.pod("light",443,33,-763,76,134,56)
        rod(m,"gold",(363,-109,-370),(443,-86,-630),47,71)
        m.pod("light",-699,-52,-391,84,78,87)
    else:
        for y in (-170,150):
            disc(m,"gold",204,y-32,y+32,z=-484)
        for i in range(4):
            a=i*pi/2
            x,z=161*cos(a),-484+161*sin(a)
            rod(m,"gold",(x,-164,z),(x,145,z),19,19)
        m.pod("light",0,-10,-484,144,174,145)
        for s in SIDES:
            rod(m,"light",(0,-87,-517),(s*114,74,-585),38,9)
    return m


def cohort():
    # The Cohort glides with both arms trailing, unlike the striking Seraph.
    m=Sculpt()
    m.limb("shade",(0,40,490,86),(0,203,120,153),(0,296,-165,205))
    armour(m,0,281,-128,244,217,237)
    m.pod("gold",0,427,-307,167,156,134)
    m.pod("ivory",0,517,-411,178,202,180)
    m.pod("shade",0,550,-547,140,72,61)
    m.pod("light",0,568,-575,116,26,34)
    for s in SIDES:
        rod(m,"ivory",(s*71,175,105),(s*104,-68,622),103,58)
        rod(m,"gold",(s*104,-68,612),(s*117,-106,802),61,4)
        armour(m,s*230,324,-133,108,133,143)
        rod(m,"ivory",(s*230,322,-135),(s*365,88,343),79,52)
        rod(m,"gold",(s*365,88,343),(s*403,70,475),53,12)
    return m


def plumage(s):
    m=Sculpt()
    for j in range(5):
        start=(s*99,12-j*18,-86+j*45)
        end=(s*(1008-j*104),488-j*90,96+j*154)
        blade(m,"ivory",start,end,104,125)
        if j==0:
            blade(m,"shade",(s*107,65,-139),(s*956,509,14),58,73)
            rod(m,"gold",(s*168,123,-177),(s*971,528,17),37,6)
        else:
            blade(m,"light",(s*212,97-j*22,-95+44*j),
                  (s*(774-j*89),389-j*72,65+j*129),35,55)
    return m


def attendant(guard):
    m=Sculpt()
    # Flared cloth panels frame a polished closed helm or a deep cowl.
    for j in range(10):
        a=j*pi/5
        x,z=cos(a),sin(a)
        m.limb("shade" if guard and z>0 else "ivory",
               (x*163,984,z*163,104),(x*230,535,z*218,99),
               (x*354,124,z*351+131,133),(x*427,55,z*414+146,6))
    m.pod("shade",0,947,0,294,337,252)
    armour(m,0,984,-128,237,238,125)
    for s in SIDES:
        for j in range(2):
            armour(m,s*(261+57*j),1092-93*j,0,171,116,180)
        rod(m,"gold",(0,654,-257),(s*236,708,-115),23,18)
        if guard:
            blade(m,"shade",(s*81,1136,16),(s*568,503,537),233,232)
            rod(m,"gold",(s*275,1062,24),(s*543,418,504),23,12)
    if guard:
        m.pod("shade",0,1290,0,193,209,190)
        m.pod("ivory",0,1399,0,225,141,239)
        m.pod("gold",0,1358,-82,217,48,202)
        m.pod("light",0,1294,-180,142,24,38)
        rod(m,"ivory",(0,1504,78),(0,1379,-276),46,16)
    else:
        m.pod("ivory",0,1311,32,273,276,281)
        rod(m,"ivory",(0,1372,88),(0,1121,483),227,31)
        m.pod("gold",0,1329,-94,228,239,174)
        m.pod("shade",0,1304,-149,208,223,174)
        rod(m,"light",(-96,1351,-312),(74,1416,-293),24,6)
    return m


def offering(guard):
    m=Sculpt()
    for s in SIDES:
        p=(s*156,-62,-532) if not guard else ((508,15,-244) if s==1 else (-484,130,-417))
        elbow=(s*379,-171,-122)
        rod(m,"shade",(s*275,0,0),elbow,109,86)
        rod(m,"ivory",elbow,p,98,61)
        m.pod("gold",*p,83,71,78)
    if guard:
        rod(m,"gold",(508,-956,-244),(508,623,-244),31,35)
        m.limb("gold",(508,528,-244,17),(508,694,-244,126),(508,972,-244,2))
        rod(m,"light",(508,616,-340),(508,895,-284),53,3)
        m.pod("light",-512,198,-466,82,84,81)
    else:
        disc(m,"gold",239,-54,-13,z=-540)
        m.pod("light",0,60,-539,181,111,154)
        for s in SIDES:
            rod(m,"gold",(s*195,-15,-520),(0,171,-521),24,9)
    return m


def font():
    m=Sculpt()
    for mat,r,y,h in [("shade",677,0,129),("gold",606,129,57),("ivory",538,186,134),
                      ("light",441,320,49),("shade",363,369,146)]:
        disc(m,mat,r,y,y+h)
    for s in SIDES:
        rod(m,"ivory",(s*506,210,144),(s*506,1430,144),86,65)
        rod(m,"gold",(s*506,332,66),(s*506,1421,89),27,23)
    rod(m,"gold",(-512,1426,143),(512,1426,143),67,67)
    rod(m,"ivory",(0,1430,173),(0,1430,-304),93,76)
    disc(m,"gold",164,1325,1441,z=-293)
    return m


def effigy():
    m=Sculpt()
    m.pod("shade",0,0,17,333,365,331)
    m.pod("ivory",0,-51,-96,294,307,286)
    for s in SIDES:
        m.pod("gold",s*303,9,-42,62,126,129)
        m.pod("light",s*342,12,-42,33,76,81)
        rod(m,"shade",(s*36,-79,-372),(s*218,-31,-292),31,12)
        rod(m,"gold",(0,37,-387),(s*184,209,-236),24,14)
    rod(m,"ivory",(0,-63,-382),(0,-160,-415),38,17)
    rod(m,"light",(0,110,-359),(0,467,-293),22,12)
    return m


def ministry():
    m=Sculpt()
    box(m,"shade",0,0,833,689,23,174,cut=142)
    for j in range(3):
        box(m,"ivory",0,-704+j*66,397,87,17,77+j*64)
    # The ribs follow a barrel vault with the opening toward the opponent.
    for s in SIDES:
        box(m,"ivory",s*559,41,201,553,164,818,cut=53)
        for z in (-496,-25,471):
            m.limb("gold",(s*739,181,z,62),(s*692,821,z,65),
                   (s*439,1113,z,57),(0,1208,z,51))
        window(m,s*570,311,-531,102,369)
        rod(m,"gold",(s*343,704,-526),(s*236,939,-526),39,33)
        rod(m,"gold",(s*236,939,-526),(0,1022,-526),33,35)
    box(m,"shade",0,200,376,223,154,893)
    m.pod("ivory",0,764,9,727,444,634)
    box(m,"shade",0,0,146,596,1109,1224,cut=56)
    box(m,"light",0,0,59,488,1223,1245)
    return m


def gate():
    m=Sculpt()
    box(m,"shade",0,0,347,72,-318,304)
    for s in SIDES:
        box(m,"ivory",s*174,0,154,85,-296,282,cut=28)
        rod(m,"gold",(s*26,-311,-97),(s*26,292,-97),24,23)
    m.pod("light",0,0,-95,104,143,44)
    return m


def conservatory():
    m=Sculpt()
    for mat,r,y,h in [("shade",697,0,143),("gold",628,143,75),("ivory",548,218,86),
                      ("shade",477,304,146),("ivory",490,699,64),("gold",508,1125,73),
                      ("light",391,1198,33)]:
        disc(m,mat,r,y,y+h)
    for j in range(6):
        a=(j+.5)*pi/3
        def pt(r,y):
            return (r*cos(a),y,r*sin(a))
        m.limb("ivory",(*pt(810,63),95),(*pt(501,638),77),(*pt(425,1196),71))
        rod(m,"gold",pt(836,101),pt(541,619),28,20)
        for y in (395,852):
            m.pod("light",*pt(341,y+79),152,158,154)
            rod(m,"gold",pt(341,y-94),pt(341,y+14),27,27)
    return m


def skylight():
    m=Sculpt()
    m.pod("shade",0,0,0,418,144,414)
    disc(m,"gold",283,83,149)
    m.pod("light",0,151,0,173,113,172)
    for j in range(4):
        a=j*pi/2
        rod(m,"ivory",(409*cos(a),22,409*sin(a)),(205*cos(a),157,205*sin(a)),64,19)
    return m


def main():
    meshes={"hcp70":seraph(),"hcp71":dominion(),"hcp75":archangel(),"hcp77":throne(),
            "hcpNave":cathedral(),"hcpWheel":wheel(),"district3":sanctuary()}
    for s,key in [(-1,"L"),(1,"R")]:
        for n in (70,75):
            meshes[f"hcp{n}{key}"]=wing(s,n==70)
    meshes.update(hcp72=reckoning(),hcpSight=sight(),hcp73=interceptor(),
                  hcp73L=crescent(-1),hcp73R=crescent(1),hcp74=revelator(),
                  hcpOracle=oracle(),hcp76=pylon(),hcpPrism=prism())
    for n in range(64,68):
        meshes[f"hcp{n}"]=processional(n)
        meshes[f"hcp{n}Hands"]=regalia(n)
    meshes.update(hcp60=font(),hcpEffigy=effigy(),hcp61=ministry(),hcpGate=gate(),
                  hcp62=attendant(False),hcp62Hands=offering(False),
                  hcp63=conservatory(),hcpSkylight=skylight(),
                  hcp68=cohort(),hcp68L=plumage(-1),hcp68R=plumage(1),
                  hcp69=attendant(True),hcp69Hands=offering(True))
    names=[]
    lines=["# Generated by scripts/bake-hcp.py. Shared pivots for HCP armour and sanctuary."]
    for prefix,m in meshes.items():
        assert set(m.parts)==({"trim","metal","light","stripe"} if prefix=="district3" else
                              {"ivory","gold","shade","light"})
        for paint,faces in m.parts.items():
            name=prefix+"_"+paint
            names.append(name)
            chunks=[" ".join(str(round(v)) for tri in faces[i:i+12] for p in tri for v in p)
                    for i in range(0,len(faces),12)]
            lines.append(name+' = '+'\n  + '.join('"'+s+' "' for s in chunks)+'.')
    lines.append('meshes = ['+',\n  '.join(f'("{n}",{n})' for n in names)+'].')
    OUT.write_text('\n'.join(lines)+'\n')


if __name__=="__main__":
    main()
