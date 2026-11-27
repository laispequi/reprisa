"""Gera os 3MF prontos (A1 e A1 mini) com as pausas de troca de filamento
e confere fatiando de novo que as pausas aparecem no G-code."""
import json, os, re, shutil, subprocess, zipfile, pathlib

EXE = r'C:\Program Files\Bambu Studio\bambu-studio.exe'
PROF = r'C:\Program Files\Bambu Studio\resources\profiles\BBL'
SAIDA = pathlib.Path('saida3mf_v2'); SAIDA.mkdir(exist_ok=True)
TMP = pathlib.Path('fatiado/tmp2'); shutil.rmtree(TMP, ignore_errors=True); TMP.mkdir(parents=True)

IMPRESSORAS = {
    'A1': dict(maq='Bambu Lab A1 0.4 nozzle', fil='Bambu PLA Basic @BBL A1',
               p20='0.20mm Standard @BBL A1', p12='0.12mm Fine @BBL A1'),
    'A1mini': dict(maq='Bambu Lab A1 mini 0.4 nozzle', fil='Bambu PLA Basic @BBL A1M',
                   p20='0.20mm Standard @BBL A1M', p12='0.12mm Fine @BBL A1M'),
}
ET = [f'saida/Reprisa-Etiqueta-{i:02d}.stl' for i in range(1, 9)]
S2 = 'saida2/'
L = [S2 + f'Reprisa-Sol-listra-{n}.stl' for n in ('1-topo', '2', '3', '4-base')]
TRABALHOS = {  # nome: (camada, arquivos por impressora, pausas [(z, cor)])
    'Caixa-lisa': ('p20', {'A1': [S2 + 'Reprisa-Caixa-v2.stl'], 'A1mini': [S2 + 'Reprisa-Caixa-v2.stl']}, []),
    'Disquetes-corpo': ('p20', {'A1': [S2 + 'Reprisa-Disquete-corpo-v2.stl'] * 4, 'A1mini': [S2 + 'Reprisa-Disquete-corpo-v2.stl']}, []),
    'Laminas': ('p20', {'A1': [S2 + 'Reprisa-Disquete-lamina.stl'] * 6, 'A1mini': [S2 + 'Reprisa-Disquete-lamina.stl'] * 6}, []),
    'Sol-listra-1-topo': ('p20', {'A1': [L[0]] * 2, 'A1mini': [L[0]] * 2}, []),
    'Sol-listra-2': ('p20', {'A1': [L[1]] * 2, 'A1mini': [L[1]] * 2}, []),
    'Sol-listra-3': ('p20', {'A1': [L[2]] * 2, 'A1mini': [L[2]] * 2}, []),
    'Sol-listra-4-base': ('p20', {'A1': [L[3]] * 2, 'A1mini': [L[3]] * 2}, []),
    'Placa-REPRISA': ('p20', {'A1': [S2 + 'Reprisa-Placa-REPRISA.stl'], 'A1mini': [S2 + 'Reprisa-Placa-REPRISA.stl']}, [(2.2, '#EF9F27')]),
    'Etiquetas': ('p12', {'A1': ET, 'A1mini': ET[:6]}, [(0.48, '#993C1D')]),
    'Etiquetas-07-08': ('p12', {'A1mini': ET[6:]}, [(0.48, '#993C1D')]),
}


_indice = {}


def _carregar_indice(pasta):
    if pasta not in _indice:
        idx = {}
        for f in pathlib.Path(PROF, pasta).glob('*.json'):
            try:
                d = json.load(open(f, encoding='utf-8'))
                idx[d.get('name', f.stem)] = d
            except Exception:
                pass
        _indice[pasta] = idx
    return _indice[pasta]


def resolver(pasta, nome):
    """Achata a cadeia 'inherits' do perfil (o CLI nao faz isso sozinho)."""
    idx = _carregar_indice(pasta)
    cadeia, n = [], nome
    while n:
        d = idx[n]; cadeia.append(d); n = d.get('inherits')
    final = {}
    for d in reversed(cadeia):
        final.update(d)
    final.pop('inherits', None)
    final['name'] = nome
    final['from'] = 'system'
    return final


def salvar(d, nome):
    arq = TMP / nome
    json.dump(d, open(arq, 'w', encoding='utf-8'), indent=1)
    return str(arq)


