shader_type spatial;
#include "ljus.gdshaderinc"
varying vec3 varld;
float h2(vec2 p) { p = fract(p * vec2(0.1031, 0.1030)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x); }
float brus(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h2(i), h2(i + vec2(1, 0)), f.x), mix(h2(i + vec2(0, 1)), h2(i + vec2(1, 1)), f.x), f.y); }
void vertex() { varld = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	float d = length(varld - CAMERA_POSITION_WORLD);
	float nara = 1.0 - smoothstep(25.0, 110.0, d);
	float n = brus(varld.xz * 1.7) * 0.6 + brus(varld.xz * 5.3) * 0.4;
	float stor = brus(varld.xz * 0.11 + varld.y * 0.2);
	vec3 f = COLOR.rgb * (0.93 + stor * 0.14 + (n - 0.5) * 0.17 * nara);
	// Branta sidor får lager i berget
	vec3 nv = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	float brant = 1.0 - smoothstep(0.62, 0.8, nv.y);
	f = mix(f, f * (0.84 + 0.24 * brus(vec2(varld.y * 1.3 + stor * 3.0, 0.5))), brant);
	float strand = smoothstep(328.0,330.0,varld.y)*(1.-smoothstep(330.,332.,varld.y));
	f *= mix(vec3(1.),mix(vec3(0.68,0.80,0.96),vec3(0.99,0.97,1.),smoothstep(0.2,0.79,stor)),strand);
	ALBEDO = lin(f);
	float glod = COLOR.a;
	float puls = 0.75 + 0.25 * sin(TIME * 0.9 + varld.x * 0.4 + brus(varld.xz * 0.5) * 6.0);
	EMISSION = glod * lin(mix(vec3(0.35, 0.07, 0.03), vec3(1.0, 0.5, 0.1), smoothstep(0.35, 0.7, brus(varld.xz * 0.7 + TIME * 0.12)))) * 1.5 * puls;
	ROUGHNESS = 1.0; SPECULAR = 0.0;
}
void light() { DIFFUSE_LIGHT += mjukt(dot(NORMAL, LIGHT)) * ATTENUATION * LIGHT_COLOR / PI; }
