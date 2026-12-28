class_name Gente extends Node3D
## Pessoa de 1,78 m com 17 ossos numa malha só, mais as tiras de pano da roupa. O corpo vem de pessoa/modelo.py e o movimento é captura de gente de verdade (pessoa/movimento.py), 30 quadros por segundo.
enum {PELVE, BARRIGA, PEITO, PESCOCO, CABECA, BRACO_D, ANTE_D, MAO_D, BRACO_E, ANTE_E, MAO_E, COXA_D, CANELA_D, PE_D, COXA_E, CANELA_E, PE_E}
const PAI := [-1, 0, 1, 2, 3, 2, 5, 6, 2, 8, 9, 0, 11, 12, 0, 14, 15]
const EMENDA := .24                                              # segundos para passar de um movimento a outro
static var guardado := {}
var esq := Skeleton3D.new(); var corpo := MeshInstance3D.new(); var mat: ShaderMaterial; var jeito := randi() % 3
var lugar := []; var q := []; var fixo := []; var sobra := []; var alto := .95; var solto := Vector2.ZERO; var p_agora := Vector3.ZERO; var p_sobra := Vector3.ZERO; var nome := ""; var pede := ""; var mistura := 1.0
var punho: Basis; var cano: Vector3; var esquerda: Basis

static func abre(n: String) -> Dictionary:
	if not guardado.has(n): guardado[n] = JSON.parse_string(FileAccess.get_file_as_string("res://gente/%s.json" % n))
	return guardado[n]
var mov := "movimento"
func passada(n: String) -> float: return abre(mov)[n].passo                              # metros por ciclo (dois passos)
static func v3(a: Array, k := 0) -> Vector3: return Vector3(a[k], a[k + 1], a[k + 2])
func giros(n: String) -> Array:
	var c: Dictionary = abre(mov)[n]
	if not c.has("g"): var a: Array = c.q; var g := []; for k in range(0, a.size(), 4): g.append(Quaternion(a[k], a[k + 1], a[k + 2], a[k + 3]).normalized()); c.g = g
	return c.g
static func eixos(z: Vector3, cima: Vector3) -> Basis: z = z.normalized(); var x := cima.cross(z).normalized(); return Basis(x, z.cross(x), z)

func monta(tex: Texture2D, _magro := 1.0, com_arma := true, quem := "homem") -> void:
	var D := abre(quem); if quem not in ["homem", "zumbi"]: mov += "_" + quem
	add_child(esq); for k in 17: lugar.append(v3(D.juntas[k])); esq.add_bone(str(k)); if PAI[k] >= 0: esq.set_bone_parent(k, PAI[k])
	for k in 17: var t := Transform3D(Basis.IDENTITY, lugar[k] - (lugar[PAI[k]] if PAI[k] >= 0 else Vector3.ZERO)); esq.set_bone_rest(k, t); esq.set_bone_pose_position(k, t.origin); q.append(Quaternion.IDENTITY); fixo.append(Quaternion.IDENTITY)
	sobra = q.duplicate(); raiz = lugar[0]; for k in 17: mola.append(Vector3.ZERO); giro_v.append(Vector3.ZERO); ggiro.append(Quaternion.IDENTITY); gpos.append(lugar[k])
	for t in D.pano:
		var a := v3(t.a); var b := v3(t.p); var o := esq.get_bone_count(); esq.add_bone("pano%d" % o); esq.set_bone_parent(o, int(t.pai)); esq.set_bone_rest(o, Transform3D(Basis.IDENTITY, a - lugar[int(t.pai)])); esq.set_bone_pose_position(o, a - lugar[int(t.pai)]); pano.append({o = o, pai = int(t.pai), a = a - lugar[int(t.pai)], d = b - a, l = (b - a).length(), tipo = int(t.tipo), p = Vector3.INF, v = Vector3.ZERO})
	if com_arma: ferro = esq.get_bone_count(); esq.add_bone("ferrolho"); esq.set_bone_parent(ferro, MAO_D); esq.set_bone_rest(ferro, Transform3D.IDENTITY)
	if not D.has("malha"): D.malha = malha(D)
	corpo.mesh = D.malha; mat = Mundo.material(tex, "gente"); corpo.material_override = mat; corpo.extra_cull_margin = 2; esq.add_child(corpo); corpo.skin = esq.create_skin_from_rest_transforms(); corpo.skeleton = NodePath("..")
	punho = eixos(v3(D.arma[1]), v3(D.arma[2])); esquerda = eixos(v3(D.esquerda[0]), v3(D.esquerda[1])); cano = v3(D.arma[0]) + punho * Vector3(0, .052, .175)
	if com_arma: pistola(v3(D.arma[0]))
