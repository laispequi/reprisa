"""Kit Reprisa: caixa para 12 disquetes (design proprio) + etiquetas de parodia.
Caixa: faixas de cor por altura (troca de filamento na pausa) + sol em relevo.
Etiquetas: base 0,36 mm + texto 0,24 mm (cabe no rebaixo de 0,64 mm do disquete)."""
import pickle
import numpy as np, trimesh, manifold3d as mf
from shapely.geometry import Polygon, box as sbox
from shapely.ops import unary_union
from shapely import affinity
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties

F = {k: f'fontes/{v}' for k, v in dict(
    press='PressStart2P-Regular.ttf', bungee='Bungee-Regular.ttf', righteous='Righteous-Regular.ttf',
    monoton='Monoton-Regular.ttf', marker='PermanentMarker-Regular.ttf', rubik='RubikMonoOne-Regular.ttf',
    vt='VT323-Regular.ttf').items()}


def texto(s, fonte, altura):
    """Texto -> shapely (regra par-impar para os furos das letras)."""
    tp = TextPath((0, 0), s, size=altura * 1.35, prop=FontProperties(fname=F[fonte]))
    g = None
    for ring in tp.to_polygons(closed_only=True):
        if len(ring) < 3:
            continue
        p = Polygon(ring).buffer(0)
        if p.is_empty:
            continue
        g = p if g is None else g.symmetric_difference(p)
    return g.buffer(0)


def caber(g, larg_max, alt_max=None):
    x0, y0, x1, y1 = g.bounds
    f = larg_max / (x1 - x0)
    if alt_max:
        f = min(f, alt_max / (y1 - y0))
    return affinity.scale(g, f, f, origin=(x0, y0)) if f < 1 else g


def posicionar(g, cx=None, x=None, y=0.0):
    x0, y0, x1, y1 = g.bounds
    dx = (cx - (x0 + x1) / 2) if cx is not None else (x - x0)
    return affinity.translate(g, dx, y - y0)


def extrudar(g, h, z0=0.0):
    polys = [g] if g.geom_type == 'Polygon' else list(g.geoms)
    ms = []
    for p in polys:
        if p.area < 0.05:
            continue
        m = trimesh.creation.extrude_polygon(p, h)
        m.apply_translation([0, 0, z0])
        ms.append(m)
    return trimesh.util.concatenate(ms)


def to_mf(m):
    return mf.Manifold(mf.Mesh(np.asarray(m.vertices, np.float32), np.asarray(m.faces, np.uint32)))


def from_mf(x):
    k = x.to_mesh()
    return trimesh.Trimesh(np.asarray(k.vert_properties)[:, :3], np.asarray(k.tri_verts))


def uniao(ms):
    acc = None
    for m in ms:
        acc = to_mf(m) if acc is None else acc + to_mf(m)
    return acc


def traco_minimo(g, nome, minimo=0.45):
    """Avisa se ha tracos mais finos do que um bico 0,4 consegue imprimir."""
    perdido = g.area - g.buffer(-minimo / 2).buffer(minimo / 2).area
    pct = perdido / g.area
    print(f'  {nome}: {pct:.0%} da area com traco < {minimo} mm' + ('  <-- ATENCAO' if pct > 0.08 else ''))
    return pct


# ---------------- CAIXA ----------------
DISCO_ESP = 3.2
N = 12
PAREDE, PISO = 2.4, 2.4
IN_X, IN_Y = 90.0 + 3.0, N * DISCO_ESP + 6.6
ALT = 52.0
EX, EY = IN_X + 2 * PAREDE, IN_Y + 2 * PAREDE
tm = trimesh.transformations.translation_matrix
caixa = to_mf(trimesh.creation.box([EX, EY, ALT], tm([0, 0, ALT / 2])))
caixa = caixa - to_mf(trimesh.creation.box([IN_X, IN_Y, ALT], tm([0, 0, PISO + ALT / 2])))

# Sol poente em relevo nas duas laterais (plano YZ): meia-lua apoiada perto da base
R, REL = 20.0, 2.5
sol = Polygon([(R * np.cos(t), R * np.sin(t)) for t in np.linspace(0, np.pi, 90)]).buffer(0)
# listras horizontais vazadas, como o sol do poster (3 frestas de 1,4 mm)
for zf in (5.0, 10.2, 15.4):
    sol = sol.difference(sbox(-R - 1, zf, R + 1, zf + 1.4))
sol = affinity.translate(sol, 0, 4.0)
for lado in (+1, -1):
    s = extrudar(sol, REL)
    # (x,y,z) do poligono extrudado -> (X = lado*z, Y = x, Z = y)
    T = np.array([[0, 0, lado, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1]], float)
    s.apply_transform(T)
    s.apply_translation([lado * (EX / 2 - 0.01), 0, 0])
    caixa = caixa + to_mf(s)

# Letreiro REPRISA na frente (plano XZ, em Y = -EY/2), faixa de cima
let = caber(texto('REPRISA', 'monoton', 14.0), EX - 12)
traco_minimo(let, 'letreiro Monoton')
x0, y0, x1, y1 = let.bounds
let = affinity.translate(let, -(x0 + x1) / 2, (ALT - 5.0 - (y1 - y0)) - y0)
m_let = extrudar(let, 0.9)
T = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1]], float)  # y->Z, z->-Y
m_let.apply_transform(T)
m_let.apply_translation([0, -EY / 2 + 0.01, 0])
caixa = caixa + to_mf(m_let)

