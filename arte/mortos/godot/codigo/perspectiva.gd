class_name Perspectiva extends Resource
## Como a distância vira tamanho e altura na tela. Mexa aqui (ou no painel F1 com o jogo aberto) e salve.
## f é o fundo no mapa: cresce para dentro da mata. A câmera anda junto (cam_f).

## Altura do horizonte na tela, em pontos. Menor = câmera mais alta.
@export_range(120, 250, 1) var horizonte := 175.0
## Altura do pé de quem está na linha da câmera.
@export_range(260, 310, 1) var chao := 287.0
## Quanto é preciso andar para a pessoa cair à metade do tamanho. Menor = encolhe mais depressa.
@export_range(100, 800, 5) var profundidade := 300.0
## Passo para dentro da mata comparado com o passo de lado.
@export_range(0.4, 2.5, 0.05) var passo_fundo := 1.15

var cam_f := 0.0

func proj(f: float) -> float: return profundidade / maxf(60.0, profundidade + f - cam_f)      # tamanho de verdade ali
func escala(f: float) -> float: return minf(1.0, proj(f))                                     # tamanho do desenho: nunca maior que o original
func chao_y(f: float) -> float: return horizonte + (chao - horizonte) * proj(f)
func fundo_de(y: float) -> float: return cam_f + profundidade * ((chao - horizonte) / maxf(1.0, y - horizonte) - 1.0)