static func malha(D: Dictionary) -> ArrayMesh:
	var a := []; a.resize(Mesh.ARRAY_MAX); var n: int = D.v.size() / 3; var V := PackedVector3Array(); var N := PackedVector3Array(); var U := PackedVector2Array(); var C := PackedColorArray(); C.resize(n); C.fill(Color.WHITE)
	for k in n: V.append(v3(D.v, k * 3)); N.append(v3(D.n, k * 3)); U.append(Vector2(D.uv[k * 2], D.uv[k * 2 + 1]))
	a[Mesh.ARRAY_VERTEX] = V; a[Mesh.ARRAY_NORMAL] = N; a[Mesh.ARRAY_TEX_UV] = U; a[Mesh.ARRAY_COLOR] = C; a[Mesh.ARRAY_BONES] = PackedInt32Array(D.b); a[Mesh.ARRAY_WEIGHTS] = PackedFloat32Array(D.w); a[Mesh.ARRAY_INDEX] = PackedInt32Array(D.i)
	var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); return m
## Pistola presa na mão. z = para onde o cano olha, y = para cima, origem no meio do punho fechado. Medidas de uma pistola 9 mm.
func pistola(o: Vector3) -> void:
	var m := Malha.new(); var aco := Color("4b4e59"); var escuro := Color("26262e"); var claro := Color("7d828c"); var R := Rect2(0, 0, 1, 1)
	m.caixa(Vector3(-.013, .036, -.030), Vector3(.013, .068, .160), R, aco); m.caixa(Vector3(-.003, .068, .145), Vector3(.003, .076, .153), R, claro); m.caixa(Vector3(-.008, .068, -.028), Vector3(.008, .075, -.020), R, claro); var c1 := m.v.size(); m.caixa(Vector3(-.0115, .020, -.018), Vector3(.0115, .036, .140), R, escuro); m.caixa(Vector3(-.006, .046, .160), Vector3(.006, .058, .175), R, escuro)
	m.caixa(Vector3(-.005, -.006, .078), Vector3(.005, -.001, .040), R, escuro); m.caixa(Vector3(-.005, -.006, .074), Vector3(.005, .022, .080), R, escuro)
	var c0 := m.v.size(); m.caixa(Vector3(-.0135, -.072, -.024), Vector3(.0135, .026, .022), R, escuro)
	for k in m.v.size():
		var p := m.v[k]; m.c[k] = (claro if m.n[k].y > .5 else aco) if k < c0 and p.y > .035 else escuro
		if k >= c0: p.z -= (.026 - p.y) * .28
		m.v[k] = o + punho * p; m.n[k] = punho * m.n[k]; m.b[k * 4] = ferro if k < c1 else MAO_D
	var i := Image.create(1, 1, false, Image.FORMAT_RGB8); i.fill(Color.WHITE); var a := MeshInstance3D.new(); a.mesh = m.pronta(true); a.material_override = Mundo.material(ImageTexture.create_from_image(i), "gente"); a.extra_cull_margin = 2; esq.add_child(a); a.skin = corpo.skin; a.skeleton = NodePath("..")

# ---------- pose
func toca(n: String, f: float, laco := true) -> void:                       # f = de 0 a 1 no movimento
	pede = n
	var c: Dictionary = abre(mov)[n]; var g := giros(n); var t: int = c.n; var x := fposmod(f, 1) * t if laco else clampf(f, 0, 1) * (t - 1); var a := int(x) % t; var b := (a + 1) % t if laco else mini(a + 1, t - 1); var u := x - int(x)
	for k in 17: fixo[k] = (g[a * 17 + k] as Quaternion).slerp(g[b * 17 + k], u)
	alto = lerpf(c.y[a], c.y[b], u); solto = Vector2(lerpf(c.xz[a * 2], c.xz[b * 2], u), lerpf(c.xz[a * 2 + 1], c.xz[b * 2 + 1], u))
	if mov != "movimento" and n != "cai": soma(CABECA, -13)                       # o outro homem tem o pescoço caído para a frente
