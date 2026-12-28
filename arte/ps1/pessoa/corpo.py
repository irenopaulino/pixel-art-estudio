"""Corpo de gente de verdade (malha base do MakeHuman, domínio público CC0) no tamanho do jogo, com roupa costurada em cima.
BASE = pasta makehuman/data do repositório makehumancommunity/makehuman. Passa os dados adiante em metros, pés em y=0, rosto para +z."""
import os, json, numpy as np
BASE = os.environ.get('MH_BASE', 'makehuman/data')
ALTO = 1.78
def carrega(alvos):
    V = []; F = []; G = {}; g = ''
    for l in open(BASE + '/3dobjs/base.obj'):
        p = l.split()
        if not p: continue
        if p[0] == 'v': V.append([float(x) for x in p[1:4]])
        elif p[0] == 'g': g = p[1]; G.setdefault(g, [])
        elif p[0] == 'f': f = [int(x.split('/')[0]) - 1 for x in p[1:]]; G[g].append(len(F)); F.append(f)
    V = np.array(V)
    for nome, k in alvos.items():
        for l in open(f'{BASE}/targets/{nome}.target'):
            p = l.split()
            if len(p) == 4 and p[0][0] != '#': V[int(p[0])] += k * np.array([float(x) for x in p[1:]])
    corpo = sorted({v for i in G['body'] for v in F[i]}); y0, y1 = V[corpo, 1].min(), V[corpo, 1].max(); e = ALTO / (y1 - y0); V = (V - [0, y0, 0]) * e
    esq = json.load(open(BASE + '/rigs/default.mhskel')); J = {n: V[v].mean(0) for n, v in esq['joints'].items()}; O = {n: (J[b['head']], J[b['tail']], b['parent']) for n, b in esq['bones'].items()}
    return V, F, G, O, json.load(open(BASE + '/rigs/default_weights.mhw'))['weights']
CARA = {'macrodetails/caucasian-male-young': .7, 'macrodetails/caucasian-male-old': .3, 'macrodetails/proportions/male-young-averagemuscle-averageweight-idealproportions': .45, 'macrodetails/height/male-young-averagemuscle-averageweight-maxheight': .25}
U_ = 'macrodetails/universal-male-young-'; HOMEM = {**CARA, U_ + 'averagemuscle-averageweight': .42, U_ + 'averagemuscle-minweight': .42, U_ + 'maxmuscle-averageweight': .16}
MORTO = {**CARA, U_ + 'averagemuscle-minweight': .55, U_ + 'minmuscle-minweight': .45}                  # zumbi: seco, osso aparecendo
# os 17 ossos do jogo e o que cada um junta do esqueleto original
OSSOS = ['pelve', 'barriga', 'peito', 'pescoco', 'cabeca', 'braco_d', 'ante_d', 'mao_d', 'braco_e', 'ante_e', 'mao_e', 'coxa_d', 'canela_d', 'pe_d', 'coxa_e', 'canela_e', 'pe_e']
PAI = [-1, 0, 1, 2, 3, 2, 5, 6, 2, 8, 9, 0, 11, 12, 0, 14, 15]
def osso_de(n):
    d = '_d' if n.endswith('.R') else '_e'; b = n.split('.')[0]
    for k, v in (('upperarm', 'braco'), ('lowerarm', 'ante'), ('wrist', 'mao'), ('metacarpal', 'mao'), ('finger', 'mao'), ('upperleg', 'coxa'), ('lowerleg', 'canela'), ('foot', 'pe'), ('toe', 'pe')):
        if b.startswith(k): return OSSOS.index(v + d)
    if b.startswith(('clavicle', 'shoulder', 'breast', 'spine01', 'spine02')): return 2
    if b.startswith(('spine03', 'spine04')): return 1
    if b.startswith(('root', 'pelvis', 'spine05')): return 0
    if b.startswith(('neck01', 'neck02')): return 3
    return 4
def juntas(O):
    h = lambda n: O[n][0]
    return np.array([(h('upperleg01.L') + h('upperleg01.R')) / 2 + [0, .03, 0], h('spine04'), h('spine02'), h('neck01'), h('head')] + [x for d in 'RL' for x in (h('upperarm01.' + d), h('lowerarm01.' + d), h('wrist.' + d))] + [x for d in 'RL' for x in (h('upperleg01.' + d), h('lowerleg01.' + d), h('foot.' + d))])
def pesos(W, n):
    P = np.zeros((n, 17))
    for o, l in W.items():
        for v, w in l: P[v, osso_de(o)] += w
    return P / np.maximum(P.sum(1, keepdims=True), 1e-9)
if __name__ == '__main__':
    V, F, G, O, W = carrega(HOMEM); J = juntas(O)
    for n, j in zip(OSSOS, J): print(n, j.round(3))
    c = sorted({v for i in G['body'] for v in F[i]}); print('verts corpo', len(c), 'faces', len(G['body']), 'cabeça', V[c, 1].max() - J[4][1], 'ombro larg', np.ptp(V[c][:, 0]))
