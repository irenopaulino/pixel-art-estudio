"""Os desenhos do cenario em texto: um caractere por ponto, um caractere por cor. O jogo monta tudo a partir de desenhos/*.txt.
python3 grade.py          grava so os desenhos que ainda nao existem (o que foi mexido a mao fica como esta)
python3 grade.py silo     desenha o silo de novo por cima"""
import os, sys
from PIL import Image
import cena
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'desenhos')
CORES = open(cena.D + '/trava.txt').read().split('PALETA')[1].split('\n')[0].split()
LETRA = dict(zip(CORES, 'KXkFfVvGgCWPMmTtBbLnOSASpqrjhisuy'.replace('SAS', 'aAS')))        # escuro em maiuscula de preferencia; '.' e vazio
assert len(set(LETRA.values())) == len(CORES) == 33

def grava(nome, d):
    import coisas; 'pinheiro' in nome or coisas.economiza(d)
    import limpeza, numpy as np
    f = np.zeros((d.t.h, d.t.w), bool)
    for x, y in d.fixo:
        if 0 <= x < d.t.w and 0 <= y < d.t.h: f[y, x] = True
    i = np.array(limpeza.limpa(d.t.img(), f)); d.t.p = {(int(x), int(y)): '%02x%02x%02x' % tuple(i[y, x, :3]) for y, x in zip(*np.nonzero(i[..., 3]))}
    p = {q: c for q, c in d.t.p.items()}; xs, ys = [x for x, _ in p], [y for _, y in p]; a, b, e, f = min(xs), max(xs), min(ys), max(ys)
    with open(f'{P}/{nome}.txt', 'w') as g:
        g.write('CORES ' + ' '.join(f'{l}={c}' for c, l in LETRA.items() if c in p.values()) + f'\nPE {d.x - a} {d.y - e}\n')
        for y in range(e, f + 1): g.write(''.join(LETRA[p[x, y]] if (x, y) in p else '.' for x in range(a, b + 1)) + '\n')
def le(nome):
    """texto -> sprite: devolve a imagem e onde fica o pe"""
    l = open(f'{P}/{nome}.txt').read().split('\n'); cor = {q.split('=')[0]: q.split('=')[1] for q in l[0].split()[1:]}; x, y = map(int, l[1].split()[1:]); L = [k for k in l[2:] if k]
    assert set(cor.values()) <= cena.PAL and len({len(k) for k in L}) == 1, nome
    i = Image.new('RGBA', (len(L[0]), len(L))); i.putdata([(0, 0, 0, 0) if c == '.' else cena.o.rgb(cor[c]) + (255,) for k in L for c in k]); return i, x, y

def todos():
    import coisas
    D = {n: getattr(coisas, n) for n in ('cabana', 'carro', 'carroca', 'poco', 'silo', 'covas', 'seca')}
    for faixa, tons, M in (('longe', ('70857d',) * 3, ((66, 140, .06), (54, 110, .05), (74, 168, .07))), ('meio', ('425359', '425359', '4c5b5c'), ((104, 206, .07), (84, 150, .06), (116, 236, .08))), ('perto', ('22242b', '333a3c', '4c5b5c'), ((156, 262, .08), (180, 290, .1), (140, 214, .07), (168, 318, .12)))):
        for i, (w, h, nu) in enumerate(M): D[f'pinheiro_{faixa}{i + 1}'] = lambda w=w, h=h, t=tons, s=7 * i + h, nu=nu: coisas.pinheiro(w, h, t, s, nu)
    return D
if __name__ == '__main__':
    os.makedirs(P, exist_ok=True); D = todos()
    for n, f in D.items():
        if n in sys.argv[1:] or len(sys.argv) == 1 and not os.path.exists(f'{P}/{n}.txt'):
            d = f(); grava(n, d); i, x, y = le(n); t = d.t.img().crop(d.t.img().getbbox()); assert t.tobytes() == i.tobytes(), n; print(n, i.size)