func soma(o: int, x: float, y := 0.0, z := 0.0) -> void: fixo[o] = fixo[o] * Quaternion.from_euler(Vector3(deg_to_rad(x), deg_to_rad(y), deg_to_rad(z)))
func gira_de(o: int) -> Quaternion:
	var r := Quaternion.IDENTITY
	while o >= 0: r = fixo[o] * r; o = PAI[o]
	return r
func onde(o: int) -> Vector3: return raiz if o == 0 else onde(PAI[o]) + gira_de(PAI[o]) * (lugar[o] - lugar[PAI[o]])
func poe(o: int, r: Quaternion, k: float) -> void: fixo[o] = (fixo[o] as Quaternion).slerp((gira_de(PAI[o]).inverse() * r).normalized(), k)      # r = giro no espaço do corpo
## Braço (l = -1 direito, 1 esquerdo): punho no ponto t do espaço do corpo, cotovelo para o lado de polo, mao = giro da mão.
func braco(l: int, t: Vector3, polo: Vector3, mao: Quaternion, k := 1.0) -> void:
	var o: int = BRACO_D if l < 0 else BRACO_E; var s := onde(o); var a: Vector3 = lugar[o + 1] - lugar[o]; var b: Vector3 = lugar[o + 2] - lugar[o + 1]; var A := a.length(); var B := b.length(); var d := t - s; var D := clampf(d.length(), .08, A + B - .004); d = d.normalized()
	var p := (polo - d * polo.dot(d)).normalized(); var w := acos(clampf((A * A + D * D - B * B) / (2 * A * D), -1, 1)); var e := d * cos(w) * A + p * sin(w) * A; var f := d * D - e; var n0 := a.cross(b).normalized(); var n := e.cross(f).normalized()
	var F := func(v: Vector3, m: Vector3) -> Basis: v = v.normalized(); return Basis(v, m, v.cross(m))
	poe(o, Quaternion((F.call(e, n) * F.call(a, n0).inverse()).orthonormalized()), k); poe(o + 1, Quaternion((F.call(f, n) * F.call(b, n0).inverse()).orthonormalized()), k); poe(o + 2, mao, k)

