import sys, zipfile, re, numpy as np, trimesh
from lxml import etree
NS={'m':'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'}
def meshes_3mf(path):
    z=zipfile.ZipFile(path); out=[]
    main=etree.fromstring(z.read('3D/3dmodel.model'))
    names={}
    for o in main.iter('{%s}object'%NS['m']):
        nm=o.get('name')
        for c in o.iter('{%s}component'%NS['m']):
            names[(c.get('{http://schemas.microsoft.com/3dmanufacturing/production/2015/06}path'),c.get('objectid'))]=nm
    for f in z.namelist():
        if f.startswith('3D/Objects/') and f.endswith('.model'):
            r=etree.fromstring(z.read(f))
            for o in r.iter('{%s}object'%NS['m']):
                v=o.find('.//m:vertices',NS)
                if v is None: continue
                pts=np.array([[float(x.get('x')),float(x.get('y')),float(x.get('z'))] for x in v])
                out.append((f+'#'+o.get('id')+' '+str(names.get(('/'+f,o.get('id')),'')),pts))
    # also print metadata names
    meta=[ (o.get('id'),o.get('name')) for o in main.iter('{%s}object'%NS['m'])]
    return out,meta
for p in sys.argv[1:]:
    print('=====',p)
    if p.endswith('.3mf'):
        ms,meta=meshes_3mf(p); print('objetos:',meta)
        for n,pts in ms:
            e=pts.max(0)-pts.min(0); print(f'  {n}: {e[0]:.2f} x {e[1]:.2f} x {e[2]:.2f} mm  ({len(pts)} vert)')
    else:
        m=trimesh.load(p); e=m.extents; print(f'  {e[0]:.2f} x {e[1]:.2f} x {e[2]:.2f} mm  watertight={m.is_watertight}')
