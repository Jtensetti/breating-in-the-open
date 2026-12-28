shader_type spatial;
render_mode cull_back;
#include "ljus.gdshaderinc"
// All animation räknas här, så att hundratals figurer kan röra sig samtidigt.
// CUSTOM0 = ledens plats och knäets höjd. CUSTOM1 = färg. UV = (ben, yta).
global uniform vec2 vind; global uniform float rorelse;
varying vec3 farg; varying float glod; varying float blixt; varying float is_;
mat2 r2(float a) { float s = sin(a), c = cos(a); return mat2(vec2(c, s), vec2(-s, c)); }
void vridx(inout vec3 p, inout vec3 n, vec3 o, float a) { mat2 m = r2(-a); p.yz = m * (p.yz - o.yz) + o.yz; n.yz = m * n.yz; }  // positivt = framåt för det som hänger ner
void vridy(inout vec3 p, inout vec3 n, vec3 o, float a) { mat2 m = r2(-a); p.xz = m * (p.xz - o.xz) + o.xz; n.xz = m * n.xz; }
void vridz(inout vec3 p, inout vec3 n, vec3 o, float a) { mat2 m = r2(a); p.xy = m * (p.xy - o.xy) + o.xy; n.xy = m * n.xy; }
void vertex() {
	int ben = int(UV.x + 0.5); int yta = int(UV.y + 0.5);
	vec3 led = CUSTOM0.xyz; float kna = CUSTOM0.w;
	vec3 p = VERTEX, n = NORMAL;
	float fas = INSTANCE_CUSTOM.x, amp = INSTANCE_CUSTOM.y;
	float pose = floor(INSTANCE_CUSTOM.z + 0.001), pr = fract(INSTANCE_CUSTOM.z + 0.001);
	int bitar = int(INSTANCE_CUSTOM.w + 0.5); int hand = bitar / 64; int fl = bitar - hand * 64;
	float fro = COLOR.a;
	bool frusen = (fl & 4) != 0; if (frusen) { amp *= 0.0; }
	float t = TIME + fro * 40.0; if (frusen) { t = fro * 40.0; }
	bool tva = false; if (pose < 100.0) {
		float s1 = sin(fas), lut = 0.0, sank = 0.0, vrid = 0.0;
		bool arm = ben == 3 || ben == 4, uben = ben == 1 || ben == 2, ovre = arm || ben == 5 || ben == 6;
		float sida = (ben == 1 || ben == 3) ? -1.0 : 1.0;
		float a = 0.0, k = 0.0, ut = 0.0;   // höft/axel, knä/armbåge, ut åt sidan
		float andas = sin(t * 1.6);
		if (uben) { float f = fas + (ben == 2 ? PI : 0.0); a = sin(f) * 0.72 * min(amp, 1.25); k = max(0.0, sin(f + 2.3)) * 1.15 * min(amp, 1.3) + 0.05; }
		if (arm) { float f = fas + (ben == 3 ? PI : 0.0); a = sin(f) * 0.62 * min(amp, 1.2) + andas * 0.025; k = 0.22 + 0.6 * min(amp, 1.2); ut = 0.1; }
		if (pose < 0.5) { sank = abs(cos(fas)) * 0.05 * min(amp, 1.2) - 0.02 * amp; lut = 0.13 * smoothstep(0.7, 1.7, amp); }
		else if (pose < 1.5) { if (uben) { a = sida * 0.55 + 0.15; k = 0.7; } if (arm) { a = 0.5; ut = 1.25 + sin(t * 9.0) * 0.1; k = 0.3; } }
		else if (pose < 2.5) { lut = 0.42; if (uben) { a = -0.35 + sin(t * 2.4 + sida) * 0.1; k = 0.35; } if (arm) { a = PI - 0.42; ut = 0.0; k = 0.0; } }
		else if (pose < 3.5) { float f = fas + (sida > 0.0 ? PI : 0.0); if (uben) { a = 0.75 + sin(f + PI) * 0.45 * amp; k = 1.35; } if (arm) { a = 2.45 + sin(f) * 0.45 * amp; k = 0.35; ut = 0.12; } }
		else if (pose < 4.5) { lut = 1.12; float f = t * 5.5 + (sida > 0.0 ? PI : 0.0); if (uben) { a = sin(f) * 0.42; k = 0.25; } if (arm) { a = 1.6 + sin(f) * 1.25; ut = 0.3; } sank = -0.35; }
		else if (pose < 5.5) { vrid = 1.15; sank = -0.17; if (uben) { a = sida * 0.5; k = 0.65; } if (arm) { ut = 1.15; a = sin(t * 3.0) * 0.15; } }
		else if (pose < 6.5) { if (uben) { a = 1.75; k = 1.9; } if (arm) { a = 1.35; k = 1.2; } }
		else if (pose < 7.5) { if (uben) { a = sida * 0.14; k = 0.18; } if (arm) { ut = 0.85; a = 0.1; } }
		else if (pose < 8.5) { if (uben) { a = 1.15; ut = 0.42; k = 1.25; } if (arm) { a = 0.85; k = 0.35; } sank = abs(s1) * 0.06 * amp; lut = 0.14 * smoothstep(0.6, 1.6, amp); }
		else { if (uben) { a = 1.35; k = 2.1; } if (arm) { a = 0.9; k = 0.2; } lut = 0.3; }   // på knä
		float sv = 0.0; float hv = 0.0;
		if (hand >= 1 && hand <= 3) {
			float up = smoothstep(0.0, 0.28, pr), ner = smoothstep(0.28, 0.52, pr), till = smoothstep(0.7, 1.0, pr);
			if (hand == 1) { sv = (-0.75 * up + 1.35 * ner) * (1.0 - till); if (ben == 4) { a = mix(mix(a, 2.6, up), 0.55, ner); ut = mix(0.35, -0.2, ner); k = mix(1.0, 0.05, ner); } }
			if (hand == 2) { sv = (0.9 * up - 1.65 * ner) * (1.0 - till); if (ben == 4) { a = 1.45; ut = mix(-0.7, 0.85, ner); k = mix(0.7, 0.05, ner); } }
			if (hand == 3) { hv = (-0.25 * up + 0.75 * ner) * (1.0 - till); if (arm) { a = mix(mix(a, 3.0, up), 0.75, ner); k = mix(0.9, 0.0, ner); ut = -0.12; } }
		} else if (hand == 4) { float u = smoothstep(0.0, 0.75, pr), d = smoothstep(0.88, 0.97, pr); if (arm) { a = mix(mix(a, 2.75, u), 0.5, d); k = mix(0.8, 0.1, d); } hv = -0.22 * u + 0.55 * d; if (ben >= 7 && ben <= 10) { a = 0.0; } }
		else if (hand == 5) { if (arm) { a = 1.35; k = 1.0; ut = -0.3; } sank -= 0.05; }
		else if (hand == 6) { if (ben == 4) { a = 1.2 + sin(t * 7.0) * 0.12; k = 1.55; ut = -0.25; } }
		else if (hand == 7) { hv = -0.24 * sin(pr * PI); if (arm) { a = -0.55 * sin(pr * PI); ut = 0.5; k = 0.5; } }
		else if (hand == 8) { hv = 0.34 * sin(pr * PI); if (arm) { a = -0.8 * sin(pr * PI); ut = 0.35; } }
		if (uben || arm) {
			if (kna > -90.0) { float w = smoothstep(kna + 0.03, kna - 0.03, VERTEX.y); vridx(p, n, vec3(0.0, kna, led.z), (uben ? -k : k) * w); }
			vridx(p, n, led, a); vridz(p, n, led, ut * sida);
		}
		if (ben >= 7 && ben <= 10) {
			float f = fas + ((ben == 7 || ben == 10) ? 0.0 : PI); float fk = pose > 1.5 && pose < 2.5 ? 0.0 : 1.0;
			if (kna > -90.0) { float w = smoothstep(kna + 0.05, kna - 0.05, VERTEX.y); vridx(p, n, vec3(led.x, kna, led.z), -max(0.0, sin(f + 2.2)) * 0.95 * min(amp, 1.2) * w * fk); }
			vridx(p, n, led, sin(f) * 0.62 * min(amp, 1.25) * fk + (pose > 1.5 && pose < 2.5 ? -0.9 : 0.0));
		}
		if (ben == 5) { vridx(p, n, led, -hv * 0.6 - lut * 0.7 + andas * 0.02 + (pose > 3.5 && pose < 4.5 ? -0.3 : 0.0)); vridy(p, n, led, sin(t * 0.45) * 0.16 * (1.0 - min(amp, 1.0)) - sv * 0.6); }
		if (ben == 6) { float l = clamp((led.y - VERTEX.y) * 1.1, 0.0, 1.0); float bak = min(amp, 1.6) * 0.42 + (pose > 1.5 && pose < 2.5 ? 0.55 : 0.0) + (pose > 0.5 && pose < 1.5 ? 0.9 : 0.0); vridx(p, n, led, -(bak * l + sin(t * 5.0 - VERTEX.y * 4.0) * 0.07 * l * (0.4 + min(amp, 1.5)) * rorelse)); vridz(p, n, led, sin(t * 2.2) * 0.05); }
		if (ben == 11 || ben == 12) { float sidv = ben == 11 ? -1.0 : 1.0; float l = abs(VERTEX.x - led.x); float oppna = pose > 1.5 && pose < 2.5 ? 1.35 : 0.0; vridz(p, n, led, sidv * (oppna + sin(fas * 1.0 - l * 0.25) * (0.12 + 0.3 * min(amp, 1.2)))); }
		if (ben == 13) { vridy(p, n, led, t * 1.2); }
		if (ben == 15) { vridy(p, n, led, t * 1.5); p.y += sin(t * 2.0) * 0.14; }
		if (ovre || (ben == 0 && VERTEX.y > 0.8 && VERTEX.y < 2.0)) { vridy(p, n, vec3(0.0), -sv); }
		vridx(p, n, vec3(0.0, 0.9, 0.0), -(lut + hv * 0.6) * ((uben && pose < 1.5) ? 0.0 : 1.0));
		p.y += sank;
		if (vrid != 0.0) { vridy(p, n, vec3(0.0), vrid); }
		if (pose > 5.5 && pose < 6.5) { p.y -= 0.22; vridx(p, n, vec3(0.0, 0.62, 0.0), -t * 12.5); }
		if (pose > 6.5 && pose < 7.5) { vridx(p, n, vec3(0.0), PI * 0.5 - 0.04); p.y += 0.17; }
		if (pose > 8.5) { p.y -= 3.1; }
	} else {
		if (ben == 13) { vridy(p, n, led, t * 0.7); }
		if (yta == 5) { vec3 v = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz; float h = max(VERTEX.y - 0.5, 0.0); p.xz += (vind * (0.5 + 0.5 * sin(TIME * 1.3 + v.x * 0.2 + VERTEX.y * 0.4)) + vec2(sin(TIME * 2.7 + VERTEX.x * 2.0 + v.z), cos(TIME * 2.3 + VERTEX.z * 2.0)) * 0.35) * 0.018 * h * rorelse; }
		if (yta == 1 && ben == 6) { p.z += sin(TIME * 3.0) * 0.1; }
	}
	VERTEX = p; NORMAL = n;
	vec3 f = CUSTOM1.rgb; glod = 0.0;
	if (yta == 1) { f *= COLOR.rgb * 1.12 + 0.03; }
	else if (yta == 2) { float h = fract(fro * 7.31); f = mix(mix(vec3(0.98, 0.8, 0.67), vec3(0.78, 0.55, 0.4), smoothstep(0.2, 0.6, h)), vec3(0.42, 0.27, 0.19), smoothstep(0.55, 0.95, h)); }
	else if (yta == 3) { float h = fract(fro * 13.7); f = h < 0.3 ? vec3(0.24, 0.15, 0.11) : h < 0.5 ? vec3(0.55, 0.3, 0.14) : h < 0.68 ? vec3(0.87, 0.7, 0.4) : h < 0.82 ? vec3(0.13, 0.12, 0.16) : h < 0.92 ? vec3(0.72, 0.3, 0.14) : vec3(0.8, 0.8, 0.84); f *= 0.9 + 0.2 * CUSTOM1.a; }
	else if (yta == 4) { glod = 1.0; }
	else if (yta == 5) { f *= COLOR.rgb; }
	blixt = (fl & 32) != 0 ? 1.0 : 0.0; is_ = frusen ? 1.0 : (fl & 8) != 0 ? 0.35 : 0.0;
	if ((fl & 1) != 0) { f = mix(f, vec3(1.0, 0.45, 0.12), 0.25); }
	if ((fl & 2) != 0) { f *= 0.72; }
	farg = lin(f);
}
void fragment() {
	vec3 f = mix(farg, vec3(0.45, 0.78, 0.95), is_ * 0.72);
	ALBEDO = f; ROUGHNESS = mix(0.95, 0.15, is_); SPECULAR = is_ * 0.6;
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	EMISSION = farg * glod * 1.7 + vec3(1.0, 0.95, 0.85) * blixt * 0.55 + f * rim * 0.12;
}
void light() { DIFFUSE_LIGHT += mjukt(dot(NORMAL, LIGHT)) * ATTENUATION * LIGHT_COLOR / PI; }
