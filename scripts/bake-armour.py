"""Bake human armoured vehicles. X right, Y up, -Z forward, millitiles.

Each paint is one draw per rigid body. Preserve the space between the tracks
at tile scale and pivot the entire upper assembly on the detachable bearing.
"""
from math import cos, sin, pi, radians
from pathlib import Path
from runpy import run_path

Sculpt = run_path(str(Path(__file__).with_name("bake-hive-models.py")))["Sculpt"]
OUTPUT = Path(__file__).resolve().parents[1] / "models/units/armour.fpr"
PAINT = ("iron", "steel", "plate", "stripe", "gold", "light")
SIDES = (-1, 1)


def plate(m, mat, outline, lo, hi, bevel=.12, shift=(0, 0)):
    """Convex plate with a lit bevel. Restore outward normals after mirroring."""
    n = len(outline)
    x = sum(u for u, v in outline) / n
    z = sum(v for u, v in outline) / n
    if sum(a*d-b*c for (a,b),(c,d) in zip(outline, outline[1:]+outline[:1])) > 0:
        outline = outline[::-1]
    def ring(k, y, t):
        return [(x+(u-x)*k+t*shift[0], y, z+(v-z)*k+t*shift[1]) for u,v in outline]
    levels = [ring(0,lo,0), ring(1,lo,0)]
    if bevel:
        levels.append(ring(1,lo+(hi-lo)*.62,.62))
    m.rings(mat, levels + [ring(1-bevel,hi,1), ring(0,hi,1)])


def box(m, mat, x, z, w, d, lo, hi, bevel=.12, cut=0):
    # Dimensions are half extents, consistent with the other miniature bakers.
    corners = [(-w,-d),(-w,d),(w,d),(w,-d)] if not cut else [
        (-w+cut,-d),(-w,-d+cut),(-w,d-cut),(-w+cut,d),
        (w-cut,d),(w,d-cut),(w,-d+cut),(w-cut,-d)]
    plate(m,mat,[(x+a,z+b) for a,b in corners],lo,hi,bevel)


def disc(m, mat, radius, lo, hi, bevel=.08, z=0):
    plate(m,mat,[(radius*cos(i*pi/12),z-radius*sin(i*pi/12))
                 for i in range(24)],lo,hi,bevel)


def tread(m, x, z, w, d):
    box(m,"iron",x,z,w,d,48,312,.09,66)
    # The front and back cleats are exposed beneath the curved skirts.
    for side in SIDES:
        for y in (94,174,254):
            box(m,"steel",x,z+side*d,w-55,19,y,y+32,0)


def gun(m, x, tip, siege=False):
    # Match the muzzle centre and twin spacing in scene.fpr.
    w=89 if not siege else 106
    box(m,"iron",x,-522,w+53,229,630,868,.14,38)
    box(m,"plate",x,-584,w+28,168,770,910,.20,28)
    box(m,"steel",x,-(tip+584)/2,w,(tip-584)/2,690,830,.24)
    box(m,"gold",x,-777,w+9,30,678,844,.09)
    box(m,"plate",x,-tip+97,w+15,97,668,852,.18,24)
    box(m,"iron",x,-tip,w-16,10,700,820,0)
    box(m,"light",x,-tip-12,w-43,6,738,782,0)
    box(m,"light",x,-593,34,96,910,923,0)
    if siege:
        box(m,"light",x,-(tip+780)/2,42,(tip-830)/2,831,845,0)


def badge(m, y, empire):
    # A raised winged pillar / sword occupies the roof instead of a tiny side decal.
    mat="gold" if empire else "plate"
    plate(m,mat,[(0,-236),(-33,-150),(-27,160),(27,160),(33,-150)],y,y+15,0)
    box(m,mat,0,126,73 if empire else 49,17,y,y+18,0)
    if empire:
        # Spread the sword's wings wider than the Republic's upright feathers.
        for s in SIDES:
            for i in range(3):
                a=68-i*60
                b=231-i*41
                plate(m,mat,[(s*u,v) for u,v in [(52,a),(b,a+112),(b-27,a+25),(52,a-45)]],y,y+15,0)
        return
    for s in SIDES:
        for i in range(3):
            a=85-i*66
            b=201-i*25
            plate(m,mat,[(s*u,v) for u,v in [(54,a),(b,a+84),(b-14,a+21),(54,a-53)]],y,y+15,0)


