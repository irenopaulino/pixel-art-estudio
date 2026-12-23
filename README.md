# Pixel Art Estúdio

**Gerador de pixel art para jogos.** Cria sprites novos, pixel por pixel, e já entrega animados.
Não gera foto e não edita foto.

Pixel art para jogo com **qualquer IA**, até as gratuitas. A IA só escreve um texto curto. Quem desenha é o programa,
que também anima, acha os erros e diz para a IA o que consertar.

## Cinco jeitos de pedir
- **Travar um estilo:** mande de 1 a 5 imagens. O programa lê luz, cores e tamanho do pixel, e tudo que você pedir depois sai assim.
- **Gente realista:** "um espião de jaqueta, com pistola". O normal é roupa de hoje; medieval, só escolhendo. O corpo humano e as roupas já vêm prontos, com proporção certa.
- **Por texto:** "um rei malvado de capa roxa".
- **Traduzir uma imagem:** um PNG ou JPG vira sprite em pixel art, editável e animado.
- **No estilo de uma imagem:** "faça um arqueiro neste estilo". O programa lê o padrão dos pixels e a IA cria outro personagem com ele.

## Num agente de programação (Claude Code, Codex, Cursor)
Abra este repositório no agente e peça o desenho. Claude Code, Codex, Cursor, Copilot e Gemini acham as instruções sozinhos.
Se o seu não achar, diga: "leia o AGENTS.md".

Depois é só pedir: "faz um espião de jaqueta, andando". O agente escreve, desenha, confere, anima e entrega os arquivos. Você não roda nada.

**Para usar no seu jogo**, peça ao agente: "instala o pixel-art-estudio neste projeto". Ele roda `python3 pixel.py instalar PASTA_DO_JOGO`.

## Pelo celular ou navegador (ChatGPT, DeepSeek, Gemini, qualquer uma)
1. Baixe o arquivo `oficina.html` e abra no navegador. Funciona sem internet.
2. Escreva o que você quer e toque em **Copiar pedido para a IA**.
3. Cole na conversa com a IA. Copie a resposta dela.
4. Volte na Oficina e toque em **Colar e desenhar**. O personagem aparece, já se mexendo.
5. Quer mudar? Escreva o que quer, toque em **Copiar laudo para a IA** e cole na mesma conversa.
6. Baixe os GIFs, a folha PNG e os dados para o jogo.

### Travar o estilo
1. No passo 1, em **Travar um estilo**, escolha suas imagens.
2. Toque na imagem que manda na cor e em **Travar este estilo**.
3. Descreva o que quer e copie o pedido. Pessoa, castelo ou objeto sai com aquela luz.

### Traduzir uma imagem
1. Ainda no passo 1, abra a imagem e arraste o dedo em volta de **um personagem só**. Sobrou cenário? Toque nele para apagar.
2. **Traduzir em pixel art** refaz a figura. Se ela já é pixel art, recupera pixel por pixel. Se é um desenho comum, faz a
   primeira versão, e a IA melhora com o laudo.
3. **Criar outro neste estilo** liga o estilo. Descreva o que quer, copie o pedido e cole na IA.
4. Com um estilo ligado, abra outra imagem e toque em **Traduzir**: ela sai com as cores e o contorno daquele estilo.

Sem a página, dá para copiar o arquivo `COLE-NA-IA.txt` inteiro e escrever o pedido no final.

## O que vem pronto
- **Bases:** herói de lado (parado, andando, pulando, levando dano), pessoa de frente, pessoa alta, gosma, morcego.
- **Corpos realistas:** homem, magro, forte e mulher, em 6 poses paradas (parado, dois passos, guarda, arco e sentado) e andando. Já saem animados: respirando e andando. Roupas antigas e de hoje (terno, jaqueta, colete, pistola).
- **Bichos de quatro patas:** cão, lobo e felino, parados, andando e correndo. Com cabeças extras, chamas, juba, coleira, espinhos e sela.
- **Roupas que se ajustam ao corpo e à pose:** capa, capuz, túnica, vestido, casaco, cinto, mochila, aljava, chapéu, cabelo comprido, barba, luvas, arco, espada, cajado.
- **Peças da base herói:** chapéu de mago, coroa, elmo, barba, cabelo comprido, orelhas, óculos, capa, espada, cajado, escudo.
- **Modelos:** poção, espada, bloco de pedra, estrela de magia.

## O que esperar
- Pela ficha, com base e peças, a IA só escolhe: o desenho difícil já está feito. É o caminho mais seguro.
- Do zero, depende da IA. A simples erra mais e precisa de mais voltas com o laudo.
- No estilo de uma imagem, cores, contorno e degrau dos tons o programa garante. Forma, proporção e detalhe dependem da IA.
- Imagem com fundo liso ou transparente funciona melhor. Foto cheia de coisa precisa de recorte.
- Os corpos de gente foram feitos a partir do corpo base do MakeHuman, que é de domínio público (CC0). Os de bicho, a partir do modelo
  "Fox" da Khronos: modelo de PixelMannen (CC0), esqueleto e animação de tomkranis (CC BY 4.0, https://creativecommons.org/licenses/by/4.0/),
  conversão de @AsoboStudio e @scurest (CC BY 4.0). Forma e proporção foram alteradas e viraram pixel. **Mantenha este crédito** se usar os bichos no jogo.
- Estilo pode ser seguido; personagem e sprite dos outros, não. Copie só arte sua ou com licença.
- Corpos de gente e de bicho são só de lado. Frente e costas ainda não tem. Ave, peixe, inseto e dragão também não têm corpo pronto.
- O estilo travado copia luz, cor e contraste. O tamanho do pixel vira recomendação para a IA, não é forçado.
- O laudo garante a técnica. Se ficou bonito, quem decide é você.