func parado(t: float) -> void: toca("parado", t * 30 / abre(mov).parado.n); soma(PESCOCO, -10); soma(CABECA, -14)
func anda(f: float) -> void: toca("anda", f); soma(CABECA, -8)
func corre(f: float) -> void: toca("corre", f); soma(CABECA, -7)
## Parado com a arma na mão: perna aberta, joelho dobrado, peso na frente.
func firma(t: float) -> void: toca("mira", t * 30 / abre(mov).mira.n * .6)
## Anda mirando: as pernas vão para o lado do passo e o tronco fica no alvo.
func ronda(f: float, lado: float) -> void: toca("devagar", f); vira = lerp_angle(vira, lado, .15); fixo[PELVE] = Quaternion(Vector3.UP, vira) * fixo[PELVE];
var vira := 0.0
## O tiro chuta a mão: a arma sobe, volta e passa um pouco do ponto antes de parar. O ferrolho corre junto.
var coice := 0.0; var coice_v := 0.0; var torto := 0.0; var ferro := -1; var ferrolho := 0.0; var vazia := false
func tiro() -> void: coice += .30; coice_v += 30; torto = randf_range(-.07, .05); ferrolho = 1.0; tranco(PEITO, -global_transform.basis.z, 4.2); tranco(CABECA, -global_transform.basis.z, 2.2); assenta(.25)
## Pistola nas duas mãos; ponto = alvo no espaço do mundo; k = quanto a arma já subiu; carga = de 0 a 1 na troca do pente
func aponta(ponto: Vector3, carga: float, k := 1.0) -> void: mira = [ponto, carga, k]
func levanta(ponto: Vector3, carga: float, k: float) -> void:
	var recuo := coice
	k = smoothstep(0, 1, k); var a := esq.global_transform.affine_inverse() * ponto; var d0: Vector3 = a - onde(PESCOCO); var plano := atan2(-d0.y, Vector2(d0.x, d0.z).length()); var rumo := atan2(d0.x, d0.z)
	poe(BARRIGA, Quaternion.from_euler(Vector3(.05 + plano * .15, rumo - .12, 0)), k * .85); poe(PEITO, Quaternion.from_euler(Vector3(.09 + plano * .35 - recuo * .10, rumo - .22, 0)), k); poe(PESCOCO, Quaternion.from_euler(Vector3(.10 + plano * .5, rumo, 0)), k); poe(CABECA, Quaternion.from_euler(Vector3(.06 + plano * .8, rumo, -.05)), k)
	var piv := onde(PESCOCO) + Vector3(0, .055, 0); var d := (a - piv).normalized(); var x := Vector3.UP.cross(d).normalized(); var m := piv + d * (.50 - .09 * recuo) - x * .03 + Vector3(0, .035 * recuo, 0)
	var B := eixos(a - (m + eixos(a - m, Vector3.UP) * Vector3(0, .052, 0)), Vector3.UP); var ar := .0022 + .007 * folego + .0025 * minf(1, vel.length())
	B = Basis(B.x, -recuo * .30 + ar * (sin(tempo * 1.7) + .6 * sin(tempo * 4.1))) * Basis(Vector3.UP, recuo * torto + ar * (sin(tempo * 1.13 + 1) + .5 * sin(tempo * 3.3))) * B      # respiração e cansaço balançam a mão
	var tr := sin(clampf(carga / .9, 0, 1) * PI) if carga > 0 else 0.0; if tr > 0: m += Vector3(0, -.10, 0) * tr - d * .12 * tr; B = Basis(B.x, -.35 * tr) * Basis(B.z, -.55 * tr) * B
	var mao := B * punho.inverse(); braco(-1, m - mao * (cano - punho * Vector3(0, .052, .175) - lugar[MAO_D]), Vector3(-.55, -1, -.1), Quaternion(mao.orthonormalized()), k)
	var E := eixos(B * Vector3(-.45, .12, 1), B * Vector3(.25, 1, 0)); var me := m + B * Vector3(.055, -.022, -.050); if carga > 0: me = me.lerp(onde(PELVE) + gira_de(PELVE) * Vector3(.20, .06, .06), smoothstep(.08, .34, carga) * (1 - smoothstep(.46, .66, carga)))      # a mão busca o pente no cinto e volta
	braco(1, me, Vector3(.75, -1, -.1), Quaternion((E * esquerda.inverse()).orthonormalized()), k)
func boca() -> Vector3: return esq.global_transform * esq.get_bone_global_pose(MAO_D) * (cano - lugar[MAO_D])
## u de 0 a 1. qual 0: direto de esquerda; 1: coronhada de direita
func soco(u: float, qual: int) -> void: toca("soco%d" % qual, u, false); solto = Vector2.ZERO
func arrasta(f: float, t: float, bote: float, perto := 0.0, quieto := false) -> void:         # zumbi: cada um tem o seu jeito de andar; perto da presa os braços sobem, cada um no seu tempo
	if quieto: toca("parado", t * .22); soma(BARRIGA, 13, 0, 5 * sin(t * .5)); soma(PEITO, 9, 6 * sin(t * .37)); soma(COXA_D, -5); soma(COXA_E, -9)
	else: toca("zumbi%d" % jeito, f)
	var k := sin(clampf(bote, 0, 1) * PI); soma(PESCOCO, -10 - 12 * perto); soma(CABECA, -14 - 12 * perto + 5 * sin(t * 1.3), 9 * sin(t * .7 + 1), 12 * sin(t * .43))
	soma(BARRIGA, 20 * k); soma(PEITO, 12 * k); soma(CABECA, -26 * k); var o := onde(PESCOCO)
	for l: int in [-1, 1]:
		var b := maxf(k, perto * (.55 + .30 * sin(t * 1.9 + l * 1.4))); if b < .02: continue
		braco(l, o + Vector3((.15 + .05 * sin(t * 2.3 + l)) * l, -.14 + .10 * sin(t * 1.6 + l * 2) + .12 * k, .44 + .08 * k), Vector3(.7 * l, -.8, 0), Quaternion.from_euler(Vector3(-.5, .75 * -l, 0)), b)

