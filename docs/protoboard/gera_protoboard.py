#!/usr/bin/env python3
"""Gera protoboard.svg: o conversor Buck completo numa protoboard dupla EPB0056.

Placa S (esquerda) = lado de sinal: Black Pill (fileiras 1-20) e CCS no LM324.
Placa P (direita)  = lado de potencia: L7805, acionamento (6N137, Q1, Q2),
                     IRF9530, FCH20A20, indutor, capacitores, saida e divisor.

O script tambem confere o desenho: monta os nos eletricos (fileiras de 5
furos, trilhos e fios) e verifica se cada pino caiu no no certo, se cada
furo recebe uma perna so e se nenhum corpo de peca ou fio deitado passa
por cima de um furo ocupado.  Uso:  python3 gera_protoboard.py
"""
import math
import os
import sys

U = 18.0                     # passo de 2,54 mm em pixels
NROWS = 63
COLX = {'L1': 1.0, 'L2': 2.0, 'a': 3.6, 'b': 4.6, 'c': 5.6, 'd': 6.6, 'e': 7.6,
        'f': 10.6, 'g': 11.6, 'h': 12.6, 'i': 13.6, 'j': 14.6, 'R1': 16.2, 'R2': 17.2}
CANAL = 9.1                  # centro do canal (e -> f = 3 passos, 0,3")
BOARD_W = 18.2
X0 = {'S': 290.0, 'P': 290.0 + (BOARD_W + 0.3) * U}
Y0 = 175.0
RAILS = ('L1', 'L2', 'R1', 'R2')


def rail_has_hole(row):
    return row % 6 != 0


def parse(h):
    """'P:c25' ou 'P:L2@7' -> (placa, coluna, fileira)."""
    b, rest = h.split(':')
    if '@' in rest:
        c, r = rest.split('@')
    else:
        c, r = rest[0], rest[1:]
    return (b, c, int(r))


def xy(h):
    if isinstance(h, tuple) and h[0] == 'ext':
        return h[1], h[2]
    b, c, r = parse(h)
    return X0[b] + COLX[c] * U, Y0 + (r - 0.5) * U


def node_of(h):
    b, c, r = parse(h)
    if c in RAILS:
        return (b, 'rail', c)
    return (b, r, 'L' if c in 'abcde' else 'R')


# --------------------------------------------------------------------------
# Redes esperadas: o nome de rede de cada pino e o que o verificador confere
# --------------------------------------------------------------------------
parts = []      # dict(nome, tipo, pinos=[(furo, rede, rotulo)], ...)
wires = []      # dict(tipo='nu'|'jumper', a, b, rede, cor)
ext_pins = {}   # pinos fora da placa: nome -> (x, y, rede)


def part(nome, tipo, pinos, **kw):
    parts.append(dict(nome=nome, tipo=tipo, pinos=pinos, **kw))


def R(nome, val, h1, n1, h2, n2, **kw):
    part(nome, 'R', [(h1, n1, ''), (h2, n2, '')], val=val, **kw)


def C(nome, val, h1, n1, h2, n2, tipo='Cc', **kw):
    part(nome, tipo, [(h1, n1, '+' if tipo == 'Ce' else ''), (h2, n2, '-' if tipo == 'Ce' else '')], val=val, **kw)


def nu(a, b, rede):
    wires.append(dict(tipo='nu', a=a, b=b, rede=rede))


def J(a, b, rede, cor, curva=0.25, ponto_unico=False, ctrl=None):
    wires.append(dict(tipo='jumper', a=a, b=b, rede=rede, cor=cor, curva=curva, ponto_unico=ponto_unico, ctrl=ctrl))


# Cores dos jumpers
COR = {'E': '#d62728', 'GNDP': '#222222', 'GNDS': '#1f5fbf', 'V5': '#ff8c00', 'V5U': '#e377c2',
       'V33': '#c9a300', 'PA8': '#2ca02c', 'PA1': '#17becf', 'SINAL': '#9467bd', 'POT': '#8c564b'}

# ======================= PLACA P (potencia) ================================
# Trilhos: L1 = terra de potencia, L2 = E, R1 = +5 V do L7805, R2 = terra de potencia
# --- L7805 e capacitores (fileiras 2 a 5) ---
part('U1', 'TO220', [('P:c2', 'E', '1 IN'), ('P:c3', 'GNDP', '2 GND'), ('P:c4', 'V5', '3 OUT')],
     val='L7805', lado='dir')
nu('P:a2', 'P:L2@2', 'E')
nu('P:a3', 'P:L1@3', 'GNDP')
nu('P:a5', 'P:L1@5', 'GNDP')
C('C3', '10 uF', 'P:b2', 'E', 'P:b3', 'GNDP', tipo='Ce', etq='esq')
C('C4', '100 nF', 'P:d2', 'E', 'P:d3', 'GNDP')
C('C5', '10 uF', 'P:b4', 'V5', 'P:b5', 'GNDP', tipo='Ce', etq='esq')
C('C6', '100 nF', 'P:d4', 'V5', 'P:d5', 'GNDP')
nu('P:e4', 'P:f4', 'V5')
nu('P:j4', 'P:R1@4', 'V5')

# --- 6N137 (fileiras 8 a 11, atravessando o canal) ---
part('U2', 'DIP', [('P:e8', 'NC1', '1'), ('P:e9', 'LEDA', '2'), ('P:e10', 'GNDS', '3'), ('P:e11', 'NC4', '4'),
                   ('P:f11', 'GNDP', '5'), ('P:f10', 'OPTO6', '6'), ('P:f9', 'V5', '7'), ('P:f8', 'V5', '8')],
     val='6N137')
R('R_LED', '180', 'P:b9', 'LEDA', 'P:b13', 'PA8', etq='esq')
R('R_PD', '10k', 'P:d10', 'GNDS', 'P:d13', 'PA8')
nu('P:j8', 'P:R1@8', 'V5')
nu('P:j9', 'P:R1@9', 'V5')
nu('P:j11', 'P:R2@11', 'GNDP')
C('C7', '100 nF', 'P:g8', 'V5', 'P:g11', 'GNDP')
R('R_P', '1k', 'P:i4', 'V5', 'P:i10', 'OPTO6')
R('R_1', '4k7', 'P:h10', 'OPTO6', 'P:h16', 'Q1B')

# --- Q1 (lado direito) ---
part('Q1', 'TO92', [('P:i15', 'Q1C', 'C'), ('P:i16', 'Q1B', 'B'), ('P:i17', 'GNDP', 'E')], val='BC547', lado='dir')
R('R_P2', '1k', 'P:g15', 'Q1C', 'P:g21', 'V5')
R('R_BE1', '10k', 'P:f16', 'Q1B', 'P:f22', 'GNDP')
nu('P:j17', 'P:R2@17', 'GNDP')
nu('P:j21', 'P:R1@21', 'V5')
nu('P:j22', 'P:R2@22', 'GNDP')
R('R_B', '2k2', 'P:f15', 'Q1C', 'P:c20', 'Q2B')

