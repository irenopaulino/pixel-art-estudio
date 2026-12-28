"""Sons de impacto feitos na conta, 22050 Hz: tiro com peso, cabeça, pancada de soco, cápsula no chão, passo na terra, corpo caindo."""
import numpy as np, wave, os
T = 22050; R = np.random.default_rng(7); P = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'godot/som/')
def t(s): return np.arange(int(T * s)) / T
def ruido(s, lo, hi): n = len(t(s)); F = np.fft.rfft(R.normal(size=n)); f = np.fft.rfftfreq(n, 1 / T); F *= (1 / (1 + (lo / np.maximum(f, 1)) ** 4)) * (1 / (1 + (f / hi) ** 4)); x = np.fft.irfft(F, n); return x / np.abs(x).max()
def grave(s, a, b, k): x = t(s); return np.sin(2 * np.pi * np.cumsum(b + (a - b) * np.exp(-x * k)) / T)
def cai(s, k): return np.exp(-t(s) * k)
def grava(n, x, v=.95):
    x = np.tanh(x * 1.4); x = x / np.abs(x).max() * v; x[-200:] *= np.linspace(1, 0, 200); w = wave.open(P + n + '.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(T); w.writeframes((x * 32767).astype('<i2').tobytes()); w.close(); print(n, round(len(x) / T, 2), 's')
eco = lambda x, d, g: x + g * np.r_[np.zeros(int(d * T)), x][:len(x)]
seco = 2.2 * ruido(1.5, 1500, 9500) * cai(1.5, 130) + 1.5 * ruido(1.5, 300, 7000) * cai(1.5, 36) + 1.7 * grave(1.5, 170, 40, 24) * cai(1.5, 12) + .5 * ruido(1.5, 80, 900) * cai(1.5, 8)      # estalo, estouro, soco no peito
grava('tiro', eco(eco(seco, .16, .20) + .16 * ruido(1.5, 90, 1300) * cai(1.5, 3.2), .37, .12))      # e a mata devolve
grava('acerta', 1.2 * ruido(.22, 150, 2200) * cai(.22, 32) + grave(.22, 170, 60, 30) * cai(.22, 22))
grava('cabeca', 1.4 * ruido(.4, 700, 6000) * cai(.4, 45) + 1.1 * grave(.4, 220, 50, 30) * cai(.4, 14) + .6 * ruido(.4, 200, 1600) * cai(.4, 12) * (.5 + .5 * np.sin(2 * np.pi * 31 * t(.4))))
grava('soco', 1.3 * ruido(.3, 90, 1300) * cai(.3, 34) + 1.5 * grave(.3, 140, 46, 26) * cai(.3, 15))
x = t(.28); grava('capsula', sum(np.sin(2 * np.pi * f * (x - d)) * np.exp(-np.maximum(x - d, 0) * 60) * (x > d) * g for d, g in ((0, 1), (.09, .5), (.15, .25)) for f in (4100, 6230)), .35)
for k in range(3): grava(f'passo{k}', ruido(.13, 120, 1500 + 500 * k) * cai(.13, 40) + .9 * grave(.13, 105 - 9 * k, 55, 40) * cai(.13, 32), .8)
grava('corpo', 1.2 * ruido(.5, 60, 800) * cai(.5, 17) + 1.5 * grave(.5, 100, 38, 18) * cai(.5, 11))
