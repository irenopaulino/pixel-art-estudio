"""Sons do jogo feitos por conta: ruido e tom que descem. Gera os .wav desta pasta."""
import math, os, random, struct, wave
T, R, A = 22050, random.Random(4), os.path.dirname(os.path.abspath(__file__))
def chiado(dur, f0, vol, f1=None, alto=False):
    f1, y, o = f1 or f0, 0, []
    for i in range(int(dur * T)):
        u = i / (dur * T); k = 1 - math.exp(-2 * math.pi * f0 * (f1 / f0) ** u / T); x = R.uniform(-1, 1) * (1 - u) ** 2.5; y += k * (x - y); o.append(vol * (x - y if alto else y))
    return o
def tom(a, b, dur, vol, forma='seno'):
    o, p = [], 0
    for i in range(int(dur * T)):
        t = i / T; p += a * (b / a) ** (t / dur) / T; q = p % 1; at = min(.03, dur / 4)
        o.append(vol * (t / at if t < at else .001 ** ((t - at) / (dur - at))) * (math.sin(2 * math.pi * p) if forma == 'seno' else 2 * q - 1 if forma == 'serra' else 1 if q < .5 else -1))
    return o
def junta(*L):
    n = max(int(a * T) + len(s) for a, s in L); o = [0] * n
    for a, s in L:
        for i, v in enumerate(s): o[int(a * T) + i] += v
    return o
def grava(nome, o):
    m = max(1, max(map(abs, o)) / .95); w = wave.open(f'{A}/{nome}.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(T); w.writeframes(b''.join(struct.pack('<h', int(v / m * 32767)) for v in o)); w.close()
grava('tiro', junta((0, chiado(.5, 5200, 1.4, 240)), (0, tom(170, 42, .16, .7)))); grava('seco', chiado(.03, 3000, .4, alto=True)); grava('tira', chiado(.05, 2200, .5)); grava('poe', junta((0, chiado(.06, 1500, .7)), (.13, chiado(.05, 3200, .5))))
grava('acerta', chiado(.12, 900, 1.6, 200)); grava('passo', chiado(.07, 520, .8)); grava('corpo', junta((0, chiado(.2, 260, 2.5)), (0, tom(80, 40, .15, .4)))); grava('capsula', junta((0, tom(3900, 3600, .07, .25)), (.02, tom(5200, 5000, .05, .15))))
grava('dor', junta((0, tom(190, 95, .22, .4, 'serra')), (0, chiado(.12, 700, .8))))
for i, f in enumerate((72, 85, 101)): grava(f'geme{i}', junta((0, tom(f, f * .7, 1.1, .35, 'serra')), (0, tom(f * 1.02, f * .66, 1.1, .25, 'quadrada'))))

def vento(seg=12):
    """vento grave que incha e some, com um tom baixo no fundo; o fim emenda no comeco"""
    n, e = seg * T, 2 * T; y = z = 0; o = []
    for i in range(n + e):
        t = i / T; f = 260 + 170 * math.sin(2 * math.pi * t / 6); k = 1 - math.exp(-2 * math.pi * f / T); y += k * (R.uniform(-1, 1) - y); z += k * (y - z)
        o.append(z * (1.5 + .9 * math.sin(2 * math.pi * t / 4 + 1)) + .10 * math.sin(2 * math.pi * 41 * t) + .07 * math.sin(2 * math.pi * 43.5 * t))
    return [o[i] if i >= e else o[i] * (i / e) + o[n + i] * (1 - i / e) for i in range(n)]
grava('vento', vento())
grava('golpe', chiado(.16, 700, .55, 2600)); grava('soco', junta((0, chiado(.09, 420, 2.2, 120)), (0, tom(120, 48, .12, .8)), (.01, chiado(.04, 2600, .35))))      # braco cortando o ar e pancada seca
