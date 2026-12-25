"""Network support machines. Each moving part pivots on its own vertical bearing."""
from math import cos, sin, pi
from pathlib import Path
from runpy import run_path

tools = run_path(str(Path(__file__).with_name("bake-armour.py")))
Sculpt, box, disc = (tools[name] for name in ("Sculpt", "box", "disc"))
OUT = Path(__file__).resolve().parents[1]/"models/units/networklogistics.fpr"
SIDES = (-1, 1)


def hoop(m, paint, radius, height, thickness, start=0, end=2*pi):
    m.limb(paint, *[(radius*cos(a), height, radius*sin(a), thickness)
                    for a in (start+(end-start)*i/20 for i in range(21))], ribs=5)


def relay(base, head):
    disc(base,"iron",743,12,236)
    disc(base,"white",672,213,403,.28)
    disc(base,"cyan",373,395,441)
    disc(base,"steel",324,425,552)
    for s in SIDES:
        box(base,"steel",s*602,-351,232,236,4,313,.18,60)
        box(base,"white",s*602,-351,207,217,256,368)
        box(base,"amber",s*602,-351,39,227,267,379)
    box(base,"iron",0,-583,254,117,0,234)
    box(base,"cyan",0,-704,181,12,154,186)
    # Tilt the concave reflector skyward. Its receiver follows the same axis.
    def rim(r,d):
        return [(r*cos(a),447+r*sin(a)*.8+d*.6,-123+r*sin(a)*.6-d*.8)
                for a in (-i*pi/12 for i in range(24))]
    head.rings("steel",[rim(0,-95),rim(300,-30),rim(603,162)])
    head.rings("white",[rim(603,162),rim(603,226),rim(423,118),rim(230,35),rim(0,0)])
    head.rings("cyan",[rim(606,174),rim(606,201)])
    # Raised ribs divide the bowl into panels without hiding the receiver.
    for i in range(0,24,3):
        head.limb("steel",(*rim(105,20)[i],10),(*rim(423,128)[i],12),(*rim(600,236)[i],16),ribs=4)
    for i in range(3):
        head.limb("iron",(*rim(534,188)[i*8+2],21),(0,796,-589,16))
    head.limb("steel",(0,-32,0,181),(0,416,0,104))
    head.pod("amber",0,796,-589,82,82,84)


def convoy(base, head):
    box(base,"iron",0,0,479,884,155,402,.12,97)
    box(base,"steel",0,20,555,833,326,502,.1,75)
    box(base,"white",0,-575,503,339,438,859,.19,110)
    box(base,"iron",0,-761,480,175,567,787,.2,80)
    for x in (-259,259):
        box(base,"steel",x,-546,82,156,850,888)
        for z in (-633,-545,-457):
            box(base,"iron",x,z,61,18,885,899,0)
    box(base,"cyan",0,-924,368,26,642,727)
    for s in SIDES:
        for z in (-588,177,622):
            base.limb("iron",(s*350,236,z,226),(s*628,236,z,226),(s*645,236,z,1),ribs=10)
            base.limb("amber",(s*647,236,z,112),(s*659,236,z,108),(s*661,236,z,1),ribs=8)
        box(base,"amber",s*339,-897,76,43,431,510)
        box(base,"steel",s*445,414,78,401,486,631)
    disc(base,"amber",216,488,560)
    head.limb("iron",(0,0,0,133),(0,673,28,102),(436,799,235,76),(657,686,335,65))
    head.limb("white",(0,71,0,147),(0,536,28,119))
    head.limb("white",(76,682,61,110),(410,800,214,93))
    head.limb("amber",(16,224,17,151),(16,291,17,151))
    head.pod("cyan",0,661,33,132,128,123)
    head.limb("steel",(657,726,335,76),(657,559,335,161))
    head.limb("amber",(657,563,335,146),(657,513,335,145),(657,510,335,1),ribs=12)


def handler(base, head):
    for s in SIDES:
        x=s*222
        base.pod("amber",x,373,-172,59,58,42)
        box(base,"iron",x,0,148,236,5,145)
        base.limb("steel",(x,91,0,124),(x,373,-90,87),(s*133,661,0,97))
        base.limb("white",(x,154,0,134),(x,352,-82,102))
        box(base,"steel",s*641,227,174,268,0,414,.16,40)
        box(base,"cyan",s*641,227,32,263,409,428)
        head.limb("iron",(s*277,438,0,110),(s*430,75,-104,81),(s*259,47,-498,63))
        head.limb("white",(s*295,392,-18,132),(s*402,148,-81,102))
        head.pod("amber",s*271,48,-498,75,93,92)
    box(base,"iron",0,0,238,163,541,731,.13,48)
    box(head,"steel",0,0,201,144,-49,469,.19,63)
    box(head,"white",0,-72,272,142,178,482,.14,65)
    box(head,"cyan",0,-219,122,15,355,395)
    box(head,"iron",0,0,86,88,448,638)
    box(head,"white",0,-70,169,272,579,831,.13,52)
    box(head,"iron",0,-331,139,34,593,801)
    box(head,"steel",0,-59,97,146,827,842)
    box(head,"cyan",0,-59,27,115,842,854)
    head.pod("amber",0,686,-361,74,75,38)
    box(head,"iron",0,-501,215,143,-90,178,.12,36)
    for s in SIDES:
        box(head,"amber",s*117,-501,29,151,-81,186)


def service(base, head):
    disc(base,"iron",616,9,178)
    disc(base,"steel",468,166,291)
    disc(base,"amber",305,273,332)
    box(base,"steel",0,0,204,204,295,1260,.07,56)
    for s in SIDES:
        box(base,"white",s*176,0,139,263,607,1147,.12,49)
        box(base,"cyan",0,s*216,27,56,358,1173)
        base.limb("iron",(s*748,0,0,173),(s*727,492,0,84),(s*509,589,0,68),(s*331,446,0,32))
        base.limb("white",(s*748,151,0,112),(s*727,420,0,100))
        base.pod("cyan",s*723,502,0,87,87,87)
        base.pod("amber",s*332,446,0,64,64,64)
    # Through-hole exposes the glowing service core even in the overhead view.
    hoop(head,"iron",537,0,108)
    hoop(head,"amber",451,-37,48)
    for i in range(4):
        a=i*pi/2
        hoop(head,"white",552,58,81,a,a+1.19)
        hoop(head,"cyan",546,74,53,a+1.25,a+1.49)
    disc(head,"steel",215,-79,-41)
    disc(head,"amber",183,-84,-28)


def main():
    lines=["# Generated by scripts/bake-network-logistics.py."]
    names=[]
    for card,bake in enumerate((relay,convoy,handler,service),40):
        base,head=Sculpt(),Sculpt()
        bake(base,head)
        for part,mesh in (("base",base),("head",head)):
            assert set(mesh.parts)=={"white","iron","steel","cyan","amber"}
            for paint,faces in mesh.parts.items():
                name=f"depot{card}_{part}_{paint}"
                names.append(name)
                chunks=[" ".join(str(round(v)) for tri in faces[i:i+12] for p in tri for v in p)
                        for i in range(0,len(faces),12)]
                lines.append(name+' = '+'\n  + '.join('"'+s+' "' for s in chunks)+'.')
    lines.append('meshes = ['+',\n  '.join(f'("{n}",{n})' for n in names)+'].')
    OUT.write_text('\n'.join(lines)+'\n')


if __name__=="__main__":
    main()