def arc(m, mat, s, start, stop, inner, outer, lo, hi, count=10):
    # Sweep a bevelled track guard around the turret, leaving an open nose.
    section=[(inner,lo),(outer,lo),(outer,hi-16),(outer-15,hi),
             (inner+15,hi),(inner,hi-16)]
    rings=[]
    for i in range(count+1):
        a=radians(start+(stop-start)*i/count)
        rings.append([(s*r*cos(a),h,1.07*r*sin(a)) for r,h in section[::s]])
    for end, pos in [(0,0),(-1,len(rings)+1)]:
        p=tuple(sum(t)/len(t) for t in zip(*rings[end]))
        rings.insert(pos,[p]*len(section))
    m.rings(mat,rings)


def battalion(h,t):
    disc(h,"iron",602,100,414)
    disc(h,"steel",561,408,496)
    for s in SIDES:
        for z in (-455,455):
            tread(h,s*590,z,171,378)
        box(h,"steel",s*729,0,122,536,126,322,.09,86)
        arc(h,"iron",s,-59,74,497,947,265,389,16)
        for a,b in [(-59,-24),(-23,26),(27,73)]:
            arc(h,"plate",s,a,b,506,939,361,556,8)
            arc(h,"stripe",s,a+1,b-1,645,831,551,584,8)
            arc(h,"gold",s,a+1,b-1,590,632,552,578,8)
        box(h,"light",s*432,-793,74,31,463,538,0)
        # Raised service cassettes sit wholly on the back of each guard.
        box(h,"gold",s*416,653,107,107,508,597,.08,27)
        box(h,"iron",s*416,653,89,87,596,607,0)
        for i in (-1,0,1):
            box(h,"steel",s*416,653+i*53,74,10,603,622,0)
        box(h,"plate",s*201,501,83,104,261,416,.2,43)
        box(h,"light",s*201,596,41,12,317,366,0)
        for angle in (-40,3,49):
            arc(h,"gold",s,angle,angle+3,846,912,549,580,2)
    disc(t,"iron",501,410,651)
    disc(t,"stripe",483,573,734)
    disc(t,"gold",465,718,791)
    disc(t,"stripe",406,780,903,.17)
    disc(t,"gold",329,902,913,.02)
    disc(t,"stripe",307,911,923,.02)
    badge(t,924,False)
    gun(t,0,1230)
    for s in SIDES:
        box(t,"light",s*236,-390,63,36,679,753,.1)

def citadel(h,t):
    disc(h,"iron",706,157,400)
    disc(h,"steel",646,394,562)
    for s in SIDES:
        for end in SIDES:
            x,z=s*717,end*660
            tread(h,x,z,195,348)
            box(h,"steel",s*482,end*465,203,121,190,381,.1,66)
            box(h,"plate",x,z,212,295,261,476,.18,95)
            box(h,"stripe",x,z,61,227,475,495,0)
            box(h,"gold",x,z+end*174,146,23,495,513,0)
            box(h,"light",x,z+end*277,87,17,334,411,0)
            box(h,"steel",x,z+end*95,98,33,494,522,.08)
            box(h,"light",x,z+end*95,51,17,522,530,0)
        box(h,"iron",s*673,0,140,285,190,459,.1,58)
        for i in range(-1,2):
            box(h,"gold",s*758,i*114,51,33,300,493,.15)
    # Eight flared scutes with gold undercuts frame a smaller cupola.
    for i in range(8):
        a=pi*i/4
        r=966 if i%2==0 else 810
        for mat,w,d,lo,hi in [("gold",1,r,436,542),("plate",.92,r-33,515,651),
                              ("stripe",.40,r-86,637,677)]:
            shape=[(-110,258),(-225,535),(-195,707),(0,d),(195,707),(225,535),(110,258)]
            plate(h,mat,[(v*sin(a)+w*u*cos(a),v*cos(a)-w*u*sin(a)) for u,v in shape],lo,hi,.12)
    disc(t,"iron",394,501,778)
    disc(t,"gold",380,731,825)
    disc(t,"stripe",338,812,952,.16)
    # Narrow radial ribs and a taller bearing distinguish the siege cupola.
    for j in range(8):
        a=pi*j/4
        plate(t,"gold",[(r*cos(a)-b*sin(a),r*sin(a)+b*cos(a))
                        for r,b in [(269,-15),(327,-24),(327,24),(269,15)]],832,960,.09)
    badge(t,961,False)
    gun(t,0,1360,True)
    for s in SIDES:
        box(t,"light",s*232,-263,64,29,770,840,.09)
        box(t,"steel",s*400,98,53,110,665,812,.11,30)


