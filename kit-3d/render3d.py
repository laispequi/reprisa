import numpy as np, trimesh, sys
from trimesh.remesh import subdivide_to_size
cx = trimesh.load('saida/Reprisa-Caixa-12-disquetes.stl')
v, f = subdivide_to_size(cx.vertices, cx.faces, max_edge=1.2)
cx = trimesh.Trimesh(v, f)
FAIXAS = [(0, 13, [74, 27, 12]), (13, 26, [153, 60, 29]), (26, 39, [216, 90, 48]), (39, 99, [239, 159, 39])]
zc = cx.triangles_center[:, 2]
cx.visual.face_colors = np.array([[*next(c for a, b, c in FAIXAS if a <= z < b), 255] for z in zc], np.uint8)
cena = trimesh.Scene()
cena.add_geometry(cx)
# disquetes dentro da caixa
cores = [[24,95,165],[44,44,42],[163,45,45],[239,159,39],[59,109,17],[250,199,117]]
IN_Y = 12*3.2+6.6
for i in range(12):
    d = trimesh.creation.box([90, 3.0, 94]); d.apply_translation([0, -IN_Y/2 + 3.4 + i*3.25, 2.4 + 47 + i*0.0])
    d.visual.face_colors = [*cores[i % 6], 255]
    # etiqueta clara na face da frente do disquete
    e = trimesh.creation.box([72, 0.4, 40]); e.apply_translation([0, -IN_Y/2 + 3.4 + i*3.25 - 1.6, 2.4 + 72])
    e.visual.face_colors = [253, 251, 246, 255]
    cena.add_geometry(d); cena.add_geometry(e)
piso = trimesh.creation.box([400, 400, 1]); piso.apply_translation([0, 0, -0.6]); piso.visual.face_colors = [250, 238, 218, 255]
cena.add_geometry(piso)
for nome, ang in [('frente', (np.radians(62), 0, np.radians(-35))), ('lateral', (np.radians(70), 0, np.radians(-120))), ('sol', (np.radians(78), 0, np.radians(-100)))]:
    cena.set_camera(angles=ang, distance=300, center=[0, 0, 45], fov=(40, 30))
    png = cena.save_image(resolution=(1400, 1000), visible=True)
    open(f'saida/render-caixa-{nome}.png', 'wb').write(png)
    print('ok', nome, len(png))
