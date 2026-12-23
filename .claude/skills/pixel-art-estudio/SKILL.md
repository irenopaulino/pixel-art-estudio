---
name: pixel-art-estudio
description: Desenha e anima pixel art para jogos a partir de um pedido em texto ou de uma imagem de referência (PNG, JPG, sprite ou foto de tela), com bases e peças prontas, laudo automático de erros e exportação para PNG, GIF e JSON. Use quando pedirem personagem, inimigo, item, bloco de cenário, efeito ou animação em pixel art. Funciona com modelos simples: um comando cria o modelo e outro desenha, anima e exporta.
---

# Pixel art em texto

Você escreve um texto curto. `scripts/oficina.py` desenha, aponta os erros com o número da linha e exporta.
Não gere imagem com IA e não desenhe com fórmula.

## Siga exatamente
`OFICINA` abaixo quer dizer `python3 CAMINHO_DESTA_PASTA/scripts/oficina.py` (no repositório da ferramenta, `python3 pixel.py`). No Windows, use `python`.
**Você faz tudo sozinho, do pedido ao arquivo pronto.** A pessoa só pede: não mande ela copiar, colar, rodar comando nem abrir página.
Faltou detalhe? Escolha você, faça e conte o que escolheu. O Pillow, única dependência, se instala sozinho.

1. **Comece de um modelo:** `OFICINA novo TIPO nome`. Ele cria `arte/nome.txt`, que já funciona.
   | Pedido | TIPO |
   |---|---|
   | pessoa, corpo de adulto (espião, policial, soldado) | `pessoa` |
   | pessoa de fantasia ou época antiga | `medieval` |
   | personagem cabeçudo, gosma, morcego | `fofo` |
   | bicho de quatro patas, monstro com corpo de bicho | `bicho` |
   | objeto, joia, comida | `item` |
   | castelo, casa, paisagem | `cena` |
2. **Mude o texto** conforme o pedido. `OFICINA lista` mostra corpos, poses, roupas e cores que existem. Dúvida no formato: `guia/MANUAL.txt`.
3. **Rode** `OFICINA fazer arte/nome.txt`. Ele confere, desenha, anima e exporta para `arte/nome/`.
   Deu `ERRO`? Conserte o texto e rode de novo, até terminar em `PRONTO`.
4. **Abra `arte/nome/ver.png` e olhe.** Dá para reconhecer a figura? A roupa é a que pediram? Conserte uma coisa por vez, no máximo 5 voltas.
   Se você não consegue abrir imagem, siga em frente e avise que não viu o resultado.
5. Entregue `ver.png` e os GIFs para a pessoa e diga qual é o ponto mais fraco. Pediram dentro de um jogo? Copie `folha.png` e `folha.json`
   para a pasta de arte dele. No `.json`, cada sprite tem posição, tamanho e o ponto dos pés, e cada animação tem os quadros e o tempo em milésimos.

**Nunca:** desenhar corpo de gente ou de bicho linha por linha (sai torto); usar roupa medieval sem pedirem (o normal é roupa de hoje);
gerar a imagem com outro programa; inventar nome de roupa ou corpo que não está na `lista`.

## Quando a pessoa manda imagens para travar o estilo
1. Rode `OFICINA travar a.png b.png c.png --manda 1 -o arte/trava`. `--manda` diz qual imagem manda na cor.
2. Conte para a pessoa o que elas têm em comum e o que muda. Leia `arte/trava_para_ia.txt`.
3. Em todo desenho depois disso, passe a trava antes: `OFICINA fazer arte/nome.txt --trava arte/trava.txt`.
4. A imagem manda em COMO é desenhado. O pedido manda em QUEM é.

## Problemas comuns e o conserto
| O que se vê | Causa | Conserto |
|---|---|---|
| Corpo torto, braço comprido | corpo inventado | `JUNTA` de um corpo pronto |
| Bicho parece saco ou batata | desenhado linha por linha | `JUNTA cao_`, `lobo_` ou `felino_` |
| Roupa parece telha ou lata | muitas dobras iguais e retas | 2 ou 3 dobras largas, saindo do ombro ou do cinto |
| Capuz parece touca | pano colado na cabeça | `VESTE capuz`; pano sobrando atrás e no ombro |
| Barra da roupa reta | corte de régua | suba e desça 1 ou 2 pixels, em pontas |
| Arma solta da mão | posição chutada | prenda em `mao_frente` |
| Rosto ou mão sumiu | roupa por cima | `VESTE rosto` ou `VESTE maos` no fim |
| Roupa que ninguém pediu | a IA chutou | sem época no pedido, roupa de hoje |
| Luz certa e forma errada | copiou só a cor | corpo e roupa primeiro, trava depois |

## Quando a pessoa manda uma imagem para traduzir ou imitar um personagem
1. Rode `OFICINA referencia IMAGEM -o arte/ref`. Em foto de tela, recorte um personagem: `--recorte X Y LARGURA ALTURA`.
2. Abra `arte/ref.png`: à esquerda o original, à direita o que o programa leu. Se veio cenário junto, recorte mais perto.
3. Descubra o que ela quer:
   - **Coisa nova no mesmo estilo:** leia `arte/ref_estilo.txt` inteiro. Comece o seu arquivo com as linhas `PALETA` e `ESTILO` dele
     e desenhe um personagem novo, com a mesma altura, proporção, tamanho de olho, quantidade de tons e tamanho de mancha.
     Figura com mais de 28 pixels de altura: desenhe do zero (`SPRITE`), com `guia/TECNICA.md` aberto.
   - **Traduzir a imagem em pixel art** (dela ou com licença): `arte/ref.txt` já é o desenho editável e animável. Se era pixel art,
     está pronto. Se era desenho ou foto, é a primeira versão: refaça olho, rosto, mãos e contorno, que são o que a redução estraga.
     Para traduzir **com o estilo de outra imagem**, ponha as linhas `PALETA` e `ESTILO` dela no começo do arquivo e use `--altura` igual.
4. Ponha o seu desenho ao lado da referência e compare: altura, cabeça, olho, contorno, contraste, detalhe. Conserte o mais diferente.
5. Estilo pode ser seguido. Personagem e sprite de jogo dos outros não entram no jogo dela.

## Quando ler mais
- Desenhar do zero ou melhorar a qualidade: `guia/TECNICA.md`.
- Movimento além dos prontos, efeito ou partícula: `guia/ANIMACAO.md`.
- Exemplos que funcionam: `exemplos/fichas.txt` (simples), `exemplos/cogumelo.txt` (do zero) , `exemplos/gente_realista.txt` (corpo e roupa prontos), `exemplos/bichos.txt` (cérbero, lobo, leão e viajante animados), `exemplos/gente_moderna.txt` (espião, agente e soldado) e `exemplos/arqueiro_realista.txt` (cena com roupa desenhada à mão).

## Regras
- Uma etapa por vez. Não diga que ficou bom sem ter olhado; diga o ponto mais fraco.
- Nunca mude um desenho aprovado sem pedirem. Faça uma cópia com outro nome.
- Todos os desenhos do jogo: mesma luz, mesmo contorno, mesmo tamanho de pixel.
- O laudo mede técnica, não beleza.