# --- Q2, gate, MOSFET, diodo (lado esquerdo) ---
part('Q2', 'TO92', [('P:b19', 'Q2C', 'C'), ('P:b20', 'Q2B', 'B'), ('P:b21', 'GNDP', 'E')], val='BC547', lado='esq')
R('R_BE2', '10k', 'P:a20', 'Q2B', 'P:L1@20', 'GNDP')
nu('P:a21', 'P:L1@21', 'GNDP')
R('R_C', '1k2', 'P:e19', 'Q2C', 'P:e25', 'GATE')
nu('P:a22', 'P:L2@22', 'E')
R('R_GS', '1k5', 'P:b22', 'E', 'P:b25', 'GATE', etq='esq')
part('DZ', 'Z', [('P:d22', 'E', 'K'), ('P:d25', 'GATE', 'A')], val='zener 15 V')
part('Q3', 'TO220', [('P:c25', 'GATE', '1 G'), ('P:c26', 'SW', '2 D'), ('P:c27', 'E', '3 S')],
     val='IRF9530', lado='esq')
nu('P:a27', 'P:L2@27', 'E')
nu('P:a28', 'P:L1@28', 'GNDP')
C('C1', '470 uF 50 V', 'P:b27', 'E', 'P:b28', 'GNDP', tipo='Ce', grande=True, etq='esq')
C('C2', '1 uF', 'P:d27', 'E', 'P:d28', 'GNDP')
nu('P:e26', 'P:e30', 'SW')
part('D1', 'TO220', [('P:c29', 'GNDP', '1 A'), ('P:c30', 'SW', '2 K'), ('P:c31', 'GNDP', '3 A')],
     val='FCH20A20', lado='esq')
nu('P:a29', 'P:L1@29', 'GNDP')
nu('P:a31', 'P:L1@31', 'GNDP')

# --- Indutor na placa (pinos a 0,3" atravessando o canal, corpo 6 x 5 furos) ---
cobre_L = [f'P:{c}{r}' for r in range(33, 39) for c in 'defg' if (c, r) not in (('e', 33), ('f', 33))]
part('L1', 'IND', [('P:e33', 'SW', '1'), ('P:f33', 'VO', '2')], val='17,71 mH', cobre=cobre_L)
nu('P:b30', 'P:b33', 'SW')
nu('P:j33', 'P:j40', 'VO')

# --- Saida: C de saida, carga, divisor (fileiras 40 a 47) ---
nu('P:e40', 'P:f40', 'VO')
nu('P:e41', 'P:f41', 'GOUT')
C('C8', '4,7 uF', 'P:g40', 'VO', 'P:g41', 'GOUT', tipo='Ce', etq='cima')
C('C9', '1 uF', 'P:h40', 'VO', 'P:h41', 'GOUT', etq='baixo')
nu('P:j41', 'P:R2@41', 'GOUT')
R('R1a', '10k', 'P:d40', 'VO', 'P:d44', 'DIVM')
R('R1b', '1k', 'P:c44', 'DIVM', 'P:c47', 'VDIV')
R('R2', '1k', 'P:a41', 'GOUT', 'P:a47', 'VDIV')

# Fora da placa, a direita: resistor de carga (10 W esquenta)
XR = X0['P'] + BOARD_W * U + 40
ext_pins['RL.1'] = (XR + 40, Y0 + 46 * U, 'VO')
ext_pins['RL.2'] = (XR + 150, Y0 + 46 * U, 'GOUT')
J(('ext',) + ext_pins['RL.1'][:2], 'P:i40', 'VO', COR['POT'], -0.2)
J(('ext',) + ext_pins['RL.2'][:2], 'P:i41', 'GOUT', COR['GNDP'], -0.25)

# Trilhos de terra de potencia unidos e fonte de bancada nos bornes
POST = {'Va': (X0['P'] + 6 * U, 105), 'Vb': (X0['P'] + 10.5 * U, 105), 'GND': (X0['P'] + 15 * U, 105)}
ext_pins['Va'] = (POST['Va'][0], POST['Va'][1], 'E')
ext_pins['GNDpost'] = (POST['GND'][0], POST['GND'][1], 'GNDP')
J(('ext',) + POST['Va'], 'P:L2@1', 'E', COR['E'], 0.2)
J(('ext',) + POST['GND'], 'P:R2@1', 'GNDP', COR['GNDP'], -0.15)
J('P:R2@62', 'P:L1@62', 'GNDP', COR['GNDP'], 0.12)
J('P:L1@1', 'P:R2@2', 'GNDP', COR['GNDP'], -0.12)

# ======================= PLACA S (sinal) ===================================
# Trilhos: L1 = terra de sinal, L2 = 3,3 V, R1 = 5 V do USB, R2 = terra de sinal
# LM324 girado 180 graus (chanfro para baixo): pinos 1-7 na direita, 8-14 na esquerda
lm = [('S:f42', 'OUTA', '1'), ('S:f41', 'SUBN', '2'), ('S:f40', 'SUBP', '3'), ('S:f39', 'V5U', '4'),
      ('S:f38', 'SKP', '5'), ('S:f37', 'OUTB', '6'), ('S:f36', 'OUTB', '7'),
      ('S:e36', 'OUTC', '8'), ('S:e37', 'OFFN', '9'), ('S:e38', 'OFFP', '10'), ('S:e39', 'GNDS', '11'),
      ('S:e40', 'GNDS', '12'), ('S:e41', 'DOUT', '13'), ('S:e42', 'DOUT', '14')]
part('U3', 'DIP', lm, val='LM324', girado=True, etq_y=0.2)
nu('S:j39', 'S:R1@39', 'V5U')
nu('S:a39', 'S:L1@39', 'GNDS')
nu('S:a40', 'S:L1@40', 'GNDS')
C('C10', '100 nF', 'S:d39', 'GNDS', 'S:g39', 'V5U', sobre_ci=True)
nu('S:d41', 'S:d42', 'DOUT')
nu('S:g36', 'S:g37', 'OUTB')

# Sallen-Key (acima do CI, lado direito)
R('Rsk2', '1k5', 'S:h38', 'SKP', 'S:h33', 'SKX')
C('C_1', '220 nF', 'S:i33', 'SKX', 'S:i36', 'OUTB', tipo='Cf')
C('C_2', '22 nF', 'S:j38', 'SKP', 'S:R2@38', 'GNDS', tipo='Cf')
R('Rsk1', '1k5', 'S:g29', 'OUTA', 'S:g33', 'SKX')

