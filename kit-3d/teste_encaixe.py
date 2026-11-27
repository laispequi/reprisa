"""Testes virtuais de encaixe antes de gastar filamento."""
import glob, numpy as np, trimesh, manifold3d as mf
from shapely.geometry import Polygon
from shapely.ops import unary_union


def to_mf(m):
    return mf.Manifold(mf.Mesh(np.asarray(m.vertices, np.float32), np.asarray(m.faces, np.uint32)))


def secao(m, z):
    s = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    return unary_union([Polygon(e[:, :2]).buffer(0) for e in s.discrete]) if s is not None else None


ok = True
corpo = trimesh.load('saida/Reprisa-Disquete-corpo.stl')
H = corpo.bounds[1][2]

# ---------- 1) Etiqueta no rebaixo ----------
print('== 1) Etiqueta no rebaixo do disquete')
topo = secao(corpo, H - 0.05)                      # material no topo (fora do rebaixo)
solido = secao(corpo, 1.0)                         # disquete inteiro
casca = unary_union([solido])
rebaixo_total = casca.exterior if casca.geom_type == 'Polygon' else None
contorno = Polygon(casca.exterior) if casca.geom_type == 'Polygon' else max(casca.geoms, key=lambda p: p.area)
vazio_topo = contorno.difference(topo)             # areas rebaixadas no topo
bolso = max(vazio_topo.geoms, key=lambda p: p.area) if vazio_topo.geom_type != 'Polygon' else vazio_topo
# profundidade do bolso
cx_, cy_ = bolso.representative_point().coords[0]
hits, _, _ = corpo.ray.intersects_location([[cx_, cy_, 10]], [[0, 0, -1]])
fundo = max(hits[:, 2])
print(f'  bolso da etiqueta: {bolso.bounds[2]-bolso.bounds[0]:.2f} x {bolso.bounds[3]-bolso.bounds[1]:.2f} mm, profundidade {H - fundo:.2f} mm')

for arq in sorted(glob.glob('saida/Reprisa-Etiqueta-0*.stl')):
    et = trimesh.load(arq)
    pe = secao(et, 0.1)
    pe = Polygon(pe.exterior) if pe.geom_type == 'Polygon' else max(pe.geoms, key=lambda p: p.area)
    # tenta encaixar: alinha os cantos de cima e centraliza em X
    dx = (bolso.bounds[0] + bolso.bounds[2]) / 2 - (pe.bounds[0] + pe.bounds[2]) / 2
    dy = (bolso.bounds[1] + bolso.bounds[3]) / 2 - (pe.bounds[1] + pe.bounds[3]) / 2  # centralizada
    from shapely import affinity
    pe2 = affinity.translate(pe, dx, dy)
    fora = pe2.difference(bolso).area
    folga = bolso.exterior.distance(pe2) if fora < 1e-3 else -1
    alt = et.extents[2]
    sobra_alt = (H - fundo) - alt
    estado = 'OK' if (fora < 0.5 and sobra_alt >= 0) else 'PROBLEMA'
    if estado != 'OK':
        ok = False
    print(f'  {arq[-21:]}: area fora do bolso {fora:.2f} mm2, folga minima {folga:.2f} mm | espessura {alt:.2f} vs bolso {H-fundo:.2f} (sobra {sobra_alt:+.2f}) -> {estado}')

# ---------- 2) 12 disquetes na caixa ----------
print('== 2) 12 disquetes dentro da caixa')
cx = trimesh.load('saida/Reprisa-Caixa-12-disquetes.stl')
caixa = to_mf(cx)
b = cx.bounds
# disquete em pe: largura 90 em X, espessura 3,2 em Y, altura 94 em Z
d0 = corpo.copy()
d0.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))  # Y(94) -> Z, Z(3,2) -> -Y
d0.apply_translation(-d0.bounds[0])
print(f'  disquete em pe: {d0.extents.round(2)} mm')
import pickle
c = pickle.load(open('saida/_caixa.pkl', 'rb'))
IN_X, IN_Y = c['IN_X'], c['IN_Y']
y_ini = -IN_Y / 2 + 0.4
colisao = 0.0
for i in range(12):
    d = d0.copy()
    d.apply_translation([-d0.extents[0] / 2, y_ini + i * (d0.extents[1] + 0.15), 2.4 + 0.05])
    v = (caixa ^ to_mf(d)).volume()
    colisao += v
fim = y_ini + 12 * (d0.extents[1] + 0.15)
print(f'  volume de colisao com 12 disquetes: {colisao:.3f} mm3')
print(f'  folga lateral (X): {(IN_X - d0.extents[0]) / 2:.2f} mm de cada lado')
print(f'  folga no comprimento (Y) com 12: {IN_Y / 2 - fim:.2f} mm sobrando')
print(f'  altura para fora da caixa: {d0.extents[2] + 2.4 - c["ALT"]:.1f} mm')
if colisao > 0.01:
    ok = False

# ---------- 3) Estabilidade ----------
print('== 3) Estabilidade (caixa cheia)')
massa_cx = cx.volume / 1000 * 1.24
massa_d = corpo.volume / 1000 * 1.24
print(f'  caixa ~{massa_cx:.0f} g de PLA (macica), disquete ~{massa_d:.0f} g cada, 12 = {12 * massa_d:.0f} g')
cg_z = (massa_cx * cx.center_mass[2] + 12 * massa_d * (2.4 + 47)) / (massa_cx + 12 * massa_d)
base_menor = cx.extents[1] / 2
import math
ang = math.degrees(math.atan(base_menor / cg_z))
print(f'  centro de gravidade a {cg_z:.0f} mm de altura; tomba so se inclinar mais de {ang:.0f} graus para frente/tras')

print('\nRESULTADO:', 'TUDO ENCAIXA' if ok else 'TEM PROBLEMA - ver acima')