# ---------- física do corpo
var raiz := Vector3(0, .95, 0); var mira := []; var mola := []; var giro_v := []; var ggiro := []; var gpos := []; var pano := []; var tempo := randf() * 50; var folego := 0.0; var firme := 1.0
var onde_estava := Vector3.INF; var vel := Vector3.ZERO; var acel := Vector3.ZERO; var tomba := Vector3.ZERO; var baque := 0.0; var baque_v := 0.0
const DOBRA := [.12, .24, .28, .30, .45, .42, .50, .50, .42, .50, .50, .1, .1, .1, .1, .1, .1]      # até onde a pancada entorta cada junta
const DURO := [260., 150., 130., 120., 110., 80., 70., 90., 80., 70., 90., 300., 300., 300., 300., 300., 300.]
## Pancada num osso: d = para onde o golpe empurra (no mundo), f = força. O giro passa para os vizinhos e volta sozinho.
func tranco(o: int, d: Vector3, f: float) -> void:
	var l := global_transform.basis.inverse() * d; var e := Vector3.UP.cross(l) * f; var lado := {BRACO_D: 1.0, ANTE_D: 1.0, BRACO_E: -1.0, ANTE_E: -1.0}.get(o, 0.0) as float
	e.y += lado * f * absf(l.z) * signf(-l.z) * -1.0
	for k in COXA_D:
		var j := longe_de(k, o); if j < 0: j = longe_de(o, k)
		if j >= 0: giro_v[k] += (ggiro[k] as Quaternion).inverse() * e * pow(.58, j) * (.4 if k == PELVE else 1.0)
func longe_de(k: int, o: int) -> int:                                        # quantas juntas de k até o, subindo; -1 se não passa
	var j := 0
	while k != o and k >= 0: k = PAI[k]; j += 1
	return j if k == o else -1
func torce(f: float) -> void: giro_v[PEITO].y += f; giro_v[BARRIGA].y += f * .6; giro_v[BRACO_D].x += absf(f) * randf_range(-.8, .2); giro_v[BRACO_E].x += absf(f) * randf_range(-.8, .2)
func ritmo() -> float: var c: Dictionary = abre(mov)["zumbi%d" % jeito]; return minf(1.0, c.passo * 30 / c.n)       # metros por segundo da gravação
func para_onde() -> Vector3: return (esq.global_transform.basis * (esq.get_bone_global_pose(MAO_D).basis * punho.z)).normalized()
func assenta(f: float) -> void: baque_v -= f                                 # peso caindo no chão
func corpo_mole(dt: float) -> void:
	coice_v += (-coice * 620 - coice_v * 27) * dt; coice += coice_v * dt; ferrolho = maxf(0, ferrolho - dt / .085)
	if ferro >= 0: esq.set_bone_pose_position(ferro, -punho.z * .034 * (1.0 if vazia else smoothstep(0, .55, ferrolho)))
	tempo += dt; var g := global_position
	if onde_estava == Vector3.INF: onde_estava = g
	if dt > .004:
		var v := (g - onde_estava) / dt; onde_estava = g; if v.length() > 9: v = vel
		var a := (v - vel) / dt; vel = v; acel = acel.lerp(a.limit_length(26), 1 - exp(-16 * dt))
	var l := global_transform.basis.inverse() * acel; tomba = tomba.lerp(l, 1 - exp(-9 * dt))                      # inclina para onde acelera, como quem se equilibra
	var i := Vector3.UP.cross(tomba) * .020 * firme; var R := Quaternion.from_euler(i.limit_length(.30)); fixo[PELVE] = R * fixo[PELVE]; raiz = R * raiz
	for k in [BARRIGA, PEITO, CABECA, BRACO_D, BRACO_E]: giro_v[k] += (ggiro[k] as Quaternion).inverse() * Vector3.UP.cross(-l) * dt * (.7 if k < BRACO_D else 1.6) * firme      # inércia: o que está solto fica para trás
	for k in 11:
		giro_v[k] += (-(mola[k] as Vector3) * DURO[k] - giro_v[k] * 2 * .38 * sqrt(DURO[k])) * dt; mola[k] = (mola[k] + giro_v[k] * dt).limit_length(DOBRA[k]); if (mola[k] as Vector3).length() >= DOBRA[k] * .99: giro_v[k] *= .6
		var m: Vector3 = mola[k]
		if m.length() > .0005: fixo[k] = fixo[k] * Quaternion(m.normalized(), m.length())
	baque_v += (-baque * 220 - baque_v * 13) * dt; baque = clampf(baque + baque_v * dt, -.10, .05); raiz.y += baque
	var r := sin(tempo * lerpf(1.7, 5.2, folego)) * lerpf(.012, .055, folego) * firme; fixo[PEITO] = fixo[PEITO] * Quaternion(Vector3.RIGHT, -r); fixo[CABECA] = fixo[CABECA] * Quaternion.from_euler(Vector3(r * .8 + .025 * sin(tempo * .83), .05 * sin(tempo * .57 + 2) * firme, .02 * sin(tempo * .71)))
	fixo[BRACO_D] = fixo[BRACO_D] * Quaternion(Vector3.BACK, r * .5); fixo[BRACO_E] = fixo[BRACO_E] * Quaternion(Vector3.BACK, -r * .5)
