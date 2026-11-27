import pickle, numpy as np, trimesh
from trimesh.remesh import subdivide_to_size
import kit_v2_helpers as H

i = pickle.load(open('saida2/_info.pkl', 'rb'))
EX, EY, ALT, REB, ESP = i['EX'], i['EY'], i['ALT'], i['REB'], i['ESP_PECA']
CREME, MARROM = [250, 238, 218], [74, 27, 12]
SOL = [[239, 159, 39], [216, 90, 48], [153, 60, 29], [74, 27, 12]]   # topo -> base
FAIXAS = [(0, 13.2, [74, 27, 12]), (13.2, 26.2, [153, 60, 29]), (26.2, 39.2, [216, 90, 48]), (39.2, 99, [239, 159, 39])]


def cor(m, c):
    m.visual.face_colors = [*c, 255]; return m


def cena_caixa(faixas):
    cx = trimesh.load('saida2/Reprisa-Caixa-v2.stl')
    if faixas:
        v, f = subdivide_to_size(cx.vertices, cx.faces, max_edge=1.2); cx = trimesh.Trimesh(v, f)
        zc = cx.triangles_center[:, 2]
        cx.visual.face_colors = np.array([[*next(c for a, b, c in FAIXAS if a <= z < b), 255] for z in zc], np.uint8)
    else:
        cor(cx, CREME)
    s = trimesh.Scene([cx])
    listras = i['listras'][::-1]   # topo primeiro
    for lado in (+1, -1):
        for k, l in enumerate(listras):
            m = H.extrudar(l, ESP)
            m.apply_translation([0, i['SOL_Z0'], 0])
            T = np.array([[0, 0, lado, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1]], float)
            m.apply_transform(T); m.apply_translation([lado * (EX / 2 - REB + 0.1), 0, 0])
            # listras do sol: com caixa lisa usa as cores do poster; com faixas, creme para destacar
            s.add_geometry(cor(m, SOL[k] if not faixas else CREME))
    T = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1]], float)
    p = H.extrudar(i['placa'], ESP); p.apply_translation([0, i['PLACA_ZC'], 0]); p.apply_transform(T)
    p.apply_translation([0, -EY / 2 + REB - 0.1, 0]); s.add_geometry(cor(p, MARROM if not faixas else CREME))
    le = H.extrudar(i['let'], i['LETRA'], ESP); le.apply_translation([0, i['PLACA_ZC'], 0]); le.apply_transform(T)
    le.apply_translation([0, -EY / 2 + REB - 0.1, 0]); s.add_geometry(cor(le, [239, 159, 39] if not faixas else MARROM))
    # disquetes
    cores = [[24, 95, 165], [44, 44, 42], [163, 45, 45], [239, 159, 39], [59, 109, 17], [250, 199, 117]]
    for k in range(12):
        d = trimesh.creation.box([90, 3.0, 94]); d.apply_translation([0, -i['IN_Y'] / 2 + 3.4 + k * 3.25, 2.4 + 47])
        s.add_geometry(cor(d, cores[k % 6]))
        e = trimesh.creation.box([72, 0.4, 40]); e.apply_translation([0, -i['IN_Y'] / 2 + 3.4 + k * 3.25 - 1.6, 2.4 + 72])
        s.add_geometry(cor(e, [253, 251, 246]))
    piso = trimesh.creation.box([400, 400, 1]); piso.apply_translation([0, 0, -0.6]); s.add_geometry(cor(piso, [210, 200, 185]))
    return s


for nome, faixas in [('lisa', False), ('faixas', True)]:
    s = cena_caixa(faixas)
    for vista, ang in [('frente', (np.radians(70), 0, np.radians(-25))), ('lado', (np.radians(78), 0, np.radians(-100)))]:
        s.set_camera(angles=ang, distance=290, center=[0, 0, 45], fov=(40, 30))
        open(f'saida2/render-caixa-{nome}-{vista}.png', 'wb').write(s.save_image(resolution=(1200, 900), visible=True))

# disquete explodido: corpo, lamina e etiqueta flutuando acima do lugar
c = cor(trimesh.load('saida2/Reprisa-Disquete-corpo-v2.stl'), [24, 95, 165])
L = i['lamina']
lam = cor(trimesh.load('saida2/Reprisa-Disquete-lamina.stl'), [190, 192, 196])
lb = L['peca'].bounds; lam.apply_translation([lb[0], lb[1], L['fundo'] + 14])
et = cor(trimesh.load('saida/Reprisa-Etiqueta-03.stl'), [253, 251, 246])
et.apply_translation([(90 - et.extents[0]) / 2, 38.5 + (55.2 - et.extents[1]) / 2, 2.56 + 22])
s = trimesh.Scene([c, lam, et])
piso = trimesh.creation.box([300, 300, 1]); piso.apply_translation([45, 47, -0.6]); s.add_geometry(cor(piso, [210, 200, 185]))
s.set_camera(angles=(np.radians(52), 0, np.radians(-20)), distance=230, center=[45, 47, 8], fov=(40, 30))
open('saida2/render-disquete-explodido.png', 'wb').write(s.save_image(resolution=(1200, 900), visible=True))
print('ok')
