shader_type spatial;
render_mode cull_disabled;
#include "ljus.gdshaderinc"
varying vec3 v;
void vertex() { v = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
float h2(vec2 p) { p = fract(p * vec2(0.1031, 0.1030)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x); }
void fragment() {
	vec2 q = v.xz * 1.1; vec2 c = floor(q); float d1 = 9.0, d2 = 9.0;
	for (int i = -1; i <= 1; i++) for (int j = -1; j <= 1; j++) { vec2 g = c + vec2(float(i), float(j)); float d = length(q - g - vec2(h2(g), h2(g + 7.0))); if (d < d1) { d2 = d1; d1 = d; } else if (d < d2) { d2 = d; } }
	float spricka = smoothstep(0.07, 0.0, d2 - d1);
	ALBEDO = mix(lin(COLOR.rgb) * 0.92, vec3(0.97), spricka * 0.7); ROUGHNESS = 0.12; SPECULAR = 0.7; EMISSION = lin(COLOR.rgb) * 0.08;
}