func soma_ossos() -> void:
	for o in 17:
		var a: int = PAI[o]; if a < 0: ggiro[o] = q[o]; gpos[o] = raiz
		else: ggiro[o] = ggiro[a] * q[o]; gpos[o] = gpos[a] + ggiro[a] * (lugar[o] - lugar[a])
## Pano: cada tira é um peso na ponta de um fio, com vento, que bate na coxa e no chão.
func balanca(dt: float) -> void:
	if pano.is_empty() or dt < .002: return
	var T := global_transform; var B := T.basis; var I := B.inverse(); var vento := Vector3(.9, 0, .25) * (1 + sin(tempo * 1.9) + .6 * sin(tempo * 4.3)) * .5; var pontas := []
	for t in pano:
		var G: Quaternion = ggiro[t.pai]; var a: Vector3 = T * (gpos[t.pai] + G * t.a); var reto: Vector3 = B * (G * t.d); var alvo := a + reto
		if t.p == Vector3.INF or t.p.distance_to(alvo) > .6: t.p = alvo; t.v = Vector3.ZERO
		var duro := 95.0 if t.tipo == 0 else 420.0
		t.v += ((alvo - t.p) * duro + Vector3(0, -7, 0) * (1.0 if t.tipo == 0 else .3) + (vento - t.v) * (5.0 if t.tipo == 0 else 13.0)) * dt; var antes: Vector3 = t.p; t.p += t.v * dt
		if t.tipo == 0:
			for c in [COXA_D, COXA_E]:                                  # coxa empurra a barra
				var x: Vector3 = T * gpos[c]; var y: Vector3 = T * gpos[c + 1]; var u := clampf((t.p - x).dot(y - x) / (y - x).length_squared(), 0, 1); var e: Vector3 = t.p - x.lerp(y, u); if e.length() < .118: t.p += e.normalized() * (.118 - e.length())
		var z: Vector3 = t.p - a; var lim := .95 if t.tipo == 0 else .22; var ang := z.angle_to(reto); if ang > lim: z = z.slerp(reto.normalized() * z.length(), 1 - lim / ang) if z.length() > .01 else reto
		t.p = a + z.normalized() * t.l; t.p.y = maxf(t.p.y, .02); t.v = (t.v + (t.p - antes) / dt) * .5; t.v = t.v.limit_length(7)
		var d: Vector3 = (G.inverse() * (I * (t.p - a))).normalized(); esq.set_bone_pose_rotation(t.o, Quaternion(t.d.normalized(), d))