def perfis(imp, camada):
    i = IMPRESSORAS[imp]
    maq = resolver('machine', i['maq'])
    proc = resolver('process', i[camada])
    h = '0.12' if camada == 'p12' else '0.2'
    proc.update(layer_height=h, initial_layer_print_height=h)
    fil = resolver('filament', i['fil'])
    return (salvar(maq, f'maq_{imp}.json'), salvar(proc, f'proc_{imp}_{camada}.json'), salvar(fil, f'fil_{imp}.json'))


def fatiar(entradas, imp, camada, outdir, export=None):
    maq, proc, fil = perfis(imp, camada)
    cmd = [EXE, '--arrange', '1', '--slice', '0', '--outputdir', str(outdir),
           '--load-settings', f'{maq};{proc}', '--load-filaments', fil]
    if export:
        cmd += ['--export-3mf', export]
    r = subprocess.run(cmd + entradas, capture_output=True, text=True, timeout=600)
    return r.returncode


def inserir_pausas(arq3mf, pausas):
    """Grava Metadata/custom_gcode_per_layer.xml (pausa M400 U1 = 'Adicionar pausa' do Bambu Studio)."""
    if not pausas:
        return
    linhas = ''.join(f'<layer top_z="{z}" type="1" extruder="1" color="{c}" extra="" gcode="M400 U1"/>\n' for z, c in pausas)
    xml = ('<?xml version="1.0" encoding="utf-8"?>\n<custom_gcodes_per_layer>\n<plate>\n<plate_info id="1"/>\n'
           + linhas + '<mode value="SingleExtruder"/>\n</plate>\n</custom_gcodes_per_layer>\n')
    tmp = str(arq3mf) + '.tmp'
    with zipfile.ZipFile(arq3mf) as zi, zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zo:
        for item in zi.infolist():
            if item.filename != 'Metadata/custom_gcode_per_layer.xml':
                zo.writestr(item, zi.read(item.filename))
        zo.writestr('Metadata/custom_gcode_per_layer.xml', xml)
    os.replace(tmp, arq3mf)


relatorio = []
for nome, (camada, por_imp, pausas) in TRABALHOS.items():
    for imp, entradas in por_imp.items():
        base = f'Reprisa-{nome}-{imp}'
        od = TMP / base
        rc = fatiar(entradas, imp, camada, od, export=base + '.3mf')
        arq = od / (base + '.3mf')
        if rc != 0 or not arq.exists():
            relatorio.append(f'{base}: FALHOU ao fatiar (rc={rc})'); continue
        inserir_pausas(arq, pausas)
        # confere: fatia o 3MF final e procura as pausas no G-code
        od2 = TMP / (base + '_conf')
        rc2 = subprocess.run([EXE, '--slice', '0', '--outputdir', str(od2), str(arq)],
                             capture_output=True, text=True, timeout=600).returncode
        gcs = list(od2.glob('plate_*.gcode'))
        txt = gcs[0].read_text(errors='ignore') if gcs else ''
        tempo = (re.search(r'total estimated time: ([^\n]+)', txt) or [None, '?'])[1]
        comp = float((re.search(r'total filament length \[mm\] : ([\d.]+)', txt) or [None, 0])[1])
        g = comp * 3.1416 * 0.875 ** 2 * 1.24e-3
        linhas = txt.splitlines()
        achadas = []
        for k, ln in enumerate(linhas):
            if ln.startswith('; PAUSE_PRINTING'):
                z = next((float(l.split(':')[1]) for l in reversed(linhas[max(0, k - 40):k]) if l.startswith('; Z_HEIGHT:')), None)
                tem_cmd = any(l.strip().startswith('M400 U1') for l in linhas[k:k + 6])
                achadas.append((z, tem_cmd))
        area = (re.search(r'; printable_area = ([^\n]+)', txt) or [None, '?'])[1]
        inicio_ok = 'M1002' in txt[:200000]  # o start G-code oficial da Bambu usa M1002
        esperadas = [p[0] for p in pausas]
        ok = [round(a[0], 2) for a in achadas] == esperadas and all(a[1] for a in achadas) and inicio_ok
        shutil.copy(arq, SAIDA / arq.name)
        relatorio.append(f'{base}: {len(entradas)} peca(s) | {tempo} | ~{g:.0f} g | mesa {area} | start oficial={inicio_ok} | '
                         f'pausas {achadas} (esperado {esperadas}) -> {"OK" if ok else "CONFERIR"}')
print('\n'.join(relatorio))
