shader_type sky;

uniform vec3 topp : source_color = vec3(0.22, 0.5, 0.84);
uniform vec3 kant : source_color = vec3(0.8, 0.91, 0.94);
uniform vec3 solf : source_color = vec3(1.0, 0.93, 0.75);
uniform vec3 soldir = vec3(0.4, 0.6, 0.3);
uniform float natt = 0.0; uniform float moln = 0.5; uniform float under = 0.0; uniform float t = 0.0;
float h2(vec2 p) { p = fract(p * vec2(0.1031, 0.1030)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x); }
float brus(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h2(i), h2(i + vec2(1, 0)), f.x), mix(h2(i + vec2(0, 1)), h2(i + vec2(1, 1)), f.x), f.y); }
float fbm(vec2 p) { float a = 0.0, k = 0.5; for (int i = 0; i < 4; i++) { a += brus(p) * k; p = p * 2.07 + 3.1; k *= 0.5; } return a; }
void sky() {
	vec3 d = EYEDIR; float y = max(d.y, 0.0);
	vec3 f = mix(kant, topp, pow(y, 0.55));
	if (d.y < 0.0) { f = mix(kant, kant * 0.75, clamp(-d.y * 3.0, 0.0, 1.0)); }
	float s = max(dot(d, normalize(soldir)), 0.0);
	f += solf * (pow(s, 6.0) * 0.16 + pow(s, 90.0) * 0.35) * (1.0 - natt);
	f = mix(f, vec3(1.0, 0.97, 0.88) * 1.6, smoothstep(0.99925, 0.9996, s) * (1.0 - natt));
	float m = max(dot(d, normalize(-soldir * vec3(1.0, 1.0, 0.6))), 0.0); f = mix(f, vec3(0.88, 0.93, 1.0), smoothstep(0.9993, 0.9995, m) * natt);
	if (natt > 0.01 && d.y > 0.0) { vec3 q = floor(d * 170.0); float st = h2(q.xy + q.z * 17.0); f += vec3(0.8, 0.9, 1.0) * step(0.9965, st) * natt * (0.4 + 0.6 * fract(st * 991.0)) * smoothstep(0.0, 0.25, d.y); }
	if (d.y > 0.01) {
		vec2 p = d.xz / (d.y + 0.16) * 1.35 + vec2(t * 0.006, t * 0.002);
		float c = fbm(p * 1.5); float c2 = fbm(p * 1.5 + normalize(soldir).xz * 0.14);
		float a = smoothstep(0.78 - moln * 0.36, 0.92 - moln * 0.26, c) * smoothstep(0.01, 0.16, d.y);
		vec3 vit = mix(mix(kant, vec3(1.0), 0.7) * mix(vec3(1.0), solf, 0.35), topp * 0.5 + kant * 0.42, clamp((c2 - c) * 4.0 + 0.35, 0.0, 1.0));
		f = mix(f, vit * mix(1.0, 0.22, natt), a * 0.92);
	}
	f = mix(f, mix(vec3(0.012, 0.02, 0.045), vec3(0.05, 0.14, 0.17), pow(max(1.0 - abs(d.y), 0.0), 3.0)), under);
	COLOR = f;
}
