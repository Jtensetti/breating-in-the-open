// Clear ice, used on glacier tongues, the pack ice of Rimewake and made ice.
// The include needs `penslar` from ljus.gdshaderinc.
float ih(vec2 p) { p = fract(p * vec2(0.1031, 0.1030)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x); }
// Distance to the nearest joint between plates, in the units of p.
float joint(vec2 p) {
	vec2 c = floor(p); float a = 9.0, b = 9.0;
	for (int j = -1; j <= 1; j++) { for (int i = -1; i <= 1; i++) {
		vec2 g = c + vec2(float(i), float(j));
		float d = length(g + vec2(ih(g), ih(g + 7.0)) - p);
		if (d < a) { b = a; a = d; } else { b = min(b, d); }
	} }
	return b - a;
}
// How far inside a dark well of meltwater this point lies. 1 in the middle.
float well(vec2 p, float ragged) {
	const float CELL = 11.0;
	vec2 c = floor(p / CELL - 0.5); float most = 0.0;
	for (int j = 0; j <= 1; j++) { for (int i = 0; i <= 1; i++) {
		vec2 g = c + vec2(float(i), float(j));
		if (ih(g + 3.0) > 0.74) { continue; }
		float r = 2.4 + 2.4 * ih(g + 11.0);
		most = max(most, 1.0 - length(g * CELL + CELL * (0.3 + 0.4 * vec2(ih(g), ih(g + 5.0))) - p) * (1.0 + ragged) / r);
	} }
	return most;
}
// `to_eye` points from the surface to the camera in world space. Each layer is
// looked up where the line of sight meets it, so the wells sink as you walk.
vec3 ice_look(vec2 p, vec3 to_eye, float px) {
	vec2 sink = -to_eye.xz / max(to_eye.y, 0.28);
	float cloud = texture(penslar, p * 0.041).g - 0.5;
	float fine = texture(penslar, p * 0.23).b - 0.5;
	vec3 f = mix(vec3(0.27, 0.58, 0.68), vec3(0.50, 0.72, 0.82), smoothstep(-0.22, 0.26, cloud + fine * 0.35));
	vec3 deep[4] = { vec3(0.20, 0.55, 0.61), vec3(0.10, 0.39, 0.47), vec3(0.055, 0.24, 0.33), vec3(0.025, 0.09, 0.15) };
	for (int k = 0; k < 4; k++) {
		float s = float(k);
		vec2 q = p + sink * (0.25 + 0.42 * s);
		float w = well(q, (texture(penslar, q * 0.13 + s * 0.17).g - 0.5) * 0.9);
		float edge = 0.04 + 0.19 * s;
		f = mix(f, deep[k] * (1.0 + fine * 0.5), smoothstep(edge, edge + 0.07, w) * 0.92);
		// Each shelf catches light on its rim.
		f += vec3(0.05, 0.11, 0.12) * smoothstep(edge - 0.03, edge + 0.01, w) * (1.0 - smoothstep(edge + 0.01, edge + 0.06, w));
	}
	float seen = 1.0 - smoothstep(0.05, 0.30, px);
	if (seen > 0.0) {
		vec2 bend = vec2(cloud, fine) * 0.8;
		float under = joint((p + sink * 0.55 + bend) * 0.47 + 9.0);
		f = mix(f, vec3(0.50, 0.78, 0.82), (1.0 - smoothstep(0.02, 0.09, under)) * 0.34 * seen);
		float top = joint((p + bend) * 0.21);
		f = mix(f, vec3(0.93, 0.98, 1.0), (1.0 - smoothstep(0.008 + px * 0.2, 0.028 + px * 0.4, top)) * 0.88 * seen);
		float hair = joint((p + bend * 0.6) * 0.72 + 31.0);
		f = mix(f, vec3(0.84, 0.95, 0.97), (1.0 - smoothstep(0.01, 0.035, hair)) * 0.45 * seen * smoothstep(-0.05, 0.2, cloud));
	}
	return f;
}
// The share of the sky that a smooth face throws back at the eye.
float sheen_of(vec3 n, vec3 eye) { return 0.05 + 0.50 * pow(1.0 - clamp(dot(n, eye), 0.0, 1.0), 4.0); }
