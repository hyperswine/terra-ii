"""NER field kit and outpost. Retain the original crew and radio rigs.
Crew additions use the existing belt pivots. The aircraft banks as one unit.
"""
from math import sin, cos, pi
from pathlib import Path
from runpy import run_path

base = Path(__file__).resolve().parent
geo = run_path(str(base / "bake-ner-models.py"))
Sculpt, place, block, loft = (geo[k] for k in ("Sculpt","place","block","loft"))
plate = run_path(str(base / "bake-armour.py"))["plate"]
out = base.parent / "models/units/scouts.fpr"
sides = (-1,1)


def bar(m, mat, a, b, w, tip=None):
    m.limb(mat, (*a,w), (*b,w if tip is None else tip), ribs=8)


def compass(m, x, y, z, k):
    # A bisected diamond on upper faces, legible from either seat.
    for s in sides:
        m.limb("trim",(x,y,z-222*k,19*k),(x+s*154*k,y,z+43*k,27*k),
               (x,y,z+161*k,14*k))
    bar(m,"light",(x,y+12*k,z-86*k),(x,y+12*k,z+210*k),43*k,6*k)


def coat(m, snow):
    # Stagger the split cape so that the two sides don't read as a cylinder.
    for i in range(-3,4):
        x=i*148
        m.limb("stripe" if i%3 else "trim",
               (x*.43,483,54,86),(x*.83,375,254,122),
               (x*1.1,116,526,103),(x*1.25,-189 if snow else -72,794-35*abs(i),8))


def spotters():
    team=Sculpt()
    for lead in (True,False):
        m=Sculpt()
        hip=415 if lead else 665
        if lead:
            coat(m,False)
            loft(m,"stripe",(0,492,-49,259,233),(0,762,-58,296,297),
                 (0,935,9,111,144),(0,971,112,11,47))
            for s in sides:
                x=s*137
                bar(m,"metal",(s*95,689,-354),(x,694,-678),95,138)
                bar(m,"trim",(x,694,-627),(x,694,-679),142)
                m.pod("light",x,694,-689,112,112,52)
                m.pod("metal",x+28,681,-733,48,52,15)
                bar(m,"trim",(s*234,760,-175),(s*254,532,-181),25,10)
        else:
            block(m,"metal",0,341,252,228,178,112)
            for s in sides:
                bar(m,"metal",(s*172,416,298),(s*243,1012,333),27,12)
                bar(m,"light",(s*233,944,328),(s*243,1012,333),20)
                m.pod("stripe",s*191,679,-56,79,118,105)
            block(m,"stripe",0,798,-203,214,37,198)
            block(m,"light",0,731,-288,159,26,21)
            bar(m,"trim",(454,524,-647),(527,592,-912),49,11)
            compass(m,0,885,-82,.65)
        if lead:
            compass(m,0,951,28,.59)
        for faces in m.parts.values():
            for i,face in enumerate(faces):
                faces[i]=[(x,y+hip,z) for x,y,z in face]
        place(team,m,-356 if lead else 332,-235 if lead else 129,.82,.24 if lead else -.21)
    return team


def ghost():
    m=Sculpt()
    coat(m,True)
    # The snow hood falls into long jagged strips across the shoulder line.
    loft(m,"stripe",(0,507,-27,311,253),(0,761,-59,285,328),
         (0,926,23,149,162),(0,951,147,15,20))
    for s in sides:
        for j in range(3):
            m.limb("trim" if j==1 else "stripe",(s*139,684,38,62),
                   (s*(289+j*47),497,114*j-144,109),(s*(447+j*58),212-j*60,218*j-179,5))
        bar(m,"metal",(66,459,-974),(66+s*223,-281,-1159),26,16)
        bar(m,"trim",(66+s*182,-169,-1124),(66+s*228,-312,-1163),26)
    bar(m,"metal",(66,616,-388),(66,616,-816),80,115)
    m.pod("light",66,616,-818,91,87,21)
    for z in (-815,-1080,-1211,-1374):
        block(m,"stripe",66,488,z,79,59,24)
    bar(m,"metal",(66,478,-1422),(66,478,-1664),79,61)
    compass(m,0,934,36,.52)
    return m


