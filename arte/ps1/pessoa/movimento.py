"""Movimento de gente de verdade: lê a captura da CMU (uso livre) e passa para os 17 ossos do jogo. Saída: movimento.json, 30 quadros por segundo.
Uso: movimento.py PASTA_CMU/data homem.json SAIDA"""
import sys, json, numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.ndimage import gaussian_filter1d
CMU, MODELO, SAIDA = sys.argv[1:4]; SO = tuple(sys.argv[4].split(',')) if len(sys.argv) > 4 else (); M = json.load(open(MODELO)); J = np.array(M['juntas']); PAI = M['pai']
FONTE = ['Hips', 'LowerBack', 'Spine1', 'Neck1', 'Head', 'RightArm', 'RightForeArm', 'RightHand', 'LeftArm', 'LeftForeArm', 'LeftHand', 'RightUpLeg', 'RightLeg', 'RightFoot', 'LeftUpLeg', 'LeftLeg', 'LeftFoot']
PONTA = {5: 6, 6: 7, 8: 9, 9: 10, 11: 12, 12: 13, 14: 15, 15: 16}                    # ossos que têm direção própria
def bvh(arq):
    N = []; pilha = []; L = open(f'{CMU}/{arq}.bvh').read().split('\n'); k = 0
    while 'MOTION' not in L[k]:
        p = L[k].split()
        if p and p[0] in ('ROOT', 'JOINT'): N.append([p[1], pilha[-1] if pilha else -1, None, []]); novo = len(N) - 1
        elif p and p[0] == 'End': N.append(['fim', pilha[-1], None, []]); novo = len(N) - 1
        elif p and p[0] == '{': pilha.append(novo)
        elif p and p[0] == '}': pilha.pop()
        elif p and p[0] == 'OFFSET': N[pilha[-1]][2] = np.array([float(x) for x in p[1:4]])
        elif p and p[0] == 'CHANNELS': N[pilha[-1]][3] = p[2:]
        k += 1
    A = np.array([[float(x) for x in l.split()] for l in L[k + 3:] if l.strip()]); c = 0; g = {}; pos = {}; nome = {}
    for i, (n, pai, off, ch) in enumerate(N):
        a = A[:, c:c + len(ch)]; c += len(ch); r = R.identity(len(A)); t = np.broadcast_to(off, (len(A), 3)).copy()
        if ch:
            if len(ch) == 6: t = a[:, :3]; a = a[:, 3:]; ch = ch[3:]
            r = R.from_euler(''.join(x[0] for x in ch), a, degrees=True)                 # intrínseco
        if pai < 0: g[i] = r; pos[i] = t
        else: g[i] = g[pai] * r; pos[i] = pos[pai] + g[pai].apply(t)
        if n != 'fim': nome[n] = i
    return N, g, pos, nome
def entre(a, b): a = a / np.linalg.norm(a); b = b / np.linalg.norm(b); c = np.cross(a, b); s = np.linalg.norm(c); return R.from_rotvec(c / s * np.arctan2(s, a @ b)) if s > 1e-8 else R.identity()
def descansa(N, nome):                                          # posição de cada junta com todos os giros em zero
    P = []
    for n, p, off, _ in N: P.append((P[p] if p >= 0 else 0) + (off if p >= 0 else 0 * off))
    return P
def passa(arq, ini, fim, cada=4):
    N, g, pos, nome = bvh(arq); q = np.arange(ini, min(fim, len(pos[0])), cada); P0 = descansa(N, nome); G = []
    for k in range(17):
        r = g[nome[FONTE[k]]][q]; u = R.identity()
        if k in PONTA: u = entre(J[PONTA[k]] - J[k], P0[nome[FONTE[PONTA[k]]]] - P0[nome[FONTE[k]]])
        elif k in (7, 10): u = entre(J[k] - J[k - 1], P0[nome[FONTE[k]]] - P0[nome[FONTE[k - 1]]])
        G.append(r * u)
    e = (J[11][1] - J[13][1]) / np.linalg.norm(P0[nome['RightUpLeg']] - P0[nome['RightFoot']]); H = pos[0][q] * e; return G, H
def suave(Q, s):                                                # tira tremido do sensor
    Q = Q.copy()
    for t in range(1, len(Q)): Q[t] *= np.where((Q[t] * Q[t - 1]).sum(-1, keepdims=True) < 0, -1, 1)
    Q = gaussian_filter1d(Q, s, axis=0, mode='nearest'); return Q / np.linalg.norm(Q, axis=-1, keepdims=True)
