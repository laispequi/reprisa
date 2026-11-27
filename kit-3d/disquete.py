"""Porta-copos disquete (NOT a lizard, dominio publico) ajustado ao tamanho
dos disquetes de referencia: 90 x 94 x 3,2 mm."""
import zipfile, numpy as np, trimesh
from lxml import etree
M='{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}'
P='{http://schemas.microsoft.com/3dmanufacturing/production/2015/06}'
z=zipfile.ZipFile('notalizard/porta-copos.3mf')
def objeto(path, oid):
    r=etree.fromstring(z.read(path.lstrip('/')))
    for o in r.iter(M+'object'):
        if o.get('id')==oid:
            v=np.array([[float(x.get(k)) for k in 'xyz'] for x in o.find(f'.//{M}vertices')])
            f=np.array([[int(t.get(k)) for k in ('v1','v2','v3')] for t in o.find(f'.//{M}triangles')])
            return trimesh.Trimesh(v,f,process=True)
def mat(s):
    a=[float(x) for x in s.split()]; T=np.eye(4)
    T[:3,0]=a[0:3]; T[:3,1]=a[3:6]; T[:3,2]=a[6:9]; T[:3,3]=a[9:12]; return T
main=etree.fromstring(z.read('3D/3dmodel.model'))
objs={}
for o in main.find(M+'resources'):
    parts=[]
    for c in o.iter(M+'component'):
        m=objeto(c.get(P+'path'),c.get('objectid')); m.apply_transform(mat(c.get('transform'))); parts.append(m)
    objs[o.get('id')]=parts
build={i.get('objectid'):mat(i.get('transform')) for i in main.iter(M+'item')}

corpo=trimesh.util.concatenate(objs['3'])
etiqueta=trimesh.util.concatenate(objs['5']); etiqueta.apply_transform(np.diag([*np.diag(build['5'])[:3],1]))  # escala usada pelo criador

e=corpo.extents; print(f'original corpo {e.round(2)}  etiqueta {etiqueta.extents.round(2)}')
s=np.array([90/e[0], 94/e[1], 3.2/e[2]])
corpo.apply_scale(s)
etiqueta.apply_scale([s[0], s[1], 1.0])   # espessura da etiqueta mantida
for nome,m in [('corpo',corpo),('etiqueta',etiqueta)]:
    m.apply_translation(-m.bounds[0])
    print(f'{nome}: {m.extents.round(2)} mm | fechado={m.is_watertight}')
    m.export(f'saida/Reprisa-Disquete-{nome}.stl')
print('escala aplicada (x,y,z):', s.round(4))