def analyst():
    m=Sculpt()
    for s in sides:
        # Wide lapels, a high collar and a double-breasted coat.
        m.limb("stripe",(s*54,134,-229,22),(s*223,476,-199,81),(s*235,613,59,38))
        m.limb("metal",(s*159,345,78,127),(s*325,32,276,157),(s*487,-546,558,86))
        bar(m,"trim",(s*289,96,377),(s*466,-523,622),23)
        m.pod("trim",s*72,682,-289,72,39,14)
        block(m,"metal",s*388,170,-570,49,66,263)
        block(m,"light",s*388,244,-577,29,12,177)
    block(m,"metal",0,151,-607,418,39,235)
    block(m,"stripe",0,190,-607,346,20,207)
    for i in range(7):
        block(m,"trim",i*85-255,200,-827,31,13,16)
    return m


def relief():
    # Floating contour lines, separated from the console for independent scaling.
    m=Sculpt()
    for j in range(4):
        z=-805+j*96
        m.limb("light",*((i*79,33+((i+2*j)%4)*24+(128 if i==1-j else 0),z,15)
                         for i in range(-4,5)))
    return m


def kite():
    m=Sculpt()
    m.limb("metal",(0,22,-717,92),(0,70,-457,241),(0,109,-67,189),(0,111,558,33),ribs=10)
    m.pod("stripe",0,186,-240,203,132,378)
    m.pod("metal",0,2,-645,207,196,182)
    m.pod("light",0,-4,-765,149,141,103)
    m.pod("metal",0,-5,-844,88,82,31)
    m.pod("light",-35,36,-871,34,35,14)
    compass(m,0,322,-203,.88)
    for s in sides:
        def wing(mat,points,lo,hi):
            plate(m,mat,[(s*x,z) for x,z in points],lo,hi)
        wing("metal",[(67,-394),(1154,-34),(1098,211),(87,231)],59,151)
        wing("stripe",[(177,-327),(958,-61),(869,129),(298,104)],145,180)
        wing("trim",[(922,-90),(1017,-56),(962,203),(890,209)],151,175)
        bar(m,"light",(s*1133,121,-7),(s*1102,131,182),28)
        bar(m,"metal",(s*352,100,12),(s*452,112,801),105,47)
        loft(m,"stripe",(s*430,109,608,85,222),(s*542,434,707,51,108))
        bar(m,"trim",(s*542,431,618),(s*542,431,794),38)
        bar(m,"light",(s*352,168,148),(s*383,174,299),33)
    block(m,"metal",0,133,716,482,34,86)
    return m


def station():
    m=Sculpt()
    # Raised shoulders sit outside the five moving dish envelopes.
    for s in sides:
        plate(m,"metal",[(s*x,z) for x,z in [(1420,-966),(1950,-956),(2190,-582),
              (2182,756),(1830,1052),(1460,918)]],81,823)
        plate(m,"stripe",[(s*x,z) for x,z in [(1618,-861),(1930,-822),(2157,-524),
              (2157,692),(1866,934),(1611,788)]],813,1026)
        for j in range(5):
            block(m,"metal",s*1907,1034,237+j*109,158,33,31)
            block(m,"light",s*2184,543,133+j*134,21,46,44)
        for z in (-693,-543):
            bar(m,"trim",(s*1744,1047,z),(s*2083,1047,z+191),43)
        bar(m,"light",(s*2014,1027,-258),(s*2014,1027,106),25)
        for j in range(3):
            x=s*(924+j*223)
            bar(m,"metal",(x,86,-1112),(x,847,-823),79,61)
            bar(m,"trim",(x,366,-1007),(x,561,-941),85,78)
        for z in (-582,775):
            block(m,"metal",s*2198,244,z,66,166,118)
            block(m,"light",s*2198,421,z,58,18,106)
        bar(m,"stripe",(s*394,114,1099),(s*1045,832,955),98)
    # North arrow above the reinforced entrance, with matching roof ID.
    block(m,"metal",292,896,-956,497,59,216)
    block(m,"stripe",292,963,-950,421,27,189)
    compass(m,292,1006,-946,.84)
    for j in range(8):
        block(m,"light",j*303-1111,565,1020,104,55,24)
    for s in sides:
        bar(m,"trim",(1110+s*533,1651,-332),(1110+s*533,1651,761),31)
        bar(m,"light",(1110+s*462,1672,-317),(1110,1672,-317),23)
    return m


