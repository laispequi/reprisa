import trimesh, numpy as np, sys
def perfil(m,axis,val):
    o=np.zeros(3); n=np.zeros(3); n[axis]=1; o[axis]=val
    s=m.section(plane_origin=o,plane_normal=n)
    if s is None: return None
    p,_=s.to_2D(); return round(p.area,1)
for nome,arq in [('CAIXA','vinsash/FloppyBox-Box.stl'),('TAMPA','vinsash/FloppyBox-Cover.stl')]:
    m=trimesh.load(arq); print('====',nome, m.bounds.round(1).tolist())
    for axis,rng,step in [(0,(-99,99),3),(1,(m.bounds[0][1]+1,m.bounds[1][1]-1),5)]:
        vals=[(round(v,1),perfil(m,axis,v)) for v in np.arange(rng[0],rng[1],step)]
        print('eixo','XYZ'[axis],':',' '.join(f'{v}:{a}' for v,a in vals))
