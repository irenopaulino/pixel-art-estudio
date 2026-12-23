# Pixel Art Estúdio: instruções para qualquer agente

Ferramenta que transforma um texto curto em pixel art para jogo, já animada. Você escreve o texto, o programa desenha.

**Faça tudo sozinho, do pedido ao arquivo pronto.** A pessoa só pede. Não mande ela copiar, colar, rodar comando ou abrir `oficina.html`.

## Fazer um desenho
```
python3 pixel.py lista                 # o que existe: corpos, poses, roupas, cores
python3 pixel.py novo pessoa espiao    # cria arte/espiao.txt (tipos: pessoa medieval fofo bicho item cena)
                                       # mude o texto conforme o pedido
python3 pixel.py fazer arte/espiao.txt # confere, desenha, anima e exporta para arte/espiao/
```
- Deu `ERRO`: conserte o texto e rode `fazer` de novo, até aparecer `PRONTO`.
- Abra `arte/espiao/ver.png` e olhe antes de responder. Não consegue abrir imagem? Entregue e avise que não viu.
- Faltou detalhe no pedido? Escolha, faça e conte o que escolheu.
- Entregue o `ver.png` e os GIFs. Para o jogo vão `folha.png` e `folha.json`.
- Nunca desenhe corpo de gente ou bicho linha por linha: use os corpos prontos.
- Sem época no pedido, a roupa é de hoje. Medieval, só se pedirem.
- Passo a passo completo, estilo travado e imagem de referência: `.claude/skills/pixel-art-estudio/SKILL.md`.
- Formato do texto: `.claude/skills/pixel-art-estudio/guia/MANUAL.txt`.

## Só se você não consegue rodar programas (IA de conversa)
Leia `COLE-NA-IA.txt` e responda só com o bloco de texto que ele descreve. A pessoa cola em `oficina.html`, que desenha.

## Usar em outro projeto
`python3 pixel.py instalar CAMINHO_DO_PROJETO` copia a ferramenta para lá e ensina os agentes daquele projeto a usar.
Depois, lá dentro: `python3 .claude/skills/pixel-art-estudio/scripts/oficina.py novo pessoa espiao`, e `fazer` do mesmo jeito.

## Mexer na ferramenta
- Edite `fonte/` ou `bases/` e rode `python3 montar.py`. Ele refaz `COLE-NA-IA.txt`, `guia/MANUAL.txt` e `oficina.html`: não edite esses três à mão.
- `fonte/nucleo.js` e `scripts/oficina.py` têm que dar o mesmo resultado. Confira com `python3 pixel.py testar` (precisa do Node).
- Não apague o crédito dos corpos no `README.md`.