def lancer():
    m=Sculpt()
    # Split windblown cowl and a bright induction coil around the raised palm.
    for s in sides:
        m.limb("stripe",(s*217,428,-114,127),(s*232,715,-85,78),
               (s*142,851,54,67),(s*61,874,234,12))
        m.limb("metal",(s*201,467,9,142),(s*274,221,278,118),
               (s*361-177,16,518,75),(s*452-290,73,783,5))
        bar(m,"trim",(s*236,534,-184),(s*182,763,-149),20,10)
        bar(m,"light",(s*168,535,239),(s*184,373,324),39)
        for j in range(2):
            x=s*(194+j*88)
            m.limb("stripe",(x,417,78,84),(x-51,235,418,83),
                   (x-204,152-j*93,687,55),(x-417,222-j*147,845-j*117,3))
    for i in range(3):
        z=-426-117*i
        bar(m,"metal",(389+13*i,428+i*31,z),(395+13*i,443+i*31,z-64),159,155)
        bar(m,"light",(395+13*i,443+i*31,z-64),(396+13*i,445+i*31,z-95),164,158)
    for j in range(5):
        a=pi*(.08+.21*j)
        p=(426+178*cos(a),516+178*sin(a),-826)
        q=(426+242*cos(a),516+242*sin(a),-866)
        bar(m,"stripe",p,q,36,23)
        m.pod("light",*q,26,28,19)
    m.pod("light",426,517,-863,85,82,32)
    compass(m,-268,566,-27,.58)
    return m


def saboteur():
    m=Sculpt()
    # The scarf forks over the radio pack. Its two tails clear the case lid.
    for j in range(2):
        m.limb("stripe",(-171,545,66,103),(-336,453,333,92),
               (-626,491-j*161,499,71),(-877+j*109,367-j*184,655,6))
    for s in sides:
        block(m,"metal",s*263,401,-99,142,88,171)
        block(m,"stripe",s*275,471,-92,128,44,147)
        bar(m,"trim",(s*395,412,-186),(s*395,412,-13),20)
        bar(m,"metal",(s*185,215,254),(s*190,498,183),63)
        bar(m,"light",(s*192,303,296),(s*193,429,267),17)
    compass(m,-279,517,-74,.61)
    # Bright rim of the handheld bypass key, oriented into the palm.
    for i in range(6):
        def rim(j):
            a=j*pi/3
            return (174+119*cos(a),357+119*sin(a),-627)
        bar(m,"light",rim(i),rim(i+1),16)
    return m


def toolkit():
    # These sockets stay with the case, not the moving torso.
    m=Sculpt()
    for s in sides:
        block(m,"stripe",s*414,165,-634,44,105,239)
        block(m,"metal",s*404,155,-816,62,103,76)
        block(m,"trim",s*405,189,-881,39,58,17)
        for i in range(3):
            block(m,"light",s*(152+63*i),226,-837,21,28,15)
        bar(m,"metal",(s*369,270,-736),(s*369,503,-426),18)
    block(m,"metal",0,173,-851,129,56,31)
    block(m,"light",0,186,-888,77,13,12)
    return m


