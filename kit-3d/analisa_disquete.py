import numpy as np, trimesh, manifold3d as mf, matplotlib, zipfile
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from shapely.geometry import Polygon
from shapely.ops import unary_union
c = trimesh.load('saida/Reprisa-Disquete-corpo.stl')
print('corpos separados no STL:', len(c.split(only_watertight=False)), 'watertight', c.is_watertight)
# mapa de altura do topo (raio vertical a cada 0.5 mm)
xs = np.arange(0.25, 90, 0.5); ys = np.arange(0.25, 94, 0.5)
X, Y = np.meshgrid(xs, ys); o = np.c_[X.ravel(), Y.ravel(), np.full(X.size, 10)]
loc, idx, _ = c.ray.intersects_location(o, np.tile([0, 0, -1], (len(o), 1)), multiple_hits=False)
Z = np.full(len(o), np.nan); Z[idx] = loc[:, 2]; Z = Z.reshape(X.shape)
vals, cnt = np.unique(np.round(Z[~np.isnan(Z)], 2), return_counts=True)
print('alturas do topo (mm: pontos):', {float(v): int(n) for v, n in zip(vals, cnt) if n > 20})
plt.figure(figsize=(7, 7)); plt.imshow(Z, origin='lower', extent=[0, 90, 0, 94], cmap='viridis'); plt.colorbar(label='altura do topo (mm)')
plt.title('Mapa de altura do disquete'); plt.savefig('saida/_mapa_disquete.png', dpi=70)
