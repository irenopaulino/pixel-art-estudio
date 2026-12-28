shader_type canvas_item;
// o chao do mapa inteiro: cada linha da tela e uma distancia. So sai cor da paleta (tabela tons.png), em manchas deitadas de ponto inteiro
uniform sampler2D mapa : filter_linear, repeat_disable;
uniform sampler2D tons : filter_nearest, repeat_disable;
uniform vec2 tam = vec2(640., 200.);
uniform float topo = 194.;
uniform float horizonte = 175.;
uniform float chao = 287.;
uniform float prof = 300.;
uniform vec2 cam = vec2(0.);
uniform vec2 mundo = vec2(3600., 2000.);
float h(vec2 p) { p = fract(p * vec2(.1031, .1130)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.y); }
float n(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h(i), h(i + vec2(1., 0.)), f.x), mix(h(i + vec2(0., 1.)), h(i + vec2(1., 1.)), f.x), f.y); }
void fragment() {
	vec2 p = floor(UV * tam); float y = p.y + topo; float s = (y + .5 - horizonte) / (chao - horizonte); float f = prof / s - prof + cam.y; float x = (p.x - floor(tam.x / 2.)) / s + tam.x / 2. + cam.x;
	float k = exp2(floor(log2(max(1., 1. / s)) + .5)); vec3 m = texture(mapa, vec2(x, f) / mundo).rgb; float d = m.r * 127.5;
	float g = n(vec2(x / 58., f / 30.)); float c = n(vec2(x / (13. * k), f / (6. * k * k))); float r = h(vec2(floor(x / (5. * k)), floor(f / (4. * k * k)))); float r2 = h(vec2(floor(x / (3. * k)) + 71., floor(f / (3. * k * k))));
	float beira = d + (g - .5) * 13. + (c - .5) * 9.; float t;
	if (beira < 35. && m.b < .9) {                                   // estrada: terra batida, faixa clara, sulco de roda e pedrinha
		t = c > .6 || g > .74 ? 0. : 1.; float roda = abs(abs(d - 1.) - 14.); if (roda < 3.4 && c < .56) t = c < .4 ? 3. : 2.;
		if (r2 > .978) t = 3.; if (beira > 30. && r > .5) t = r > .8 ? 4. : 2.;
	} else {
		float mata = clamp(m.g * 1.35 - .12 + (g - .5) * .5, 0., 1.); float v = mata * 3.4 + (c - .5) * 1.7 + (beira < 48. ? -1.1 : 0.);      // do capim claro da beira ao chao escuro da mata
		t = 5. + clamp(floor(v + .75), -1., 4.); if (mata > .5 && r2 > .955) t = 11.; if (r2 < .02) t = max(4., t - 1.);
		if (m.b > .34 + (c - .5) * .3) t = min(10., t + (m.b > .7 ? 2. : 1.));
	}
	COLOR = vec4(texture(tons, vec2((t + .5) / 14., clamp(s, .005, .995))).rgb, 1.);
}