def jammer():
    m=Sculpt()
    # Tapered blade aerials surround the five existing emitter tips.
    for i in range(-2,3):
        h=1070-abs(i)*72
        x=i*248
        m.limb("metal",(i*83,476,329,55),(x*.86,h-105,398,77),
               (x,h,425,54),(x*1.16,h+139,479,3))
        bar(m,"stripe",(x*.85,h-105,333),(x,h,373),46,36)
        bar(m,"light",(x,h,372),(x*1.09,h+89,430),30,8)
        bar(m,"trim",(x*.71,h-188,421),(x*.76,h-161,426),64,60)
    for s in sides:
        m.pod("metal",s*238,671,-72,63,141,133)
        m.pod("stripe",s*287,671,-72,42,97,94)
        m.pod("light",s*319,671,-72,17,51,51)
        block(m,"metal",s*254,288,-484,38,53,185)
        block(m,"trim",s*254,341,-616,31,11,42)
        bar(m,"stripe",(s*204,580,-119),(s*278,430,181),64)
    block(m,"stripe",0,693,-319,173,55,24)
    block(m,"light",0,707,-345,136,15,6)
    block(m,"metal",0,399,377,261,159,68)
    compass(m,0,571,339,.65)
    return m


def signal():
    # Local origin at the surface of the tablet. Scaling Y raises the trace.
    m=Sculpt()
    m.limb("light",*((i*48,h,-518,14) for i,h in
        enumerate([24,37,126,27,63,194,45,81,29],-4)))
    return m


def array():
    m=Sculpt()
    # Open a cyan-lit slot down the middle of the segmented roof.
    for s in sides:
        for j in range(3):
            x=156+j*182
            z=467-j*73
            plate(m,"stripe" if j==1 else "metal",
                  [(s*(x-88),-z),(s*(x+86),-z+100),(s*(x+86),z-100),(s*(x-88),z)],
                  606,989-95*j)
            for k in (-1,0,1):
                block(m,"stripe",s*x,992-95*j,k*(z-140),74,16,36)
        bar(m,"light",(s*69,996,-396),(s*69,996,396),22)
        for t in sides:
            bar(m,"trim",(s*714,782,t*357),(s*1109,966,t*357),23)
            bar(m,"metal",(s*699,118,t*288),(s*644,554,t*246),77,59)
            bar(m,"stripe",(s*707,113,t*303),(s*688,301,t*284),71,66)
            for j in range(3):
                block(m,"trim",s*(233+j*107),449,t*(609-j*57),33,48,36)
        block(m,"metal",s*1087,939,0,29,27,368)
        block(m,"light",s*1089,963,0,22,17,146)
        block(m,"stripe",s*198,236,-755,52,218,59)
    block(m,"metal",0,476,-732,271,54,117)
    compass(m,0,556,-729,.55)
    bar(m,"metal",(-494,758,198),(-494,1341,198),44,15)
    m.pod("trim",-494,1342,198,46,64,46)
    return m


def decoy():
    m=Sculpt()
    # A real tripod and a hollow helmet under the projected shoulder line.
    for i in range(3):
        a=i*2*pi/3
        x,z=sin(a),cos(a)
        bar(m,"metal",(x*287,335,z*287),(x*568,54,z*568),66,45)
        bar(m,"trim",(x*465,141,z*465),(x*509,97,z*509),62,57)
        block(m,"stripe",x*566,78,z*566,93,39,99)
    for s in sides:
        m.limb("metal",(s*268,928,115,84),(s*258,1231,24,72),(s*118,1469,11,78))
        m.limb("trim",(s*236,1353,-179,21),(s*126,1319,-299,43),
               (0,1266,-334,35),(0,1189,-327,5))
        bar(m,"stripe",(s*186,1415,-109),(0,1507,82),47,21)
        for j in range(3):
            # Stagger the hem, leaving the centre open above the tripod.
            x=s*(195+85*j)
            m.limb("stripe" if j!=1 else "metal",(s*155,1082,52*j,123),
                   (x,849,98*j,117),(x-153,637-72*j,143*j,84),
                   (x-285,423-92*j,171*j+97,5))
    block(m,"metal",-145,956,-307,111,127,42)
    for j in range(3):
        block(m,"light",-145,913+j*41,-352,69-j*16,9,11)
    return m


