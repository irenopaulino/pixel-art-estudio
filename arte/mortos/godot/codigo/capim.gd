class_name Capim extends Node2D
## Uma fileira de touceiras atravessando o mapa. As que ficam na frente de alguém cobrem o pé.
var mundo; var i := 0
func arruma(qual: int, z: int) -> void: i = qual; z_index = z; queue_redraw()
func _draw() -> void:
	var M = mundo; var P: Perspectiva = M.persp; var f: float = i * M.VAO_F; var s := P.proj(f); var y := roundf(P.chao_y(f)); var N: int = M.capim_n; var n := 0
	if i < 0 or i >= M.capim_f: return
	for k in 8: if absf(M.mapa.grama[k] - s) < absf(M.mapa.grama[n] - s): n = k
	var meio: float = M.larg / 2.0; var cx: float = M.cam_x + meio; var a := maxi(0, int((cx - (meio + 12) / s) / M.VAO_X)); var b := mini(N - 1, int((cx + (meio + 12) / s) / M.VAO_X) + 1); var T: Texture2D = M.folha_grama; var C: PackedByteArray = M.capim
	for j in range(a, b + 1):
		var c := C[i * N + j]
		if c: draw_texture_rect_region(T, Rect2(roundf(meio + (j * M.VAO_X + (j * 37 + i * 53) % 13 - 6 - cx) * s) - 10, y - 15, 20, 16), Rect2(((c - 1) % 32) * 20, n * 16, 20, 16))
