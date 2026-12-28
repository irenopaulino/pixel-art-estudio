class_name Clima extends Resource
## O clima: quanto se enxerga e quanta neblina anda pela mata.

## Escuro nas bordas da tela. 1 = preto.
@export_range(0, 1, 0.05) var escuridao := 0.0
## Tamanho da parte que se enxerga em volta do homem.
@export_range(0.3, 2, 0.05) var alcance_da_vista := 1.0
## Quanto o tiro apaga essa escuridão por um instante.
@export_range(0, 1, 0.05) var clarao_do_tiro := 0.9
@export_range(0, 1, 0.05) var nevoa := 0.55
@export_range(-60, 60, 1) var vento := 9.0