# ---------- corpo morto: vinte e dois pesos ligados por varas, com gravidade e chão
var morto := false; var pts := []; var ant := []; var varas := []; var solta := 0.0; var eixo0 := []; var caiu := false
const PONTA := {MAO_D: 17, MAO_E: 18, PE_D: 19, PE_E: 20, CABECA: 21}; const GROSSO := [.10, .11, .12, .08, .09, .06, .05, .04, .06, .05, .04, .09, .06, .07, .09, .06, .07, .03, .03, .03, .03, .09]
func descanso(k: int) -> Vector3: return lugar[k] if k < 17 else {17: lugar[MAO_D] + (lugar[MAO_D] - lugar[ANTE_D]).normalized() * .14, 18: lugar[MAO_E] + (lugar[MAO_E] - lugar[ANTE_E]).normalized() * .14, 19: lugar[PE_D] + Vector3(-.02, -.05, .15), 20: lugar[PE_E] + Vector3(.02, -.05, .15), 21: lugar[CABECA] + Vector3(0, .17, .01)}[k]
static func quadro(x: Vector3, y: Vector3) -> Basis: y = y.normalized(); var z := x.cross(y).normalized(); return Basis(y.cross(z), y, z)
func morre(d: Vector3, f: float, osso := PEITO) -> void:
	if morto: return
	morto = true; solta = 0; var l := global_transform.basis.inverse() * d; var v0 := global_transform.basis.inverse() * vel
	for k in 22: pts.append(gpos[k] if k < 17 else Vector3.ZERO)
	for k in PONTA: pts[PONTA[k]] = gpos[k] + ggiro[k] * (descanso(PONTA[k]) - lugar[k])
	for k in 22:
		var perto: float = exp(-pow((pts[k] as Vector3).distance_to(pts[osso]) / .38, 2)); ant.append(pts[k] - (v0 * .8 + l * f * (.14 + .95 * perto) + Vector3(randf_range(-.3, .3), 0, randf_range(-.3, .3))) / 60.0)
	var liga := func(a: int, b: int, w: float, menor := 1.0): varas.append([a, b, descanso(a).distance_to(descanso(b)), w, menor])
	for k in range(1, 17): liga.call(PAI[k], k, 1.0)
	for k in PONTA: liga.call(k, PONTA[k], 1.0)
	for c in [[COXA_D, COXA_E], [BRACO_D, BRACO_E], [PEITO, BRACO_D], [PEITO, BRACO_E], [PESCOCO, BRACO_D], [PESCOCO, BRACO_E], [BARRIGA, COXA_D], [BARRIGA, COXA_E]]: liga.call(c[0], c[1], 1.0)
	for c in [[PELVE, PEITO, .90], [PELVE, PESCOCO, .84], [COXA_D, BRACO_D, .80], [COXA_E, BRACO_E, .80], [COXA_D, BRACO_E, .80], [COXA_E, BRACO_D, .80], [PEITO, CABECA, .88], [PEITO, 21, .74], [BRACO_D, 21, .70], [BRACO_E, 21, .70], [COXA_D, PE_D, .42], [COXA_E, PE_E, .42], [BRACO_D, MAO_D, .40], [BRACO_E, MAO_E, .40], [CANELA_D, 19, .80], [CANELA_E, 20, .80]]: liga.call(c[0], c[1], .7, c[2])
	liga.call(CANELA_D, CANELA_E, .5, .45); liga.call(PE_D, PE_E, .5, .35)
