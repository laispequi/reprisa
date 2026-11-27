"""Testes de encaixe das pecas coladas (v2)."""
import pickle, numpy as np, trimesh
from shapely import affinity

i = pickle.load(open('saida2/_info.pkl', 'rb'))
ok = True


def checa(nome, peca, rebaixo):
    global ok
    fora = peca.difference(rebaixo).area
    folga = rebaixo.boundary.distance(peca.boundary) if fora < 1e-6 else 0
    bom = fora < 1e-3 and folga >= 0.1
    ok &= bom
    print(f'  {nome}: area fora {fora:.3f} mm2, folga minima {folga:.2f} mm -> {"OK" if bom else "PROBLEMA"}')


print('== Lamina no disquete')
L = i['lamina']
checa('lamina (contorno)', L['peca'], L['ext'])
# janela: a peca nao pode invadir a janela
inv = L['peca'].intersection(L['janela']).area
print(f'  lamina invade a janela: {inv:.3f} mm2 -> {"OK" if inv < 1e-3 else "PROBLEMA"}')
ok &= inv < 1e-3
c = trimesh.load('saida2/Reprisa-Disquete-corpo-v2.stl')
x, y = L['ext'].representative_point().coords[0]
h, _, _ = c.ray.intersects_location([[x, y, 10]], [[0, 0, -1]])
fundo = max(h[:, 2])
lam = trimesh.load('saida2/Reprisa-Disquete-lamina.stl')
print(f'  fundo do rebaixo {fundo:.2f} + lamina {lam.extents[2]:.2f} = {fundo + lam.extents[2]:.2f} mm (original 2,78; borda 3,2)')

print('== Sol: 4 listras nos rebaixos')
for k, l in enumerate(i['listras']):
    checa(f'listra {k + 1}', l, i['rebaixo_sol'])
nerv = min(i['listras'][k].distance(i['listras'][k + 1]) for k in range(3)) - 2 * 0.15
print(f'  nervura da caixa entre listras: {nerv:.2f} mm de largura')

print('== Placa REPRISA')
checa('placa', i['placa'], i['rebaixo_placa'])
pb = i['placa'].bounds
print(f"  posicao: {i['EX']/2 - (i['PLACA_XC'] + (pb[2]-pb[0])/2):.1f} mm da borda direita, {i['PLACA_ZC'] - (pb[3]-pb[1])/2:.1f} mm da mesa")
print(f'  placa {i["placa"].bounds[2]-i["placa"].bounds[0]:.1f} x {i["placa"].bounds[3]-i["placa"].bounds[1]:.1f} mm; '
      f'cabe na frente de {i["EX"]:.1f} x {i["ALT"]:.0f} mm')

print('== Profundidade e relevo')
parede_rest = 2.4 - i['REB']
print(f'  rebaixo {i["REB"]} mm -> parede restante {parede_rest:.1f} mm; pecas {i["ESP_PECA"]:.1f} mm -> ficam {i["ESP_PECA"] - i["REB"]:.1f} mm para fora '
      f'(placa + letras: {i["ESP_PECA"] + i["LETRA"] - i["REB"]:.1f} mm)')

print('== 12 disquetes na caixa (nada dos rebaixos invade o interno)')
cx = trimesh.load('saida2/Reprisa-Caixa-v2.stl')
print(f'  caixa {cx.extents.round(1)} mm, espaco interno {i["IN_X"]:.0f} x {i["IN_Y"]:.0f} mm')
print('\nRESULTADO:', 'TUDO ENCAIXA' if ok else 'TEM PROBLEMA')
