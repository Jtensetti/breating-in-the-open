shader_type spatial;
render_mode cull_disabled, depth_draw_opaque, shadows_disabled;
#include "ljus.gdshaderinc"
global uniform vec2 vind;
uniform vec3 himmel : source_color = vec3(0.55, 0.78, 0.92);
varying vec3 varld;
float h2(vec2 p) { p = fract(p * vec2(0.1031, 0.1030)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x); }
float brus(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h2(i), h2(i + vec2(1, 0)), f.x), mix(h2(i + vec2(0, 1)), h2(i + vec2(1, 1)), f.x), f.y); }
void vertex() { varld = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; VERTEX.y += (sin(varld.x * 0.35 + TIME * 1.1) + sin(varld.z * 0.27 - TIME * 0.9)) * mix(0.05, 0.018, COLOR.g); }
void fragment() {
	float djup = COLOR.r;
	// In the flooded workings, only faint ripples reach the pump.
	float below = COLOR.g;
	vec2 p = varld.xz; vec2 v = mix(vind * 0.25, vec2(0.032, 0.017), below);
	float e = 0.25;
	float a = brus(p * 0.5 + v * TIME) + brus(p * 1.3 - v.yx * TIME * 1.4) * 0.5;
	float ax = brus((p + vec2(e, 0)) * 0.5 + v * TIME) + brus((p + vec2(e, 0)) * 1.3 - v.yx * TIME * 1.4) * 0.5;
	float az = brus((p + vec2(0, e)) * 0.5 + v * TIME) + brus((p + vec2(0, e)) * 1.3 - v.yx * TIME * 1.4) * 0.5;
	vec3 n = normalize(vec3((a - ax) * 0.55, 1.0, (a - az) * 0.55));
	vec3 titt = normalize(CAMERA_POSITION_WORLD - varld);
	float fres = pow(1.0 - clamp(dot(n, titt), 0.0, 1.0), 3.0);
	vec3 grund = lin(vec3(0.33, 0.74, 0.72)), djupt = lin(vec3(0.06, 0.31, 0.44));
	vec3 f = mix(grund, djupt, smoothstep(0.0, 0.75, djup));
	float skum = smoothstep(0.13, 0.02, djup + (a - 0.75) * 0.06 + sin(TIME * 0.8 + varld.x * 0.2 + varld.z * 0.13) * 0.012) * step(0.0001, djup);
	vec3 mineral = mix(lin(vec3(0.25,0.72,0.65)), lin(vec3(0.035,0.12,0.21)), smoothstep(0.0,0.84,djup));
	f = mix(f, mineral, below);
	f = mix(f, mix(lin(himmel), lin(vec3(0.11,0.24,0.28)), below), fres * 0.65);
	EMISSION = mineral * below * (0.17 + 0.04 * a);
	f = mix(f, vec3(0.9), skum * 0.75);
	// Solglitter
	float g = smoothstep(1.12, 1.3, a) * (1.0 - smoothstep(60.0, 260.0, length(varld - CAMERA_POSITION_WORLD)));
	ALBEDO = f + g * mix(0.22, 0.035, below);
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	// Looking down into the Inkwell opens a window onto the fry.
	// Keep the distant surface and the white lip of the ford intact.
	float opacity = clamp(0.5 + djup * 0.6 + fres * 0.4 + skum, 0.0, 0.96);
	float near_pool = below * (1.0 - smoothstep(25.0, 68.0, length(CAMERA_POSITION_WORLD - varld)));
	ALPHA = mix(opacity, min(opacity, 0.40 + 0.48 * fres + skum), near_pool);
	ROUGHNESS = 0.12; SPECULAR = 0.6;
}
