"""Anatomia -> roupa com fisica -> pixels.
1. corpo humano 3D (MakeHuman, CC0) posado pelo esqueleto; 2. blusa e calca sao malhas de pano soltas, com gravidade,
costura que estica pouco e colisao no corpo; 3. o resultado vira pixel art na paleta de trava.txt."""
import os
import numpy as np
from scipy.spatial import cKDTree
D = os.path.dirname(os.path.abspath(__file__))

def rot(eixo, g):
    a = np.array(eixo, float); a /= np.linalg.norm(a); g = np.radians(g)
    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + np.sin(g) * K + (1 - np.cos(g)) * K @ K

def leva(a, b):
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
    return rot(np.cross(a, b), np.degrees(np.arccos(np.clip(a @ b, -1, 1))))

def tri(F): return np.vstack([F[:, [0, 1, 2]], F[:, [0, 2, 3]]])

def normais(V, T):
    n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); N = np.zeros_like(V)
    for i in range(3): np.add.at(N, T[:, i], n)
    return N / np.maximum(1e-9, np.linalg.norm(N, axis=1))[:, None]

def divide(V, F, *extra):
    """cada quadrado vira quatro: pano mais fino dobra melhor"""
    E, m, R = [np.vstack([V])], {}, []
    P = [np.asarray(x, float) for x in (V,) + extra]; novos = [[] for _ in P]; n = len(V)
    def meio(ids):
        nonlocal n
        k = tuple(sorted(set(ids)))
        if k not in m:
            for q, l in zip(P, novos): l.append(q[list(k)].mean(0))
            m[k] = n; n += 1
        return m[k]
    for a, b, c, d in F.tolist():
        e, f, g, h, o = meio((a, b)), meio((b, c)), meio((c, d)), meio((d, a)), meio((a, b, c, d))
        R += [(a, e, o, h), (e, b, f, o), (o, f, c, g), (h, o, g, d)]
    return [np.vstack([q, np.array(l)]) for q, l in zip(P, novos)], np.array(R)

def alisa(V, F, peso, n=10):
    """tira o relevo miudo do tronco, para o pano assentar liso"""
    Q = np.unique(np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]]), 1), axis=0); V = V.copy()
    for _ in range(n):
        S, C = np.zeros_like(V), np.zeros(len(V))
        for a, b in ((0, 1), (1, 0)): np.add.at(S, Q[:, a], V[Q[:, b]]); np.add.at(C, Q[:, a], 1)
        V += (S / np.maximum(1, C)[:, None] - V) * (.6 * peso)[:, None]
    return V

class Corpo:
    def __init__(s):
        z = np.load(D + '/corpo_mulher.npz')
        s.V, s.F, s.R = z['V'].astype(float), z['corpo'].astype(int), z['roupa'].astype(int)
        s.nomes, s.pai, s.J = list(z['nomes']), z['pai'], z['J'].astype(float)
        s.W = np.zeros((len(s.V), len(s.nomes)))
        for k in range(4): np.add.at(s.W, (np.arange(len(s.V)), z['wi'][:, k]), z['ww'][:, k])
        s.W /= np.maximum(1e-9, s.W.sum(1))[:, None]
    def pose(s, giro, alvo):
        """giro: osso -> matriz no mundo; alvo: osso -> direcao final no mundo"""
        M = [None] * len(s.nomes)
        feito = lambda i: M[i] if M[i] is not None else calc(i)
        def calc(i):
            A = feito(s.pai[i]) if s.pai[i] >= 0 else np.eye(4)
            a, b = s.J[i]; p = (A @ np.r_[a, 1])[:3]; n = s.nomes[i]; r = np.eye(3)
            if n in giro: r = giro[n]
            if n in alvo: r = leva(A[:3, :3] @ (b - a), np.array(alvo[n], float))
            G = np.eye(4); G[:3, :3] = r; G[:3, 3] = p - r @ p
            M[i] = G @ A; return M[i]
        for i in range(len(M)): feito(i)
        return np.array(M)
    def pele(s, V, W, M):
        return np.einsum('vb,bij,vj->vi', W, M, np.c_[V, np.ones(len(V))])[:, :3]

