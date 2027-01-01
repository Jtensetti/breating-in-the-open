shader_type spatial;
render_mode cull_disabled;
#include "ljus.gdshaderinc"
#include "falt.gdshaderinc"
#include "ice.gdshaderinc"
varying vec3 v;
varying vec2 near_mark;
void vertex() { v = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; near_mark = nara_plats(MODEL_MATRIX, VERTEX); }
void fragment() {
	vec3 eye = mat3(INV_VIEW_MATRIX) * VIEW;
	vec3 f;
	if (COLOR.a < 0.5) { // frost on land, with needles reaching out over the bed
		vec2 q = v.xz * 1.1, c = floor(q);
		float edge = falt_edge(COLOR.rg, COLOR.b);
		float needle = abs(fract(atan(v.x - c.x / 1.1, v.z - c.y / 1.1) * 1.9) - 0.5) + joint(q) * 0.35;
		if (edge + (falt_grain(v.xz * 6.0) - 0.5) * 0.3 - needle * 0.24 < 0.05) { discard; }
		f = mix(vec3(0.84, 0.92, 0.97), vec3(0.50, 0.73, 0.87), smoothstep(0.05, 0.6, edge));
		f = mix(f, vec3(0.97), (1.0 - smoothstep(0.0, 0.07, joint(q))) * 0.7);
	} else {
		vec2 w = fwidth(near_mark);
		f = ice_look(near_mark, eye, max(w.x, w.y));
	}
	ALBEDO = lin(ute(f, near_mark)); ROUGHNESS = 0.12; SPECULAR = 0.7;
	EMISSION = himmelsken * sheen_of(NORMAL, VIEW) ;
}