caixa_m = from_mf(caixa)
caixa_m.apply_translation([0, 0, -caixa_m.bounds[0][2]])
print(f'CAIXA: {caixa_m.extents.round(1)} mm  fechada={caixa_m.is_watertight}  volume={caixa_m.volume / 1000:.1f} cm3')
caixa_m.export('saida/Reprisa-Caixa-12-disquetes.stl')
pickle.dump(dict(EX=EX, EY=EY, ALT=ALT, IN_X=IN_X, IN_Y=IN_Y), open('saida/_caixa.pkl', 'wb'))

# ---------------- ETIQUETAS ----------------
lab = trimesh.load('saida/Reprisa-Disquete-etiqueta.stl')
partes_lab = [Polygon(e[:, :2]).buffer(0) for e in lab.section(plane_origin=[0, 0, 0.29], plane_normal=[0, 0, 1]).discrete]
contorno = max(partes_lab, key=lambda p: p.area)
contorno = Polygon(contorno.exterior)
LX0, LY0, LX1, LY1 = contorno.bounds
LW = LX1 - LX0
CX = (LX0 + LX1) / 2
BASE, TXT = 0.40, 0.20   # camadas de 0,2 mm: 2 de base + 1 de texto (pausa na camada 0,6)

ETIQ = [  # titulo, fonte, subtitulo, ano/disco
    ('PRÍNCIPE DA PERSIANA', 'rubik', 'Pule antes que ela feche', '1990 · 1/2'),
    ('O Segredo da Ilha do Mico', 'righteous', 'Aventura point-and-click', '1990 · 1/4'),
    ('MORTAL KOMBI', 'bungee', 'Finish him... no posto', '1992 · 1/3'),
    ('STREET FOFOCA II', 'press', 'Treta no portão', '1991 · 1/2'),
    ('TOP GOL 1.0', 'bungee', 'Corrida sem ar-condicionado', '1992 · 1/1'),
    ('COME-COME DO RODÍZIO', 'press', 'Os fantasmas são os garçons', '1980 · 1/1'),
    ('Tetrix da Mudança', 'marker', 'encaixa a geladeira!!', '1989'),
    ('DISCADA 56K', 'rubik', 'Só depois da meia-noite', '1998 · 1/9'),  # Monoton fica fino demais
]


def quebra(titulo, fonte, larg, alt):
    """Titulo em 1 ou 2 linhas, escolhendo o que fica maior."""
    um = caber(texto(titulo, fonte, alt), larg, alt)
    melhor = (um.bounds[3] - um.bounds[1], [um])
    pal = titulo.split()
    for i in range(1, len(pal)):
        a, b = ' '.join(pal[:i]), ' '.join(pal[i:])
        ga = caber(texto(a, fonte, alt * 0.8), larg)
        gb = caber(texto(b, fonte, alt * 0.8), larg)
        h = min(ga.bounds[3] - ga.bounds[1], gb.bounds[3] - gb.bounds[1])
        if h > melhor[0] * 1.15:
            melhor = (h, [ga, gb])
    return melhor[1]


prev = []
for i, (tit, fonte, sub, ano) in enumerate(ETIQ, 1):
    m = 4.0
    larg = LW - 2 * m
    y = LY1 - 6.0
    partes = []
    for g in quebra(tit, fonte, larg, 9.0):
        y -= g.bounds[3] - g.bounds[1]
        partes.append(posicionar(g, cx=CX, y=y))
        y -= 2.2
    gs = caber(texto(sub, 'vt', 5.2), larg)
    y -= gs.bounds[3] - gs.bounds[1]
    partes.append(posicionar(gs, cx=CX, y=y))
    rod = LY0 + 4.0
    partes.append(posicionar(caber(texto('Reprisa Soft', 'vt', 4.4), larg / 2), x=LX0 + m, y=rod))
    ga = caber(texto(ano, 'vt', 4.4), larg / 2)
    partes.append(posicionar(ga, x=LX1 - m - (ga.bounds[2] - ga.bounds[0]), y=rod))
    partes.append(sbox(LX0 + m, rod + 5.0, LX1 - m, rod + 5.5))  # filete acima do rodape
    # engrossa 0,12 mm de cada lado para os tracos imprimirem com bico 0,4
    txt = unary_union(partes).buffer(0.12).intersection(contorno.buffer(-1.0))
    traco_minimo(txt, f'etiqueta {i:02d}')
    et = from_mf(uniao([extrudar(contorno, BASE), extrudar(txt, TXT + 0.02, BASE - 0.02)]))
    et.export(f'saida/Reprisa-Etiqueta-{i:02d}.stl')
    prev.append((tit, contorno, txt))
    print(f'etiqueta {i:02d} {tit}: {et.extents.round(2)} fechada={et.is_watertight}')

pickle.dump(prev, open('saida/_prev_etiquetas.pkl', 'wb'))