func cede(dt: float) -> void:
	if dt < .002: return
	solta += dt; if solta > 5: return
	var tom := .22 * clampf(1 - solta / .30, 0, 1); var h := dt / 2; var bateu := false; var pe := lerpf(.10, 1.0, smoothstep(.30, .75, solta)); var leve := func(k: int) -> float: return pe if k in [PE_D, PE_E, 19, 20] and pts[k].y < .16 else 1.0      # enquanto o corpo desaba, o pé fica plantado e quem dobra é o joelho
	for _s in 2:
		for k in 22:
			var p: Vector3 = pts[k]; var v: Vector3 = (p - ant[k]) * .992; ant[k] = p; pts[k] = p + v.limit_length(.12) + Vector3(0, -9.8 * h * h * (1 - tom * 2.5), 0)
		for _i in 7:
			for c in varas:
				var a: Vector3 = pts[c[0]]; var b: Vector3 = pts[c[1]]; var e := b - a; var L := e.length(); if c[4] < 1 and L > c[2] * c[4] and L < c[2] * 1.02: continue
				var alvo: float = c[2] if c[4] == 1.0 or L > c[2] else c[2] * c[4]; var wa: float = leve.call(c[0]); var wb: float = leve.call(c[1]); e *= c[3] * (L - alvo) / maxf(L, .001) / (wa + wb); pts[c[0]] = a + e * wa; pts[c[1]] = b - e * wb
			var fr: Vector3 = (pts[COXA_E] - pts[COXA_D]).cross(pts[PEITO] - pts[PELVE]).normalized()
			for c in [[COXA_D, CANELA_D, PE_D, -1.0], [COXA_E, CANELA_E, PE_E, -1.0], [BRACO_D, ANTE_D, MAO_D, 1.0], [BRACO_E, ANTE_E, MAO_E, 1.0]]:         # joelho e cotovelo só dobram para um lado
				var u: Vector3 = (pts[c[1]] - pts[c[0]]).normalized(); var w := fr - u * fr.dot(u); if w.length() < .35: continue
				w = w.normalized() * c[3]; var x: float = (pts[c[2]] - pts[c[1]]).dot(w); if x < .02: var wp: float = leve.call(c[2]); pts[c[2]] += w * (.02 - x) * .5 * wp; pts[c[1]] -= w * (.02 - x) * (.5 - .25 * wp)
			for k in 22:
				if pts[k].y >= GROSSO[k]: continue
				pts[k].y = GROSSO[k]
				if _i == 6:
					if pts[k].y - ant[k].y < -.012 and k < 5: bateu = true
					ant[k] = Vector3(lerpf(ant[k].x, pts[k].x, .5), pts[k].y, lerpf(ant[k].z, pts[k].z, .5))
	if bateu: caiu = true
	var X: Vector3 = pts[COXA_E] - pts[COXA_D]; var Y: Vector3 = pts[PEITO] - pts[PELVE]; var P := Quaternion((quadro(X, Y) * quadro(lugar[COXA_E] - lugar[COXA_D], lugar[PEITO] - lugar[PELVE]).inverse()).orthonormalized())
	var C := Quaternion((quadro(pts[BRACO_E] - pts[BRACO_D], pts[PESCOCO] - pts[PEITO]) * quadro(lugar[BRACO_E] - lugar[BRACO_D], lugar[PESCOCO] - lugar[PEITO]).inverse()).orthonormalized())
	var G := []; G.resize(17); G[PELVE] = P; G[BARRIGA] = P.slerp(C, .5); G[PEITO] = C
	for c in [[PESCOCO, PEITO, CABECA], [CABECA, PESCOCO, 21], [BRACO_D, PEITO, ANTE_D], [ANTE_D, BRACO_D, MAO_D], [MAO_D, ANTE_D, 17], [BRACO_E, PEITO, ANTE_E], [ANTE_E, BRACO_E, MAO_E], [MAO_E, ANTE_E, 18], [COXA_D, PELVE, CANELA_D], [CANELA_D, COXA_D, PE_D], [PE_D, CANELA_D, 19], [COXA_E, PELVE, CANELA_E], [CANELA_E, COXA_E, PE_E], [PE_E, CANELA_E, 20]]:
		var m: Quaternion = G[c[1]]; var d0: Vector3 = m * (descanso(c[2]) - lugar[c[0]]).normalized(); G[c[0]] = (Quaternion(d0, (pts[c[2]] - pts[c[0]]).normalized()) * m).normalized()
	for o in 17: q[o] = G[o] if PAI[o] < 0 else ((G[PAI[o]] as Quaternion).inverse() * G[o]).normalized()
	raiz = pts[PELVE]

## Leva os ossos para a pose pedida: emenda com o movimento anterior sem parar, soma a física e só então firma a arma.
func aplica(dt: float) -> void:
	if morto: cede(dt)
	else:
		raiz = Vector3(lugar[0].x + solto.x, alto, lugar[0].z + solto.y)
		if pede != nome:
			for o in 17: sobra[o] = (fixo[o] as Quaternion).inverse() * (pose_velha[o] if pose_velha.size() else q[o])
			p_sobra = p_agora - raiz; mistura = 0.0 if nome != "" else 1.0; nome = pede
		mistura = minf(1, mistura + dt / (.08 if nome.begins_with("soco") else EMENDA)); var k := 1 - smoothstep(0, 1, mistura)
		if k > 0:
			for o in 17: fixo[o] = (fixo[o] * Quaternion.IDENTITY.slerp(sobra[o], k)).normalized()
		raiz += p_sobra * k; firme = lerpf(firme, .25 if mira.size() and mira[2] > .5 else 1.0, 1 - exp(-10 * dt)); p_agora = raiz
		var limpo := fixo.duplicate(); corpo_mole(dt); if mira.size(): levanta(mira[0], mira[1], mira[2])
		mira = []; for o in 17: q[o] = fixo[o]
		pose_velha = limpo
	for o in 17: esq.set_bone_pose_rotation(o, q[o])
	esq.set_bone_pose_position(PELVE, raiz); soma_ossos(); balanca(dt)
var pose_velha := []