# Subtrator (abaixo do CI, lado direito)
R('Rb', '100k', 'S:h40', 'SUBP', 'S:R2@40', 'GNDS')
R('Ra', '100k', 'S:g40', 'SUBP', 'S:g46', 'VDIV', etq='baixo')
R('Rf', '100k', 'S:j41', 'SUBN', 'S:j45', 'OUTA')
R('Ri3', '82', 'S:h41', 'SUBN', 'S:h44', 'RIN2')
nu('S:i42', 'S:i45', 'OUTA')
R('Ri2', '820', 'S:f44', 'RIN2', 'S:f48', 'RIN1', etq='esq')
R('Ri1', '100k', 'S:h48', 'RIN1', 'S:h52', 'GNDP')
J('S:h45', 'S:f29', 'OUTA', COR['SINAL'], 0.35)

# Offset (acima do CI, lado esquerdo)
nu('S:a23', 'S:L2@23', 'V33')
R('Rx1', '6k8', 'S:d23', 'V33', 'S:d27', 'RXM')
R('Rx2', '680', 'S:c27', 'RXM', 'S:c31', 'OFFREF')
nu('S:a25', 'S:L1@25', 'GNDS')
R('Ry', '1k', 'S:b25', 'GNDS', 'S:b31', 'OFFREF')
R('Rb1', '8k2', 'S:a31', 'OFFREF', 'S:a35', 'RBM')
R('Rb2', '820', 'S:b35', 'RBM', 'S:b38', 'OFFP')
R('Rf2', '10k', 'S:c33', 'OUTC', 'S:c37', 'OFFN')
nu('S:d33', 'S:d36', 'OUTC')
R('Ri4', '10k', 'S:a37', 'OFFN', 'S:L1@37', 'GNDS')
R('Ra2', '10k', 'S:c38', 'OFFP', 'S:c43', 'OUTB')
J('S:j36', 'S:a43', 'OUTB', COR['SINAL'], -0.3)
R('R100', '100', 'S:e29', 'PA1', 'S:e33', 'OUTC')

# Terra de sinal: os dois trilhos unidos
J('S:L1@62', 'S:R2@62', 'GNDS', COR['GNDS'], 0.12)

# ======================= Ligacoes entre placas =============================
J('S:R2@10', 'P:a10', 'GNDS', COR['GNDS'], -0.4)                     # catodo do LED do 6N137
J('S:R2@41', 'P:c41', 'GNDS', COR['GNDS'], -0.25, ponto_unico=True)  # ponto unico
J('P:b41', 'S:j52', 'GNDP', COR['GNDP'], 0.3)                        # fio do terra de potencia ao Ri
J('P:b47', 'S:j46', 'VDIV', COR['SINAL'], 0.3)                       # ponto medio do divisor ao Ra

# ======================= Black Pill na placa S ==============================
# USB-C para cima (para fora da placa), pinos nas colunas c e g (fileiras a 0,6")
BP_ESQ = ['B12', 'B13', 'B14', 'B15', 'A8', 'A9', 'A10', 'A11', 'A12', 'A15',
          'B3', 'B4', 'B5', 'B6', 'B7', 'B8', 'B9', '5V', 'G', '3V3']
BP_DIR = ['VB', 'C13', 'C14', 'C15', 'R', 'A0', 'A1', 'A2', 'A3', 'A4',
          'A5', 'A6', 'A7', 'B0', 'B1', 'B2', 'B10', '3V3', 'G', '5V']
BP_REDE_ESQ = {'A8': 'PA8', 'A9': 'PA9', 'G': 'GNDS', '3V3': 'V33'}
BP_REDE_DIR = {'A1': 'PA1', 'G': 'GNDS', '5V': 'V5U'}
bp = []
for k, n in enumerate(BP_ESQ):
    bp.append((f'S:c{k + 1}', BP_REDE_ESQ.get(n, f'NC_{n}e'), n))
for k, n in enumerate(BP_DIR):
    bp.append((f'S:g{k + 1}', BP_REDE_DIR.get(n, f'NC_{n}d'), n))
cobre_bp = [f'S:{c}{r}' for r in range(1, 21) for c in 'bcdefgh' if c not in 'cg']
part('BP', 'BP', bp, val='Black Pill F411', cobre=cobre_bp)
nu('S:a19', 'S:L1@19', 'GNDS')
nu('S:a20', 'S:L2@20', 'V33')
nu('S:i19', 'S:R2@19', 'GNDS')
nu('S:j20', 'S:R1@20', 'V5U')
J('S:j7', 'S:a29', 'PA1', COR['PA1'], ctrl='S:j34')  # contorna o Black Pill pela direita
J('S:a5', 'P:a13', 'PA8', COR['PA8'], ctrl='S:f1')  # passa por cima, longe do rotulo A1

# Filtro RC da referencia (PA9), so para ver o Sinal 1 no osciloscopio (bloco 5 da bancada).
# Usa as pecas que sobram do carrinho: 15k, 10 nF (103), 150k, 1 nF (102).
J('S:a6', 'S:a53', 'PA9', COR['SINAL'], ctrl='S:L2@30')
R('Rr1', '15k', 'S:b53', 'PA9', 'S:b57', 'REFX')
C('Cr1', '10 nF', 'S:c57', 'REFX', 'S:c59', 'GNDS', tipo='Cf', etq='esq')
nu('S:a59', 'S:L1@59', 'GNDS')
R('Rr2', '150k', 'S:d57', 'REFX', 'S:d61', 'REFY')
C('Cr2', '1 nF', 'S:b61', 'REFY', 'S:b59', 'GNDS', tipo='Cf')