def clipe(arq, ini, fim, laco=False, reto=True, quadros=None, espelho=False, alisa=.8, alvo=None, no_lugar=False):
    """Devolve giros locais e altura da pelve, sempre olhando para +z. laco: acha o ciclo e fecha a emenda."""
    G, H = passa(arq, ini, fim); g = np.stack([x.as_quat() for x in G], 1); rumo = np.array([R.from_quat(q).apply([0, 0, 1]) for q in g[:, 0]]); ang = np.unwrap(np.arctan2(rumo[:, 0], rumo[:, 2]))
    if alvo is not None:                                         # soco: o golpe sai para a frente
        _, p = frente(local(g)); k, o = alvo; v = p[k, o] - p[k, 2]; ang = np.full(len(H), np.arctan2(v[0], v[2]))
    elif laco and not no_lugar:                                  # rumo = para onde o corpo anda
        v = H[-1] - H[0]; ang = np.full(len(H), np.arctan2(v[0], v[2]))
    elif reto: ang = np.full(len(H), ang[:6].mean())
    r = R.from_euler('y', -ang[:, None]); g = np.stack([(r * R.from_quat(g[:, k])).as_quat() for k in range(17)], 1); H = r.apply(H - H[0] * [1, 0, 1])
    if laco:
        L = np.stack([local(g)[:, k] for k in range(17)], 1); D = lambda a, b: (1 - np.abs((L[a] * L[b]).sum(-1))).sum(); m = []
        for a in range(0, len(L) - laco[0] - 2):
            for n in range(laco[0], min(laco[1], len(L) - a - 1)): m.append((D(a, a + n) + D(a + 1, a + n + 1), a, n))
        d, a, n = min(m); print(arq, 'ciclo', n, 'quadros, emenda', round(d, 4)); g = g[a:a + n + 1]; H = H[a:a + n + 1]; passo = H[-1, 2] - H[0, 2]; t = np.linspace(0, 1, n + 1)[:, None]
        L = local(g); alvo = L[0] * np.where((L[0] * L[-1]).sum(-1, keepdims=True) < 0, -1, 1); erro = (R.from_quat(L[-1]).inv() * R.from_quat(alvo)).as_rotvec()
        L = np.stack([(R.from_quat(L[k]) * R.from_rotvec(erro * (t[k] - .0))).as_quat() for k in range(n + 1)]); H = H - (H[-1] - H[0]) * t; L = L[:-1]; H = H[:-1]; k = int((frente(L)[1][:, 13, 2]).argmax()); L = np.roll(L, -k, 0); H = np.roll(H, -k, 0); L = np.concatenate([L, L, L]); L = suave(L, alisa)[n:2 * n]
    else: L = suave(local(g), alisa); passo = 0
    return L, H, passo
def local(g): return np.stack([g[:, k] if PAI[k] < 0 else (R.from_quat(g[:, PAI[k]]).inv() * R.from_quat(g[:, k])).as_quat() for k in range(17)], 1)
def frente(L):                                                  # juntas no espaço, com a pelve em 0
    g = []; p = []
    for k in range(17):
        r = R.from_quat(L[:, k])
        if PAI[k] < 0: g.append(r); p.append(np.zeros((len(L), 3)))
        else: g.append(g[PAI[k]] * r); p.append(p[PAI[k]] + g[PAI[k]].apply(J[k] - J[PAI[k]]))
    return g, np.stack(p, 1)
SOLA = [(13, np.array([.0, -.073, -.06])), (13, np.array([.0, -.073, .15])), (16, np.array([.0, -.073, -.06])), (16, np.array([.0, -.073, .15]))]
def pisa(L, deitado=False):                                     # altura da pelve para a sola encostar no chão
    g, p = frente(L); S = np.stack([(p[:, k] + g[k].apply(o))[:, 1] for k, o in SOLA] + ([p[:, k, 1] - .09 for k in range(17)] if deitado else []), 1); return -S.min(1)
def solta(L, abre, bal):                                        # quem foi gravado era mais estreito e sem jaqueta: abre o cotovelo e, na corrida, alarga o balanço
    L = L.copy()
    for o, s in ((5, -1), (8, 1)):
        m = R.from_quat(L[:, o]).mean(); L[:, o] = (R.from_rotvec([0, 0, np.radians(s * abre)]) * m * R.from_rotvec((m.inv() * R.from_quat(L[:, o])).as_rotvec() * bal)).as_quat()
        L[:, o + 1] = (R.from_rotvec(J[o + 1] * 0 + [0, 0, np.radians(-s * abre * .35)]) * R.from_quat(L[:, o + 1])).as_quat()
    return L
def guarda(nome, L, H, passo, voa=False, deitado=False, lado=True, abre=0, bal=1.):
    if SO and not nome.startswith(SO): return
    if abre or bal != 1: L = solta(L, abre, bal)
    y = pisa(L, deitado)
    if voa: h = H[:, 1] - H[:, 1].mean(); y = np.maximum(y, y.min() + 0) ; y = np.where(True, np.maximum(y, y.mean() + h * .9), y)
    if len(y) > 4: y = gaussian_filter1d(y, .7, mode='wrap' if passo else 'nearest')
    C[nome] = dict(n=len(L), passo=round(float(passo), 3), q=np.round(L, 4).ravel().tolist(), y=np.round(y, 4).tolist(), xz=np.round(H[:, [0, 2]] - (H[:, [0, 2]].mean(0) if passo else 0), 4).ravel().tolist())
    print(nome, len(L), 'quadros', round(len(L) / 30, 2), 's  passo', round(float(passo), 2), 'm  vel', round(float(passo) / len(L) * 30, 2), 'm/s  altura', y.min().round(2), y.max().round(2))
C = {}
if __name__ == '__main__': exec(open(__file__.replace('movimento.py', 'lista.py')).read()); json.dump(C, open(SAIDA, 'w'), separators=(',', ':'))
