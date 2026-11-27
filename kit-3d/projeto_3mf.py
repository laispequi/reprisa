"""Monta UM projeto 3MF por impressora, com varias placas nomeadas, pausas por placa
e o logo configurado para AMS (base no filamento 1, letras no filamento 2).
Depois fatia o projeto inteiro pelo Bambu Studio e confere cada placa no G-code."""
import json, os, re, shutil, subprocess, sys, zipfile, pathlib, uuid
import numpy as np, trimesh

EXE = r'C:\Program Files\Bambu Studio\bambu-studio.exe'
PROF = r'C:\Program Files\Bambu Studio\resources\profiles\BBL'
TMP = pathlib.Path('fatiado/projeto'); shutil.rmtree(TMP, ignore_errors=True); TMP.mkdir(parents=True)
OUT = pathlib.Path('saida_projeto'); OUT.mkdir(exist_ok=True)
GAP = 6.0

IMP = {
    'A1': dict(maq='Bambu Lab A1 0.4 nozzle', fil='Bambu PLA Basic @BBL A1', proc='0.20mm Standard @BBL A1', mesa=256.0),
    'A1mini': dict(maq='Bambu Lab A1 mini 0.4 nozzle', fil='Bambu PLA Basic @BBL A1M', proc='0.20mm Standard @BBL A1M', mesa=180.0),
}
S2, S1 = 'saida2/', 'saida/'
ET = [S1 + f'Reprisa-Etiqueta-{i:02d}.stl' for i in range(1, 9)]
LOGO = ('logo', S2 + 'Reprisa-Logo-AMS-base.stl', S2 + 'Reprisa-Logo-AMS-letras.stl')


def placas(imp):
    mini = imp == 'A1mini'
    p = [
        ('Caixa lisa', [S2 + 'Reprisa-Caixa-v2.stl'], []),
        ('Disquetes (corpo)', [S2 + 'Reprisa-Disquete-corpo-v2.stl'] * (1 if mini else 4), []),
    ]
    if not mini:
        p.append(('Disquetes (corpo) +2', [S2 + 'Reprisa-Disquete-corpo-v2.stl'] * 2, []))
    p += [
        ('Laminas', [S2 + 'Reprisa-Disquete-lamina.stl'] * 6, []),
        ('Sol 1 topo - ambar', [S2 + 'Reprisa-Sol-listra-1-topo.stl'] * 2, []),
        ('Sol 2 - coral', [S2 + 'Reprisa-Sol-listra-2.stl'] * 2, []),
        ('Sol 3 - ferrugem', [S2 + 'Reprisa-Sol-listra-3.stl'] * 2, []),
        ('Sol 4 base - marrom', [S2 + 'Reprisa-Sol-listra-4-base.stl'] * 2, []),
        ('Logo Reprisa', [LOGO], [2.2]),
    ]
    if mini:
        p += [('Etiquetas 01-06', ET[:6], [0.6]), ('Etiquetas 07-08', ET[6:], [0.6])]
    else:
        p += [('Etiquetas 01-08', ET, [0.6])]
    return p


# ---------- perfis achatados (o CLI nao resolve 'inherits') ----------
_idx = {}


def resolver(pasta, nome):
    if pasta not in _idx:
        _idx[pasta] = {}
        for f in pathlib.Path(PROF, pasta).glob('*.json'):
            try:
                d = json.load(open(f, encoding='utf-8')); _idx[pasta][d.get('name', f.stem)] = d
            except Exception:
                pass
    cadeia, n = [], nome
    while n:
        d = _idx[pasta][n]; cadeia.append(d); n = d.get('inherits')
    out = {}
    for d in reversed(cadeia):
        out.update(d)
    out.pop('inherits', None); out['name'] = nome; out['from'] = 'system'
    return out


def base_project_settings(imp):
    """Fatia um cubo com 2 filamentos para obter um project_settings completo e valido."""
    i = IMP[imp]
    arqs = []
    for pasta, nome, tag in [('machine', i['maq'], 'maq'), ('process', i['proc'], 'proc'), ('filament', i['fil'], 'fil')]:
        a = TMP / f'{tag}_{imp}.json'; json.dump(resolver(pasta, nome), open(a, 'w', encoding='utf-8'), indent=1); arqs.append(str(a))
    cubo = TMP / 'cubo.stl'; trimesh.creation.box([10, 10, 2]).export(cubo)
    od = TMP / f'base_{imp}'
    subprocess.run([EXE, '--slice', '0', '--outputdir', str(od), '--export-3mf', 'base.3mf',
                    '--load-settings', f'{arqs[0]};{arqs[1]}', '--load-filaments', arqs[2], str(cubo)],
                   capture_output=True, timeout=600)
    z = zipfile.ZipFile(od / 'base.3mf')
    ps = json.loads(z.read('Metadata/project_settings.config'))
    # o CLI so aceita a lista de cores que ele mesmo gera; as cores reais sao escolhidas no AMS na hora de imprimir
    return ps