# ==========================================================================
# Verificacao
# ==========================================================================
def verifica():
    erros = []
    usados = {}

    def usa(h, quem):
        if isinstance(h, tuple):
            return
        b, c, r = parse(h)
        if c in RAILS and not rail_has_hole(r):
            erros.append(f'{quem}: {h} cai num vao do trilho')
        if h in usados:
            erros.append(f'furo {h} usado por {usados[h]} e {quem}')
        usados[h] = quem

    for p in parts:
        for h, rede, _ in p['pinos']:
            usa(h, p['nome'])
    for k, w in enumerate(wires):
        usa(w['a'], f"fio{k}({w['rede']})")
        usa(w['b'], f"fio{k}({w['rede']})")

    # Corpos grandes (indutor, Black Pill) tapam furos: nada pode usar esses furos
    cobertos = {}
    for p in parts:
        for h in p.get('cobre', []):
            cobertos[h] = p['nome']
            if h in usados:
                erros.append(f"{h} ({usados[h]}) fica embaixo de {p['nome']}")

    # Corpos deitados e fios nus nao podem passar sobre furos ocupados ou tapados
    def furos_sob(a, b):
        (x1, y1), (x2, y2) = xy(a), xy(b)
        sob = set()
        n = int(max(abs(x2 - x1), abs(y2 - y1)) / (U / 4)) + 2
        for k in range(1, n):
            t = k / n
            x, y = x1 + (x2 - x1) * t, y1 + (y2 - y1) * t
            for h in list(usados) + list(cobertos):
                hx, hy = xy(h)
                if math.hypot(hx - x, hy - y) < 0.35 * U and h not in (a, b):
                    sob.add(h)
        return sob

    for p in parts:
        if p['tipo'] in ('R', 'Z', 'Cf', 'Cc') and len(p['pinos']) == 2 and not p.get('sobre_ci'):
            a, b = p['pinos'][0][0], p['pinos'][1][0]
            for h in furos_sob(a, b):
                erros.append(f"corpo de {p['nome']} passa sobre {h} ({usados.get(h) or cobertos[h]})")
    for w in wires:
        if w['tipo'] == 'nu':
            for h in furos_sob(w['a'], w['b']):
                erros.append(f"fio nu {w['a']}-{w['b']} passa sobre {h} ({usados.get(h) or cobertos[h]})")

    # Nos eletricos
    pai = {}

    def acha(x):
        pai.setdefault(x, x)
        while pai[x] != x:
            pai[x] = pai[pai[x]]
            x = pai[x]
        return x

    def une(x, y):
        pai[acha(x)] = acha(y)

    def no(h):
        if isinstance(h, tuple):
            for k, v in ext_pins.items():
                if abs(v[0] - h[1]) < 1e-6 and abs(v[1] - h[2]) < 1e-6:
                    return ('ext', k)
            raise ValueError(f'ponto externo sem pino: {h}')
        return node_of(h)

    redes_pino = []
    for p in parts:
        for h, rede, rot in p['pinos']:
            redes_pino.append((no(h), rede, f"{p['nome']}.{rot or h}"))
    for k, (x, y, rede) in ext_pins.items():
        redes_pino.append((('ext', k), rede, k))
    ponto = None
    for w in wires:
        if w.get('ponto_unico'):
            ponto = (no(w['a']), no(w['b']))
            continue
        une(no(w['a']), no(w['b']))
    # GOUT e terra de potencia sao o mesmo no pelo trilho: trata como GNDP
    equiv = {'GOUT': 'GNDP'}
    rede_do_grupo = {}
    for n, rede, quem in redes_pino:
        rede = equiv.get(rede, rede)
        g = acha(n)
        if rede.startswith('NC'):
            continue
        if g in rede_do_grupo and rede_do_grupo[g][0] != rede:
            erros.append(f'curto: {quem} ({rede}) no mesmo no que {rede_do_grupo[g][1]} ({rede_do_grupo[g][0]})')
        rede_do_grupo.setdefault(g, (rede, quem))
    grupos_da_rede = {}
    for g, (rede, quem) in rede_do_grupo.items():
        grupos_da_rede.setdefault(rede, []).append(quem)
    for n, rede, quem in redes_pino:
        rede = equiv.get(rede, rede)
        if rede.startswith('NC'):
            continue
        gs = {acha(n2) for n2, r2, _ in redes_pino if equiv.get(r2, r2) == rede}
        if len(gs) > 1:
            erros.append(f'rede {rede} partida em {len(gs)} pedacos (ex.: {quem})')
            break
    # Ponto unico: liga GNDS ao no do negativo do C de saida
    if ponto:
        ga, gb = acha(ponto[0]), acha(ponto[1])
        ra = rede_do_grupo.get(ga, ('?',))[0]
        rb = rede_do_grupo.get(gb, ('?',))[0]
        if {ra, rb} != {'GNDS', 'GNDP'}:
            erros.append(f'ponto unico liga {ra} a {rb}')
        if acha(node_of('P:g41')) != gb:
            erros.append('ponto unico nao chega na fileira do negativo do C de saida')
    # Redes partidas (mensagem unica por rede)
    vistos = set()
    for n, rede, quem in redes_pino:
        rede = equiv.get(rede, rede)
        if rede.startswith('NC') or rede in vistos:
            continue
        vistos.add(rede)
        gs = {acha(n2) for n2, r2, _ in redes_pino if equiv.get(r2, r2) == rede}
        if len(gs) > 1:
            membros = {}
            for n2, r2, q2 in redes_pino:
                if equiv.get(r2, r2) == rede:
                    membros.setdefault(acha(n2), []).append(q2)
            erros.append(f'rede {rede} partida: ' + ' | '.join(', '.join(v) for v in membros.values()))
    return sorted(set(erros))


# ==========================================================================
# Desenho
# ==========================================================================
NOME_REDE = {'E': 'E (18-30 V)', 'GNDP': 'terra de potencia', 'GNDS': 'terra de sinal', 'V5': '+5 V (L7805)',
             'V5U': '+5 V (USB)', 'V33': '+3,3 V'}
TRILHO = {('P', 'L1'): 'GNDP', ('P', 'L2'): 'E', ('P', 'R1'): 'V5', ('P', 'R2'): 'GNDP',
          ('S', 'L1'): 'GNDS', ('S', 'L2'): 'V33', ('S', 'R1'): 'V5U', ('S', 'R2'): 'GNDS'}
COR_TRILHO = {'GNDP': '#222', 'GNDS': '#1f5fbf', 'E': '#d62728', 'V5': '#ff8c00', 'V5U': '#e377c2', 'V33': '#c9a300'}
FAIXAS = {'0': '#000', '1': '#8b4513', '2': '#e00', '3': '#f80', '4': '#ee0', '5': '#0a0', '6': '#00e',
          '7': '#90e', '8': '#888', '9': '#fff'}


def cores_resistor(val):
    mult = {'k': 1e3, 'M': 1e6}
    s = val
    v = None
    for m, f in mult.items():
        if m in s:
            a, b = s.split(m)
            v = float(a + ('.' + b if b else '')) * f
    if v is None:
        v = float(s)
    exp = int(math.floor(math.log10(v))) - 1
    dig = f'{int(round(v / 10 ** exp)):02d}'
    return [FAIXAS[dig[0]], FAIXAS[dig[1]], FAIXAS[str(exp)] if exp >= 0 else '#d4af37']


out = []


def add(s):
    out.append(s)


def texto(x, y, s, tam=9, cor='#111', anc='middle', peso='normal', rot=0, fundo=False):
    tr = f' transform="rotate({rot} {x:.1f} {y:.1f})"' if rot else ''
    if fundo:
        w = len(s) * tam * 0.56 + 4
        add(f'<rect x="{x - (w / 2 if anc == "middle" else (0 if anc == "start" else w)):.1f}" y="{y - tam * 0.85:.1f}" '
            f'width="{w:.1f}" height="{tam * 1.15:.1f}" rx="2" fill="#fff" fill-opacity="0.85"{tr}/>')
    add(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{tam}" fill="{cor}" text-anchor="{anc}" '
        f'font-weight="{peso}"{tr}>{s}</text>')