def phantom():
    m=Sculpt()
    # Separate translucent arcs, so a glitch never moves the physical helmet.
    for s in sides:
        for j in range(3):
            m.limb("light",(s*210,1171-j*74,-82,26),(s*404,1167-j*74,-113,36),
                   (s*586,1001-j*74,-93,14))
        for j in range(7):
            block(m,"light",s*(539+67*(j%3)),758+j*69,128*(j%2)-62,24,26,21)
    return m


def pair_kit(shade):
    # Match the two independent crew placements from bake-ner-models.py.
    # Each upper kit starts at its own waist, then shares the squad pivot.
    pair=Sculpt()
    poses=[(-260,-225,.88,.17),(363,269,.70,-.32)] if shade else [
           (-348,-148,.79,.06),(309,262,.86,-.06)]
    for n,(x,z,k,yaw) in enumerate(poses):
        m=Sculpt()
        for s in sides:
            m.pod("metal",s*282,434,-76,159,132,171)
            bar(m,"stripe",(s*198,524,-197),(s*398,468,-101),43,29)
            for i in range(3):
                dx=s*(188+86*i)
                m.limb("metal" if i==1 else "stripe",(s*153,478,48,87),
                       (dx,329,276,109),(dx+s*66,209-i*93,509,83),
                       (dx+s*133,63-i*123,741-45*i,4))
        if shade:
            # Swept hood, recessed black mask and one continuous amber slit.
            loft(m,"stripe",(0,458,80,286,228),(0,737,-22,303,282),
                 (0,908,-48,203,296),(0,1049,142,54,68))
            for s in sides:
                m.limb("metal",(s*194,474,-221,82),(s*211,759,-253,74),(0,884,-371,48))
                bar(m,"trim",(s*161,704,-334),(0,679,-381),19,26)
            block(m,"metal",0,307,-244,148,66,32)
            for j in range(4):
                block(m,"light",j*57-87,318,-280,14,28,13)
        else:
            # Sealed faceted helmets and long optics distinguish the precision pair.
            loft(m,"metal",(0,547,-96,221,205),(0,758,-109,239,253),
                 (0,891,-35,159,174),(0,913,-23,79,107),sides=8)
            for s in sides:
                bar(m,"stripe",(s*221,686,-102),(s*132,851,34),36)
                for j in range(3):
                    m.pod("light",s*(51+j*36),632+j*46,-368+13*j,23,23,21)
            bar(m,"metal",(53,622,-390),(53,622,-819),75,96)
            m.pod("light",53,622,-818,69,69,26)
            for j in range(3):
                block(m,"stripe",53,498,-747-j*74,97,85,19)
            bar(m,"metal",(53,504,-1338),(53,504,-1643),71,60)
            bar(m,"trim",(53,504,-1526),(53,504,-1560),72)
            compass(m,0,916,-33,.52)
        hip=415 if n==0 else 665
        for faces in m.parts.values():
            for i,face in enumerate(faces):
                faces[i]=[(a,b+hip,c) for a,b,c in face]
        place(pair,m,x,z,k,yaw)
    return pair


def veil():
    m=Sculpt()
    for j in range(6):
        x=436+62*j
        m.limb("light",(x,814-j*38,193,12),(x+97,632-j*51,387,29),
               (x+182,415-j*44,593,5))
        block(m,"light",x+122,742-j*79,223+38*j,17,19,18)
    return m