def division(h,t):
    # A low spear-shaped glacis runs between three independent bogies per side.
    def wedge(w,tip):
        return [(0,-tip),(-w,-306),(-w,509),(-382,782),(382,782),(w,509),(w,-306)]
    for s in SIDES:
        for i in (-1,0,1):
            x,z=s*(787-abs(i)*61),i*586
            tread(h,x,z,179,256)
            box(h,"iron",s*593,z,197,161,115,346,.1,37)
            box(h,"steel",x,z,211,225,225,405,.21,78)
            box(h,"plate",x,z,161,169,398,477,.22,60)
            box(h,"stripe",x,z-55,124,48,475,492,0)
            box(h,"gold",x+s*134,z,22,85,421,455,0)
        box(h,"light",s*720,-810,71,30,287,353,0)
    plate(h,"iron",wedge(659,1089),89,401,.045)
    plate(h,"steel",wedge(650,1068),397,455,.04)
    plate(h,"stripe",wedge(602,996),450,509,.035)
    plate(h,"plate",wedge(548,756),498,552,.05)
    plate(h,"stripe",[(0,-1012),(-116,-852),(116,-852)],502,529,.1)
    plate(h,"gold",[(0,-1016),(-47,-924),(47,-924)],529,544,.06)
    for s in SIDES:
        for i in range(3):
            box(h,"iron",s*320,457+i*83,127,24,543,579,0)
        box(h,"gold",s*510,103,29,154,516,567,0)
    box(t,"iron",0,0,487,497,520,749,.17,148)
    box(t,"plate",0,0,451,452,738,876,.14,130)
    box(t,"stripe",0,0,307,314,874,912,.08,71)
    badge(t,913,True)
    box(t,"light",0,-415,241,38,745,805,.05)
    for s in SIDES:
        gun(t,s*180,1180)
        box(t,"steel",s*341,470,64,114,647,965,.19,31)
        box(t,"gold",s*341,470,45,70,955,991,.08)
        box(t,"iron",s*341,470,31,44,990,1001,0)
        box(t,"stripe",s*421,0,38,184,779,839,.14)
        for i in range(3):
            box(t,"steel",s*130,357+i*49,106,11,800,886,0)
        box(h,"light",s*314,750,87,23,369,428,0)


def breaker(h,t):
    # Keep an open central channel. The long glowing rail and recoil move
    # with the sight while the fins and side armour stay on the chassis.
    box(h,"iron",0,324,755,574,106,470,.1,136)
    for s in SIDES:
        x=605*s
        tread(h,x,0,342,1050)
        box(h,"steel",x,0,370,983,187,446,.12,172)
        shape=[(257,-832),(378,-991),(689,-991),(874,-590),(874,723),
               (692,914),(362,914),(238,527)]
        plate(h,"plate",[(s*u,v) for u,v in shape],413,582,.1)
        plate(h,"stripe",[(s*u,v) for u,v in [(339,-886),(576,-918),(783,-512),
              (783,702),(602,829),(510,606)]],568,615,.06)
        for i in range(4):
            z=i*204-565
            plate(h,"steel",[(s*u,z+v) for u,v in [(294,0),(388,-86),(660,55),(610,151),(374,35),(287,84)]],
                  614,691,.17)
        box(h,"light",s*497,-964,109,30,446,513,0)
        box(h,"gold",s*770,-340,21,215,588,630,0)
        # Outward-swept cooling towers with tall red inserts.
        for mat,w,d,y in [("iron",124,190,984),("stripe",81,200,933)]:
            plate(h,mat,[(s*483+u*w,686+v*d) for u,v in [(-1,-1),(-1,1),(1,1),(1,-1)]],
                  531,y,.08,(s*153,150))
        box(h,"gold",s*636,836,103,41,977,1008,.08)
        box(h,"stripe",s*636,740,92,50,974,997,0)
        box(h,"iron",s*456,-831,87,43,610,635,.15)
        box(h,"gold",s*453,-833,37,26,635,649,0)
        for i in range(4):
            box(h,"steel",s*824,182*i-391,36,53,505,577,.19)
        # A row of hot exhausts breaks up the broad rear deck.
        for i in range(3):
            box(h,"steel",s*(73+98*i),658,38,155,451,510,.12)
            box(h,"light",s*(73+98*i),770,26,36,505,519,0)
    disc(t,"iron",414,451,757)
    box(t,"plate",0,0,356,420,736,908,.14,118)
    box(t,"stripe",0,0,265,287,897,932,.08,80)
    badge(t,934,True)
    gun(t,0,1310,True)
    for s in SIDES:
        box(t,"light",s*241,-311,77,43,764,845,.1)
        box(t,"steel",s*154,-874,39,373,717,847,.11,27)
        box(t,"gold",s*153,-1114,44,39,802,868,0)


