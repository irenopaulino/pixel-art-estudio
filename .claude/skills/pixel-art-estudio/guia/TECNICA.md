# A técnica, passo a passo

Aqui está o que fazer, em que ordem, com números. Não é preciso ter olho treinado: siga e confira no laudo.

## A ideia
O desenho é um texto: **uma letra é um pixel**. A IA escreve, o programa pinta, alguém olha, a IA muda só as
linhas ruins. Imagem comum só diminuída fica borrada e suja. O comando `referencia` traduz para pixels de verdade, e depois o rosto, as mãos
e o contorno são consertados à mão.
Fórmula matemática também não: círculo e reta calculados ficam com cara de computador. Cada linha é decidida.

Sempre nesta ordem: **silhueta, tamanho, forma, contorno, tons, detalhe, movimento**.
Se uma etapa está ruim, a próxima não salva. Não ponha detalhe em silhueta ruim.

## 1. Silhueta
Pinte tudo de uma cor na cabeça. Dá para saber o que é?
- Escolha **uma** coisa marcante e exagere: chapéu enorme, ombro largo, orelha comprida, barriga.
- Deixe vão entre braço e corpo e entre as pernas. Tudo grudado vira um tijolo.
- De lado (ou meio de lado) conta mais que de frente: aparecem nariz, barriga, arma.
- Tudo médio fica sem graça. Misture uma coisa grande, uma média e uma pequena.

## 2. Tamanho e proporção
| O quê | Folha | Cabeça | Tronco | Pernas |
|---|---|---|---|---|
| Item | 12x14 a 16x16 | | | |
| Bicho pequeno | 16x16 a 24x16 | | | |
| Pessoa fofa | 20x24 | 13 linhas | 7 | 4 |
| Pessoa magra | 20x33 | 10 linhas | 12 | 11 |
| Chefe | 40x40 a 64x64 | pequena para o corpo | enorme | curtas |

- A figura encosta nas bordas da folha. Todos os personagens do jogo usam o mesmo tamanho de pixel: nunca amplie um só.
- Até 16 linhas de altura cabem corpo, olho e uma coisa marcante. Em 24, uns 3 detalhes. Em 48, uns 8.

## 3. Forma: a lista de larguras
Antes das letras, escreva a largura de cada linha. A curva boa muda **cada vez menos** até a parte reta:

```
bola de 8:   4 6 8 8 8 8 6 4
bola de 12:  4 8 10 10 12 12 12 12 10 10 8 4
bola de 16:  6 10 12 14 14 16 16 16 16 16 16 14 14 12 10 6
gota:        2 2 4 4 6 8 10 10 10 8 6
```
- Errado: `4 8 6 10 8 12`. Vai e volta, e a borda fica serrilhada.
- Largura igual por mais de 8 linhas parece caixa. Entre ou saia 1 pixel em alguma.
- Reta inclinada tem degraus iguais: 1 para o lado a cada 2 linhas, sempre. Se os degraus variam, deixe em pé ou deitada.

## 4. Contorno
- 1 pixel, escuro e puxado para o roxo ou azul, nunca preto puro. Fecha a figura inteira.
- Toda linha começa e termina com K. A primeira e a última são quase só K.
- Por dentro, K só onde uma parte passa na frente da outra. O resto se separa com a cor de sombra.
- A manga emenda no ombro: não ponha contorno na raiz do braço, senão parece colado.
- Brilho, magia e bloco de cenário não têm contorno.

## 5. Três tons e uma luz
Cada material tem 3 cores. Escolha a do meio; as outras saem dela:

| Tom | Como fica | Quanto ocupa | Onde |
|---|---|---|---|
| sombra | pouco mais da metade da claridade, mais azulada | uns 25% | lado contrário da luz e embaixo |
| meio | a cor escolhida | mais da metade | centro |
| luz | mais clara e mais quente | uns 15 a 20% | lado da luz e em cima |

- **Uma luz só no jogo inteiro.** Decida e não mude.
- A sombra é uma **mancha**, com borda que entra e sai: 3 pixels numa linha, 4 na outra, 3 na outra.
- Errado: sombra acompanhando o contorno em toda a volta. O desenho fica inchado como almofada.

```
certo (luz na direita)      errado (almofada)
KGGHHHHJJK                  KGGGGGGGGK
KGGGHHHHJK                  KGHHHHHHGK
KGGHHHHHJK                  KGHHJJHHGK
KGGGGHHHHK                  KGHHHHHHGK
KGGGGGHHHK                  KGGGGGGGGK
```

## 6. Cores
- 3 materiais grandes por personagem bastam. Uma cor forte, uma calma e um detalhe que contraste.
- O personagem é mais vivo e mais claro que o fundo. Cenário é apagado e tem pouco contraste.
- Personagem escuro em fundo escuro some: clareie a roupa ou ponha um filete contínuo de luz no lado da luz.
- Materiais diferentes têm diferenças diferentes: metal salta do escuro ao claro; pano e pele mudam pouco.
- No jogo inteiro, cada cor quer dizer uma coisa. Por exemplo: azul é magia, dourado é pancada, cinza é poeira.

