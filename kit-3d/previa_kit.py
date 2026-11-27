import pickle, numpy as np, trimesh, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

# ---- etiquetas
prev = pickle.load(open('saida/_prev_etiquetas.pkl', 'rb'))
cores = ['#993C1D', '#0F6E56', '#854F0B', '#3C3489', '#185FA5', '#BA7517', '#0C447C', '#D85A30']
fig, axs = plt.subplots(2, 4, figsize=(16, 6.6))
for ax, (tit, cont, txt), c in zip(axs.flat, prev, cores):
    ax.fill(*cont.exterior.xy, fc='#FDFBF6', ec='#888780', lw=1)
    for p in ([txt] if txt.geom_type == 'Polygon' else txt.geoms):
        ax.fill(*p.exterior.xy, fc=c, ec='none')
        for h in p.interiors:
            ax.fill(*h.xy, fc='#FDFBF6', ec='none')
    ax.set_aspect('equal'); ax.axis('off')
fig.suptitle('Etiquetas Reprisa (72 x 54 mm) - base clara 0,36 mm + texto colorido 0,24 mm', fontsize=13)
plt.tight_layout(); plt.savefig('saida/previa-etiquetas.png', dpi=90)

# ---- caixa com faixas do por do sol
cx = trimesh.load('saida/Reprisa-Caixa-12-disquetes.stl')
faixas = [(0, 13, '#4A1B0C'), (13, 26, '#993C1D'), (26, 39, '#D85A30'), (39, 99, '#EF9F27')]
tri = cx.triangles
zc = tri[:, :, 2].mean(1)
fc = [next(c for a, b, c in faixas if a <= z < b) for z in zc]
fig = plt.figure(figsize=(13, 6))
for k, (el, az, t) in enumerate([(22, -60, 'Frente e lateral (sol em relevo)'), (55, -120, 'Por cima: espaco para 12 disquetes')]):
    ax = fig.add_subplot(1, 2, k + 1, projection='3d')
    luz = np.clip(np.abs(cx.face_normals @ np.array([0.4, -0.7, 0.6])), 0.35, 1)
    import matplotlib.colors as mc
    cols = [tuple(np.array(mc.to_rgb(c)) * (0.55 + 0.45 * l)) for c, l in zip(fc, luz)]
    ax.add_collection3d(Poly3DCollection(tri, facecolors=cols, edgecolors='none'))
    # disquetes fantasmas para dar escala
    if k == 1:
        for i in range(12):
            y = -19.2 + i * 3.4
            ax.plot([-45, 45, 45, -45, -45], [y] * 5, [2.4, 2.4, 96, 96, 2.4], color='#3C3489', lw=0.6, alpha=0.5)
    b = cx.bounds
    ax.set_xlim(-55, 55); ax.set_ylim(-55, 55); ax.set_zlim(0, 100 if k else 70)
    ax.view_init(el, az); ax.set_box_aspect((1, 1, 0.9 if k else 0.6)); ax.axis('off'); ax.set_title(t)
fig.suptitle(f'Caixa Reprisa: {cx.extents[0]:.0f} x {cx.extents[1]:.0f} x {cx.extents[2]:.0f} mm  -  troca de filamento em 13, 26 e 39 mm', fontsize=13)
plt.tight_layout(); plt.savefig('saida/previa-caixa.png', dpi=90)
