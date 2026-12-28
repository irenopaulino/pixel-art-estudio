"""Tira o vazio das folhas de gente: guarda so o desenho de cada quadro, um ao lado do outro. O desenho nao muda.
Uso: python3 aperta.py PASTA. Escreve gente.json: folha -> quadro -> [x, y, largura, altura, recuo x, recuo y]. Folha ja apertada e deixada como esta."""
import json, os, sys
from PIL import Image

def aperta(pasta, largura=1024):
    info = json.load(open(f'{pasta}/mundo.json')); alvo = f'{pasta}/gente.json'; T = json.load(open(alvo)) if os.path.exists(alvo) else {}; antes = depois = 0
    for nome, ate in (('homem', 12), ('braco', 12), ('zumbi', 17)):
        F = info[nome]
        for n in range(ate):
            c = f'{pasta}/{nome}{n}.png'; im = Image.open(c).convert('RGBA'); w, h = (int(F[k] * info['escalas'][n] + .5) for k in 'wh')
            if im.width != w * F['col']: continue
            Q = []
            for i in range(im.width // w * (im.height // h)):
                x, y = i % F['col'] * w, i // F['col'] * h; b = im.crop((x, y, x + w, y + h)).getbbox(); Q.append((x, y, *b) if b else None)
            lugar = [[0, 0, 0, 0, 0, 0] for _ in Q]; x = y = alta = 0
            for i in sorted((i for i in range(len(Q)) if Q[i]), key=lambda i: Q[i][3] - Q[i][5]):
                l, a = Q[i][4] - Q[i][2], Q[i][5] - Q[i][3]
                if x + l > largura: x, y, alta = 0, y + alta + 1, 0
                lugar[i] = [x, y, l, a, Q[i][2], Q[i][3]]; x += l + 1; alta = max(alta, a)
            o = Image.new('RGBA', (largura, y + alta))
            for q, p in zip(Q, lugar):
                if q: o.paste(im.crop((q[0] + q[2], q[1] + q[3], q[0] + q[4], q[1] + q[5])), p[:2])
            for i, (q, p) in enumerate(zip(Q, lugar)):       # confere: remontado tem que dar o mesmo quadro
                r = Image.new('RGBA', (w, h)); r.paste(o.crop((p[0], p[1], p[0] + p[2], p[1] + p[3])), (p[4], p[5])); x, y = i % F['col'] * w, i // F['col'] * h
                assert r.tobytes() == im.crop((x, y, x + w, y + h)).tobytes(), (nome, n, i)
            antes += im.width * im.height * 4; depois += o.width * o.height * 4; o.save(c, optimize=True); T[nome + str(n)] = lugar
    json.dump(T, open(alvo, 'w'), separators=(',', ':')); print('folhas de gente: %.0f MB -> %.0f MB' % (antes / 1e6, depois / 1e6))
if __name__ == '__main__': aperta(sys.argv[1])
