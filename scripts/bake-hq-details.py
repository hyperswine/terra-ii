"""Bake district details by material. Local -Z faces the battlefield.
Keep the moving mechanisms in headquarters.fpr and the old districts intact.
"""
from math import pi, sin, cos
from pathlib import Path
from runpy import run_path

tools = run_path(str(Path(__file__).with_name("bake-armour.py")))
Sculpt, box, disc = (tools[k] for k in ("Sculpt", "box", "disc"))
OUT = Path(__file__).resolve().parents[1] / "models/hq/details.fpr"
SIDES = (-1, 1)


def senate(m):
    # Brass ribs follow the ellipsoid of the glass rotunda.
    # The near camera looks at the rear gallery and its three banks of glass.
    for x in (-1400,0,1400):
        z=790 if x==0 else 805
        for i in range(-2,3):
            box(m,"light",x+i*161,z,59,29,409,621)
        for y in (365,682):
            box(m,"trim",x,z,432,46,y,y+31)
    for x in (-648,648):
        box(m,"trim",x,794,55,38,150,1024)
    for i in range(12):
        a=i*pi/6
        m.limb("trim", *[(637*cos(a)*cos(b),1130+372*sin(b),175+482*sin(a)*cos(b),24)
                         for b in (0,.35,.70,1.04,1.39)], ribs=4)
    disc(m,"trim",166,1480,1545,z=175)
    disc(m,"light",96,1541,1595,z=175)
    box(m,"stripe",0,-634,934,37,1030,1092)
    box(m,"trim",0,-675,892,19,1093,1126)
    for s in SIDES:
        x=s*1400
        box(m,"stripe",x,365,461,412,825,919,.09,65)
        box(m,"metal",x,365,362,315,912,961,.12,43)
        for i in range(3):
            box(m,"stripe",x,160+i*202,328,81,960,984)
            box(m,"light",x,160+i*202,276,13,984,993,0)
        box(m,"trim",x,-114,488,23,665,717)
        box(m,"stripe",x,-114,471,22,220,339)
        for z in (47,365,683):
            box(m,"light",s*1874,z,14,118,390,578)
        for px in (510,1930):
            box(m,"trim",s*px,-960,73,73,442,514)
    for i in range(3):
        box(m,"stripe",0,-1026+i*130,442,63,126,164+40*i)
        box(m,"trim",0,-1088+i*130,439,10,147+40*i,167+40*i)


def command(m):
    # A stepped observation tower overlooks the motor pool. Crimson bands
    # on the sloping barracks roofs remain readable from behind the wire.
    for x in (-1330,-300):
        for s in SIDES:
            for z in (-93,783):
                m.limb("stripe",(x,814,z,59),(x+s*430,679,z,53),ribs=5)
        box(m,"trim",x,370,27,609,834,853)
        for i in (-1,0,1):
            box(m,"light",x+i*233,950,78,22,360,475)
        box(m,"stripe",x,967,412,29,507,591)
        box(m,"stripe",x,-240,371,26,554,642)
        box(m,"light",x,-270,181,15,565,590)
    x,z=460,650
    box(m,"metal",x,z,263,288,58,1123,.1,65)
    box(m,"stripe",x,z,293,318,708,884,.07,60)
    box(m,"trim",x,z,371,365,1100,1156,.04,75)
    box(m,"light",x,z,320,321,1156,1352,.03,76)
    for s in SIDES:
        for t in SIDES:
            box(m,"metal",x+s*261,z+t*261,52,52,1140,1360)
    box(m,"metal",x,z,411,393,1350,1487,.18,98)
    box(m,"stripe",x,z,301,294,1485,1535,.12,75)
    for s in SIDES:
        m.limb("trim",(x+s*170,1530,z,25),(x+s*170,1890+s*89,z,12))
    for x in (-1920,1910):
        box(m,"metal",x,-888,103,124,97,538)
        box(m,"light",x,-888,90,103,540,616)


def foundry(m):
    # Ceramic chimney collars surround open amber exhaust cores.
    for s in SIDES:
        x=s*1450
        box(m,"metal",x,80,467,797,764,856,.07,82)
        for z in (-40,390):
            for mat,y,r in (("stripe",849,213),("metal",1100,191),("light",1195,163)):
                m.limb(mat,(x,y,z,r),(x,y+90,z,r),(x,y+94,z,1),ribs=10)
            m.limb("trim",(x,1291,z,117),(x,1304,z,114),(x,1306,z,1),ribs=10)
        for z in (-575,-437,-299):
            box(m,"stripe",x,z,335,50,855,902)
            box(m,"light",x,z,269,13,903,914)
        box(m,"stripe",x,-708,401,42,606,697)
        box(m,"trim",x,-755,349,16,624,661)
        for z in (-460,0,460):
            box(m,"metal",s*1869,z,47,111,141,795)
            box(m,"light",s*1918,z,10,38,302,696)
    for x in (-1450,1450):
        for off in (-213,0,213):
            box(m,"stripe",x+off,849,77,32,269,664)
            box(m,"trim",x+off,885,54,16,538,579)
    box(m,"metal",0,841,817,52,252,711,.1,43)
    for x in range(-660,661,220):
        box(m,"light",x,900,69,14,414,635)
    box(m,"stripe",0,570,1049,107,1295,1398,.05)
    for x in range(-840,841,210):
        box(m,"trim",x,454,72,13,1319,1370)


def reef(m):
    # Curved shell ribs shelter the living mantle without covering its face.
    for s in SIDES:
        for i in range(4):
            x=885+i*111
            z=-434+i*359
            h=(970,1320,1480,1170)[i]
            m.limb("stripe",(s*x,155,z,202),(s*(x+113),h*.47,z+45,146),
                   (s*(x+36),h*.72,z+90,101),ribs=8)
            m.limb("trim",(s*(x+72),h*.61,z+70,137),(s*(x-26),h*.83,z+81,85),
                   (s*(x-277),h,z+51,3),ribs=8)
            m.pod("light",s*(x+84),h*.48,z-99,54,108,46)
        for i in range(3):
            x=s*(1310+i*232)
            z=-433+i*234
            m.pod("metal",x,209,z,185,177,217)
            m.pod("light",x,317,z,100,95,138)
        m.limb("trim",(-135+s*362,210,-788,102),(-135+s*461,287,-957,64),
               (-135+s*341,485,-1033,5))
        for j in range(3):
            m.limb("stripe",(s*611,234,171,108),(s*(906+j*175),224,638,78),
                   (s*(1287+j*183),107,716-j*223,14))


def main():
    lines=["# Generated by scripts/bake-hq-details.py. Dimensions in millitiles."]
    names=[]
    for fac,build in [(0,senate),(1,command),(2,foundry),(4,reef)]:
        m=Sculpt()
        build(m)
        assert set(m.parts)=={"trim","stripe","light","metal"}
        for mat,faces in m.parts.items():
            name=f"district{fac}_{mat}"
            names.append(name)
            chunks=[" ".join(str(round(v)) for tri in faces[i:i+12] for p in tri for v in p)
                    for i in range(0,len(faces),12)]
            lines.append(name+' = '+'\n  + '.join('"'+s+' "' for s in chunks)+'.')
    lines.append('meshes = ['+',\n  '.join(f'("{n}",{n})' for n in names)+'].')
    OUT.write_text('\n'.join(lines)+'\n')


if __name__=="__main__":
    main()