def pano(P0, F, repouso, folga, corpo, Tc, gruda, passos=90, solto=.03, g=.0011):
    """simula: cada aresta e uma costura; o corpo empurra para fora; atrito segura no ombro e no quadril"""
    Q = np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]]); Q = np.unique(np.sort(Q, 1), axis=0)
    X = np.vstack([F[:, [0, 2]], F[:, [1, 3]]])
    L = np.linalg.norm(repouso[Q[:, 0]] - repouso[Q[:, 1]], axis=1) * folga[Q].mean(1)
    LX = np.linalg.norm(repouso[X[:, 0]] - repouso[X[:, 1]], axis=1) * folga[X].mean(1)
    A = [(Q, L, .9), (X, LX, .25)]; n = len(P0)
    arv, Nc, P, ant = cKDTree(corpo), normais(corpo, Tc), P0.copy(), P0.copy()
    for t in range(passos):
        v = (P - ant) * .93; ant = P.copy(); P = P + v; P[:, 1] -= g
        for _ in range(12):
            for E, l, k in A:
                d = P[E[:, 1]] - P[E[:, 0]]; c = np.linalg.norm(d, axis=1)
                f = (c - l) / np.maximum(c, 1e-6) * k * .5; f = np.where(f < 0, f * .5, f)[:, None] * d
                S = np.zeros_like(P); C = np.zeros(n)
                np.add.at(S, E[:, 0], f); np.add.at(S, E[:, 1], -f); np.add.at(C, E[:, 0], 1); np.add.at(C, E[:, 1], 1)
                P += S / np.maximum(1, C)[:, None] * 1.7
            P[gruda] = P0[gruda]
        _, i = arv.query(P); h = ((P - corpo[i]) * Nc[i]).sum(1); m = h < solto
        P[m] += (solto - h[m])[:, None] * Nc[i][m]
        ant[m] += (P[m] - ant[m]) * .7
    return P

