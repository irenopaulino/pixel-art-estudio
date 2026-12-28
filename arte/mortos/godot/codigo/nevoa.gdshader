shader_type canvas_item;
// um banco de neblina parado num lugar do mapa: anda com o vento e cresce quando a camera chega perto. Manchas compridas de ponto inteiro
uniform vec2 tam = vec2(640., 70.);
uniform vec3 onde = vec3(0.);            // coluna do mapa no meio da tela, distancia, tamanho ali
uniform float tempo = 0.;
uniform float vento = 10.;
uniform float forca = .5;
uniform vec3 cor : source_color = vec3(.71, .776, .702);
float h(vec2 p) { p = fract(p * vec2(.1031, .1130)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.y); }
float n(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h(i), h(i + vec2(1., 0.)), f.x), mix(h(i + vec2(0., 1.)), h(i + vec2(1., 1.)), f.x), f.y); }
void fragment() {
	vec2 p = floor(UV * tam); p = vec2(floor(p.x / 3.) * 3., floor(p.y / 2.) * 2.); float x = (p.x - tam.x / 2.) / onde.z + onde.x - tempo * vento; float y = (tam.y - p.y) / onde.z;
	float v = n(vec2(x / 120., y / 17. + onde.y + tempo * .05)) * .62 + n(vec2(x / 37., y / 8. - tempo * .11 + onde.y)) * .38;
	float b = 1. - abs(UV.y * 2. - 1.); v *= smoothstep(.02, .85, b + (n(vec2(x / 52., onde.y + 3.)) - .5) * .8) * (.55 + .75 * n(vec2(x / 310., onde.y + 9.)));
	float a = v < .24 ? 0. : v < .33 ? .22 : v < .44 ? .42 : v < .56 ? .62 : .78;
	COLOR = vec4(cor, a * forca);
}
