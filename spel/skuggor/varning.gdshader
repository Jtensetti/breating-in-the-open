shader_type spatial;
render_mode unshaded, depth_draw_never, cull_disabled, shadows_disabled;
uniform vec3 farg : source_color = vec3(1.0, 0.33, 0.18);
#include "falt.gdshaderinc"
varying vec4 c; varying vec2 place;
void vertex() { c = COLOR; place = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz; }
void fragment() {
	if (c.b > 0.5) { // bränd, blöt eller brinnande mark
		vec2 p = abs(c.rg - 0.5) * 2.0; float a = 1.0 - smoothstep(0.55, 1.0, max(p.x, p.y));
		float edge = falt_edge(c.rg, c.b);
		float n = falt_grain(place * 3.1) * 0.65 + falt_grain(place * 9.0) * 0.35;
		float body = smoothstep(0.02, 0.28, edge + (n - 0.5) * 0.42) * smoothstep(0.0, 0.06, edge);
		ALBEDO = c.a > 0.4 ? vec3(0.012, 0.01, 0.01) : vec3(0.02, 0.05, 0.08); ALPHA = min(c.a * (c.a > 0.4 ? 1.0 : 1.6) * body * (0.86 + 0.28 * n), 1.0);
		if (c.a > 0.95) {
			// A solid plate over the fissure. The hot seam remains at the edges.
			float rim = smoothstep(0.93, 1.0, max(p.x, p.y));
			ALBEDO = mix(vec3(0.045, 0.041, 0.052) + 0.022 * a, vec3(0.64, 0.13, 0.02), rim);
			ALPHA = 1.0;
		}
	} else {
		float fyll = step(c.r, c.a); float kant = smoothstep(0.93, 0.98, c.r) + smoothstep(0.93, 0.98, c.g);
		float front = 1.0 - smoothstep(0.0, 0.05, abs(c.r - c.a));
		ALBEDO = mix(farg, vec3(1.0, 0.9, 0.6), front); ALPHA = clamp(0.13 + fyll * 0.24 + kant * 0.55 + front * 0.5, 0.0, 0.92);
	}
}