def desenha_placas():
    H = Y0 + NROWS * U + 150
    add(f'<rect x="{X0["S"] - 18}" y="68" width="{2 * BOARD_W * U + 0.3 * U + 36}" height="{H - 68}" rx="14" fill="#141414"/>')
    texto(X0['S'] + 30, 115, 'EPB0056', 26, '#fff', 'start', 'bold')
    for k, (x, y) in POST.items():
        add(f'<circle cx="{x}" cy="{y}" r="11" fill="#eee" stroke="#999"/>')
        texto(x, y - 17, {'Va': 'Va', 'Vb': 'Vb', 'GND': 'GND'}[k], 10, '#bbb')
    texto(POST['Va'][0] - 16, POST['Va'][1] + 4, '+E', 10, '#ff6b6b', 'end', 'bold')
    texto(POST['GND'][0] + 16, POST['GND'][1] + 4, '− E', 10, '#ddd', 'start', 'bold')
    for b in ('S', 'P'):
        x0 = X0[b]
        y1, y2 = Y0 - 0.6 * U, Y0 + (NROWS + 0.1) * U
        for c0, c1 in (('L1', 'L2'), ('a', 'e'), ('f', 'j'), ('R1', 'R2')):
            xa = x0 + (COLX[c0] - 0.6) * U
            xb = x0 + (COLX[c1] + 0.6) * U
            add(f'<rect x="{xa:.1f}" y="{y1:.1f}" width="{xb - xa:.1f}" height="{y2 - y1:.1f}" rx="3" fill="#f4f4f0" stroke="#ccc"/>')
        for c in ('L1', 'L2', 'R1', 'R2'):
            rede = TRILHO[(b, c)]
            xx = x0 + COLX[c] * U
            add(f'<line x1="{xx:.1f}" y1="{y1 + 4:.1f}" x2="{xx:.1f}" y2="{y2 - 4:.1f}" stroke="{COR_TRILHO[rede]}" '
                f'stroke-width="5" stroke-opacity="0.18"/>')
        for r in range(1, NROWS + 1):
            for c, cx in COLX.items():
                if c in RAILS and not rail_has_hole(r):
                    continue
                x, y = x0 + cx * U, Y0 + (r - 0.5) * U
                add(f'<rect x="{x - 2.2:.1f}" y="{y - 2.2:.1f}" width="4.4" height="4.4" fill="#555"/>')
            if r % 5 == 0 or r == 1:
                texto(x0 + CANAL * U, Y0 + (r - 0.5) * U + 3, str(r), 7, '#999')
        for c in 'abcdefghij':
            texto(x0 + COLX[c] * U, Y0 - 0.9 * U, c, 8, '#bbb')
        nome = 'PLACA S — SINAL' if b == 'S' else 'PLACA P — POTÊNCIA'
        texto(x0 + BOARD_W * U / 2, Y0 - 34, nome, 12, '#fff', peso='bold')
        # rotulos dos trilhos (embaixo da placa)
        for c in ('L1', 'L2', 'R1', 'R2'):
            rede = TRILHO[(b, c)]
            xx = x0 + COLX[c] * U
            texto(xx + 3, y2 + 8, NOME_REDE[rede], 8, COR_TRILHO[rede] if rede != 'GNDP' else '#ddd', 'start', 'bold', rot=90)


REGIOES = [  # (placa, col0, fil0, col1, fil1, cor, numero, descricao)
    ('P', 'a', 2, 'f', 5, '#ff8c00', '1', 'L7805 e capacitores (bloco 1)'),
    ('P', 'a', 8, 'j', 22, '#2ca02c', '2', '6N137, Q1, Q2, gate (bloco 2)'),
    ('P', 'a', 22, 'e', 31, '#d62728', '3', 'IRF9530, FCH20A20, 470 µF (bloco 3)'),
    ('P', 'a', 33, 'j', 47, '#8c564b', '4', 'Indutor, C de saída, carga, divisor (3 e 4a)'),
    ('S', 'a', 1, 'j', 20, '#0b3d91', '5', 'Black Pill: 5 V, 3,3 V, GND, PA1, PA8 (bloco 5)'),
    ('S', 'a', 23, 'e', 43, '#17becf', '6', 'Offset 0,39 V (LM324 C) e saída PA1'),
    ('S', 'f', 29, 'j', 38, '#9467bd', '7', 'Sallen-Key (LM324 B)'),
    ('S', 'f', 40, 'j', 52, '#1f77b4', '8', 'Subtrator (LM324 A)'),
    ('S', 'a', 53, 'e', 61, '#7f7f7f', '9', 'Filtro RC do PA9 (só teste do bloco 5)'),
]


def regioes():
    for b, c0, r0, c1, r1, cor, num, _ in REGIOES:
        xa = X0[b] + (COLX[c0] - 0.55) * U
        xb = X0[b] + (COLX[c1] + 0.55) * U
        ya, yb = Y0 + (r0 - 1) * U, Y0 + r1 * U
        add(f'<rect x="{xa:.1f}" y="{ya:.1f}" width="{xb - xa:.1f}" height="{yb - ya:.1f}" rx="4" fill="{cor}" '
            f'fill-opacity="0.12" stroke="{cor}" stroke-opacity="0.7" stroke-dasharray="4 3"/>')


def etiqueta_regiao():
    for b, c0, r0, c1, r1, cor, num, _ in REGIOES:
        # numero na borda do canal central, onde nao ha furos
        x = X0[b] + (COLX[c0] - 0.55) * U
        y = Y0 + (r0 - 1) * U
        add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="8.5" fill="{cor}" stroke="#fff" stroke-width="1.5"/>')
        texto(x, y + 4, num, 11, '#fff', peso='bold')


def desenha_fio_nu(w):
    (x1, y1), (x2, y2) = xy(w['a']), xy(w['b'])
    add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#7a4a16" stroke-width="3.6" stroke-linecap="round"/>')
    add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#e39b4c" stroke-width="2" stroke-linecap="round"/>')


def desenha_jumper(w):
    (x1, y1), (x2, y2) = xy(w['a']), xy(w['b'])
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy) or 1
    k = w['curva'] * L
    cx, cy = mx - dy / L * k, my + dx / L * k
    if w.get('ctrl'):
        cx, cy = xy(w['ctrl'])
        cx += 0.5 * U
    cor = w['cor']
    add(f'<path d="M{x1:.1f},{y1:.1f} Q{cx:.1f},{cy:.1f} {x2:.1f},{y2:.1f}" fill="none" stroke="#000" '
        f'stroke-opacity="0.35" stroke-width="4.6" stroke-linecap="round"/>')
    add(f'<path d="M{x1:.1f},{y1:.1f} Q{cx:.1f},{cy:.1f} {x2:.1f},{y2:.1f}" fill="none" stroke="{cor}" '
        f'stroke-width="3" stroke-linecap="round"/>')
    for x, y in ((x1, y1), (x2, y2)):
        add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="{cor}" stroke="#000" stroke-width="0.8"/>')
    if w.get('ponto_unico'):
        texto(cx, cy - 6, 'PONTO ÚNICO', 9, '#1f5fbf', peso='bold', fundo=True)


def perna(x1, y1, x2, y2):
    add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#999" stroke-width="1.4"/>')
    add(f'<circle cx="{x1:.1f}" cy="{y1:.1f}" r="1.8" fill="#777"/>')


