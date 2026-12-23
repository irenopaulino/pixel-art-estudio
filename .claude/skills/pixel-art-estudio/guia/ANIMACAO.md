# Animação

Comece pelos movimentos prontos (`PRONTA`). Quando quiser melhor que eles, copie o desenho com `COPIA` e redesenhe só
o que se mexe. Só anime depois que o personagem parado foi aprovado.

## Esticar e achatar (squash and stretch)
- Volume constante: **esticou, afina; achatou, alarga**.
- Estica no impulso e na queda rápida. Achata antes de pular e ao pousar.
- Mexe em corpo e partes moles. **Olho, nariz, mão, braço e objeto na mão nunca deformam**: quando mudam
  de direção, continuam com o mesmo comprimento e a mesma largura, e a mão segura no mesmo ponto.
- Objeto comprido e duro (cajado, espada, lança) fica em pé ou deitado. Inclinado, vira escadinha.
  Para deitar, vire 90 graus pixel por pixel, espelhando para a luz continuar em cima.
- Estilo pesado e sério: quase nada.

## Partes soltas (cabelo, capa, chapéu, rabo)
- Chegam depois do corpo e apontam para onde ele **estava**. Subindo, arrastam para baixo; caindo, sobem.
- Mantêm a forma e inclinam. Se enrola, vira minhoca.

## Parado respirando (6 quadros, uns 1,5 s)
- Pés e o que apoia no chão não saem do lugar. O peito abre 1 pixel e a cabeça sobe; depois desce.
- Segure os extremos uns 400 ms e passe rápido pelo meio. Pisca a cada duas respirações, por 100 ms.

## Andar (8 quadros, uns 100 ms)
- Corpo: 0, +1, 0, -1, repetido duas vezes. O pé apoiado fica parado no chão, então recua dentro do sprite.
- Confira a velocidade do jogo: se ele corre muito mais que o passo desenhado, o pé patina. Desenhe uma corrida.
- Braços ao contrário das pernas. O que está na mão anda junto com ela.

## Golpe ou pulo
1. **Preparação:** vai para o lado contrário e achata, 80 a 300 ms. É o que dá peso.
2. **Ação:** um ou dois quadros rápidos, 50 a 60 ms, na pose mais exagerada.
3. **Recuo:** volta um pouco e segura.
4. **Descanso:** pose parada, mais longa.

## Levar dano
1. **Clarão:** um quadro, 70 ms, a silhueta inteira numa cor clara.
2. **Tranco:** corpo para trás, olho apertado, braço livre jogado.
3. **Pouso achatado** e volta ao parado.

## Morrer
- Conte algo do personagem, em vez de ele só cair. Termine numa imagem parada que diga tudo.
- No jogo, mais de 2 segundos cansa quem morre muito. Deixe pular.

## Efeitos e partículas
- Sem partícula, golpe e pouso ficam secos. Cada uma vem de algum lugar: do ponto da pancada, do pé no chão.
- **Cor diz o que é**, sempre a mesma no jogo inteiro. Anote e não mude.
- A magia tem a cor de onde ela sai (joia, mão, arma).
- Vida: ponto, cruz de 3, estrela de 5 ou 7, cruz, ponto, some. Nunca some grande.
- Sai rápido e freia. Faísca de pancada faz arco e cai; **brilho flutua e pisca no lugar**; poeira abre rente ao chão.
- Gota azul com rabinho caindo em arco vira água, mesmo que a ideia fosse magia.
- Misture 2 ou 3 grandes com várias pequenas, em quadros diferentes e sem espelhar os lados.
- Carregar poder: vêm de fora e aceleram para o centro. Soltar: o contrário. Rastro fica no lugar, não corre junto.
- Buraco ou portal tem o meio escuro e a borda acesa.

## Como escrever
```
COPIA fera COMO fera_2
MOVE 1-9 baixo 1
10: 2. 1K 3G 5H 1K = 12
FIM
ANIMA fera_atacar
fera 200
fera_2 60 frente 4
fera 200
FIM
```
O número depois do nome é o tempo em milésimos de segundo. Depois podem vir `sobe`, `desce`, `frente` e `tras`, em pixels.

## Conferir
Abra a tira de quadros lado a lado. O pé escorrega? Alguma parte some por um quadro só?
A mão descola do objeto? Alguma peça pula de lugar?
