class_name Heroi extends Node2D
## Anda para todo lado, mira, atira. O corpo obedece à mira: cano, braços, tronco e laser são uma linha só.

const PENTE := 12
const RECARGA := 1.3
const CADENCIA := .24
const BAIXA := 3.5

var mundo; var x := 640.0; var f := 0.0; var d := 1; var vista := "frente"; var mirando := "lado"; var a := 0.0; var anda := false; var q := 16; var lateral := true
var vida := 4; var tiros := PENTE; var rec := 0.0; var espera := 0.0; var coice := 0.0; var mira := 0.0; var sobe := 0.0; var dor := 0.0; var morto := false; var pede := false
var vel := Vector2.ZERO; var empurrao := Vector2.ZERO; var alvo := Vector2(300, 236)

func levanta() -> void: mira = BAIXA

func olha_mira() -> void:                                        # de lado, de costas para a mata ou de frente para a câmera
	var s: float = mundo.persp.escala(f); var p: Vector2 = alvo - mundo.pe(self) + Vector2(0, 62 * s); var larg := (30.0 if mirando == "lado" else 42.0) * s
	if absf(p.x) > 4: d = int(signf(p.x))
	mirando = "lado" if absf(p.x) > larg else "frente" if p.y > 14 * s else "costas"

func passo(dt: float, dir: Vector2) -> void:
	if morto: dor -= dt; return
	var P: Perspectiva = mundo.persp; var F: Fisica = mundo.fisica; var armado := mira > 0; dir = dir.limit_length(1)
	alvo = alvo.clamp(Vector2(3, 3 - mundo.sobra), Vector2(mundo.larg - 3, 300))
	if armado: olha_mira()
	elif dir.length() > .15:
		if absf(dir.x) > absf(dir.y) * .45: vista = "lado"; d = int(signf(dir.x))
		else: vista = "frente" if dir.y > 0 else "costas"; d = 1
	if mundo.toque and not mundo.arrastando and not armado and absf(dir.x) > .3 and (alvo.x - mundo.pe(self).x) * dir.x < 0: alvo.x = 2 * mundo.pe(self).x - alvo.x
	vel = vel.move_toward(dir * (F.velocidade_mirando if armado else F.velocidade), F.velocidade / F.arranque * dt)     # peso: demora um instante para sair e parar
	if empurrao.length() > .5: mundo.move(self, empurrao.x * dt, 0, false); empurrao *= exp(-F.freio_recuo * dt)
	anda = false
	if vel.length() > 6:
		var s := P.escala(f); var x0 := x; var f0 := f; var tx := vel.x * dt * s / P.arrasta(s); var tf := -vel.y * dt * P.passo_fundo
		var preso := false
		for z in mundo.zumbis: if not z.rasteja and Vector2(z.x - x0 - tx * 5, z.f - f0 - tf * 5).length() < 13: preso = true
		if not preso and mundo.move(self, tx, tf, false):
			var px := (x - x0) * P.arrasta(s) / s; var pf := (f - f0) * .75; var v := mirando if armado else vista; var antes := floori(a / 26); lateral = absf(px) >= absf(pf)
			var sent := (signf(px) * d if lateral else 1.0) if v == "lado" or lateral else (signf(pf) if v == "costas" else -signf(pf))
			a += Vector2(px, pf).length() * sent; anda = true
			if floori(a / 26) != antes:
				mundo.toca("passo", mundo.pe(self), -8)
				if z_index == mundo.Z_TRILHA: mundo.poeira(mundo.pe(self) + Vector2(signf(dir.x) * 6, 0), f, 3)
	if not anda and vel.length() < 6: a = 0
	q = posmod(floori(a / 52 * 16), 16) if anda else 16
	if rec <= 0 and not mundo.arrastando: mira = maxf(0, mira - dt)
	sobe = clampf(sobe + (dt / .13 if mira > 0 else -dt / .25), 0, 1); espera -= dt; coice = maxf(0, coice - dt / .13); dor -= dt
	if pede and sobe > .9: espera = 0; atira()
	if rec > 0:
		var antes := rec; rec = maxf(0, rec - dt)
		if antes > .45 and rec <= .45: mundo.toca("poe", mundo.pe(self))
		if rec == 0: tiros = PENTE