def wheels(h, zs, x, radius, empire=False):
    # The hub sits proud of the tyre so the axle count reads from above.
    for s in SIDES:
        for z in zs:
            for ink,lo,hi,r in [("iron",-152,90,1),("steel",89,106,.71),
                                ("plate",105,120,.57),("stripe",119,135,.33),
                                ("gold",134,146,.17)]:
                a,b=sorted((s*(x+lo),s*(x+hi)))
                y=radius+28
                h.limb(ink,(a-1,y,z,0),(a,y,z,r*radius),(b,y,z,r*radius),(b+1,y,z,0),ribs=12)
            box(h,"plate" if not empire else "steel",s*x,z,111,radius-18,
                radius*2-36,radius*2+69,.2,64)
            box(h,"stripe",s*x,z,74,39,radius*2+65,radius*2+84,0)


def convoy(h,t):
    # Separate the cab from the canvas bed. Only the load rocks on its springs.
    wheels(h,(-649,237,731),519,221)
    box(h,"iron",0,0,433,984,164,386,.07,92)
    box(h,"stripe",0,-531,497,378,340,630,.1,76)
    box(h,"plate",0,-800,305,223,519,698,.13,51)
    box(h,"gold",0,-1017,229,24,350,643,.08,22)
    box(h,"iron",0,-1043,190,12,379,612,0)
    for x in range(-144,145,72):
        box(h,"steel",x,-1056,12,10,391,601,0)
    box(h,"steel",0,-1041,469,55,233,334,.15)
    box(h,"iron",0,-379,448,223,600,869,.1,53)
    box(h,"plate",0,-370,495,264,852,936,.14,56)
    box(h,"stripe",0,-370,198,246,934,948,0)
    for s in SIDES:
        box(h,"light",s*200,-601,163,13,676,789,0)
        box(h,"gold",s*435,-420,32,181,604,886,.08)
        box(h,"light",s*482,-448,32,75,922,967,.19)
        box(h,"gold",s*384,-936,83,42,427,567,.16,32)
        box(h,"light",s*384,-974,58,20,455,546,.15)
        box(h,"plate",s*497,445,65,504,430,547,.09)
    box(t,"steel",0,464,523,525,360,532,.08,50)
    box(t,"stripe",0,464,551,520,515,704,.1,44)
    # Soft ridge, brass tie-downs, roll-up rear flap and signal lamps.
    box(t,"plate",0,468,535,514,665,983,.25,67)
    for z in (54,330,606,882):
        box(t,"gold",0,z,551,21,592,997,.25)
    box(t,"iron",0,989,346,18,583,845,0)
    box(t,"plate",0,1009,321,21,741,866,.19)
    for s in SIDES:
        box(t,"light",s*434,991,54,17,548,632,0)
        box(t,"stripe",s*286,466,54,387,983,994,0)
        box(t,"iron",s*551,464,21,461,545,582,0)


def carrier(h,t):
    # A ramp and recessed door replace the tank's engine deck.
    wheels(h,(-666,-222,222,666),618,204)
    box(h,"iron",0,0,574,941,120,399,.09,130)
    box(h,"stripe",0,0,599,953,347,493,.10,147)
    box(h,"plate",0,0,561,923,476,607,.15,134)
    box(h,"iron",0,-692,384,111,585,634,.16,78)
    for s in SIDES:
        box(h,"light",s*189,-715,147,48,632,644,.06)
        box(h,"gold",s*436,-350,31,392,595,620,0)
        box(h,"steel",s*350,660,64,174,568,656,.13)
        for i in range(3):
            box(h,"iron",s*350,552+102*i,56,25,653,665,0)
        box(h,"light",s*438,-844,70,31,444,513,0)
        box(h,"light",s*384,892,55,19,358,456,0)
    box(h,"iron",0,909,290,67,188,566,.08,48)
    box(h,"steel",0,967,227,26,218,522,.09)
    box(h,"stripe",0,714,219,158,601,624,.07,49)
    for i in range(3):
        box(h,"gold",0,631+i*85,160,19,624,638,0)
    disc(t,"iron",368,555,716)
    disc(t,"gold",363,705,769)
    disc(t,"stripe",339,753,862)
    badge(t,863,False)
    box(t,"plate",0,-360,152,157,689,840,.2,49)
    box(t,"steel",0,-716,57,264,706,814,.08)
    box(t,"iron",0,-941,81,109,680,840,.21)
    box(t,"light",0,-1050,46,10,731,789,0)
    for s in SIDES:
        box(t,"light",s*198,-260,52,53,788,849,.12)


