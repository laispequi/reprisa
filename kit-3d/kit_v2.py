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


import os
os.makedirs('saida2', exist_ok=True)
info = {}

# =================== DISQUETE ===================
corpo = trimesh.load('saida/Reprisa-Disquete-corpo.stl')
corpo_mf = None
for parte in corpo.split(only_watertight=False):          # une as 2 partes do modelo original
    corpo_mf = to_mf(parte) if corpo_mf is None else corpo_mf + to_mf(parte)
corpo = from_mf(corpo_mf)

alto = secao(corpo, 2.70)          # topo >= 2,70: borda (3,2) + lamina (2,78)
borda = secao(corpo, 3.00)         # topo >= 3,0: so a borda
lam = alto.difference(borda).intersection(sbox(15, -1, 66, 36))
lam = max(lam.geoms, key=lambda p: p.area) if lam.geom_type != 'Polygon' else lam
lam_ext = Polygon(lam.exterior)                     # contorno externo da lamina
janela = lam_ext.difference(lam)                    # janelinha
print(f'lamina: {lam_ext.bounds[2]-lam_ext.bounds[0]:.1f} x {lam_ext.bounds[3]-lam_ext.bounds[1]:.1f} mm; '
      f'janela {janela.bounds[2]-janela.bounds[0]:.1f} x {janela.bounds[3]-janela.bounds[1]:.1f} mm')

FUNDO = 1.34
TOPO_LAM = 2.78
# o modelo original tem um vao interno sob a janela (0,34-0,85 mm): preenche para virar peca macica
jb = janela.bounds
vao = trimesh.creation.box([jb[2] - jb[0] + 8, jb[3] - jb[1] + 8, 0.7],
                           trimesh.transformations.translation_matrix([(jb[0] + jb[2]) / 2, (jb[1] + jb[3]) / 2, 0.6]))
corpo_mf = corpo_mf + to_mf(vao)
# a lamina e colada (nao desliza): rebaixo um pouco maior para nao coincidir arestas
corpo2 = corpo_mf - to_mf(extrudar(lam_ext.buffer(0.02, join_style=2), 5.0, FUNDO))
corpo2_m = from_mf(corpo2)
lam_peca = lam_ext.buffer(-FOLGA, join_style=2).difference(janela.buffer(FOLGA, join_style=2))
lam_m = extrudar(lam_peca, TOPO_LAM - FUNDO)
salvar(corpo2_m, 'Reprisa-Disquete-corpo-v2')
salvar(lam_m, 'Reprisa-Disquete-lamina')
info['lamina'] = dict(ext=lam_ext, janela=janela, peca=lam_peca, fundo=FUNDO, topo=TOPO_LAM)

# =================== CAIXA ===================
N, ESP = 12, 3.2
PAREDE, PISO = 2.4, 2.4
IN_X, IN_Y = 90.0 + 3.0, N * ESP + 6.6
ALT = 52.0
EX, EY = IN_X + 2 * PAREDE, IN_Y + 2 * PAREDE
tm = trimesh.transformations.translation_matrix
caixa = to_mf(trimesh.creation.box([EX, EY, ALT], tm([0, 0, ALT / 2])))
caixa = caixa - to_mf(trimesh.creation.box([IN_X, IN_Y, ALT], tm([0, 0, PISO + ALT / 2])))

# ---- sol: meia-lua com 4 listras separadas por frestas de 1,4 mm (frestas ficam como nervuras da caixa)
R = 20.0
meia = Polygon([(R * np.cos(t), R * np.sin(t)) for t in np.linspace(0, np.pi, 120)]).buffer(0)
cortes = [5.0, 10.2, 15.4]
limites = [0.0] + [c for c in cortes for _ in (0, 1)] + [R + 1]
listras = []
ys = [(0.0, 5.0), (6.4, 10.2), (11.6, 15.4), (16.8, R + 1)]
for (a, b) in ys:
    listras.append(meia.intersection(sbox(-R - 1, a, R + 1, b)))
SOL_Z0 = 4.0                     # pe do sol a 4 mm da mesa
rebaixo_sol = unary_union([l.buffer(FOLGA, join_style=2) for l in listras])


