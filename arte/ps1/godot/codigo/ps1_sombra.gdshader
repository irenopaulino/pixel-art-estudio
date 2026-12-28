shader_type spatial;
render_mode unshaded, cull_disabled, blend_mix, depth_draw_never;
// Vertice que gruda na grade da tela, textura sem correcao total de perspectiva, luz e neblina calculadas so nos vertices.
uniform sampler2D tex : source_color, filter_nearest, repeat_enable;
uniform vec2 grade = vec2(426., 240.);
uniform float torta = .55;
uniform vec3 neblina : source_color = vec3(.64, .70, .62);
uniform vec2 alcance = vec2(8., 34.);
uniform float apaga = 0.;
varying vec3 v_uv; varying vec3 v_luz; varying float v_nev;
void vertex() {
	vec4 v = MODELVIEW_MATRIX * vec4(VERTEX, 1.); vec4 p = PROJECTION_MATRIX * v;
	p.xy = p.w > .05 ? floor(p.xy / p.w * grade * .5 + .5) / (grade * .5) * p.w : p.xy; POSITION = p;
	vec3 n = normalize((MODEL_MATRIX * vec4(NORMAL, 0.)).xyz);
	v_luz = COLOR.rgb * mix(vec3(.62, .66, .70), vec3(1.10, 1.08, 1.02), clamp(dot(n, normalize(vec3(.35, .85, .45))) * .6 + .4, 0., 1.));
	v_nev = clamp((length(v.xyz) - alcance.x) / (alcance.y - alcance.x), 0., 1.) * .96;
	float w = mix(1., max(p.w, .05), torta); v_uv = vec3(UV * w, w);
}
void fragment() {
	vec4 c = texture(tex, v_uv.xy / v_uv.z);
	float r = length(v_uv.xy / v_uv.z - .5) * 2.; ALBEDO = vec3(.13, .14, .17); ALPHA = r < .62 ? .5 : r < 1. ? .25 : 0.;
}
