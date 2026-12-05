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

    def bug(self, x, y, z, size, width=1, heavy=False):
        def p(mat, a,b,c,w,h,d):
            self.pod(mat,x+a*size,y+b*size,z+c*size,w*size,h*size,d*size)
        p("shell",0,355,80,350*width,255,510)
        p("bone",0,330,-380,235*width,158,195)
        for s in [-1,1]:
            leg = "left" if s<0 else "right"
            p("light",s*145,380,-510,55,60,50)
            for n in [-1,0,1]:
                def joint(a,b,c,r):
                    return (x+s*a*width*size,y+b*size,z+c*size,r*size)
                self.limb(leg,joint(230,310,210*n,100 if heavy else 67),
                          joint(485,380,280*n,86 if heavy else 46),
                          joint(612,30,360*n+55,40),joint(680,12,360*n-35,0))
            self.limb("bone",joint(140,310,-460,74),joint(200,230,-600,43),joint(100,225,-705,0))
        for n in range(3):
            p("shell",0,475-15*n,30+160*n,290*width-34*n,155,175)

    def sail(self, mat, root, tip, back, ridge):
        self.parts[mat].extend([[root,tip,ridge],[tip,back,ridge],[back,root,ridge],
                                [root,back,tip]])


def sculpt(card):
    m=Sculpt()
    if card==80:  # Egg nursery around an open luminous pool
        m.pod("light",0,150,0,650,140,580)
        for n in range(10):
            a=n*2*pi/10
            m.pod("shell",620*cos(a),215,540*sin(a),198,190,175)
        for x,z in [(-240,90),(0,-120),(250,40)]:
            m.pod("bone",x,320,z,135,195,130)
    elif card==81:  # A warm translucent storage bladder in a rib cage
        m.pod("light",0,570,0,555,545,560)
        for n in range(8):
            a=n*pi/4
            m.limb("shell", (780*cos(a),20,780*sin(a),100),(525*cos(a),650,525*sin(a),135),
                   (300*cos(a),1010,300*sin(a),78),(100*cos(a),1090,100*sin(a),0))
        m.pod("bone",0,1080,0,164,92,162)
    elif card in (82,83,88,91):
        # Shelter vanes, weaving claws, signal petals and mortar bells.
        for n in range({82:5,83:4,88:3,91:4}[card]):
            a=n*2*pi/{82:5,83:4,88:3,91:4}[card]
            x,z=cos(a),sin(a)
            h={82:1300,83:800,88:1050,91:945}[card]-n*45
            m.limb("shell",(550*x,20,550*z,150),(390*x,300,390*z,175),
                   (340*x,h*.65,340*z,100),(470*x,h,470*z-95,90))
            if card==82:
                m.sail("bone",(260*x,260,260*z),(790*x,h,790*z),(240*x,h*.7,240*z),(530*x-95*z,h*.77,530*z+95*x))
            elif card==83:
                m.limb("bone",(470*x,h,470*z-95,110),(290*x,h+120,290*z-45,76),(65*x,h-115,65*z,0))
            elif card==88:
                m.pod("light",470*x,h+55,470*z-95,165,190,150)
                m.limb("bone",(470*x,h,470*z-95,72),(670*x,h+170,670*z,56),(700*x,h+350,700*z,0))
            else:
                m.limb("bone",(340*x,h*.65,340*z,77),(470*x,h,470*z-95,156),(500*x,h+95,500*z-146,182))
                m.pod("light",500*x,h+90,500*z-146,112,30,112)
        m.pod("light",0,320,0,250,280,240)
    elif card in (84,85,89):
        for x,z,k in [(0,-280,.72),(-410,295,.55),(400,305,.57)]:
            m.bug(x,0,z,k,1.26 if card==85 else .80,card==85)
            if card==89:
                for s in [-1,1]:
                    m.limb("bone",(x+s*135,220,z-145,60),(x+s*270,480,z-285,55),(x+s*165,300,z-525,0))
    elif card==87:
        for x,z,h in [(-370,200,540),(320,160,660),(0,-250,880)]:
            for j in range(4):
                m.pod("bone" if j==2 else "shell",x,h*(j+1)/5,z-j*48,215-j*9,160,185)
            for n in range(6):
                a=n*pi/3
                m.limb("bone",(x+140*cos(a),h*.8,z-145+140*sin(a),62),
                       (x+205*cos(a),h,z-170+205*sin(a),38),(x+115*cos(a+.5),h+100,z-165+115*sin(a+.5),0))
            m.pod("light",x,h*.84,z-150,92,65,100)
    elif card in (92,95):
        apex=card==95
        m.bug(0,0,0,.76 if apex else .62,.72)
        m.limb("shell",(0,285,60,150),(0,275,530,110),(0,370,930 if apex else 670,0))
        for s,mat in [(-1,"left"),(1,"right")]:
            for n in range(2 if apex else 1):
                root=(s*100,375,85+n*155)
                tip=(s*(1090-n*145),520,-475+n*800)
                back=(s*740,405,100+n*480)
                m.sail(mat,root,tip,back,(s*520,510,15+n*255))
    else:
        m.bug(0,0,0,{86:.86,90:1.12,93:1,94:1.25}[card],
              {86:.73,90:1.14,93:1,94:1.17}[card],card in (90,94))
        if card==86:
            m.limb("shell",(0,390,-180,130),(0,690,-365,105),(0,850,-460,112))
            m.pod("bone",0,850,-530,155,110,190)
            for s in [-1,1]: m.pod("light",s*125,800,-470,115,115,130)
        if card==90:
            for s,mat in [(-1,"left"),(1,"right")]:
                m.pod(mat,s*510,275,-520,245,265,300)
            m.limb("bone",(0,465,-465,145),(0,630,-710,98),(0,760,-855,0))
        if card==93:
            for n in range(7):
                a=(n-3)*.37
                m.limb("bone",(75*sin(a),420,-230,62),(420*sin(a),880*cos(a)+200,-160,88),
                       (620*sin(a),1250*cos(a)+260,-90,0))
            for s in [-1,1]:
                for k in range(3): m.pod("light",s*310,465,30+k*135,138,165,125)
        if card==94:
            for n in range(3):
                m.pod("bone",0,585-n*28,30+n*183,545-n*75,190,160)
            for s in [-1,1]:
                m.limb("bone",(s*220,385,-545,105),(s*310,240,-770,72),(s*185,380,-940,0))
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