def veste():
    C = Corpo(); nm = C.nomes
    giro = {'root': rot((0, 0, 1), 3), 'spine04': rot((0, 0, 1), -3.5), 'spine02': rot((0, 0, 1), -3), 'neck01': rot((0, 0, 1), 3), 'head': rot((0, 1, 0), 6)}
    alvo = {'upperleg01.L': (.10, -1, .03), 'upperleg02.L': (.02, -1, .05), 'lowerleg01.L': (.02, -1, -.06), 'lowerleg02.L': (.02, -1, -.04),
            'upperleg01.R': (-.2, -1, .12), 'upperleg02.R': (-.13, -1, .16), 'lowerleg01.R': (-.06, -1, -.12), 'lowerleg02.R': (-.05, -1, -.1),
            'foot.L': (.18, -.35, 1), 'foot.R': (-.45, -.35, 1),
            'upperarm01.R': (-.3, -1, -.08), 'upperarm02.R': (-.24, -1, -.08), 'lowerarm01.R': (-.12, -1, .28), 'lowerarm02.R': (-.08, -1, .3), 'wrist.R': (0, -1, .25),
            'upperarm01.L': (.42, -1, -.1), 'upperarm02.L': (.4, -1, -.05), 'lowerarm01.L': (-.42, 1, .75), 'lowerarm02.L': (-.45, 1, .62), 'wrist.L': (-.5, .9, .3)}
    M = C.pose(giro, alvo)
    B = C.pele(C.V, C.W, M); Tc = tri(C.F); us = np.unique(C.F)
    re = -np.ones(len(B), int); re[us] = np.arange(len(us)); corpo, Tb = alisa(B[us], re[C.F], C.W[us][:, [i for i, b in enumerate(nm) if b.startswith(('spine', 'breast', 'pelvis', 'root', 'upperleg01'))]].sum(1)), re[Tc]
    # malha de roupa: mesma topologia do corpo, afastada da pele
    ur = np.unique(C.R); rr = -np.ones(len(C.V), int); rr[ur] = np.arange(len(ur)); FR = rr[C.R]
    (V0, W0), F1 = divide(C.V[ur], FR, C.W[ur])
    N0 = normais(V0, tri(F1)); NP = None
    bra = W0[:, [i for i, b in enumerate(nm) if b.startswith(('lowerarm', 'wrist', 'finger', 'metacarpal', 'upperarm'))]].sum(1)
    x, y = np.abs(V0[:, 0]), V0[:, 1]
    lado = np.where(bra > .5, (x - 1.55) / (4.24 - 1.55), 0)   # 0 ombro, 1 pulso
    pecas = {}
    for nome, dentro, afasta in (('calca', (bra < .3) & (y < .75) & (y > -7.35), .05), ('blusa', (y > -.2) & (lado < .93) & ~((y > 4.95) & (x < .95)), .12)):
        f = F1[dentro[F1].all(1)]; u = np.unique(f); r = -np.ones(len(V0), int); r[u] = np.arange(len(u)); f = r[f]
        yy, xx, ll = y[u], V0[u, 0], lado[u]; rep = V0[u] + N0[u] * afasta
        P0 = C.pele(rep, W0[u], M)
        if nome == 'calca':
            fol = .97 + .05 * (yy < -2.2) + .07 * (yy < -5.4)          # sobra pano no joelho e na barra
            gruda = yy > .1
        else:
            fol = 1.0 + .10 * (ll > .15) + .03 * (yy < 1.6) * (ll == 0)
            gruda = (yy > 4.75) & (np.abs(xx) < 1.2)
        P = pano(P0, f, rep, fol, corpo, Tb, gruda, solto=.03 if nome == 'calca' else .1)
        (P, rp), f = divide(P, f, V0[u])
        pecas[nome] = [alisa(P, f, np.full(len(P), .5), 2), f, rp]
    return C, M, B, Tc, pecas