def stabilizers():
    m=Sculpt()
    for s in sides:
        for t in sides:
            m.limb("metal",(s*513,418,t*413,144),(s*776,149,t*636,113),
                   (s*793,99,t*669,104))
            block(m,"stripe",s*771,156,t*652,143,42,121)
            block(m,"trim",s*789,179,t*741,86,16,39)
            bar(m,"light",(s*494,442,t*438),(s*709,232,t*609),28)
        for j in range(3):
            block(m,"metal",s*676,349,j*175-175,158,146,63)
            block(m,"stripe",s*676,495,j*175-175,113,23,44)
        bar(m,"stripe",(s*273,409,-662),(s*444,197,-702),66)
    return m


def pulse_fork():
    m=Sculpt()
    for s in sides:
        # Blade edges converge on the same axis as the original charge cell.
        m.limb("metal",(s*351,893,295,154),(s*435,1093,-194,142),
               (s*416,1435,-856,90),(s*358,1633,-1152,5))
        m.limb("stripe",(s*442,971,195,68),(s*526,1119,-214,58),
               (s*462,1498,-973,28),(s*369,1628,-1150,3))
        bar(m,"light",(s*235,1075,-242),(s*324,1520,-1037),36,14)
        for j in range(3):
            bar(m,"trim",(s*473,1005+44*j,-58-98*j),(s*508,1135+44*j,-43-98*j),16)
        block(m,"metal",s*253,956,405,121,93,132)
        for j in range(3):
            block(m,"light",s*254,1050,318+j*75,84,13,15)
    compass(m,0,1031,107,.87)
    return m


def wing_panels():
    m=Sculpt()
    # The intake rings must leave the rotating blades visible at every bank.
    for s in sides:
        for i in range(16):
            def lip(j):
                a=pi*j/8
                return (s*(572+263*cos(a)),176,47+263*sin(a))
            bar(m,"light" if i%4==0 else "stripe",lip(i),lip(i+1),19)
        plate(m,"stripe",[(s*x,z) for x,z in [(232,235),(485,353),(818,279),(1139,333),(714,510),(290,492)]],122,158)
        bar(m,"metal",(s*172,139,-535),(s*385,182,-187),51,70)
        bar(m,"trim",(s*170,174,-526),(s*380,236,-185),15)
        m.limb("stripe",(s*882,147,107,61),(s*1142,178,303,76),(s*1222,475,478,9))
        bar(m,"light",(s*1181,278,356),(s*1219,454,461),18,6)
        bar(m,"metal",(s*152,282,150),(s*213,487,664),72,21)
        bar(m,"trim",(s*151,346,183),(s*211,505,662),16,6)
        for j in range(3):
            block(m,"light",s*(411+60*j),163,394,17,8,48)
    compass(m,0,390,191,.73)
    return m


def receiver():
    m=Sculpt()
    # Use the original dish's tilted basis for both the rim and the feed.
    def p(i,r,h):
        a=pi*i/12
        return (r*cos(a),646+.83*h+.56*r*sin(a),.83*r*sin(a)-.56*h)
    for i in range(24):
        bar(m,"stripe" if i%6 else "trim",p(i,852,361),p(i+1,852,361),32)
        bar(m,"light",p(i,486,139),p(i+1,486,139),11)
        if i%3==0:
            m.limb("metal",(*p(i,210,-69),42),(*p(i,490,19),43),(*p(i,855,308),23))
        if i%8==6:
            bar(m,"stripe",p(i,779,325),p(0,0,855),37,20)
            bar(m,"trim",p(i,779,325),p(i,626,431),44,36)
    for h,paint,r in [(602,"light",119),(689,"metal",136),(787,"trim",100),(852,"stripe",87)]:
        bar(m,paint,p(0,0,h-30),p(0,0,h+30),r)
    return m


