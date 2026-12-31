varying vec2 uv; varying vec4 c; varying vec2 fart; varying float form; varying float ald;
void vertex() {
	uv = VERTEX.xy; c = COLOR; form = INSTANCE_CUSTOM.x; ald = INSTANCE_CUSTOM.y; fart = INSTANCE_CUSTOM.zw;
	vec3 m = MODEL_MATRIX[3].xyz; float s = length(MODEL_MATRIX[1].xyz);
	float v = fract(sin(dot(m.xz, vec2(12.9, 78.2))) * 43758.5) * 0.0;
	vec2 q = VERTEX.xy; if (form > 8.5) {
        q *= vec2(0.095, 1.85);
        q.x += q.y * clamp(fart.x, -0.5, 0.5);
    } else if (form > 7.5) { q *= vec2(0.16, 1.9); }
	VERTEX = (VIEW_MATRIX * vec4(m, 1.0)).xyz + vec3(q * s, 0.0);
}
float blobb(vec2 p) { return 1.0 - smoothstep(0.25, 1.0, length(p)); }
float formen() {
	int f = int(form + 0.5); vec2 p = uv; float r = length(p);
	if (f == 0) { return pow(max(1.0 - r, 0.0), 1.5); }
	if (f == 1) { p.y += 0.25; p.x *= 1.0 + max(p.y, -0.3) * 1.3; return smoothstep(0.75, 0.35, length(p)); }
	if (f == 2) { return smoothstep(1.0, 0.1, r * 1.16 + 0.16 * sin(atan(p.y, p.x) * 5.0 + ald * 3.0)) * 0.9; }
	if (f == 3) { float a = atan(p.y, p.x) + ald * 2.0; float g = abs(cos(a * 3.0)); return smoothstep(0.9, 0.7, r) * smoothstep(0.8, 0.97, g) + smoothstep(0.35, 0.2, r); }
	if (f == 4) { p.y -= 0.1; p.x *= 1.0 + max(p.y, 0.0) * 2.0; return smoothstep(0.72, 0.5, length(p)); }
	if (f == 5) { float z = abs(p.x - 0.3 * sign(fract(p.y * 1.4 + 0.3) - 0.5) * (1.0 - abs(p.y))); return smoothstep(0.22, 0.04, z) * smoothstep(1.0, 0.8, abs(p.y)); }
	if (f == 6) { float a = atan(p.y, p.x) + ald * 5.0; return smoothstep(0.16, 0.04, abs(r - 0.6)) * smoothstep(-0.4, 0.7, cos(a)); }
	if (f == 7) { return smoothstep(1.0, 0.3, r); }
	return smoothstep(1.0, 0.2, abs(p.x)) * smoothstep(1.0, 0.3, abs(p.y));
}
