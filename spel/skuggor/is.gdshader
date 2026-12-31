shader_type spatial;
render_mode cull_disabled;
#include "ljus.gdshaderinc"
#include "falt.gdshaderinc"
varying vec3 v;
void vertex() { v = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
float h2(vec2 p) { p = fract(p * vec2(0.1031, 0.1030)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x); }
void fragment() {
	vec2 q = v.xz * 1.1; vec2 c = floor(q); float d1 = 9.0, d2 = 9.0;
	for (int i = -1; i <= 1; i++) for (int j = -1; j <= 1; j++) { vec2 g = c + vec2(float(i), float(j)); float d = length(q - g - vec2(h2(g), h2(g + 7.0))); if (d < d1) { d2 = d1; d1 = d; } else if (d < d2) { d2 = d; } }
	float spricka = smoothstep(0.07, 0.0, d2 - d1);
	vec3 tint = COLOR.rgb;
	if (COLOR.a < 0.5) { // frost on land, with needles reaching out over the bed
		float edge = falt_edge(COLOR.rg, COLOR.b);
		float needle = abs(fract(atan(v.x - c.x / 1.1, v.z - c.y / 1.1) * 1.9) - 0.5) + (d2 - d1) * 0.35;
		if (edge + (falt_grain(v.xz * 6.0) - 0.5) * 0.3 - needle * 0.24 < 0.05) { discard; }
		tint = mix(vec3(0.84, 0.92, 0.97), vec3(0.50, 0.73, 0.87), smoothstep(0.05, 0.6, edge));
	}
	ALBEDO = mix(lin(tint) * 0.92, vec3(0.97), spricka * 0.7); ROUGHNESS = 0.12; SPECULAR = 0.7; EMISSION = lin(tint) * 0.08;
}