def vault():
    m=Sculpt()
    # Trace the raised lid on its inside face. The light strips float separately.
    def lid(x,z):
        return (x,678-.84*z,149+.54*z)
    for s in sides:
        bar(m,"stripe",lid(s*598,-398),lid(s*598,384),53)
        bar(m,"metal",lid(s*547,211),(s*545,330,-316),33)
        bar(m,"trim",lid(s*561,-323),lid(s*561,-146),56)
        for j in range(3):
            block(m,"light",s*420,388,-209+j*111,29,14,36)
        block(m,"stripe",s*478,231,-501,124,148,45)
        block(m,"trim",s*478,237,-553,55,42,13)
        bar(m,"metal",(s*657,346,-496),(s*649,346,369),51)
        m.limb("light",(*lid(0,-245),18),(*lid(s*210,0),23),(*lid(0,226),14))
    block(m,"metal",0,195,-558,141,151,39)
    block(m,"light",0,239,-600,82,18,8)
    return m


def packets():
    m=Sculpt()
    for i in range(3):
        block(m,"light",0,400+i*61,-273,249-i*56,13,10)
    for i in range(5):
        block(m,"light",i*86-172,548,-88,23,9,109-15*i)
    return m


def spire():
    m=Sculpt()
    for s in sides:
        for j in sides:
            bar(m,"metal",(s*555,295,j*307),(s*126,795,j*98),85,43)
            bar(m,"trim",(s*497,431,j*306),(s*390,549,j*255),22)
            block(m,"stripe",s*530,302,j*284,141,45,156)
        m.limb("stripe",(s*502,483,0,10),(s*379,845,0,101),(s*158,1430,0,29))
        bar(m,"light",(s*458,641,-53),(s*208,1311,-65),24,8)
        bar(m,"metal",(0,466,s*302),(0,1160,s*143),71,29)
        bar(m,"light",(0,540,s*358),(0,1098,s*181),25,12)
    for y,r in [(1168,176),(1550,116),(1822,62)]:
        loft(m,"trim",(0,y,0,r,r),(0,y+46,0,r-7,r-7))
    return m


def canopy():
    m=Sculpt()
    # Thin meridians keep the tiles beneath the interference field legible.
    for i in range(8):
        a=i*pi/4
        m.limb("light",*[(r*cos(a),y,r*sin(a),w) for r,y,w in
            [(0,1966,8),(366,1910,12),(711,1710,10),(956,1401,4)]],ribs=4)
    return m


def main():
    meshes={"field103":(spotters(),430),"field104":(kite(),0),"field105":(ghost(),0),
            "field106":(analyst(),0),"fieldRelief":(relief(),0),"district5":(station(),0)}
    meshes.update(field107=(lancer(),0),field108=(saboteur(),0),field109=(jammer(),0),
                  field110=(array(),0),fieldCase=(toolkit(),0),fieldTrace=(signal(),0))
    meshes.update(field111=(decoy(),0),fieldProjection=(phantom(),0),
                  field112=(pair_kit(True),402),fieldVeil=(veil(),0),
                  field113=(pulse_fork(),0),fieldFeet=(stabilizers(),0),
                  field114=(pair_kit(False),421))
    meshes.update(field115=(wing_panels(),0),field116=(receiver(),0),
                  field117=(vault(),0),fieldPackets=(packets(),0),
                  field118=(spire(),0),fieldCanopy=(canopy(),0))
    names=[]
    lines=["# Generated by scripts/bake-scouts.py. Crew and kit share their waist pivot."]
    for key,(m,pivot) in meshes.items():
        assert set(m.parts)==({"light"} if key in ("fieldRelief","fieldTrace","fieldProjection","fieldVeil","fieldPackets","fieldCanopy") else {"light","trim","metal","stripe"})
        for paint,faces in m.parts.items():
            name=f"{key}_{paint}"
            names.append(name)
            chunks=[' '.join(str(round(v)) for face in faces[i:i+12] for x,y,z in face
                             for v in (x,y-pivot,z)) for i in range(0,len(faces),12)]
            lines.append(name+' = '+'\n  + '.join('"'+chunk+' "' for chunk in chunks)+'.')
    lines.append('meshes = ['+',\n  '.join(f'("{name}",{name})' for name in names)+'].')
    out.write_text('\n'.join(lines)+'\n')


if __name__=="__main__":
    main()