## Acha o giro em que a linha do cano passa pelo alvo. O tronco inclina com a mira e leva o eixo junto, então repete até bater.
func cano() -> Dictionary:
	var s: float = mundo.persp.escala(f); var M: Dictionary = mundo.info.mira[mirando]; var alto: float = mundo.info.sobe[q]; var p: Vector2 = mundo.pe(self); var N: int = M.cano.size(); var i := roundi(-M.de / M.passo)
	for _n in 6:
		var e: Array = M.eixo[i]; var X := (alvo.x - p.x) * d / s - float(e[0]); var Y := -((alvo.y - p.y) / s - float(e[1]) + alto); var D := maxf(M.fora + 1, Vector2(X, Y).length())
		var meio: float = M.de + M.passo * N / 2.0; var g := meio + wrapf(rad_to_deg(atan2(Y, X) - asin(M.fora / D)) - meio, -180, 180); var j := clampi(roundi((g - M.de) / M.passo), 0, N - 1)
		if j == i: break
		i = j
	var preso := deg_to_rad(M.de + i * M.passo); var c: Array = M.cano[i]; var boca := p + Vector2(c[0] * d, c[1] - alto) * s
	var r := preso + clampf(wrapf(atan2(-(alvo.y - boca.y), (alvo.x - boca.x) * d) - preso, -PI, PI), -.03, .03); var u := Vector2(cos(r) * d, -sin(r))
	return {i = int(M.ini) + i, boca = boca, u = u, n = maxf(6, (alvo - boca).dot(u)), giro = rad_to_deg(preso)}

func atira() -> void:
	if morto or rec > 0 or espera > 0: return
	var pronto := sobe > .9; levanta(); olha_mira()
	if not pronto: pede = true; return
	pede = false
	if tiros <= 0: mundo.toca("seco", mundo.pe(self)); recarrega(); return
	tiros -= 1; espera = CADENCIA; var r: Dictionary = mundo.raio(); coice = 1.0; mundo.disparo(r)
	if tiros <= 0: recarrega()

func recarrega() -> void:
	if morto or rec > 0 or tiros == PENTE: return
	rec = RECARGA; levanta(); mundo.toca("tira", mundo.pe(self))

func apanha(lado: int) -> void:
	if morto or dor > 0: return
	vida -= 1; dor = .9; empurrao = Vector2(lado * 120, 0); mundo.treme = 4; mundo.toca("dor", mundo.pe(self))
	mundo.respinga(mundo.pe(self) - Vector2(0, 60 * mundo.persp.escala(f)), 8, ["7b3c3c", "934a4c"], lado, 45, f)
	if vida <= 0: morto = true; visible = false; mundo.homem_cai(lado)

func arruma(cam: float) -> void:
	var p: Vector2 = mundo.pe(self); position = p.round(); z_index = mundo.ordem(p.y, p.x + cam); queue_redraw()

func _draw() -> void:
	var n: int = mundo.mais_perto(mundo.persp.escala(f), 10); var I: Dictionary = mundo.info; var s: float = I.escalas[n]; var L: Dictionary = I.vistas; var O := Vector2(40, 118)
	if z_index == mundo.Z_TRILHA: mundo.sombra(self, 0.0, s, 38)
	if dor > 0 and int(dor * 14) % 2: return
	if sobe <= .35: mundo.quadro(self, "homem", n, L[vista] + q, Vector2.ZERO, O, d if vista == "lado" else 1); return
	var lat := anda and lateral; var M: Dictionary = I.mira[mirando]; var i: int = cano().i
	if rec > 0: i -= roundi(13 * sin(minf(1, (1 - rec / RECARGA) * 1.25) * PI))
	elif sobe < .9: i -= 14
	if coice > .25: i += roundi(coice * 4)
	i = clampi(i, int(M.ini), int(M.ini) + M.cano.size() - 1); var respira := 1 if not anda and sin(mundo.tempo * 2.3) > .35 else 0
	mundo.quadro(self, "homem", n, L[("lado" if lat else mirando) + "M"] + q, Vector2.ZERO, O, d if mirando == "lado" or lat else 1)
	mundo.quadro(self, "braco", n, i, Vector2(0, respira - roundi(I.sobe[q] * s)), O, d)
