class_name Coisa extends Sprite2D
## Qualquer coisa parada no mapa: pinheiro, cabana, silo, carro. Guarda a base no chão e troca de folha conforme a distância.
var tipo := ""; var x := 0.0; var f := 0.0; var vira := false; var base: PackedVector2Array; var F: Dictionary; var nivel := -1; var fica := 1.0; var mapa_bits: BitMap; var arvore := false; var tapa := false

func frente(X: float) -> float:                                  # até onde a frente da base vem, nessa coluna
	var m := INF
	for i in base.size():
		var a := base[i]; var b := base[(i + 1) % base.size()]
		if minf(a.x, b.x) <= X and X <= maxf(a.x, b.x): m = minf(m, a.y if a.x == b.x else lerpf(a.y, b.y, (X - a.x) / (b.x - a.x)))
	if m < INF: return m
	var perto := base[0]
	for p in base: if absf(p.x - X) < absf(perto.x - X): perto = p
	return perto.y
func troca(n: int, e: float) -> void:
	nivel = n; var r: Array = F.q[n]; region_rect = Rect2(r[0], r[1], r[2], r[3]); var ax := roundf(F.pe[0] * e); offset = Vector2(-(r[2] - 1 - ax) if vira else -ax, -roundf(F.pe[1] * e))
func tem_ponto(p: Vector2, e: float) -> bool:                    # o desenho tem ponto pintado aqui? Folha de pinheiro nao segura bala, tronco sim
	var q := (p - position) / e
	if arvore: return absf(q.x) < 5 and q.y < 0 and q.y > -F.pe[1] * .8
	var u := Vector2i(roundi(F.tam[0] - 1 - F.pe[0] + q.x if vira else F.pe[0] + q.x), roundi(F.pe[1] + q.y))
	if vira: u.x = F.tam[0] - 1 - u.x
	return u.x >= 0 and u.y >= 0 and u.x < F.tam[0] and u.y < F.tam[1] and mapa_bits.get_bitv(u)
