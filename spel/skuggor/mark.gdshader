shader_type spatial;
#include "ljus.gdshaderinc"
varying vec3 varld;
float h2(vec2 p) { p = fract(p * vec2(0.1031, 0.1030)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x); }
float brus(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h2(i), h2(i + vec2(1, 0)), f.x), mix(h2(i + vec2(0, 1)), h2(i + vec2(1, 1)), f.x), f.y); }
// Ängens fält. Samma formler finns i gras.gdshader. Ändra båda samtidigt.
float gronska(vec3 c) { return smoothstep(-0.05, 0.0, c.g - c.r) * smoothstep(0.14, 0.24, c.g - c.b); }
vec3 angsfarg(float f) {
	vec3 c = mix(vec3(0.30, 0.37, 0.17), vec3(0.46, 0.50, 0.21), smoothstep(0.22, 0.46, f));
	return mix(c, vec3(0.66, 0.58, 0.26), smoothstep(0.50, 0.76, f));
}
void vertex() { varld = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	float d = length(varld - CAMERA_POSITION_WORLD);
	float nara = 1.0 - smoothstep(25.0, 110.0, d);
	float n = 0.5;
	if (nara > 0.0) { n = brus(varld.xz * 1.7) * 0.6 + brus(varld.xz * 5.3) * 0.4; }
	float stor = brus(varld.xz * 0.11 + varld.y * 0.2);
	vec3 nv = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	float brant = 1.0 - smoothstep(0.62, 0.8, nv.y);
	vec3 f = COLOR.rgb;
	// Bara gräsgrön mark målas om. Väg, sand, snö, ljung och sten behåller sin färg.
	float gront = gronska(f) * (1.0 - brant);
	if (gront > 0.001) {
		float falt = brus(varld.xz * 0.045 + 11.0) * 0.65 + brus(varld.xz * 0.17 + 3.0) * 0.35;
		// Avlånga penseldrag bryter fältens kanter nära kameran
		float drag = 0.5;
		if (nara > 0.0) { drag = brus(vec2(dot(varld.xz, vec2(0.8, 0.6)) * 0.8 + stor * 4.0, dot(varld.xz, vec2(-0.6, 0.8)) * 3.4)); }
		vec3 a = angsfarg(falt + (drag - 0.5) * 0.24 * nara);
		// Varm umbra i svackorna i stället för blågrön skugga
		a *= mix(vec3(0.86, 0.77, 0.68), vec3(1.0), smoothstep(0.2, 0.5, stor));
		f = mix(f, a, gront * 0.78);
	}
	f *= 0.93 + stor * 0.14 + (n - 0.5) * 0.17 * nara;
	// Branta sidor får lager i berget
	if (brant > 0.0) { f = mix(f, f * (0.84 + 0.24 * brus(vec2(varld.y * 1.3 + stor * 3.0, 0.5))), brant); }
	// Den svala tonen på den här höjden gäller inte gräset, som annars blir limegrönt
	float strand = smoothstep(328.0,330.0,varld.y)*(1.-smoothstep(330.,332.,varld.y)) * (1.0 - gront);
	f *= mix(vec3(1.),mix(vec3(0.68,0.80,0.96),vec3(0.99,0.97,1.),smoothstep(0.2,0.79,stor)),strand);
	ALBEDO = lin(f);
	float glod = COLOR.a;
	if (glod > 0.0) {
		float puls = 0.75 + 0.25 * sin(TIME * 0.9 + varld.x * 0.4 + brus(varld.xz * 0.5) * 6.0);
		EMISSION = glod * lin(mix(vec3(0.35, 0.07, 0.03), vec3(1.0, 0.5, 0.1), smoothstep(0.35, 0.7, brus(varld.xz * 0.7 + TIME * 0.12)))) * 1.5 * puls;
	}
	ROUGHNESS = 1.0; SPECULAR = 0.0;
}
void light() { DIFFUSE_LIGHT += mjukt(dot(NORMAL, LIGHT)) * ATTENUATION * LIGHT_COLOR / PI; }
