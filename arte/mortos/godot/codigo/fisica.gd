class_name Fisica extends Resource
## Peso, força e juntas. 88 pontos = um homem de 1,80 m, então 480 é a gravidade de verdade.

@export_group("Corpo que cai")
## Gravidade, em pontos por segundo ao quadrado.
@export_range(50, 1200, 10) var gravidade := 480.0
## Empurrão da bala no pedaço do corpo que ela acerta.
@export_range(0, 900, 10) var impulso_tiro := 200.0
## Quanto o corpo segura o movimento no ar e nas juntas.
@export_range(0, 8, 0.1) var amortece := 1.6
## Força que impede joelho e cotovelo de dobrar para o lado errado.
@export_range(0, 60, 1) var firmeza_junta := 26.0
## Força que derruba o tronco até deitar. Em 0 o corpo pode ficar sentado, equilibrado.
@export_range(0, 2, 0.05) var desmaio := 0.6
@export_range(0, 1, 0.05) var atrito := 0.85
@export_range(0, 1, 0.05) var quique := 0.08

@export_group("Quem está de pé")
## Velocidade do homem, em pontos por segundo.
@export_range(20, 160, 1) var velocidade := 66.0
@export_range(60, 260, 1) var velocidade_correndo := 138.0
@export_range(20, 140, 1) var velocidade_mirando := 46.0
## Tempo para chegar à velocidade cheia e para parar, em segundos.
@export_range(0.01, 0.5, 0.01) var arranque := 0.09
## Quanto o zumbi é jogado para trás quando leva tiro e não cai.
@export_range(0, 200, 5) var recuo_zumbi := 55.0
## Quanto o soco joga o zumbi para trás.
@export_range(0, 400, 5) var forca_soco := 190.0
@export_range(1, 20, 0.5) var freio_recuo := 9.0

@export_group("Cápsula")
@export_range(0, 1, 0.05) var quique_capsula := 0.4