def radial(m,mat,s,e,x,z,w,d,lo,hi,dx,dz):
    # Feet splay out from the shoulder. Keep each mirrored pair lit alike.
    plate(m,mat,[(s*(x+a*w),e*(z+b*d)) for a,b in SIDES_2D],
          lo,hi,.14,(s*dx,e*dz))


SIDES_2D = [(-1,-1),(-1,1),(1,1),(1,-1)]


def coilgun(h,t):
    for s in SIDES:
        for e in SIDES:
            box(h,"iron",s*602,e*583,179,182,24,158,.14,51)
            radial(h,"plate",s,e,602,583,141,158,125,514,-232,-225)
            radial(h,"stripe",s,e,602,583,59,166,155,507,-232,-225)
            box(h,"gold",s*588,e*571,161,164,150,212,.12,32)
        arc(h,"steel",s,-90,90,402,642,391,515,14)
        arc(h,"gold",s,-90,90,491,641,507,562,14)
        for a in (-76,-32,12,56):
            arc(h,"light",s,a,a+21,519,584,560,577,4)
    disc(h,"iron",465,360,545)
    disc(t,"iron",387,481,787)
    disc(t,"gold",381,766,835)
    disc(t,"stripe",349,811,955)
    badge(t,956,False)
    for s in SIDES:
        # Elevated induction ring. Four gaps in the illuminated band make
        # the small tracking movement visible in the overhead view.
        for e in SIDES:
            radial(t,"steel",s,e,209,204,46,46,821,1122,190,215)
        arc(t,"gold",s,-90,90,534,652,1082,1160,18)
        for a in (-85,5):
            arc(t,"light",s,a,a+80,570,616,1158,1171,8)
    box(t,"steel",0,-787,101,483,682,838,.11)
    box(t,"light",0,-860,43,387,836,859,0)
    for z in (-438,-604,-770,-1135,-1256):
        box(t,"plate",0,z,144,47,637,883,.12,24)
        box(t,"gold",0,z,151,18,632,892,.12)
    box(t,"iron",0,-1303,106,15,666,854,0)
    box(t,"light",0,-1320,69,10,704,816,0)


def walker(h,t):
    # Bare floor between the four legs distinguishes the walker from tracks.
    for s in SIDES:
        for e in SIDES:
            box(h,"iron",s*726,e*664,152,172,26,162,.21,55)
            radial(h,"steel",s,e,724,660,113,131,110,395,-121,-110)
            radial(h,"plate",s,e,616,567,152,147,368,625,-302,-300)
            radial(h,"stripe",s,e,621,571,87,152,381,635,-302,-300)
            box(h,"iron",s*596,e*534,146,143,306,427,.13,65)
            box(h,"gold",s*596,e*534,87,76,424,455,.08,48)
            box(h,"light",s*727,e*752,73,31,133,189,.09)
    disc(h,"iron",432,354,552)
    disc(h,"stripe",448,522,600)
    disc(t,"iron",462,512,668)
    for s in SIDES:
        for mat,w,lo,hi in [("stripe",602,588,719),("plate",570,710,814)]:
            plate(t,mat,[(s*x,z) for x,z in [(0,-595),(w,-35),(391,352),(0,491)]],lo,hi,.1)
        box(t,"light",s*276,-270,91,45,700,764,0)
        box(t,"steel",s*246,257,55,73,769,1028,.14)
        box(t,"gold",s*246,257,59,74,949,987,.1)
    disc(t,"steel",308,799,881)
    disc(t,"plate",283,867,911)
    badge(t,913,True)
    gun(t,0,1220)
    box(t,"stripe",0,-1099,121,27,660,865,.05)