## 7. Rosto e mãos
- Olho: 1 de largura e 2 de altura, abaixo do meio da cabeça, os dois na mesma linha, 3 ou 4 pixels entre eles.
- De lado, os olhos ficam puxados para a frente do rosto.
- Rosto com menos de 12 pixels de largura: só olhos. Risco a mais vira bigode.
- Mão: 2 ou 3 pixels de pele, sem dedos, colada no que segura.
- O braço e a perna mais longe da câmera são mais finos, mais curtos e mais escuros. A mão de lá nunca é maior.

## 8. Materiais
- **Pano:** liso, com no máximo 3 vincos no personagem inteiro, feitos com a cor de sombra.
- **Metal:** sombra, meio e luz lado a lado, mais 1 a 3 pixels de brilho.
- **Vidro:** borda de metal, líquido embaixo, 2 pixels de brilho juntos.
- **Pedra:** linha clara em cima, linha escura embaixo, 1 ou 2 marcas pequenas fora do centro.
- **Madeira:** 2 ou 3 veios em espaços desiguais.

## 9. Limpeza
- Pixel sozinho só vale para olho, brilho e joia. O resto anda em manchas de 2 ou mais.
- Nada de xadrez, pontinhos ou degradê.
- Tira de 1 pixel presa entre dois contornos é sujeira.
- Na dúvida, **tire**. Sprite limpo com pouco detalhe parece mais profissional que cheio.

## 10. Exemplo: um cogumelo, da ideia ao desenho
1. Marcante: o chapéu, mais largo que o corpo. Folha 16x16, igual dos dois lados, então `ESPELHO sim`.
2. Larguras: chapéu `6 10 12 14 16 16 16 16 14`, corpo `10 10 10 10 10 10 8`.
3. Contorno: K no começo de cada linha, e uma linha de K separando chapéu e corpo.
4. Tons, luz de cima: J no alto do chapéu, H no meio, G na beira de baixo. No corpo, C, B e A.
5. Detalhe: manchas claras de 2 pixels ou mais no chapéu e dois olhos. Acabou.

O resultado está em `exemplos/cogumelo.txt`.

## 11. Cenário
- Bloco de 16x16, cheio, sem ponto. O lado direito continua no esquerdo e o de baixo no de cima.
- Marca chamativa denuncia a repetição. Faça 3 versões do bloco: a comum em quase todo lugar e as outras de vez em quando.
- O chão onde se pisa tem uma linha clara em cima. Perigo tem forma pontuda e cor que nada mais usa.

## 12. Ler o padrão dos pixels e traduzir para outra arte
"Faça um arqueiro neste estilo" quer dizer: outro personagem, com as mesmas **decisões de pixel**. O programa lê o padrão e
escreve no estilo. Assim se usa cada linha dele:

| O que o estilo diz | O que você faz no desenho novo |
|---|---|
| Tamanho e larguras | mesma altura; a cabeça ocupa a mesma parte do corpo |
| Contorno e cor da borda | mesmo tipo. Colorido: verde escuro em volta do verde, vinho em volta da pele |
| Filete de luz | mesma tira de 1 pixel, do mesmo lado, em toda peça grande |
| Tons de cada cor | mesmo número de tons e mesma divisão: o meio domina, a luz é pouca |
| Degrau entre tons | cor nova (um verde que a imagem não tem) usa o mesmo degrau |
| Trecho médio e mancha | mesmo tamanho de detalhe. Mancha grande lá, mancha grande aqui |
| Olho | mesma largura, altura e distância |

**O que se repete:** as medidas da tabela. **O que muda:** a ideia toda, ou seja, roupa, cabelo, objeto, pose e silhueta.

Passo a passo:
1. Marque no MAPA onde estão topo, olhos, queixo, ombro, cintura, joelho e pé. Anote as linhas.
2. Escolha a silhueta do novo: o arqueiro tem capuz pontudo, aljava nas costas e arco na frente.
3. Escreva as peças separadas, cada uma na sua altura: cabeça, tronco, braço de trás, objeto, braço da frente, pernas.
4. Em cada peça grande, da esquerda para a direita: contorno, filete, sombra, meio, luz, contorno.
5. Ponha 1 ou 2 enfeites de cor contrária: uma fivela dourada, uma pena vermelha.
6. Compare os dois lado a lado no tamanho do jogo. Parecem do mesmo jogo? O que destoa primeiro é cabeça grande ou pequena demais,
   contorno de outra cor e detalhe miúdo demais.

O resultado está em `exemplos/arqueiro.txt`: figura de 46 linhas, com filete, contorno por peça e 3 tons por material.

## 13. Como melhorar
1. Conserte os ERROS do laudo, depois os avisos que não são de propósito.
2. Veja no tamanho do jogo, no fundo escuro e no claro.
3. Diga **um** defeito por vez, com lugar: "o braço direito está colado no corpo".
4. Mude só as linhas dele. Refazer tudo perde o que já estava bom.

O laudo mede técnica, não beleza. Nota 100 quer dizer sem erro técnico; quem aprova é gente.
