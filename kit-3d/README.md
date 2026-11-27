# Reprisa · Kit Disquetes Porta-Copos

Kit de decoração retrô impresso em 3D para a loja **Reprisa** (réplicas de objetos dos anos 80 e 90):
6 disquetes porta-copos com etiquetas de paródia de jogos clássicos, guardados numa caixa com o sol poente da marca.

Tudo foi **modelado por código** (Python) e **validado virtualmente** antes de gastar filamento: encaixes, colisões, estabilidade e fatiamento no Bambu Studio.

![Caixa Reprisa com os disquetes](saida2/render-caixa-lisa-frente.png)

| | |
|---|---|
| ![Sol listrado na lateral](saida2/render-caixa-lisa-lado.png) | ![Disquete com lâmina e etiqueta separadas](saida2/render-disquete-explodido.png) |

![Etiquetas de paródia](saida/previa-etiquetas.png)

## O kit
| Peça | Medida | Como é feita |
|---|---|---|
| Disquete porta-copos | 90 × 94 × 3,2 mm (tamanho real de um disquete 3,5") | corpo + lâmina colada |
| Lâmina (shutter) | 38 × 32 × 1,4 mm | peça separada, com a janelinha |
| Etiquetas (8 títulos) | 72 × 54 × 0,6 mm | 2 cores por pausa; encaixam no rebaixo de 0,64 mm |
| Caixa para 12 disquetes | 98 × 50 × 52 mm | lisa, com rebaixos de 1 mm |
| Sol poente | 4 listras | uma peça por cor, coladas na lateral |
| Logo Reprisa | 64 × 15 mm | fonte Monoton, igual ao site; 2 cores (pausa ou AMS) |

Títulos das etiquetas: *Príncipe da Persiana · O Segredo da Ilha do Mico · Mortal Kombi · Street Fofoca II · Top Gol 1.0 · Come-Come do Rodízio · Tetrix da Mudança · Discada 56K* — editora fictícia "Reprisa Soft".

## Pronto para imprimir
`saida_projeto/` tem **um projeto Bambu Studio por impressora**, com todas as placas dentro, perfis oficiais e pausas de troca de filamento já configuradas:
- `Reprisa-Kit-A1.3mf` — 10 placas
- `Reprisa-Kit-A1mini.3mf` — 10 placas

Kit completo na A1: ~5 h 30 min e ~190 g de PLA.

## Como foi feito
| Script | O que faz |
|---|---|
| `disquete.py` | ajusta o disquete base para 90 × 94 × 3,2 mm |
| `reprisa_kit.py` | gera as 8 etiquetas (texto → polígonos → extrusão em 2 alturas) |
| `kit_v2.py` | caixa com rebaixos, sol em 4 listras, logo, lâmina separada do corpo |
| `teste_encaixe.py`, `teste_v2.py` | testes virtuais: folgas (0,15 mm), colisão dos 12 disquetes, estabilidade |
| `projeto_3mf.py` | monta o 3MF multi-placa, fatia pelo Bambu Studio e confere cada placa no G-code |

Técnicas: `trimesh` + `manifold3d` (booleanas), `shapely` (polígonos e folgas), `matplotlib` (texto em vetor), CLI do Bambu Studio (fatiamento e validação).

```
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
python kit_v2.py && python teste_v2.py && python projeto_3mf.py
```

## Créditos e licenças
- Corpo do disquete baseado em [Floppy disk coaster no AMS](https://makerworld.com/pt/models/726284-floppy-disk-coaster-no-ams), de **NOT a lizard** — domínio público (CC0).
- Caixa, sol, lâmina, logo e etiquetas: design próprio Reprisa.
- Fontes ([Google Fonts](https://fonts.google.com)): Monoton, Press Start 2P, Bungee, Righteous, Rubik Mono One, VT323 (SIL OFL 1.1) e Permanent Marker (Apache 2.0).
- Os títulos das etiquetas são paródias; não usam logos nem nomes oficiais.
