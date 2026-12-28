extends PanelContainer
## Controles deslizantes de tudo que está em ajustes/perspectiva.tres e ajustes/fisica.tres. Muda na hora; Salvar grava nos arquivos.

var mundo: Mundo; var linhas: Array = []; var aviso: Label
const NOMES := {horizonte = "Horizonte (altura da câmera)", chao = "Chão da trilha", profundidade = "Distância que encolhe à metade", passo_fundo = "Passo para o fundo",
	gravidade = "Gravidade", impulso_tiro = "Empurrão do tiro", amortece = "Corpo pesado ou solto", firmeza_junta = "Firmeza das juntas", desmaio = "Desmaio (tronco deita)", atrito = "Atrito no chão", quique = "Quique do corpo", velocidade = "Velocidade andando", velocidade_mirando = "Velocidade mirando",
	arranque = "Tempo para arrancar e parar", velocidade_correndo = "Velocidade correndo", forca_soco = "Força do soco", recuo_zumbi = "Recuo do zumbi", freio_recuo = "Freio do recuo", quique_capsula = "Quique da cápsula", escuridao = "Escuridão", alcance_da_vista = "Até onde se enxerga", clarao_do_tiro = "Clarão do tiro", nevoa = "Neblina", particulas = "Cinza e folha no ar", vento = "Vento"}

func monta(m: Mundo) -> void:
	mundo = m; var tema := Theme.new(); tema.default_font = Mundo.letra(); tema.default_font_size = 16; theme = tema; var fundo := StyleBoxFlat.new(); fundo.bg_color = Color("22242b"); fundo.border_color = Color("17141f"); fundo.set_border_width_all(3); fundo.set_content_margin_all(12); add_theme_stylebox_override("panel", fundo); var v: VBoxContainer = $Rola/Linhas
	var g := CheckBox.new(); g.text = "Mostrar linhas da perspectiva"; g.toggled.connect(func(x): mundo.grade = x); v.add_child(g); linhas.append([g])
	for par in [["Perspectiva", m.persp], ["Física", m.fisica], ["Horror", m.clima]]:
		var t := Label.new(); t.text = par[0]; t.add_theme_font_size_override("font_size", 32); v.add_child(t)
		for p in par[1].get_property_list():
			if not (p.usage & PROPERTY_USAGE_SCRIPT_VARIABLE) or p.hint != PROPERTY_HINT_RANGE: continue
			var h: PackedStringArray = p.hint_string.split(","); var l := Label.new(); var s := HSlider.new(); s.min_value = float(h[0]); s.max_value = float(h[1]); s.step = float(h[2]); s.custom_minimum_size = Vector2(250, 22); s.focus_mode = FOCUS_NONE
			var r: Resource = par[1]; var nome: String = p.name; var padrao = r.get(nome); s.value = padrao
			var mostra := func(): l.text = "%s: %s" % [NOMES.get(nome, nome), String.num(r.get(nome), 2)]
			s.value_changed.connect(func(x): r.set(nome, x); mostra.call()); mostra.call(); v.add_child(l); v.add_child(s); linhas.append([s, r, nome, padrao])
	for b in [["Salvar", salva], ["Voltar ao que estava", volta]]: var k := Button.new(); k.text = b[0]; k.focus_mode = FOCUS_NONE; k.custom_minimum_size.y = 40; k.pressed.connect(b[1]); v.add_child(k)
	aviso = Label.new(); aviso.autowrap_mode = TextServer.AUTOWRAP_WORD; v.add_child(aviso)

func atualiza() -> void:
	linhas[0][0].button_pressed = mundo.grade
	for l in linhas.slice(1): l[0].value = l[1].get(l[2])
func volta() -> void:
	for l in linhas.slice(1): l[0].value = l[3]
	aviso.text = ""
func salva() -> void:
	if OS.has_feature("editor") and ResourceSaver.save(mundo.persp, "res://ajustes/perspectiva.tres") == OK and ResourceSaver.save(mundo.fisica, "res://ajustes/fisica.tres") == OK and ResourceSaver.save(mundo.clima, "res://ajustes/clima.tres") == OK: aviso.text = "Salvo na pasta ajustes."; return
	var t := ""
	for l in linhas.slice(1): t += "%s = %s\n" % [l[2], String.num(l[1].get(l[2]), 3)]
	DisplayServer.clipboard_set(t); aviso.text = "Fora do editor não dá para gravar no projeto. Copiei os valores: cole na conversa."

# o dedo também arrasta os controles, sem depender de mouse falso
func _input(e: InputEvent) -> void:
	if not visible or not (e is InputEventScreenTouch or e is InputEventScreenDrag) or not get_global_rect().has_point(e.position): return
	for l in linhas.slice(1): if l[0].get_global_rect().grow(4).has_point(e.position): var r: Rect2 = l[0].get_global_rect(); l[0].value = lerpf(l[0].min_value, l[0].max_value, clampf((e.position.x - r.position.x) / r.size.x, 0, 1)); return
	if e is InputEventScreenDrag: $Rola.scroll_vertical -= int(e.relative.y); return
	if not e.pressed: return
	for b in $Rola/Linhas.get_children():
		if b is BaseButton and b.get_global_rect().has_point(e.position):
			if b is CheckBox: b.button_pressed = not b.button_pressed
			else: b.pressed.emit()