def no_lado(m, lado):
    """poligono no plano XY (x->Y da caixa, y->Z da caixa), espessura z -> X para fora/dentro."""
    T = np.array([[0, 0, lado, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1]], float)
    m = m.copy(); m.apply_transform(T); return m


for lado in (+1, -1):
    furo = extrudar(affinity.translate(rebaixo_sol, 0, SOL_Z0), REB + 1.0)   # vai de dentro (-1) ate fora
    furo = no_lado(furo, lado)
    furo.apply_translation([lado * (EX / 2 - REB), 0, 0])
    caixa = caixa - to_mf(furo)

# ---- placa REPRISA na frente: letras Monoton sobre uma placa arredondada
LOGO_W = 60.0      # largura das letras: minimo em que os riscos da Monoton imprimem com bico 0,4
let = texto('Reprisa', 'Monoton-Regular.ttf', 14.0)     # mesmo logo do rodape do site
x0, y0, x1, y1 = let.bounds
f = LOGO_W / (x1 - x0)
let = affinity.scale(let, f, f, origin=(x0, y0))
x0, y0, x1, y1 = let.bounds
let = affinity.translate(let, -(x0 + x1) / 2, -(y0 + y1) / 2)
x0, y0, x1, y1 = let.bounds
MARG = 2.2
placa = sbox(x0 - MARG, y0 - MARG, x1 + MARG, y1 + MARG).buffer(-1.5).buffer(1.5)   # cantos arredondados
MARGEM_CANTO = 5.0
pb = placa.bounds
PLACA_XC = EX / 2 - MARGEM_CANTO - (pb[2] - pb[0]) / 2   # canto inferior direito da frente
PLACA_ZC = MARGEM_CANTO + (pb[3] - pb[1]) / 2
rebaixo_placa = placa.buffer(FOLGA, join_style=2)
furo = extrudar(affinity.translate(rebaixo_placa, PLACA_XC, PLACA_ZC), REB + 1.0)
T = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1]], float)   # y->Z, z->-Y
furo.apply_transform(T)
furo.apply_translation([0, -EY / 2 + REB, 0])
caixa = caixa - to_mf(furo)

caixa_m = salvar(from_mf(caixa), 'Reprisa-Caixa-v2')

# ---- pecas para colar
ESP_PECA = 2.0              # entra 1,0 mm no rebaixo e sai 1,0 mm (multiplo de 0,2 para a pausa cair certa)
nomes = ['1-topo', '2', '3', '4-base']
for i, l in enumerate(reversed(listras)):     # 1 = listra de cima
    salvar(extrudar(l, ESP_PECA), f'Reprisa-Sol-listra-{nomes[i]}')
# placa: base ESP_PECA + letras 0,6 mm (pausa para trocar a cor das letras)
LETRA = 0.6
placa_m = from_mf(to_mf(extrudar(placa, ESP_PECA)) + to_mf(extrudar(let, LETRA + 0.02, ESP_PECA - 0.02)))
salvar(placa_m, 'Reprisa-Placa-REPRISA')
# versao AMS: base e letras como pecas separadas no mesmo sistema de coordenadas (cada uma num filamento)
base_ams = extrudar(placa, ESP_PECA)
letras_ams = extrudar(let, LETRA, ESP_PECA)
base_ams.export('saida2/Reprisa-Logo-AMS-base.stl')
letras_ams.export('saida2/Reprisa-Logo-AMS-letras.stl')
print(f'logo AMS: base {base_ams.extents.round(2)} + letras {letras_ams.extents.round(2)}')
info.update(EX=EX, EY=EY, ALT=ALT, IN_X=IN_X, IN_Y=IN_Y, listras=listras, rebaixo_sol=rebaixo_sol, SOL_Z0=SOL_Z0,
            placa=placa, rebaixo_placa=rebaixo_placa, let=let, PLACA_ZC=PLACA_ZC, PLACA_XC=PLACA_XC,
            ESP_PECA=ESP_PECA, LETRA=LETRA, REB=REB)
pickle.dump(info, open('saida2/_info.pkl', 'wb'))
print(f'pausa da placa REPRISA (troca para a cor das letras): na camada {ESP_PECA:.2f} mm')
