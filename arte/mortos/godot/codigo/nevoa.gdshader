shader_type canvas_item;
// bancos de neblina rente ao chao, em manchas compridas que andam
uniform vec2 tam = vec2(640., 70.);
uniform vec2 anda = vec2(0.);
uniform float forca = .5;
uniform vec3 cor : source_color = vec3(.71, .776, .702);
float h(vec2 p) { p = fract(p * vec2(.1031, .1130)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.y); }
float n(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h(i), h(i + vec2(1., 0.)), f.x), mix(h(i + vec2(0., 1.)), h(i + vec2(1., 1.)), f.x), f.y); }
void fragment() {
	vec2 p = floor(FRAGCOORD.xy); vec2 q = vec2(floor((p.x + floor(anda.x)) / 3.) * 3., floor(p.y / 2.) * 2.);
	float v = n(vec2(q.x / 70., q.y / 13. + anda.y)) * .65 + n(vec2(q.x / 24., q.y / 6. - anda.y)) * .35; float b = 1. - abs(UV.y * 2. - 1.); v *= smoothstep(.05, .9, b + (n(vec2(q.x / 34., 3.)) - .5) * .7);      // borda de cima ondulada, nunca reta
	float a = v < .3 ? 0. : v < .42 ? .3 : v < .56 ? .55 : .8;
	COLOR = vec4(cor, a * forca);
}