def desenha_parte(p):
    t = p['tipo']
    if t == 'BP':
        return desenha_bp(p)
    if t == 'IND':
        return desenha_ind(p)
    pts = [xy(h) for h, _, _ in p['pinos']]
    if t in ('R', 'Z', 'Cf', 'Cc', 'Ce'):
        (x1, y1), (x2, y2) = pts
        ang = math.degrees(math.atan2(y2 - y1, x2 - x1))
        L = math.hypot(x2 - x1, y2 - y1)
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        perna(x1, y1, x2, y2)
        perna(x2, y2, x1, y1)
        g = f'<g transform="translate({mx:.1f},{my:.1f}) rotate({ang:.1f})">'
        if t == 'R':
            bl = min(L - 6, 26)
            s = g + f'<rect x="{-bl / 2:.1f}" y="-3.6" width="{bl:.1f}" height="7.2" rx="3" fill="#e8cf9a" stroke="#8a7140" stroke-width="0.7"/>'
            for k, c in enumerate(cores_resistor(p['val'])):
                s += f'<rect x="{-bl / 2 + 3 + k * 3.6:.1f}" y="-3.6" width="2" height="7.2" fill="{c}"/>'
            s += f'<rect x="{bl / 2 - 5:.1f}" y="-3.6" width="2" height="7.2" fill="#d4af37"/></g>'
            add(s)
        elif t == 'Z':
            add(g + '<rect x="-9" y="-3.2" width="18" height="6.4" rx="2" fill="#f2a65a" stroke="#a55" stroke-width="0.6"/>'
                '<rect x="-9" y="-3.2" width="3" height="6.4" fill="#111"/></g>')
        elif t == 'Cc':
            add(g + '<ellipse cx="0" cy="0" rx="5.5" ry="4.5" fill="#e08a1e" stroke="#8a4d0c" stroke-width="0.7"/></g>')
        elif t == 'Cf':
            add(g + '<rect x="-7" y="-4.5" width="14" height="9" rx="1.5" fill="#d33" stroke="#811" stroke-width="0.7"/></g>')
        elif t == 'Ce':
            r = 10 if p.get('grande') else 6.5
            add(f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{r}" fill="#2b4fa0" stroke="#122a5e" stroke-width="0.8"/>')
            # faixa do negativo no lado do segundo pino
            dx, dy = (x2 - x1) / (L or 1), (y2 - y1) / (L or 1)
            add(f'<path d="M{mx + dx * r * 0.45 - dy * r * 0.9:.1f},{my + dy * r * 0.45 + dx * r * 0.9:.1f} '
                f'L{mx + dx * r * 0.45 + dy * r * 0.9:.1f},{my + dy * r * 0.45 - dx * r * 0.9:.1f}" stroke="#cfd8ea" stroke-width="2.4"/>')
            texto(mx - dx * r * 0.45, my - dy * r * 0.45 + 3, '+', 8, '#fff', peso='bold')
        # rotulo
        lab = f"{p['nome'].replace('_', ' ')} {p['val']}"
        etq = p.get('etq')
        if etq == 'esq':
            texto(mx - (12 if t == 'Ce' and p.get('grande') else 9), my + 3, lab, 7.2, '#111', 'end', fundo=True)
        elif etq == 'cima':
            texto(mx, min(y1, y2) - 8, lab, 7.2, '#111', fundo=True)
        elif etq == 'baixo':
            texto(mx, max(y1, y2) + 12, lab, 7.2, '#111', fundo=True)
        elif abs(y2 - y1) > abs(x2 - x1):
            texto(mx + 9, my + 3, lab, 7.2, '#111', 'start', fundo=True)
        else:
            texto(mx, my - 7.5 if t != 'Ce' else my - 11, lab, 7.2, '#111', fundo=True)
    elif t == 'DIP':
        xs = [x for x, _ in pts]
        ys = [y for _, y in pts]
        xa, xb = min(xs) + 2, max(xs) - 2
        ya, yb = min(ys) - 6, max(ys) + 6
        add(f'<rect x="{xa:.1f}" y="{ya:.1f}" width="{xb - xa:.1f}" height="{yb - ya:.1f}" rx="2" fill="#222" stroke="#000"/>')
        cy = yb if p.get('girado') else ya
        add(f'<path d="M{(xa + xb) / 2 - 4:.1f},{cy:.1f} a4,4 0 0 {0 if p.get("girado") else 1} 8,0" fill="#555"/>')
        for (x, y), (h, _, rot) in zip(pts, p['pinos']):
            add(f'<rect x="{x - 2.6:.1f}" y="{y - 1.6:.1f}" width="5.2" height="3.2" fill="#ccc"/>')
            texto(x + (5 if x < (xa + xb) / 2 else -5), y + 2.6, rot, 6.5, '#fff', 'start' if x < (xa + xb) / 2 else 'end')
        ly = ya + (yb - ya) * p.get('etq_y', 0.5)
        texto((xa + xb) / 2 + 3, ly, p['val'], 7.5, '#fff', peso='bold', rot=90)
    elif t == 'TO220':
        # em pe, visto de cima: corpo fino sobre os 3 pinos, aba metalica de um lado
        xs = [x for x, _ in pts]
        ys = [y for _, y in pts]
        x = xs[0]
        esq = p.get('lado') == 'esq'
        ya, yb = min(ys) - 0.62 * U, max(ys) + 0.62 * U
        add(f'<rect x="{x - 4.5:.1f}" y="{ya:.1f}" width="9" height="{yb - ya:.1f}" rx="1.5" fill="#1b1b1b" stroke="#000"/>')
        tx = x - 7.5 if esq else x + 4.5
        add(f'<rect x="{tx:.1f}" y="{ya:.1f}" width="3" height="{yb - ya:.1f}" fill="#c4c4c4" stroke="#777" stroke-width="0.5"/>')
        for (px, py), (_, _, rot) in zip(pts, p['pinos']):
            texto(px, py + 2.4, rot.split()[-1][0], 6.8, '#fff', peso='bold')
        lab = p['val']
        if esq:
            texto(x + 2, ya - 3, lab, 7.5, '#111', 'start', 'bold', fundo=True)
        else:
            texto(x - 2, ya - 3, lab, 7.5, '#111', 'end', 'bold', fundo=True)
    elif t == 'TO92':
        # em pe, visto de cima: meia-lua, face plana do lado dos rotulos C B E
        xs = [x for x, _ in pts]
        ys = [y for _, y in pts]
        x = xs[0]
        esq = p.get('lado') == 'esq'
        ya, yb = min(ys) - 0.5 * U, max(ys) + 0.5 * U
        r = (yb - ya) / 2
        cy = (ya + yb) / 2
        xf = x + (3 if esq else -3)             # face plana
        sweep = 1 if not esq else 0
        add(f'<path d="M{xf:.1f},{ya:.1f} A{r:.1f},{r:.1f} 0 0 {sweep} {xf:.1f},{yb:.1f} Z" '
            f'transform="translate({xf:.1f},{cy:.1f}) scale({0.42},1) translate({-xf:.1f},{-cy:.1f})" '
            f'fill="#222" stroke="#000"/>')
        for (px, py), (_, _, rot) in zip(pts, p['pinos']):
            add(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="1.6" fill="#999"/>')
            texto(px + (5 if esq else -5), py + 2.5, rot, 6.8, '#111', 'start' if esq else 'end', 'bold', fundo=True)
        texto(x, ya - 3, f"{p['nome']} {p['val']}", 7.2, '#111', fundo=True, peso='bold')


def desenha_bp(p):
    xs = [xy(h)[0] for h, _, _ in p['pinos']]
    ys = [xy(h)[1] for h, _, _ in p['pinos']]
    xa, xb = min(xs) - 1.1 * U, max(xs) + 1.1 * U
    ya, yb = min(ys) - 0.6 * U, max(ys) + 0.6 * U
    xm = (xa + xb) / 2
    add(f'<rect x="{xa:.1f}" y="{ya:.1f}" width="{xb - xa:.1f}" height="{yb - ya:.1f}" rx="4" fill="#1d3f8f" '
        f'fill-opacity="0.96" stroke="#0b1d4a"/>')
    # USB-C saindo pela borda de cima da protoboard
    add(f'<rect x="{xm - 15:.1f}" y="{ya - 14:.1f}" width="30" height="20" rx="4" fill="#c9c9c9" stroke="#777"/>')
    texto(xm, ya - 1, 'USB-C', 7, '#333', peso='bold')
    # CI e botoes
    add(f'<rect x="{xm - 14:.1f}" y="{ya + 6.2 * U:.1f}" width="28" height="28" fill="#111" stroke="#000" '
        f'transform="rotate(45 {xm:.1f} {ya + 6.2 * U + 14:.1f})"/>')
    texto(xm, ya + 6.2 * U + 17, 'F411', 7, '#ccc', peso='bold')
    for k, t in enumerate(('BOOT0', 'NRST')):
        add(f'<rect x="{xm - 15 + k * 18:.1f}" y="{ya + 2.4 * U:.1f}" width="12" height="9" rx="1" fill="#ddd" stroke="#888"/>')
        texto(xm - 9 + k * 18, ya + 2.4 * U - 3, t, 5.5, '#cdd8f5')
    texto(xm, ya + 10.6 * U, 'Black Pill', 9.5, '#fff', peso='bold')
    texto(xm, ya + 11.4 * U, 'F411', 9.5, '#fff', peso='bold')
    texto(xm, ya + 12.4 * U, 'serigrafia:', 6.5, '#cdd8f5')
    texto(xm, ya + 13.0 * U, 'confira os', 6.5, '#cdd8f5')
    texto(xm, ya + 13.6 * U, 'nomes', 6.5, '#cdd8f5')
    # conector SWD na ponta de baixo
    for k in range(4):
        add(f'<rect x="{xm - 15 + k * 8:.1f}" y="{yb - 9:.1f}" width="5" height="5" fill="#d4af37"/>')
    texto(xm, yb - 12, 'SWD (ST-Link)', 6, '#cdd8f5')
    importantes = {'A8', 'A1', '5V', 'G', '3V3'}
    for (x, y), (h, rede, rot) in zip(zip(xs, ys), p['pinos']):
        usado = not rede.startswith('NC')
        add(f'<rect x="{x - 3:.1f}" y="{y - 3:.1f}" width="6" height="6" fill="{"#ffd54a" if usado else "#d4af37"}" '
            f'stroke="#6b5200" stroke-width="0.6"/>')
        esq = x < xm
        texto(x + (6 if esq else -6), y + 2.5, rot, 6.6 if usado else 6, '#fff' if usado else '#9fb3e0',
              'start' if esq else 'end', 'bold' if usado else 'normal')


def desenha_ind(p):
    (x1, y1), (x2, y2) = [xy(h) for h, _, _ in p['pinos']]
    xa, xb = x1 - 1.45 * U, x2 + 1.45 * U
    ya, yb = y1 - 0.5 * U, y1 + 5.5 * U
    add(f'<rect x="{xa:.1f}" y="{ya:.1f}" width="{xb - xa:.1f}" height="{yb - ya:.1f}" rx="5" fill="#3a2a1a" '
        f'fill-opacity="0.95" stroke="#1a1008" stroke-width="1.2"/>')
    cx, cy = (xa + xb) / 2, (ya + yb) / 2 + 0.25 * U
    r = min(xb - xa, yb - ya) / 2 - 4
    add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="#b8732e" stroke="#5a3410" stroke-width="2"/>')
    for k in range(28):
        ang = 2 * math.pi * k / 28
        add(f'<line x1="{cx + 0.42 * r * math.cos(ang):.1f}" y1="{cy + 0.42 * r * math.sin(ang):.1f}" '
            f'x2="{cx + r * math.cos(ang):.1f}" y2="{cy + r * math.sin(ang):.1f}" stroke="#7a4512" stroke-width="1.1"/>')
    add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{0.42 * r:.1f}" fill="#3a2a1a"/>')
    for (x, y), (_, _, rot) in zip(((x1, y1), (x2, y2)), p['pinos']):
        add(f'<rect x="{x - 3.2:.1f}" y="{y - 3.2:.1f}" width="6.4" height="6.4" fill="#ffd54a" stroke="#6b5200" stroke-width="0.6"/>')
    texto(cx, cy + 3, 'L', 11, '#fff', peso='bold')
    texto(xb + 4, ya + 1.6 * U, 'L 17,71 mH', 8, '#111', 'start', 'bold', fundo=True)
    texto(xb + 4, ya + 2.3 * U, '(tapa 6 x 5 furos)', 7, '#333', 'start', fundo=True)


def desenha_externos():
    # Resistor de carga
    x1, y1, _ = ext_pins['RL.1']
    x2, y2, _ = ext_pins['RL.2']
    add(f'<rect x="{x1 + 6:.1f}" y="{y1 + 14:.1f}" width="{x2 - x1 - 12:.1f}" height="34" rx="3" fill="#f2f2f2" stroke="#999"/>')
    for x in (x1, x2):
        add(f'<line x1="{x:.1f}" y1="{y1:.1f}" x2="{x:.1f}" y2="{y1 + 31:.1f}" stroke="#aaa" stroke-width="2"/>')
        add(f'<line x1="{x:.1f}" y1="{y1 + 31:.1f}" x2="{x + (8 if x == x1 else -8):.1f}" y2="{y1 + 31:.1f}" stroke="#aaa" stroke-width="2"/>')
    texto((x1 + x2) / 2, y1 + 29, 'R47  46,6 Ω  10 W', 9, '#111', peso='bold')
    texto((x1 + x2) / 2, y1 + 41, 'cimento (esquenta)', 7.5, '#555')
    texto((x1 + x2) / 2, y1 + 64, 'Carga fora da placa,', 8, '#555')
    texto((x1 + x2) / 2, y1 + 74, 'longe dos fios', 8, '#555')
    for k, (x, y, rede) in ext_pins.items():
        if k.startswith(('L.', 'RL.')):
            add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.5" fill="#c87533"/>')


def legenda(x, y):
    linhas = [
        ('b', 'Como ler'),
        ('t', 'Cada fileira de 5 furos (a–e ou f–j) é um nó.'),
        ('t', 'Os trilhos (colunas nas bordas) correm a placa toda.'),
        ('t', 'Furo = coluna + fileira: "c25" = coluna c, fileira 25.'),
        ('s', ''),
        ('b', 'Blocos (números nas placas)'),
    ] + [('n', cor, num, desc) for (_, _, _, _, _, cor, num, desc) in REGIOES] + [
        ('s', ''),
        ('b', 'Fios'),
        ('w', 'cobre nu, cortado no tamanho, rente à placa'),
        ('j', 'jumper (cor = rede)'),
        ('s', ''),
        ('b', 'Cores dos jumpers'),
        ('c', COR['E'], 'E (fonte de bancada)'),
        ('c', COR['GNDP'], 'terra de potência'),
        ('c', COR['GNDS'], 'terra de sinal'),
        ('c', COR['V5U'], '+5 V do USB (LM324)'),
        ('c', COR['V33'], '+3,3 V do Black Pill'),
        ('c', COR['PA8'], 'PA8 (comando da chave)'),
        ('c', COR['PA1'], 'PA1 (ADC)'),
        ('c', COR['SINAL'], 'sinais do CCS'),
        ('c', COR['POT'], 'carga (resistor de 10 W)'),
        ('s', ''),
        ('b', 'Trilhos'),
        ('t', 'Placa P: esquerda = terra pot. | E;'),
        ('t', '  direita = +5 V (L7805) | terra pot.'),
        ('t', 'Placa S: esquerda = terra sinal | 3,3 V;'),
        ('t', '  direita = 5 V USB | terra sinal.'),
        ('t', 'Conferir com o multímetro se os trilhos'),
        ('t', '  não são cortados no meio da placa.'),
        ('s', ''),
        ('b', 'Terras'),
        ('t', 'Terra de potência e terra de sinal só se'),
        ('t', '  encontram no jumper azul "PONTO ÚNICO",'),
        ('t', '  na fileira do negativo do C de saída (41).'),
        ('s', ''),
        ('b', 'Ordem de montagem (roteiro)'),
        ('t', '1  L7805 + capacitores (fileiras 2–5)'),
        ('t', '2  6N137, Q1, Q2, MOSFET (8–31)'),
        ('t', '3  diodo, 470 µF, saída e carga'),
        ('t', '4  CCS na placa S (sem o Buck ligado)'),
        ('t', '5  Black Pill (fileiras 1–20 da placa S);'),
        ('t', '6  ponto único e jumpers'),
        ('t', '   entre as placas (PA8, divisor, Ri).'),
        ('s', ''),
        ('b', 'Cuidados'),
        ('t', '• Eletrolíticos: + marcado, faixa = −.'),
        ('t', '• Abas do IRF9530 e do FCH20A20 = dreno /'),
        ('t', '  catodo (nó de chaveamento): não encostar.'),
        ('t', '• LM324 com o chanfro para BAIXO.'),
        ('t', '• Fonte com limite de corrente (0,6 A).'),
        ('t', '• Black Pill: USB-C para fora da placa;'),
        ('t', '  conferir 5V, G, 3V3, A1, A8 na serigrafia.'),
        ('t', '• Indutor: pino 1 (e33) no nó de chaveamento,'),
        ('t', '  pino 2 (f33) na saída; corpo para baixo.'),
    ]
    yy = y
    for it in linhas:
        if it[0] == 'b':
            texto(x, yy, it[1], 11, '#111', 'start', 'bold')
            yy += 15
        elif it[0] == 't':
            texto(x, yy, it[1], 9, '#333', 'start')
            yy += 12
        elif it[0] == 's':
            yy += 6
        elif it[0] == 'w':
            add(f'<line x1="{x}" y1="{yy - 3}" x2="{x + 26}" y2="{yy - 3}" stroke="#7a4a16" stroke-width="3.6"/>'
                f'<line x1="{x}" y1="{yy - 3}" x2="{x + 26}" y2="{yy - 3}" stroke="#e39b4c" stroke-width="2"/>')
            texto(x + 32, yy, it[1], 9, '#333', 'start')
            yy += 13
        elif it[0] == 'j':
            add(f'<path d="M{x},{yy - 1} Q{x + 13},{yy - 12} {x + 26},{yy - 1}" fill="none" stroke="{COR["SINAL"]}" stroke-width="3"/>')
            texto(x + 32, yy, it[1], 9, '#333', 'start')
            yy += 13
        elif it[0] == 'n':
            add(f'<circle cx="{x + 8}" cy="{yy - 4}" r="7" fill="{it[1]}"/>')
            texto(x + 8, yy - 0.5, it[2], 9.5, '#fff', peso='bold')
            texto(x + 22, yy, it[3], 9, '#333', 'start')
            yy += 16
        elif it[0] == 'c':
            add(f'<rect x="{x}" y="{yy - 8}" width="22" height="6" rx="3" fill="{it[1]}"/>')
            texto(x + 30, yy - 2, it[2], 9, '#333', 'start')
            yy += 12


def main():
    erros = verifica()
    if erros:
        print(f'{len(erros)} problema(s):')
        for e in erros:
            print('  -', e)
    else:
        print('Verificacao OK: todas as ligacoes batem com o circuito, sem furo repetido nem peca sobre furo usado.')
    LX = X0['P'] + BOARD_W * U + 230
    W = LX + 300
    H = Y0 + NROWS * U + 170
    add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{H:.0f}" viewBox="0 0 {W:.0f} {H:.0f}" '
        f'font-family="Helvetica, Arial, sans-serif">')
    add(f'<rect width="100%" height="100%" fill="#fafafa"/>')
    texto(20, 30, 'Conversor Buck — montagem na protoboard dupla EPB0056', 17, '#111', 'start', 'bold')
    texto(20, 48, 'Gerado por docs/protoboard/gera_protoboard.py (confere as ligações automaticamente). '
          'Ligações: docs/roteiro_montagem.md; testes: docs/roteiro_bancada.md.', 9, '#555', 'start')
    desenha_placas()
    regioes()
    for w in wires:
        if w['tipo'] == 'nu':
            desenha_fio_nu(w)
    for p in parts:
        desenha_parte(p)
    etiqueta_regiao()
    desenha_externos()
    for w in wires:
        if w['tipo'] == 'jumper':
            desenha_jumper(w)
    legenda(LX, 90)
    add('</svg>')
    aqui = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(aqui, 'protoboard.svg'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(out))
    print('SVG salvo em', os.path.join(aqui, 'protoboard.svg'))
    return 1 if erros else 0


if __name__ == '__main__':
    sys.exit(main())
