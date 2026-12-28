"""Costura a roupa em cima do corpo e deixa o tecido cair de verdade. Grava as peças finas (cheias de dobra) em roupa.npz."""
import sys, numpy as np, bpy, corpo
SAIDA = sys.argv[1]; V, F, G, O, W = corpo.carrega(corpo.HOMEM); J = corpo.juntas(O); P = corpo.pesos(W, len(V)); I = {n: k for k, n in enumerate(corpo.OSSOS)}
FC = [F[i] for i in G['body']]; dono = P.argmax(1)
def malha(n, V, F):
    m = bpy.data.meshes.new(n); m.from_pydata([(x, -z, y) for x, y, z in V], [], F); m.update(); o = bpy.data.objects.new(n, m); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o; return o
def recorta(quero):
    f = [q for q in FC if all(quero[v] for v in q)]; u = sorted({v for q in f for v in q}); k = {v: i for i, v in enumerate(u)}; return np.array(u), [[k[v] for v in q] for q in f]
def vizinhos(n, F):
    A = [set() for _ in range(n)]
    for q in F:
        for a, b in zip(q, q[1:] + q[:1]): A[a].add(b); A[b].add(a)
    return [list(a) for a in A]
def alisa(X, F, vezes, k=.5):
    A = vizinhos(len(X), F); m = max(map(len, A)); T = np.array([(a * m)[:m] if a else [i] * m for i, a in enumerate(A)])
    for _ in range(vezes): X = X * (1 - k) + X[T].mean(1) * k
    return X
def normais(X, F):
    N = np.zeros_like(X); f = np.array([q if len(q) == 4 else q + q[-1:] for q in F]); n = np.cross(X[f[:, 2]] - X[f[:, 0]], X[f[:, 3]] - X[f[:, 1]])
    for k in range(4): np.add.at(N, f[:, k], n)
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
def pontos(o):
    d = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); X = np.array([v.co[:] for v in d.vertices]); return np.stack([X[:, 0], X[:, 2], -X[:, 1]], 1), [list(p.vertices) for p in d.polygons]
def tecido(nome, X, F, preso, sobra, duro, quadros=28):
    o = malha(nome, X, F); g = o.vertex_groups.new(name='preso'); [g.add([int(i)], float(preso[i]), 'REPLACE') for i in np.nonzero(preso > .01)[0]]
    s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = 1; c = o.modifiers.new('c', 'CLOTH'); t = c.settings; t.quality = 8; t.mass = .35; t.vertex_group_mass = 'preso'; t.shrink_min = -sobra; t.tension_stiffness = t.compression_stiffness = 18; t.shear_stiffness = 6; t.bending_stiffness = duro; t.tension_damping = t.compression_damping = 8; t.air_damping = 3
    c.collision_settings.collision_quality = 3; c.collision_settings.distance_min = .003; c.collision_settings.use_self_collision = False; c.point_cache.frame_end = quadros
    return o
bpy.ops.wm.read_factory_settings(use_empty=True); cena = bpy.context.scene; cena.frame_end = 30
manequim = malha('corpo', V, FC); col = manequim.modifiers.new('k', 'COLLISION'); manequim.collision.thickness_outer = .004; manequim.collision.cloth_friction = 20
y = V[:, 1]; sai = {}
# calça: solta na perna, junta na bota
u, f = recorta((y < 1.07) & (y > .075) & (P[:, [I['mao_d'], I['mao_e'], I['ante_d'], I['ante_e']]].sum(1) < .2)); X = alisa(V[u], f, 14); X = X + normais(X, f) * (.015 + .010 * np.clip((.55 - X[:, 1:2]) / .4, 0, 1)); q = X[:, 1]
calca = tecido('calca', X, f, np.clip((q - .90) / .06, 0, 1) + np.clip((.12 - q) / .03, 0, 1) * .8, .10, .8)
# camisa: só aparece no peito
u, f = recorta((y > .92) & (y < 1.50) & (np.abs(V[:, 0]) < .2) & (P[:, 5:].sum(1) - P[:, [11, 14]].sum(1) < .5)); X = alisa(V[u], f, 10); sai['camisa'] = (X + normais(X, f) * .008, f)
# jaqueta aberta na frente
braco = P[:, 5:11].sum(1); mao = P[:, [7, 10]].sum(1); cabeca = P[:, 4]
u, f = recorta((y > .93) & (y < 1.575) & (mao < .75) & (cabeca < .5) & (~((np.abs(V[:, 0]) < .022 + .035 * np.clip((V[:, 1] - 1.2) / .25, 0, 1)) & (V[:, 2] > .0) & (y < 1.60)) | (y < 0)))
X = alisa(V[u], f, 12); N = normais(X, f); t = np.clip((1.20 - X[:, 1]) / .15, 0, 1) * (np.abs(X[:, 0]) < .24); gola = np.clip((X[:, 1] - 1.49) / .06, 0, 1) * (np.abs(X[:, 0]) < .12); X = X + N * (.027 + .010 * t - .006 * gola)[:, None]
barra = np.clip((.965 - X[:, 1]) / .03, 0, 1) * (np.abs(X[:, 0]) < .24); pr = np.maximum(np.clip((X[:, 1] - 1.41) / .05, 0, 1), barra * .9); ponta = np.clip((mao[u] - .15) / .3, 0, 1)
jaq = tecido('jaqueta', X, f, np.maximum(pr, ponta * .9), .11, 1.2)
for k in range(1, 29): cena.frame_set(k)
sai['calca'] = pontos(calca); sai['jaqueta'] = pontos(jaq); D = {}
for n, (X, f) in sai.items(): D[n + '_v'] = X; D[n + '_f'] = np.array([q if len(q) == 4 else q + q[-1:] for q in f])
np.savez(SAIDA, **D); print({n: (len(X), X.min(0).round(2), X.max(0).round(2)) for n, (X, f) in sai.items()})
