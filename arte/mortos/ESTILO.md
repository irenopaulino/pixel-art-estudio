# Estilo do projeto

O conteúdo muda, a assinatura não. Tudo tem que parecer desenhado pela mesma mão: gente, bicho, veículo, casa, planta, objeto.

**Referência permanente:** a imagem de floresta aprovada pelo dono do projeto (fica fora do repositório). Ela manda em traço, cor, luz e material. Não manda em proporção de corpo. Desenho novo se compara com ela, nunca só com o último que saiu.

## Forma
- A forma vem da realidade: antes de desenhar, medir em foto ou ficha do objeto de verdade.
- Escala: 88 pontos = 1,78 m (49 pontos por metro). Adulto com cerca de 7,5 cabeças.
- Câmera com o olho a 112 pontos do chão. O que está acima desce para o fundo, o que está abaixo sobe. Um ponto de fuga por peça.
- Curva de Bézier só como guia: o resultado é ponto inteiro na grade.

## Luz
- Céu nublado, de cima e um pouco da direita. Clareia o que olha para o céu; escurece embaixo e à esquerda.
- Tom em faixas largas, no máximo 5 ou 6 por material. Nada de degradê nem de pontilhado.

## Preto
- Só em sombra funda, buraco e contorno do lado esquerdo e de baixo. Emenda e contorno do lado da luz usam o tom escuro do próprio material.
- Cenário: até 15% da peça. Personagem: até 30%.

## Materiais
Os tons saem todos de `materiais.py`. Não escrever cor de material na mão.
| Material | Como se desenha |
|---|---|
| Madeira | marrom quente, veio comprido no sentido da tábua, fresta escura, topo claro |
| Metal, pintado ou não | `metal_velho`: tinta queimada, sujeira escorrida, ferrugem rasgada de miolo claro; quina acesa |
| Pedra | bloco com junta escura, um ou outro mais claro |
| Pele e carne | sombra vai para o vinho |
| Folhagem | massa escura, tufo claro em cima do galho |

## Limpeza
Sem pixel órfão, farpa, dente ou degrau fora de ordem. Proibido antialiasing, blur, meio pixel e pixel de tamanhos diferentes. Só as 33 cores de `trava.txt`.

## Conferir antes de entregar
1. `python3 estilo.py`: compara a peça com a referência e com as outras (preto, claro, contraste, tamanho da mancha).
2. `python3 limpeza.py`: conta os defeitos de pixel.
3. `python3 prova.py saida.png`: todas as peças na mesma cena, com gente ao lado. Alguma parece de outro desenhista? Corrigir antes de mostrar.

## Distância e mapa
- A neblina é uma só para tudo: `neblina()` em `materiais.py`. Quem está longe encolhe por área, volta para a paleta e passa pela limpeza. Planta na neblina só usa os tons frios.
- `python3 mapa.py` monta o mapa aberto (lugares, estradas, mata, base de cada coisa no chão). Mudar de lugar: lista `LUGARES`.
- O que fica entre a câmera e o herói some em pontos inteiros, sem transparência.

## Câmeras fixas
- O cenário é parado. São 25 câmeras em `camera.py` (lista `CAMERAS`); cada uma vira uma tela pintada (`f_nome.png`) e uma moldura da frente (`p_nome.png`). `python3 mapa.py` pinta todas.
- Quem anda é o homem. Saiu pela borda, corta para outra câmera. Atrás de uma coisa grande abre só um vão em volta dele.

## Peso no celular
- `aperta.py` tira o vazio das folhas de gente (180 MB para 31 MB de memória) e confere quadro a quadro que o desenho não mudou. `jogo.py` já chama.
- No navegador, mandar pausar um som a cada quadro cria uma cópia dele a cada quadro. Só mandar quando muda.
- Quem está inteiro atrás de uma parede não é desenhado; quem está fora da tela pensa uma vez a cada 6 quadros.

## Movimento e mapa
- Andar tem 32 quadros por ciclo (homem e zumbi), correr 24, cada golpe 12. A contagem de cada um vai no `mundo.json`; o jogo não usa número fixo.
- `acao.py` faz a corrida e os golpes com o mesmo tronco, cabeça e tecido de `andar.py`: só muda a pose.
- `carta.py` desenha o mapa de papel e o mapinha a partir das mesmas estradas e lugares de `mapa.py`. O mapinha some quando a mira passa por cima.
- Correr abaixa a arma e faz barulho: chama zumbi a 300 pontos.
