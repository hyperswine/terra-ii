"""Bake named Classic unit meshes into three indexed orthographic LODs.

Use a fixed three-quarter camera. Cluster vertices in three dimensions,
discard degenerate and occluded faces, then select the cluster size with
the closest projected silhouette within each triangle budget. No graphics
library, generated artwork or run-time coordinate strings are required.
"""
from collections import defaultdict
from pathlib import Path
import argparse
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
NAMES = """truck rep_depot rep_eng rep_registry infantry rep_civdef rep_medic rep_lightinf
rep_guard rep_recon rep_mechinf_hull tank_hull rep_coilgun_base rep_airwing rep_jake fuel_barrel
- - - - emp_fwddepot emp_warind emp_salvage emp_explpost emp_levy emp_ironclad emp_vetsquad
emp_grenadr emp_storm emp_commisar emp_asltgun_hull emp_railgun_base emp_ironcol_hull
emp_hvyarmor_hull emp_maximlan emp_executrs emp_gunship""".split()
BUDGETS = (12, 24, 48)


def source():
    raw = {}
    for name in ['units/republic', 'units/empire', 'units/gunship',
                 'truck/truck', 'tank/tank', 'infantry/infantry', 'fuel/fuel']:
        text = (ROOT / 'models' / (name+'.fpr')).read_text()
        text = re.sub(r'"\s*\+\s*"', "", text)
        for key, data in re.findall(r'^(\w+) = "([0-9 \-]+)"', text, re.M):
            ns = list(map(int, data.split()))
            assert ns and len(ns) % 9 == 0, key
            raw[key] = list(zip(*[iter(ns)]*3))
    return raw


def project(points,reference=None):
    # Camera right, down, towards eye. Keep a single uniform scale.
    p = [(8*x-6*z, 3*x-9*y+4*z, 6*x+5*y+8*z) for x,y,z in points]
    bounds = [(min(col),max(col)) for col in zip(*p[:reference])]
    diameter = max(hi-lo for lo,hi in bounds)
    return [tuple(round(31.5 + 62*(v-(lo+hi)/2)/diameter)
                  for v,(lo,hi) in zip(pt,bounds)) for pt in p]


def orient(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])


def triangles(p, step):
    groups = defaultdict(set)
    for v in p:
        groups[tuple(x//step for x in v)].add(v)
    centers = {}
    for bucket in groups.values():
        center = tuple(round(sum(col)/len(bucket)) for col in zip(*sorted(bucket)))
        centers.update(dict.fromkeys(bucket,center))
    out = set()
    for a,b,c in zip(*[iter(p)]*3):
        a,b,c = centers[a],centers[b],centers[c]
        if orient(a,b,c) < 0: b,c = c,b
        if orient(a,b,c): out.add(min((a,b,c),(b,c,a),(c,a,b)))
    return sorted(out)


def visible(faces):
    pixels = {}
    for i,(a,b,c) in enumerate(faces):
        x,y,z = zip(a,b,c)
        depth = sum(z)
        for j in range(min(y),max(y)+1):
            for k in range(min(x),max(x)+1):
                q = k,j
                if q in pixels and pixels[q][0] >= depth: continue
                if orient(a,b,q)>=0 and orient(b,c,q)>=0 and orient(c,a,q)>=0:
                    pixels[q] = depth,i
    return set(pixels), [faces[i] for i in sorted({i for _,i in pixels.values()})]


def encode(faces):
    faces = sorted(faces,key=lambda f: sum(v[2] for v in f))
    vertices = sorted({v for face in faces for v in face})
    assert 0 < len(vertices) <= 127 and 0 < len(faces) <= 48
    return bytes([len(vertices),len(faces)]+[v for p in vertices for v in p]+
                 [vertices.index(p) for face in faces for p in face])


def collapsed(points):
    """Blender background mode only. Keep the original projection bounds."""
    import bpy
    import bmesh
    vertices = {}
    indices = [vertices.setdefault(v,len(vertices)) for v in points]
    faces = [indices[i:i+3] for i in range(0,len(indices),3)]
    mesh = bpy.data.meshes.new('Classic')
    mesh.from_pydata(list(vertices),[],faces)
    mesh.validate()
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new('Classic',mesh)
    bpy.context.scene.collection.objects.link(obj)
    try:
        mod = obj.modifiers.new('Classic LOD','DECIMATE')
        mod.decimate_type = 'COLLAPSE'
        mod.use_collapse_triangulate = True
        graph = bpy.context.evaluated_depsgraph_get()
        for budget in (12,16,20,24,28,32,38,44,48,54,60,68,76,88,96,112,128,144):
            mod.ratio = min(budget/len(mesh.polygons),1)
            graph.update()
            result = obj.evaluated_get(graph).data
            reduced = [tuple(v.co) for v in result.vertices]
            # Project in the original coordinate frame. Never refit a LOD
            # to its own bounds or silhouettes can jump on a level change.
            screen = project(points+reduced,len(points))[len(points):]
            packed = [tuple(max(0,min(63,k)) for k in screen[i])
                      for tri in result.loop_triangles for i in tri.vertices]
            yield triangles(packed,1)
            if budget>=len(mesh.polygons):
                break
    finally:
        bpy.data.objects.remove(obj,do_unlink=True)
        bpy.data.meshes.remove(mesh)


def bake(pts,blender=False):
    p = project(pts)
    full,_ = visible(triangles(p,1))
    variants = []
    for size in range(5,36):
        pts2 = triangles(p,size)
        if len(pts2)>230: continue
        sample,fs = visible(pts2)
        if not fs: continue
        iou = len(full & sample) / len(full | sample)
        variants.append((iou,len(fs),fs,"cluster"))
    if blender:
        for candidate in collapsed(pts):
            sample,fs = visible(candidate)
            if not fs or len(fs)>48 or len({v for f in fs for v in f})>127:
                continue
            variants.append((len(full & sample)/len(full | sample),len(fs),fs,"blender"))
    out = []
    for limit in BUDGETS:
        score,n,fs,method = max(v for v in variants if v[1]<=limit)
        out.append((round(score,4),n,encode(fs),method))
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('--blender',action='store_true',help='also test Collapse Decimate in Blender')
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else None)
    path = args.output
    path.mkdir(exist_ok=True,parents=True)
    raw = source()
    stats = {}
    for id,name in enumerate(NAMES):
        if name == '-': continue
        levels = bake(raw[name],args.blender)
        stats[name] = dict(id=id,source=len(raw[name])//3,
                           lod=[dict(iou=q,triangles=n,bytes=len(b),method=m) for q,n,b,m in levels])
        (path/name).write_bytes(b''.join(row[2] for row in levels))
        print(name, [q for q,_,_,_ in levels], flush=True)
    # Groups of four are fetched through Files. Empty slots have size 0.
    for start in range(0,len(NAMES),4):
        out = bytearray()
        for name in (NAMES+['-']*3)[start:start+4]:
            data = b'' if name == '-' else (path/name).read_bytes()
            out.extend(divmod(len(data),128))
            out.extend(data)
        assert len(out) <= 4096
        (path/f'units{start//4}').write_bytes(out)
    (path/'stats.json').write_text(json.dumps(stats,indent=2)+'\n')


if __name__=='__main__':
    main()