def pixels(S=5.12, w=46, h=90, yaw=-20, ss=6, ver='roupa'):
    """projeta tudo e devolve, por pixel, a peca que manda, a luz media, a profundidade e onde fica a cabeca"""
    C, M, B, Tc, pecas = veste(); nm = C.nomes; Ry = rot((0, 1, 0), yaw)
    osso = lambda *t: C.W[:, [i for i, b in enumerate(nm) if b.startswith(t)]].sum(1)
    dedo = osso('finger', 'metacarpal')                     # mao fechada: dedos recolhem para a palma
    for l in 'LR':
        i = nm.index('wrist.' + l); c = (M[i] @ np.r_[C.J[i][1], 1])[:3]; k = (dedo > .5) & ((C.V[:, 0] > 0) == (l == 'L')); B[k] = c + (B[k] - c) * .55
    L = [('pele', B, C.F, 0, None)]
    pe = (C.V[:, 1] < -6.75); f = C.F[pe[C.F].all(1)]; N = normais(B, Tc); P = B + N * .13
    P = alisa(P, C.F, pe * 1.0, 14) + N * .06
    L.append(('bota', P, f, .02, None))
    if ver == 'roupa':
        for k, z in (('calca', .08), ('blusa', .2)):
            P, f, r = pecas[k]
            alca = ((np.abs(np.abs(r[:, 0]) - .78) < .17) & (r[:, 1] > 2.7) & (normais(P, tri(f))[:, 2] > -.3)) if k == 'blusa' else None
            L.append((k, P, f, z, alca))
        u, v = np.meshgrid(np.linspace(-np.pi, np.pi, 33), np.linspace(-np.pi / 2, np.pi / 2, 17)); e = lambda t: np.sign(t) * np.abs(t) ** .55
        G = np.stack([1.62 * e(np.cos(v)) * e(np.cos(u)), 2.55 + 1.75 * e(np.sin(v)), -1.25 + .62 * e(np.cos(v)) * e(np.sin(u))], -1).reshape(-1, 3)
        i = np.arange(33 * 16).reshape(16, 33)[:, :32].ravel(); f = np.stack([i, i + 33, i + 34, i + 1], 1)
        L.append(('mochila', (np.c_[G, np.ones(len(G))] @ M[nm.index('spine02')].T)[:, :3], f, 0, None))
    nomes = ['', 'pele', 'bota', 'calca', 'blusa', 'mochila', 'alca']
    WW, HH, s = w * ss, h * ss, S * ss; Z = np.full((HH, WW), -1e9); I = np.zeros((HH, WW), int); NN = np.zeros((HH, WW, 3))
    base = min((q[1][np.unique(q[2])] @ Ry.T)[:, 1].min() for q in L)
    prj = lambda Q: (Q[..., 0] * s + WW / 2, HH - ss * 2 - (Q[..., 1] - base) * s)
    for nome, P, f, vies, alca in L:
        T = tri(f); N = normais(P, T); N = N @ Ry.T; Q = P @ Ry.T; x, y = prj(Q)
        if nome == 'mochila' and N[np.argmax(Q[:, 1])][1] < 0: N = -N
        for a, b, c in T:
            x0, x1, y0, y1 = int(max(0, min(x[a], x[b], x[c]))), int(min(WW - 1, max(x[a], x[b], x[c]) + 1)), int(max(0, min(y[a], y[b], y[c]))), int(min(HH - 1, max(y[a], y[b], y[c]) + 1))
            d = (y[b] - y[c]) * (x[a] - x[c]) + (x[c] - x[b]) * (y[a] - y[c])
            if x1 < x0 or y1 < y0 or abs(d) < 1e-9: continue
            X, Y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
            u = ((y[b] - y[c]) * (X - x[c]) + (x[c] - x[b]) * (Y - y[c])) / d; v = ((y[c] - y[a]) * (X - x[c]) + (x[a] - x[c]) * (Y - y[c])) / d; t = 1 - u - v
            z = u * Q[a, 2] + v * Q[b, 2] + t * Q[c, 2] + vies; k = (u >= -.001) & (v >= -.001) & (t >= -.001) & (z > Z[Y, X])
            if not k.any(): continue
            Z[Y[k], X[k]] = z[k]; I[Y[k], X[k]] = nomes.index('alca' if alca is not None and alca[[a, b, c]].all() else nome)
            NN[Y[k], X[k]] = (u[..., None] * N[a] + v[..., None] * N[b] + t[..., None] * N[c])[k]
    luz = NN @ np.array([.42, .38, .82]); R = {}
    for j in range(h):
        for i in range(w):
            q = np.s_[j * ss:(j + 1) * ss, i * ss:(i + 1) * ss]; c = np.bincount(I[q].ravel(), minlength=7)
            if c[0] > ss * ss * .52: continue
            m = 6 if c[6] > ss * ss * .3 else int(np.argmax(c[1:])) + 1; k = I[q] == m
            R[i, j] = (nomes[m], float(luz[q][k].mean()), float(Z[q][k].mean()))
    cab = (np.c_[C.V, np.ones(len(C.V))] @ M[nm.index('head')].T)[:, :3][(C.V[:, 1] > 5.9)] @ Ry.T
    x, y = prj(cab)
    return R, ((x.min() + x.max()) / 2 / ss, y.min() / ss, y.max() / ss)

if __name__ == '__main__':
    import pickle, sys, time
    t = time.time(); C, M, B, Tc, p = veste()
    pickle.dump((C.V, C.W, C.nomes, B, Tc, p, M, C.J), open(sys.argv[1], 'wb')); print('simulado em', round(time.time() - t, 1), 's', {k: v[0].shape for k, v in p.items()}, B[np.unique(C.F)].min(0), B[np.unique(C.F)].max(0))
