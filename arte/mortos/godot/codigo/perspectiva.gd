class_name Perspectiva extends Resource
## Como a distância vira tamanho e altura na tela. Mexa aqui (ou no painel F1 com o jogo aberto) e salve.
## f é o fundo: 0 é a trilha, cresce para dentro da mata.

## Altura do horizonte na tela, em pontos. Menor = câmera mais alta.
@export_range(120, 250, 1) var horizonte := 175.0
## Altura do pé de quem está na trilha.
@export_range(260, 310, 1) var chao := 287.0
## Quanto é preciso andar para a pessoa cair à metade do tamanho. Menor = encolhe mais depressa.
@export_range(100, 800, 5) var profundidade := 300.0
## Quanto dá para chegar perto da câmera (negativo) e entrar na mata.
@export_range(-60, 0, 1) var limite_perto := -14.0
@export_range(60, 400, 1) var limite_longe := 172.0
## Passo para dentro da mata comparado com o passo de lado.
@export_range(0.4, 2.5, 0.05) var passo_fundo := 1.15

func escala(f: float) -> float: return profundidade / maxf(1.0, profundidade + f)
func chao_y(f: float) -> float: return horizonte + (chao - horizonte) * escala(f)
func fundo_de(y: float) -> float: return profundidade * ((chao - horizonte) / maxf(1.0, y - horizonte) - 1.0)
## Quanto a câmera arrasta cada distância: igual às camadas pintadas do cenário (0,55 na mata perto, 1 na cabana).
func arrasta(s: float) -> float: return 1.0 if s >= .82 else s if s <= .55 else .55 + (s - .55) / .27 * .45