# ---------- empacotamento simples em prateleiras ----------
def empacotar(tamanhos, mesa):
    pos, x, y, alt_linha = [], 0.0, 0.0, 0.0
    for w, h in tamanhos:
        if x + w > mesa - 2 * GAP and x > 0:
            x, y, alt_linha = 0.0, y + alt_linha + GAP, 0.0
        pos.append((x + w / 2, y + h / 2)); x += w + GAP; alt_linha = max(alt_linha, h)
    larg = max(p[0] + t[0] / 2 for p, t in zip(pos, tamanhos)); alt = max(p[1] + t[1] / 2 for p, t in zip(pos, tamanhos))
    if larg > mesa - 2 or alt > mesa - 2:
        raise ValueError(f'nao cabe na mesa: {larg:.0f} x {alt:.0f} mm')
    dx, dy = (mesa - larg) / 2, (mesa - alt) / 2
    return [(px + dx, py + dy) for px, py in pos]


def origem_placa(k, n, mesa):
    """Posicao da placa k (0-based) na cena do Bambu Studio."""
    v = np.sqrt(n); r = round(v); cols = r + 1 if v > r else r
    passo = mesa * 1.2
    return (k % cols) * passo, -(k // cols) * passo


def mesh_xml(oid, m):
    v = '\n'.join(f'     <vertex x="{a:.5f}" y="{b:.5f}" z="{c:.5f}"/>' for a, b, c in m.vertices)
    t = '\n'.join(f'     <triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in m.faces)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" '
            'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" '
            'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p">\n'
            ' <metadata name="BambuStudio:3mfVersion">1</metadata>\n <resources>\n'
            f'  <object id="{oid}" p:UUID="{uuid.uuid4()}" type="model">\n   <mesh>\n    <vertices>\n{v}\n    </vertices>\n'
            f'    <triangles>\n{t}\n    </triangles>\n   </mesh>\n  </object>\n </resources>\n <build/>\n</model>\n')


def montar(imp):
    mesa = IMP[imp]['mesa']
    lista = placas(imp)[:int(os.environ.get('NPLACAS', '99'))]
    nome3mf = OUT / f'Reprisa-Kit-{imp}.3mf'
    zf = zipfile.ZipFile(nome3mf, 'w', zipfile.ZIP_DEFLATED)
    recursos, itens, rels, objs_cfg, plates_cfg, gcodes = [], [], [], [], [], []
    nid = 1
    for k, (titulo, arquivos, pausas) in enumerate(lista):
        # cada entrada: arquivo STL simples ou tupla de logo (base + letras)
        pecas = []
        for a in arquivos:
            if isinstance(a, tuple):
                b, l = trimesh.load(a[1]), trimesh.load(a[2])
                pecas.append(('Logo Reprisa', [(b, 1, 'base'), (l, 1, 'letras')]))  # AMS: trocar letras para o filamento 2 no Bambu Studio
            else:
                pecas.append((os.path.basename(a)[:-4], [(trimesh.load(a), 1, 'peca')]))
        tam = []
        for _, partes in pecas:
            bb = np.vstack([p[0].bounds for p in partes]); tam.append((bb[:, 0].ptp() if False else bb[1::2, 0].max() - bb[0::2, 0].min(),
                                                                        bb[1::2, 1].max() - bb[0::2, 1].min()))
        pos = empacotar(tam, mesa)
        ox, oy = origem_placa(k, len(lista), mesa)
        insts = []
        for (nome, partes), (px, py) in zip(pecas, pos):
            bb = np.vstack([p[0].bounds for p in partes])
            cx = (bb[1::2, 0].max() + bb[0::2, 0].min()) / 2; cy = (bb[1::2, 1].max() + bb[0::2, 1].min()) / 2; z0 = bb[0::2, 2].min()
            outer = nid + len(partes); comps, parts_cfg = [], []
            for j, (m, extr, rot) in enumerate(partes):
                inner = nid + j
                mm = m.copy(); mm.apply_translation([-cx, -cy, -z0])
                arq = f'3D/Objects/object_{inner}.model'
                zf.writestr(arq, mesh_xml(inner, mm))
                rels.append(f' <Relationship Target="/{arq}" Id="rel-{inner}" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>')
                comps.append(f'    <component p:path="/{arq}" objectid="{inner}" p:UUID="{uuid.uuid4()}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>')
                parts_cfg.append(f'    <part id="{inner}" subtype="normal_part">\n      <metadata key="name" value="{nome} {rot}"/>\n'
                                 f'      <metadata key="extruder" value="{extr}"/>\n      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n    </part>')
            recursos.append(f'  <object id="{outer}" p:UUID="{uuid.uuid4()}" type="model">\n   <components>\n' + '\n'.join(comps) + '\n   </components>\n  </object>')
            itens.append(f'  <item objectid="{outer}" p:UUID="{uuid.uuid4()}" transform="1 0 0 0 1 0 0 0 1 {ox + px:.4f} {oy + py:.4f} 0" printable="1"/>')
            objs_cfg.append(f'  <object id="{outer}">\n    <metadata key="name" value="{nome}"/>\n    <metadata key="extruder" value="1"/>\n' + '\n'.join(parts_cfg) + '\n  </object>')
            insts.append(f'    <model_instance>\n      <metadata key="object_id" value="{outer}"/>\n      <metadata key="instance_id" value="0"/>\n'
                         f'      <metadata key="identify_id" value="{outer * 10}"/>\n    </model_instance>')
            nid = outer + 1
        plates_cfg.append(f'  <plate>\n    <metadata key="plater_id" value="{k + 1}"/>\n    <metadata key="plater_name" value="{titulo}"/>\n'
                          f'    <metadata key="locked" value="false"/>\n    <metadata key="filament_map_mode" value="Auto For Flush"/>\n'
                          f'    <metadata key="filament_maps" value="1 1"/>\n    <metadata key="filament_volume_maps" value="0 0"/>\n'
                          + '\n'.join(insts) + '\n  </plate>')
        if pausas:
            linhas = ''.join(f'<layer top_z="{z}" type="1" extruder="1" color="#EF9F27" extra="" gcode="M400 U1"/>\n' for z in pausas)
            gcodes.append(f'<plate>\n<plate_info id="{k + 1}"/>\n{linhas}<mode value="SingleExtruder"/>\n</plate>\n')
    model = ('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
             'xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p">\n'
             ' <metadata name="Application">BambuStudio-02.09.02.62</metadata>\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n'
             ' <metadata name="Title">Kit Reprisa</metadata>\n <metadata name="Designer">Reprisa</metadata>\n'
             ' <resources>\n' + '\n'.join(recursos) + '\n </resources>\n <build>\n' + '\n'.join(itens) + '\n </build>\n</model>\n')
    zf.writestr('[Content_Types].xml', '<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n'
                ' <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n'
                ' <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n'
                ' <Default Extension="png" ContentType="image/png"/>\n <Default Extension="gcode" ContentType="text/x.gcode"/>\n</Types>\n')
    zf.writestr('_rels/.rels', '<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
                ' <Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>\n')
    zf.writestr('3D/3dmodel.model', model)
    zf.writestr('3D/_rels/3dmodel.model.rels', '<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
                + '\n'.join(rels) + '\n</Relationships>\n')
    zf.writestr('Metadata/model_settings.config', '<?xml version="1.0" encoding="UTF-8"?>\n<config>\n' + '\n'.join(objs_cfg) + '\n'
                + '\n'.join(plates_cfg) + '\n  <assemble>\n  </assemble>\n</config>\n')
    zf.writestr('Metadata/project_settings.config', json.dumps(base_project_settings(imp), indent=4, ensure_ascii=False).encode('utf-8'))
    if gcodes:
        zf.writestr('Metadata/custom_gcode_per_layer.xml', '<?xml version="1.0" encoding="utf-8"?>\n<custom_gcodes_per_layer>\n' + ''.join(gcodes) + '</custom_gcodes_per_layer>\n')
    zf.close()
    return nome3mf, lista


def conferir(arq, lista):
    od = TMP / ('conf_' + arq.stem)
    r = subprocess.run([EXE, '--slice', '0', '--outputdir', str(od), str(arq)], capture_output=True, text=True, timeout=900)
    res = json.load(open(od / 'result.json')) if (od / 'result.json').exists() else {}
    print(f'\n### {arq.name}: retorno {r.returncode} {res.get("error_string", "")}')
    tudo_ok = r.returncode == 0
    for k, (titulo, arquivos, pausas) in enumerate(lista, 1):
        g = od / f'plate_{k}.gcode'
        if not g.exists():
            print(f'  placa {k} {titulo}: SEM G-CODE'); tudo_ok = False; continue
        t = g.read_text(errors='ignore'); L = t.splitlines()
        tempo = (re.search(r'total estimated time: ([^\n]+)', t) or [None, '?'])[1]
        comp = float((re.search(r'total filament length \[mm\] : ([\d.,]+)', t) or [None, '0'])[1].split(',')[0])
        achou = []
        for i2, ln in enumerate(L):
            if ln.startswith('; PAUSE_PRINTING'):
                z = next((float(x.split(':')[1]) for x in reversed(L[max(0, i2 - 40):i2]) if x.startswith('; Z_HEIGHT:')), None)
                achou.append((z, any(x.strip().startswith('M400 U1') for x in L[i2:i2 + 6])))
        trocas = len(re.findall(r'^M620 S1A', t, re.M))
        objs = len(set(re.findall(r'^; start printing object, unique label id: (\d+)', t, re.M)))
        ok = [round(a[0], 2) for a in achou] == pausas and all(a[1] for a in achou) and 'M1002' in t[:200000]
        if 'AMS' in titulo:
            ok &= trocas >= 1
        tudo_ok &= ok
        print(f'  placa {k:2d} {titulo:24s}: {tempo:>12s} | ~{comp * 0.002982:.0f} g | pausas {achou} | trocas AMS {trocas} -> {"OK" if ok else "CONFERIR"}')
    return tudo_ok


if __name__ == '__main__':
    imps = sys.argv[1:] or list(IMP)
    for imp in imps:
        arq, lista = montar(imp)
        conferir(arq, lista)
