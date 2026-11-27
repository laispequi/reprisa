"""Kit Reprisa v2 - pecas separadas para imprimir sem AMS e colar:
- Disquete: corpo + lamina (shutter) separada
- Caixa: lisa, com rebaixos para o sol (4 listras) e para a placa REPRISA
- Sol: 4 listras separadas (cada uma numa cor)
- Placa REPRISA: base + letras em relevo (2 cores com pausa)"""
import pickle
import numpy as np, trimesh, manifold3d as mf
from shapely.geometry import Polygon, box as sbox
from shapely.ops import unary_union
from shapely import affinity
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties

FOLGA = 0.15          # folga de encaixe por lado (mm)
REB = 1.0             # profundidade dos rebaixos na caixa (mm)
SALTO = 1.2           # quanto as pecas coladas ficam para fora (relevo)


def to_mf(m):
    return mf.Manifold(mf.Mesh(np.asarray(m.vertices, np.float32), np.asarray(m.faces, np.uint32)))


def from_mf(x):
    k = x.to_mesh()
    return trimesh.Trimesh(np.asarray(k.vert_properties)[:, :3], np.asarray(k.tri_verts))


def extrudar(g, h, z0=0.0):
    polys = [g] if g.geom_type == 'Polygon' else [p for p in g.geoms if p.geom_type == 'Polygon']
    ms = []
    for p in polys:
        if p.area < 0.05:
            continue
        m = trimesh.creation.extrude_polygon(p, h)
        m.apply_translation([0, 0, z0])
        ms.append(m)
    return trimesh.util.concatenate(ms)


def secao(m, z):
    """Corte horizontal com regra par-impar (preserva os furos)."""
    s = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    g = None
    for e in s.discrete:
        p = Polygon(e[:, :2]).buffer(0)
        if not p.is_empty:
            g = p if g is None else g.symmetric_difference(p)
    return g.buffer(0)


def texto(s, fonte, altura):
    tp = TextPath((0, 0), s, size=altura * 1.35, prop=FontProperties(fname=f'fontes/{fonte}'))
    g = None
    for ring in tp.to_polygons(closed_only=True):
        if len(ring) < 3:
            continue
        p = Polygon(ring).buffer(0)
        if not p.is_empty:
            g = p if g is None else g.symmetric_difference(p)
    return g.buffer(0)


def salvar(m, nome):
    m = m.copy()
    m.apply_translation([0, 0, -m.bounds[0][2]])
    m.export(f'saida2/{nome}.stl')
    print(f'{nome}: {m.extents.round(2)} mm  fechada={m.is_watertight}  volume={m.volume / 1000:.2f} cm3')
    return m


