"""Vistas 2D da caixa (frente, lateral, topo) com as faixas de cor por altura."""
import pickle, numpy as np, trimesh, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from shapely.geometry import Polygon, box as sbox
from shapely.ops import unary_union

d = pickle.load(open('saida/_caixa.pkl', 'rb'))
EX, EY, ALT, IN_X, IN_Y = d['EX'], d['EY'], d['ALT'], d['IN_X'], d['IN_Y']
cx = trimesh.load('saida/Reprisa-Caixa-12-disquetes.stl')
FAIXAS = [(0, 13, '#4A1B0C'), (13, 26, '#993C1D'), (26, 39, '#D85A30'), (39, ALT, '#EF9F27')]
ESCURO = {'#4A1B0C': '#2C0F06', '#993C1D': '#6E2A13', '#D85A30': '#A8411F', '#EF9F27': '#B87511'}


def relevo(normal, eixo_fora, limite, ix, iz):
    """Poligonos 2D das faces em relevo voltadas para 'normal' alem de 'limite'."""
    sel = (cx.face_normals @ normal > 0.99) & (np.abs(cx.triangles_center[:, eixo_fora]) > limite)
    polys = [Polygon(t[:, [ix, iz]]).buffer(0.001) for t in cx.triangles[sel]]
    return unary_union(polys)


def pinta(ax, g, larg_ext, rel=None, x0=0.0):
    for a, b, c in FAIXAS:
        ax.add_patch(plt.Rectangle((x0 - larg_ext / 2, a), larg_ext, b - a, fc=c, ec='none'))
    if rel is not None and not rel.is_empty:
        for a, b, c in FAIXAS:
            parte = rel.intersection(sbox(-500, a, 500, b))
            for p in ([parte] if parte.geom_type == 'Polygon' else getattr(parte, 'geoms', [])):
                if p.geom_type != 'Polygon' or p.is_empty:
                    continue
                ax.fill(*p.exterior.xy, fc=ESCURO[c], ec='#FAEEDA', lw=0.4)
                for h in p.interiors:
                    ax.fill(*h.xy, fc=c, ec='none')


fig, axs = plt.subplots(1, 3, figsize=(16, 5.6), gridspec_kw=dict(width_ratios=[EX, EY + 10, EX]))
# Frente: letreiro REPRISA
pinta(axs[0], None, EX, relevo(np.array([0, -1, 0]), 1, EY / 2 + 0.3, 0, 2))
axs[0].set_title(f'Frente  ({EX:.0f} mm)')
# Lateral: sol em relevo
pinta(axs[1], None, EY, relevo(np.array([1, 0, 0]), 0, EX / 2 + 0.3, 1, 2))
axs[1].set_title(f'Lateral  ({EY:.0f} mm)')
# Topo com 12 disquetes
ax = axs[2]
ax.add_patch(plt.Rectangle((-EX / 2, -EY / 2), EX, EY, fc='#EF9F27'))
ax.add_patch(plt.Rectangle((-IN_X / 2, -IN_Y / 2), IN_X, IN_Y, fc='#4A1B0C'))
for i in range(12):
    y = -IN_Y / 2 + 3.3 + i * 3.2
    ax.add_patch(plt.Rectangle((-45, y), 90, 3.0, fc=['#185FA5', '#2C2C2A', '#A32D2D', '#EF9F27', '#3B6D11', '#FAC775'][i % 6], ec='#FDFBF6', lw=0.3))
ax.set_title('Topo com 12 disquetes')
for a in axs:
    a.set_aspect('equal'); a.axis('off')
axs[0].set_xlim(-EX / 2 - 3, EX / 2 + 3); axs[0].set_ylim(-2, ALT + 3)
axs[1].set_xlim(-EY / 2 - 3, EY / 2 + 3); axs[1].set_ylim(-2, ALT + 3)
axs[2].set_xlim(-EX / 2 - 3, EX / 2 + 3); axs[2].set_ylim(-EY / 2 - 3, EY / 2 + 3)
fig.suptitle(f'Caixa Reprisa {cx.extents[0]:.0f} x {cx.extents[1]:.0f} x {cx.extents[2]:.0f} mm  -  '
             'troque o filamento em 13, 26 e 39 mm (marrom > ferrugem > coral > ambar)', fontsize=12)
plt.tight_layout(); plt.savefig('saida/previa-caixa.png', dpi=90)