def column(h,t):
    # An armoured ram and split standards frame the pair of stub guns.
    box(h,"iron",0,140,660,714,97,402,.1,151)
    for s in SIDES:
        tread(h,s*613,0,226,928)
        box(h,"steel",s*613,0,248,888,238,416,.09,113)
        for z in (-596,0,596):
            box(h,"plate",s*673,z,191,272,367,538,.14,54)
            box(h,"stripe",s*672,z,80,249,535,557,0)
            for i in range(2):
                box(h,"steel",s*662,z+61+72*i,118,19,554,578,0)
        box(h,"gold",s*669,-773,119,23,544,573,0)
        box(h,"light",s*628,-865,126,41,334,401,.09)
        for i in range(4):
            box(h,"steel",s*215,501+i*86,163,24,470,532,.09)
    for mat,tip,w,lo,hi in [("steel",1081,592,331,456),("stripe",1054,564,449,510),
                             ("plate",839,472,506,553)]:
        plate(h,mat,[(0,-tip),(-w,-tip+451),(-w,390),(w,390),(w,-tip+451)],lo,hi,.06)
    plate(h,"gold",[(0,-1014),(-81,-873),(81,-873)],511,534,0)
    box(t,"iron",0,0,462,417,505,772,.18,134)
    box(t,"steel",0,0,437,401,735,880,.14,119)
    box(t,"stripe",0,0,328,322,868,942,.12,89)
    badge(t,943,True)
    for s in SIDES:
        gun(t,s*180,1160)
        box(t,"light",s*343,-245,57,44,796,863,.12)
        box(t,"iron",s*368,363,33,38,588,1170,.1)
        box(t,"gold",s*368,363,51,49,1132,1220,.16,26)
        plate(t,"stripe",[(s*368,312),(s*368,402),(s*550,594),(s*550,498)],
              815,1124,.02,(0,-49))
        box(t,"gold",s*458,430,33,41,934,1047,.1)


def railgun(h,t):
    wheels(h,(-608,0,608),570,265,True)
    box(h,"iron",0,0,483,914,198,478,.09,118)
    box(h,"plate",0,0,467,902,421,580,.1,115)
    for s in SIDES:
        box(h,"light",s*292,-880,91,23,398,471,.09)
        box(h,"stripe",s*298,0,59,841,574,595,.05)
        for i in range(3):
            box(h,"gold",s*274,596+85*i,127,23,589,613,0)
    box(t,"iron",0,26,409,420,551,802,.13,102)
    box(t,"plate",0,64,382,363,781,923,.11,108)
    box(t,"stripe",0,37,293,305,917,951,.08,58)
    badge(t,952,True)
    for s in SIDES:
        x=s*151
        # The projectile travels down the open channel between the rails.
        box(t,"steel",x,-773,87,602,649,871,.08,34)
        box(t,"iron",x,-798,63,423,867,895,0)
        for i in range(6):
            box(t,"light",x,-451-131*i,33,41,894,910,.09)
        box(t,"stripe",x,-1283,101,92,644,883,.08,25)
        box(t,"gold",x,-1374,88,15,666,854,.1)
        box(t,"light",s*76,-1336,24,49,706,814,0)
        box(t,"iron",s*296,361,51,78,728,1128,.17,32)
        box(t,"gold",s*296,361,52,76,1030,1061,.1)
        box(t,"steel",s*296,361,18,18,1116,1327,.16)


def main():
    lines=["# Generated by scripts/bake-armour.py. Local forward is -Z."]
    names=[]
    for card,build in [(11,battalion),(16,citadel),(33,division),(37,breaker),
                       (0,convoy),(10,carrier),(12,coilgun),
                       (30,walker),(32,column),(31,railgun)]:
        hull,turret=Sculpt(),Sculpt()
        build(hull,turret)
        for body,model,mount in [("h",hull,0),("t",turret,520)]:
            assert set(model.parts)==set(PAINT)
            print(card,body,sum(map(len,model.parts.values())),"triangles")
            for ink in PAINT:
                name=f"arm{card}{body}_{ink}"
                names.append(name)
                faces=model.parts[ink]
                chunks=[]
                for i in range(0,len(faces),12):
                    chunks.append(' '.join(str(v) for face in faces[i:i+12]
                                           for x,y,z in face for v in (x,y-mount,z)))
                lines.append(name+' = '+'\n  + '.join('"'+s+' "' for s in chunks)+'.')
    lines.append('meshes = ['+',\n  '.join(f'("{n}",{n})' for n in names)+'].')
    OUTPUT.write_text('\n'.join(lines)+'\n')


if __name__=="__main__":
    main()
