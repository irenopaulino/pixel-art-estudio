#!/usr/bin/env python3
"""Atalho da ferramenta. Exemplos:
  python3 pixel.py lista
  python3 pixel.py novo pessoa espiao
  python3 pixel.py fazer arte/espiao.txt
  python3 pixel.py instalar ../meu-jogo    poe a ferramenta em outro projeto
  python3 pixel.py testar"""
import os, runpy, shutil, subprocess, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
PROG = os.path.join(AQUI, '.claude', 'skills', 'pixel-art-estudio', 'scripts', 'oficina.py')
if sys.argv[1:2] == ['testar']:
    sys.exit(subprocess.call(['node', os.path.join(AQUI, 'fonte', 'testar.js')]))
if sys.argv[1:2] == ['instalar']:
    alvo = sys.argv[2] if len(sys.argv) > 2 else ''
    if not os.path.isdir(alvo):
        sys.exit('ERRO: diga a pasta do projeto, que ja precisa existir. Exemplo: python3 pixel.py instalar ../meu-jogo')
    if os.path.realpath(alvo) == os.path.realpath(AQUI):
        sys.exit('ERRO: essa pasta e a da propria ferramenta.')
    para = os.path.join(alvo, '.claude', 'skills', 'pixel-art-estudio')
    shutil.copytree(os.path.dirname(os.path.dirname(PROG)), para, dirs_exist_ok=True, ignore=shutil.ignore_patterns('__pycache__'))
    guia, marca = os.path.join(alvo, 'AGENTS.md'), '## Pixel art (pixel-art-estudio)'
    antes = open(guia, encoding='utf-8').read() if os.path.exists(guia) else ''
    if marca not in antes:
        with open(guia, 'a', encoding='utf-8') as f:
            f.write(('\n\n' if antes else '') + marca + """
Pediram sprite, personagem, bicho, item, cenario ou animacao em pixel art? Faca voce mesmo, do pedido ao arquivo pronto, com:
```
python3 .claude/skills/pixel-art-estudio/scripts/oficina.py lista
python3 .claude/skills/pixel-art-estudio/scripts/oficina.py novo pessoa NOME      # pessoa medieval fofo bicho item cena
python3 .claude/skills/pixel-art-estudio/scripts/oficina.py fazer arte/NOME.txt   # depois de mudar o texto
```
Passo a passo: `.claude/skills/pixel-art-estudio/SKILL.md`. Os corpos de bicho pedem credito: `CREDITOS.md`, na mesma pasta.
""")
    print(f'Instalado em {para}\nInstrucoes em {guia}')
    sys.exit()
sys.argv[0] = PROG
runpy.run_path(PROG, run_name='__main__')
